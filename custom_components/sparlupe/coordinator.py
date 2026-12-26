"""Keeps the report up to date: once an hour and after every change."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import CONF_FEED_IN, CONF_PRICE, CONF_PV_KWP, DOMAIN
from .history import History
from .report import Inputs, build_report
from .sources import async_energy_sources
from .store import DeviceStore

_LOGGER = logging.getLogger(__name__)

type SparlupeConfigEntry = ConfigEntry[SparlupeCoordinator]


class SparlupeCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Reads the statistics and calculates the report."""

    config_entry: SparlupeConfigEntry

    def __init__(self, hass: HomeAssistant, entry: SparlupeConfigEntry, store: DeviceStore) -> None:
        """Prepare, without reading anything yet."""
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN)
        self.store = store
        self.history = History(hass)
        self.used_settings: dict[str, Any] = {}
        """Prices of the current report."""

    @property
    def settings(self) -> dict[str, Any]:
        """Prices from the setup, replaced by later changes."""
        return {**self.config_entry.data, **self.config_entry.options}

    async def async_change_settings(self, changes: dict[str, Any]) -> None:
        """Save new prices and calculate the report again."""
        options = {**self.config_entry.options, **changes}
        self.used_settings = {**self.config_entry.data, **options}
        self.hass.config_entries.async_update_entry(self.config_entry, options=options)
        await self.async_refresh()

    async def _async_update_data(self) -> dict[str, Any]:
        sources = await async_energy_sources(self.hass)
        if not sources.usable:
            raise UpdateFailed("The Energy dashboard has no grid meter")
        used = {s["statistic_id"] for d in self.store.devices for s in d["sources"]}
        wanted = sources.energy_ids | used
        if sources.home_power:
            wanted.add(sources.home_power)
        await self.history.async_update(dt_util.utcnow(), wanted)

        settings = self.used_settings = self.settings
        series = self.history.series
        home = sources.home_power or sources.home_energy
        inputs = Inputs(
            first_hour=self.history.first_hour,
            tz=dt_util.get_default_time_zone(),
            latitude=self.hass.config.latitude,
            price=float(settings[CONF_PRICE]),
            feed_in=float(settings.get(CONF_FEED_IN) or 0),
            kwp=float(settings.get(CONF_PV_KWP) or 0),
            home=series(home) if home else None,
            grid_in=[series(s) for s in sources.grid_in],
            grid_out=[series(s) for s in sources.grid_out],
            solar=[series(s) for s in sources.solar],
            battery_in=[series(s) for s in sources.battery_in],
            battery_out=[series(s) for s in sources.battery_out],
            battery_kwh=sources.battery_kwh,
            devices=[dict(d) for d in self.store.devices],
            series={s: series(s) for s in used},
            gaps={s: self.history.gaps.get(s, {}) for s in used},
        )
        return await self.hass.async_add_executor_job(build_report, inputs)
