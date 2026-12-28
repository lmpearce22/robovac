"""Button entities for RoboVac SES station commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ID, CONF_MODEL, CONF_NAME, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_VACS, DOMAIN
from .vacuums import ROBOVAC_MODELS, resolve_model_code

if TYPE_CHECKING:
    from .vacuum import RoboVacEntity


def _device_info(item: dict) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, item[CONF_ID])},
        name=item[CONF_NAME],
    )


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RoboVac button entities for models with SES station commands."""
    vacuums = config_entry.data[CONF_VACS]
    entities: list[ButtonEntity] = []

    for key in vacuums:
        item = vacuums[key]
        model_code = resolve_model_code(item.get(CONF_MODEL) or "")
        model_class = ROBOVAC_MODELS.get(model_code)
        if model_class is None:
            continue
        station_commands = getattr(model_class, "station_commands", None)
        if not isinstance(station_commands, dict):
            continue
        for command_key, spec in station_commands.items():
            if not isinstance(spec, dict):
                continue
            entities.append(RobovacStationButton(item, str(command_key), spec))

    async_add_entities(entities)


class RobovacStationButton(ButtonEntity):
    """Trigger a Self-Empty Station command such as dust collection."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, item: dict, command_key: str, spec: dict[str, Any]) -> None:
        self.robovac_id = item[CONF_ID]
        self._dps_code = str(spec["code"])
        self._payload = spec["payload"]
        self._attr_unique_id = f"{item[CONF_ID]}_{command_key}"
        self._attr_name = str(spec.get("name") or command_key.replace("_", " ").title())
        self._attr_icon = str(spec.get("icon") or "mdi:robot-vacuum")
        self._attr_device_info = _device_info(item)

    async def async_press(self) -> None:
        """Send the station command payload to the vacuum."""
        vacuum_entity = self._vacuum()
        if not (vacuum_entity and vacuum_entity.vacuum is not None):
            return
        await vacuum_entity.vacuum.async_set({self._dps_code: self._payload})

    def _vacuum(self) -> RoboVacEntity | None:
        try:
            return cast(
                "RoboVacEntity | None",
                self.hass.data[DOMAIN][CONF_VACS].get(self.robovac_id),
            )
        except KeyError:
            return None
