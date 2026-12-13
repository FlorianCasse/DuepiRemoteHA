"""Climate entity: temperature API names across Home Assistant versions (issue #20)."""

from __future__ import annotations

import enum
import importlib
import sys
from types import ModuleType, SimpleNamespace

import pytest

PACKAGE = "custom_components.duepi"


class _CoordinatorEntity:
    def __init__(self, coordinator: object) -> None:
        self.coordinator = coordinator

    def __class_getitem__(cls, _item: object) -> type[_CoordinatorEntity]:
        return cls

    @property
    def available(self) -> bool:
        return True


class _HVACMode(enum.StrEnum):
    OFF = "off"
    HEAT = "heat"


class _HVACAction(enum.StrEnum):
    OFF = "off"
    IDLE = "idle"
    HEATING = "heating"


class _Feature(enum.IntFlag):
    TARGET_TEMPERATURE = 1
    FAN_MODE = 8
    PRESET_MODE = 16
    TURN_OFF = 128
    TURN_ON = 256


class _OldClimateEntity:
    """Climate base of Home Assistant < 2026.11: old names only."""


class _NativeClimateEntity:
    """Climate base of Home Assistant >= 2026.11: native_* names exist."""

    _attr_native_temperature_unit: str
    _attr_native_current_temperature: float | None = None
    _attr_native_target_temperature: float | None = None

    @property
    def native_current_temperature(self) -> float | None:
        return self._attr_native_current_temperature

    @property
    def native_target_temperature(self) -> float | None:
        return self._attr_native_target_temperature

    @property
    def native_temperature_unit(self) -> str:
        return self._attr_native_temperature_unit


def _load_climate(
    duepi: SimpleNamespace, monkeypatch: pytest.MonkeyPatch, base: type
) -> ModuleType:
    climate_component = ModuleType("homeassistant.components.climate")
    climate_component.ClimateEntity = base
    climate_component.ClimateEntityFeature = _Feature
    climate_component.HVACAction = _HVACAction
    climate_component.HVACMode = _HVACMode
    entity_platform = ModuleType("homeassistant.helpers.entity_platform")
    entity_platform.AddEntitiesCallback = object
    update_coordinator = ModuleType("homeassistant.helpers.update_coordinator")
    update_coordinator.CoordinatorEntity = _CoordinatorEntity
    device_registry = ModuleType("homeassistant.helpers.device_registry")
    device_registry.DeviceInfo = dict
    const = ModuleType("homeassistant.const")
    const.ATTR_TEMPERATURE = "temperature"
    const.UnitOfTemperature = SimpleNamespace(CELSIUS="°C")
    for name, module in {
        "homeassistant.components.climate": climate_component,
        "homeassistant.helpers.entity_platform": entity_platform,
        "homeassistant.helpers.update_coordinator": update_coordinator,
        "homeassistant.helpers.device_registry": device_registry,
        "homeassistant.const": const,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)
    for name in (f"{PACKAGE}.climate", f"{PACKAGE}.device"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    return importlib.import_module(f"{PACKAGE}.climate")


def _entity(climate: ModuleType, duepi: SimpleNamespace, **state: object) -> object:
    data = duepi.api.DuepiStoveState(
        **{
            "power_on": True,
            "status_text": "Heating",
            "room_temperature": 20.5,
            "working_power": 3,
            "set_temperature": 21,
            "raw_online": True,
            "online": True,
            **state,
        }
    )
    coordinator = SimpleNamespace(data=data)
    entry = SimpleNamespace(data={"device_id": "relay_0000"})
    return climate.DuepiClimateEntity(coordinator, entry)


def test_native_names_on_home_assistant_2026_11(
    duepi_test_modules: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """protects=on HA >= 2026.11 the entity provides only the native_* names, so
    HA logs no deprecation warning and keeps working after 2027.11 (issue #20);
    fails_when=an old name is still defined by the entity; no_claim=HA's own
    unit conversion."""
    climate = _load_climate(duepi_test_modules, monkeypatch, _NativeClimateEntity)
    assert climate.NATIVE_TEMPERATURE_API is True
    entity = _entity(climate, duepi_test_modules)
    assert entity.native_current_temperature == 20.5
    assert entity.native_target_temperature == 21
    assert entity.native_temperature_unit == "°C"
    own = vars(climate.DuepiClimateEntity)
    for old in ("current_temperature", "target_temperature", "_attr_temperature_unit"):
        assert old not in own


def test_old_names_on_older_home_assistant(
    duepi_test_modules: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """protects=HA 2024.6-2026.10 (allowed by hacs.json) still gets the room and
    target temperatures (issue #20 compatibility); fails_when=only native_* names
    are defined; no_claim=behaviour of versions older than 2024.6."""
    climate = _load_climate(duepi_test_modules, monkeypatch, _OldClimateEntity)
    assert climate.NATIVE_TEMPERATURE_API is False
    entity = _entity(climate, duepi_test_modules)
    assert entity.current_temperature == 20.5
    assert entity.target_temperature == 21
    assert entity._attr_temperature_unit == "°C"
    assert "native_current_temperature" not in vars(climate.DuepiClimateEntity)


@pytest.mark.parametrize(
    ("status", "power_on", "flame_on", "mode", "action"),
    [
        ("Off", False, False, "off", "off"),
        ("Shutdown", False, False, "off", "off"),
        ("Ignition", True, True, "heat", "heating"),
        ("Heating", True, True, "heat", "heating"),
        ("Standby", True, False, "heat", "idle"),  # phase 0x10xx (issue #19)
        ("Phase 7", True, None, "heat", "heating"),
    ],
)
def test_hvac_mode_and_action_per_phase(
    duepi_test_modules: SimpleNamespace,
    monkeypatch: pytest.MonkeyPatch,
    status,
    power_on,
    flame_on,
    mode,
    action,
) -> None:
    """protects=eco stand-by shows heat mode with an idle action, like the cloud
    stand-by (#13), so OFF stays available and HA does not show it as heating
    (issue #19.2); fails_when=stand-by reads as off or heating; no_claim=frontend."""
    climate = _load_climate(duepi_test_modules, monkeypatch, _NativeClimateEntity)
    entity = _entity(
        climate, duepi_test_modules, status_text=status, power_on=power_on, flame_on=flame_on
    )
    assert entity.hvac_mode == mode
    assert entity.hvac_action == action
