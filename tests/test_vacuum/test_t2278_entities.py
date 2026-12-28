"""Tests for T2278 L60 Hybrid SES Home Assistant entities and commands."""

from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from homeassistant.const import (
    CONF_ACCESS_TOKEN,
    CONF_DESCRIPTION,
    CONF_ID,
    CONF_IP_ADDRESS,
    CONF_MAC,
    CONF_MODEL,
    CONF_NAME,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from custom_components.robovac.button import async_setup_entry as async_setup_button_entry
from custom_components.robovac.const import (
    CONF_ROOM_SEGMENT_MAP_ID,
    CONF_ROOM_SEGMENTS,
    CONF_VACS,
)
from custom_components.robovac.proto_decode import (
    build_select_rooms_clean_mode,
    decode_undisturbed,
    encode_undisturbed_request,
)
from custom_components.robovac.robovac import RoboVac
from custom_components.robovac.select import async_setup_entry as async_setup_select_entry
from custom_components.robovac.sensor import async_setup_entry as async_setup_sensor_entry
from custom_components.robovac.switch import async_setup_entry as async_setup_switch_entry
from custom_components.robovac.vacuum import RoboVacEntity
from custom_components.robovac.vacuums.base import RobovacCommand


def _vacuum_config(model: str = "T2278") -> dict[str, Any]:
    return {
        CONF_NAME: "Test Vacuum",
        CONF_ID: f"test_{model.lower()}",
        CONF_MODEL: model,
        CONF_IP_ADDRESS: "192.168.1.100",
        CONF_ACCESS_TOKEN: "test_key",
        CONF_DESCRIPTION: model,
        CONF_MAC: "aa:bb:cc:dd:ee:ff",
    }


def _t2278_entity(extra: dict[str, Any] | None = None) -> tuple[RoboVacEntity, RoboVac]:
    data = {**_vacuum_config(), **(extra or {})}
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2278",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(data)
    return entity, robovac


@pytest.mark.asyncio
async def test_t2278_exposes_cleaning_config_entities() -> None:
    """T2278 exposes clean type, mop level, fan, room, DND, BoostIQ, and edge mop."""
    entry = SimpleNamespace(data={CONF_VACS: {"vacuum": _vacuum_config()}})
    select_entities: list[Any] = []
    switch_entities: list[Any] = []
    button_entities: list[Any] = []

    await async_setup_select_entry(None, entry, select_entities.extend)
    await async_setup_switch_entry(None, entry, switch_entities.extend)
    await async_setup_button_entry(None, entry, button_entities.extend)

    assert [entity.name for entity in select_entities] == [
        "Fan speed",
        "Clean type",
        "Mop level",
        "Room",
    ]
    assert [entity.name for entity in switch_entities] == [
        "Edge mopping",
        "Do not disturb",
        "BoostIQ",
    ]
    assert [entity.name for entity in button_entities] == [
        "Empty dust bin",
        "Cut hair",
    ]
    clean_type = next(entity for entity in select_entities if entity.name == "Clean type")
    assert clean_type.options == [
        "Sweep only",
        "Mop only",
        "Vacuum and mop",
        "Vacuum then mop",
    ]
    mop_level = next(entity for entity in select_entities if entity.name == "Mop level")
    assert mop_level.options == ["Low", "Middle", "High"]
    fan = next(entity for entity in select_entities if entity.name == "Fan speed")
    assert fan.options == ["Quiet", "Standard", "Turbo", "Max"]


@pytest.mark.asyncio
async def test_non_ses_models_do_not_create_station_buttons() -> None:
    """Station buttons stay off models that do not declare SES commands."""
    entry = SimpleNamespace(data={CONF_VACS: {"vacuum": _vacuum_config("T2276")}})
    button_entities: list[Any] = []
    await async_setup_button_entry(None, entry, button_entities.extend)
    assert button_entities == []


@pytest.mark.asyncio
async def test_t2278_exposes_decoded_status_and_consumable_sensors(
    hass: HomeAssistant,
) -> None:
    """T2278 creates the protobuf sensors already supported by sensor.py."""
    entry = SimpleNamespace(data={CONF_VACS: {"vacuum": _vacuum_config()}})
    sensor_entities: list[Any] = []
    await async_setup_sensor_entry(hass, entry, sensor_entities.extend)
    names = [entity.name for entity in sensor_entities]
    for expected in (
        "Battery",
        "Error",
        "Notification",
        "Side Brush",
        "Rolling Brush",
        "Filter",
        "Sensor",
        "Mop",
        "Dust Bag",
        "Last Clean",
        "Station Status",
        "Last Clean Area",
        "Last Clean Duration",
        "Firmware",
        "WiFi Signal",
        "WiFi SSID",
    ):
        assert expected in names
    assert "Clean Type" not in names
    assert "Scraper" not in names


@pytest.mark.asyncio
async def test_t2278_room_clean_protobuf_uses_one_based_order_and_map_id() -> None:
    """L60 room cleaning sends 1-based order and SelectRoomsClean map_id."""
    entity, robovac = _t2278_entity(
        {
            CONF_ROOM_SEGMENT_MAP_ID: 4,
            CONF_ROOM_SEGMENTS: "2:Kitchen,3:Lounge",
        }
    )
    await entity.async_send_command(
        "roomClean",
        {"room_ids": [2], "map_id": 4, "count": 1},
    )
    expected = build_select_rooms_clean_mode([2], map_id=4, clean_times=1)
    robovac.async_set.assert_awaited_once_with({"152": expected})
    assert expected == "DggBIgoKBAgCEAEQARgE"


@pytest.mark.asyncio
async def test_t2278_room_clean_defaults_to_configured_map_id() -> None:
    """Room cleaning falls back to the configured map ID when none is supplied."""
    entity, robovac = _t2278_entity({CONF_ROOM_SEGMENT_MAP_ID: 7})
    await entity.async_send_command("roomClean", {"roomIds": [3], "count": 1})
    expected = build_select_rooms_clean_mode([3], map_id=7, clean_times=1)
    robovac.async_set.assert_awaited_once_with({"152": expected})


@pytest.mark.asyncio
async def test_t2278_boost_iq_toggle_writes_dps_159() -> None:
    """BoostIQ send_command writes the L60 DPS 159 boolean."""
    entity, robovac = _t2278_entity()
    entity._attr_boost_iq = "False"
    entity._attr_robovac_supported = robovac.getRoboVacFeatures()
    await entity.async_send_command("boostIQ")
    robovac.async_set.assert_awaited_once_with({"159": True})


@pytest.mark.asyncio
async def test_t2278_dnd_toggle_writes_protobuf_dps_157() -> None:
    """Do Not Disturb writes an UndisturbedRequest rather than a boolean."""
    entity, robovac = _t2278_entity()
    entity.tuyastatus = {"157": encode_undisturbed_request(enabled=False)}
    entity._attr_do_not_disturb = "False"
    await entity.async_send_command("doNotDisturb")
    payload = robovac.async_set.await_args.args[0]["157"]
    assert decode_undisturbed(payload)["enabled"] is True


@pytest.mark.asyncio
async def test_t2278_station_send_command_payloads() -> None:
    """vacuum.send_command can trigger SES dust collection and hair cutting."""
    entity, robovac = _t2278_entity()
    await entity.async_send_command("emptyDustBin")
    await entity.async_send_command("cutHair")
    await entity.async_send_command("173", {"value": "BBICGAE="})
    assert robovac.async_set.await_args_list[0].args[0] == {"173": "BBICGAE="}
    assert robovac.async_set.await_args_list[1].args[0] == {"173": "BBICMAE="}
    assert robovac.async_set.await_args_list[2].args[0] == {"173": "BBICGAE="}


@pytest.mark.asyncio
async def test_station_send_command_rejected_on_non_ses_model(
    mock_vacuum_data: dict[str, Any],
) -> None:
    """Non-SES models refuse station commands instead of writing DPS 173."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2118",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    robovac.async_set = AsyncMock(return_value=True)
    with patch("custom_components.robovac.vacuum.RoboVac", return_value=robovac):
        entity = RoboVacEntity(mock_vacuum_data)
    with pytest.raises(HomeAssistantError, match="does not support station command"):
        await entity.async_send_command("emptyDustBin")
    robovac.async_set.assert_not_awaited()


@pytest.mark.asyncio
async def test_t2278_spot_clean_uses_known_payload() -> None:
    """Spot clean sends the L60 START_SPOT_CLEAN ModeCtrlRequest."""
    entity, robovac = _t2278_entity()
    await entity.async_clean_spot()
    robovac.async_set.assert_awaited_once_with({"152": "BggDMgIIAQ=="})


@pytest.mark.asyncio
async def test_t2278_station_button_press_sends_payload() -> None:
    """Empty-dust and cut-hair buttons write the station payloads."""
    from custom_components.robovac.button import RobovacStationButton
    from custom_components.robovac.vacuums.T2278 import T2278

    item = _vacuum_config()
    button = RobovacStationButton(item, "empty_dust", T2278.station_commands["empty_dust"])
    device = MagicMock()
    device.async_set = AsyncMock()
    vacuum = MagicMock()
    vacuum.vacuum = device
    hass = MagicMock()
    hass.data = {"robovac": {"vacuums": {item[CONF_ID]: vacuum}}}
    button.hass = hass
    await button.async_press()
    device.async_set.assert_awaited_once_with({"173": "BBICGAE="})


def test_t2278_spot_mode_is_supported() -> None:
    """T2278 advertises CLEAN_SPOT and maps a real spot payload."""
    with patch("custom_components.robovac.robovac.TuyaDevice.__init__", return_value=None):
        robovac = RoboVac(
            model_code="T2278",
            device_id="test_id",
            host="192.168.1.100",
            local_key="test_key",
        )
    assert robovac.supportsRoboVacCommandValue(RobovacCommand.MODE, "spot")
    assert robovac.getRoboVacCommandValue(RobovacCommand.MODE, "spot") == "BggDMgIIAQ=="
