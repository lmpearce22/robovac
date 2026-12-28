"""eufy Clean L60 Hybrid SES (T2278)"""
import logging
from homeassistant.components.vacuum import VacuumActivity, VacuumEntityFeature
from .base import RoboVacEntityFeature, RobovacCommand, RobovacModelDetails

_LOGGER = logging.getLogger(__name__)


class T2278(RobovacModelDetails):
    expose_config_entities = True
    expose_room_select = True
    dnd_encoding = "protobuf"
    default_clean_param_dps154 = "EgoOCgIIAhoCCAEiBAgBEAASAA=="
    clean_type_select_keys = (
        "sweep_only",
        "mop_only",
        "sweep_and_mop",
        "sweep_then_mop",
    )
    consumable_sensor_keys = (
        "side_brush",
        "rolling_brush",
        "filter_mesh",
        "sensor",
        "mop",
        "dustbag",
    )
    station_commands = {
        "empty_dust": {
            "code": 173,
            "payload": "BBICGAE=",
            "name": "Empty dust bin",
            "icon": "mdi:delete-sweep",
        },
        "cut_hair": {
            "code": 173,
            "payload": "BBICMAE=",
            "name": "Cut hair",
            "icon": "mdi:content-cut",
        },
    }

    homeassistant_features = (
        VacuumEntityFeature.CLEAN_SPOT
        | VacuumEntityFeature.FAN_SPEED
        | VacuumEntityFeature.LOCATE
        | VacuumEntityFeature.PAUSE
        | VacuumEntityFeature.RETURN_HOME
        | VacuumEntityFeature.SEND_COMMAND
        | VacuumEntityFeature.START
        | VacuumEntityFeature.STATE
        | VacuumEntityFeature.STOP
    )
    robovac_features = (
        RoboVacEntityFeature.CLEANING_TIME
        | RoboVacEntityFeature.CLEANING_AREA
        | RoboVacEntityFeature.DO_NOT_DISTURB
        | RoboVacEntityFeature.AUTO_RETURN
        | RoboVacEntityFeature.ROOM
        | RoboVacEntityFeature.ZONE
        | RoboVacEntityFeature.BOOST_IQ
        | RoboVacEntityFeature.MAP
    )
    commands = {
        RobovacCommand.MODE: {
            "code": 152,
            "values": {
                "standby": "AA==",
                "pause": "AggN",
                "stop": "AggG",
                "return": "AggG",
                "auto": "BBoCCAE=",
                "spot": "BggDMgIIAQ==",
                "vacuum_and_mop": "AggB",
                "nosweep": "AggO",
                "AA==": "standby",
                "AggB": "vacuum_and_mop",
                "AggN": "pause",
                "AggG": "stop",
                "BBoCCAE=": "auto",
                "BggDMgIIAQ==": "spot",
                "AggO": "nosweep",
            },
        },
        RobovacCommand.START_PAUSE: {  # via mode command
            "code": 152,
            "values": {
                "pause": "AggN",
            },
        },
        RobovacCommand.RETURN_HOME: {  # via mode command
            "code": 152,
            "values": {
                "return": "AggG",
            },
        },
        RobovacCommand.STATUS: {  # works
            "code": 153,
            "values": {
                "AA==": "Standby",
                "AggB": "Paused",
                "AhAB": "Sleeping",
                "BBADGgA=": "Charging",
                "BBAHQgA=": "Heading Home",
                "BgoAEAUyAA==": "Cleaning",
                "BgoAEAVSAA==": "Positioning",
                "BhADGgIIAQ==": "Completed",
                "CAoAEAUyAggB": "Paused",
                "CAoCCAEQBTIA": "Room Cleaning",
                "CAoCCAEQBVIA": "Room Positioning",
                "CAoCCAIQBTIA": "Zone Cleaning",
                "CAoCCAIQBVIA": "Zone Positioning",
                "CgoCCAEQBTICCAE=": "Room Paused",
                "CgoCCAIQBTICCAE=": "Zone Paused",
            },
        },
        RobovacCommand.CLEAN_PARAM: {
            "code": 154,
        },
        RobovacCommand.AUTO_RETURN: {
            "code": 156,
        },
        RobovacCommand.DO_NOT_DISTURB: {
            "code": 157,
        },
        RobovacCommand.FAN_SPEED: {
            "code": 158,
            "values": {
                "quiet": "Quiet",
                "standard": "Standard",
                "turbo": "Turbo",
                "max": "Max",
            },
        },
        RobovacCommand.BOOST_IQ: {
            "code": 159,
        },
        RobovacCommand.LOCATE: {
            "code": 160,
            "values": {
                "locate": "true",
            },
        },
        RobovacCommand.BATTERY: {
            "code": 163,
        },
        RobovacCommand.CLEAN_RECORDS: {
            "code": 164,
        },
        RobovacCommand.ANALYSIS_STATS: {
            "code": 167,
        },
        RobovacCommand.CONSUMABLES: {
            "code": 168,
        },
        RobovacCommand.DEVICE_INFO: {
            "code": 169,
        },
        RobovacCommand.WORK_STATUS_V2: {
            "code": 173,
        },
        RobovacCommand.UNISETTING: {
            "code": 176,
        },
        RobovacCommand.ERROR: {
            "code": 177,
        },
        RobovacCommand.ACTIVE_ERRORS: {
            "code": 178,
        },
        RobovacCommand.LAST_CLEAN: {
            "code": 179,
        },
    }

    activity_mapping = {
        "Cleaning": VacuumActivity.CLEANING,
        "Charging": VacuumActivity.DOCKED,
        "Completed": VacuumActivity.DOCKED,
        "Heading Home": VacuumActivity.RETURNING,
        "Paused": VacuumActivity.PAUSED,
        "Positioning": VacuumActivity.CLEANING,
        "Room Cleaning": VacuumActivity.CLEANING,
        "Room Paused": VacuumActivity.PAUSED,
        "Room Positioning": VacuumActivity.CLEANING,
        "Sleeping": VacuumActivity.IDLE,
        "Standby": VacuumActivity.IDLE,
        "Zone Cleaning": VacuumActivity.CLEANING,
        "Zone Paused": VacuumActivity.PAUSED,
        "Zone Positioning": VacuumActivity.CLEANING,
    }

    @classmethod
    def decode_dps(cls, dps_code: int | str, raw_b64: str) -> str | None:
        """Decode a T2278 DPS value using protobuf. Returns None to fall back."""
        from custom_components.robovac.proto_decode import (
            decode_analysis_response,
            decode_analysis_stats,
            decode_clean_param_response,
            decode_clean_record_list,
            decode_consumable_response,
            decode_device_info,
            decode_error_code,
            decode_undisturbed,
            decode_unisetting_response,
            decode_work_status_v2,
        )

        try:
            code = int(dps_code)
        except (TypeError, ValueError):
            return None

        try:
            if code == 154:
                decoded = decode_clean_param_response(raw_b64)
                running = decoded.get("running_clean_param") or decoded.get("clean_param") or {}
                return running.get("fan") or running.get("clean_type") or (
                    str(decoded) if decoded else None
                )
            if code == 157:
                return "True" if decode_undisturbed(raw_b64).get("enabled") else "False"
            if code == 164:
                records = decode_clean_record_list(raw_b64)
                return f"{len(records)} record(s)" if records else None
            if code == 167:
                decoded = decode_analysis_stats(raw_b64)
                return str(decoded) if decoded else None
            if code == 168:
                hours = decode_consumable_response(raw_b64)
                if not hours:
                    return None
                return " | ".join(f"{key}: {value}h" for key, value in hours.items())
            if code == 169:
                decoded = decode_device_info(raw_b64)
                return str(decoded) if decoded else None
            if code == 173:
                return decode_work_status_v2(raw_b64)
            if code == 176:
                decoded = decode_unisetting_response(raw_b64)
                return str(decoded) if decoded else None
            if code in (177, 178):
                return decode_error_code(raw_b64)
            if code == 179:
                decoded = decode_analysis_response(raw_b64)
                return str(decoded) if decoded else None
        except Exception as exc:
            _LOGGER.warning("proto_decode failed for DPS %s value %r: %s", dps_code, raw_b64, exc)
        return None
