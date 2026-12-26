"""Shared test fixtures."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import Any

from homeassistant.components.energy.data import async_get_manager
from homeassistant.components.recorder import Recorder
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.statistics import async_import_statistics
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_wait_recording_done,
)

DAYS = 20


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(
    recorder_mock: Recorder, enable_custom_integrations: None
) -> None:
    """Start the recorder first, then allow loading custom_components/sparlupe."""


def add_power(hass: HomeAssistant, entity_id: str, watts: Callable[[Any], float]) -> None:
    """Write hourly averages of a power sensor."""
    end = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
    async_import_statistics(
        hass,
        {
            "source": "recorder",
            "statistic_id": entity_id,
            "name": None,
            "unit_of_measurement": "W",
            "unit_class": "power",
            "mean_type": StatisticMeanType.ARITHMETIC,
            "has_sum": False,
        },
        [
            {"start": start, "mean": watts(start), "min": 0, "max": 9000}
            for start in (end - timedelta(hours=h) for h in range(DAYS * 24, 0, -1))
        ],
    )


def add_energy(
    hass: HomeAssistant,
    entity_id: str,
    watts: Callable[[Any], float],
    only: Callable[[Any], bool] = lambda _: True,
) -> None:
    """Write hourly readings of an energy meter, optionally only for some hours."""
    end = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
    total = 0.0
    rows = []
    for start in (end - timedelta(hours=h) for h in range(DAYS * 24, 0, -1)):
        total += watts(start) / 1000
        if only(start):
            rows.append({"start": start, "state": total, "sum": total})
    async_import_statistics(
        hass,
        {
            "source": "recorder",
            "statistic_id": entity_id,
            "name": None,
            "unit_of_measurement": "kWh",
            "unit_class": "energy",
            "mean_type": StatisticMeanType.NONE,
            "has_sum": True,
        },
        rows,
    )


@pytest.fixture
async def energy(hass: HomeAssistant) -> None:
    """An Energy dashboard with grid, solar, battery and two devices."""
    await async_setup_component(hass, "energy", {})
    hass.config.latitude = 48.6
    hour = lambda t: dt_util.as_local(t).hour  # noqa: E731
    add_energy(hass, "sensor.grid_in", lambda t: 600 if hour(t) < 6 else 900)
    add_energy(hass, "sensor.grid_out", lambda t: 100 if hour(t) == 12 else 0)
    add_energy(hass, "sensor.sun", lambda t: 1000 if 10 <= hour(t) <= 14 else 0)
    add_energy(hass, "sensor.battery_in", lambda t: 200 if hour(t) == 12 else 0)
    add_energy(hass, "sensor.battery_out", lambda t: 180 if hour(t) == 20 else 0)
    add_power(hass, "sensor.server_power", lambda t: 100)
    add_energy(hass, "sensor.server_energy", lambda t: 100)
    add_power(hass, "sensor.plug_power", lambda t: 60)
    add_energy(hass, "sensor.washer_energy", lambda t: 800 if hour(t) == 11 else 2)
    await async_wait_recording_done(hass)
    await (await async_get_manager(hass)).async_update(
        {
            "energy_sources": [
                {
                    "type": "grid",
                    "stat_energy_from": "sensor.grid_in",
                    "stat_energy_to": "sensor.grid_out",
                    "stat_cost": None,
                    "entity_energy_price": None,
                    "number_energy_price": 0.3441,
                    "stat_compensation": None,
                    "entity_energy_price_export": None,
                    "number_energy_price_export": 0.07,
                    "cost_adjustment_day": 0,
                },
                {
                    "type": "solar",
                    "stat_energy_from": "sensor.sun",
                    "config_entry_solar_forecast": None,
                },
                {
                    "type": "battery",
                    "stat_energy_from": "sensor.battery_out",
                    "stat_energy_to": "sensor.battery_in",
                    "capacity": 10,
                },
            ],
            "device_consumption": [
                {
                    "stat_consumption": "sensor.server_energy",
                    "stat_rate": "sensor.server_power",
                    "name": "Server",
                },
                {"stat_consumption": "sensor.washer_energy", "name": "Waschmaschine"},
            ],
        }
    )


@pytest.fixture
async def entry(hass: HomeAssistant, energy: None) -> MockConfigEntry:
    """A running Sparlupe."""
    config_entry = MockConfigEntry(
        domain="sparlupe",
        title="Sparlupe",
        data={"price": 0.3441, "feed_in": 0.07, "pv_kwp": 8, "import_devices": True},
    )
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    return config_entry
