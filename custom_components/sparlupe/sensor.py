"""The most important results as sensors, for own dashboards and automations."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN, NAME
from .coordinator import SparlupeConfigEntry, SparlupeCoordinator


@dataclass(frozen=True, kw_only=True)
class SparlupeSensorDescription(SensorEntityDescription):
    """A sensor and where its value comes from."""

    value: Callable[[dict[str, Any]], float | None]
    money: str | None = None


def _base(key: str) -> Callable[[dict[str, Any]], float | None]:
    return lambda data: data["base"][key] if data["base"] else None


SENSORS = (
    SparlupeSensorDescription(
        key="base_load",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value=_base("watts"),
    ),
    SparlupeSensorDescription(
        key="base_load_unknown",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value=_base("unknown"),
    ),
    SparlupeSensorDescription(
        key="base_load_known",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value=_base("known_share"),
    ),
    SparlupeSensorDescription(key="base_load_cost", money="", value=_base("cost_year")),
    SparlupeSensorDescription(
        key="saved_kwh_value",
        money="/kWh",
        suggested_display_precision=3,
        value=lambda data: data["value"]["months"][dt_util.now().month - 1]
        if data["value"]
        else None,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SparlupeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors."""
    async_add_entities(SparlupeSensor(entry.runtime_data, description) for description in SENSORS)


class SparlupeSensor(CoordinatorEntity[SparlupeCoordinator], SensorEntity):
    """One result of the report."""

    _attr_has_entity_name = True
    entity_description: SparlupeSensorDescription

    def __init__(
        self, coordinator: SparlupeCoordinator, description: SparlupeSensorDescription
    ) -> None:
        """Set up name, unit and device."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_translation_key = description.key
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)}, name=NAME, entry_type=DeviceEntryType.SERVICE
        )
        if description.money is not None:
            currency = coordinator.hass.config.currency
            self._attr_native_unit_of_measurement = f"{currency}{description.money}"

    @property
    def available(self) -> bool:
        """Only available once something was calculated."""
        return super().available and self.coordinator.data is not None

    @property
    def native_value(self) -> float | None:
        """The current result."""
        return self.entity_description.value(self.coordinator.data)
