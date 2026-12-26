"""Sparlupe: what the base load is made of and when a replacement pays off."""

from __future__ import annotations

from datetime import datetime

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from . import panel, services, websocket_api
from .const import CONF_IMPORT, DOMAIN
from .coordinator import SparlupeConfigEntry, SparlupeCoordinator
from .sources import async_energy_sources
from .store import DeviceStore

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.SENSOR]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the commands of the page and the actions."""
    websocket_api.async_register(hass)
    services.async_register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: SparlupeConfigEntry) -> bool:
    """Set up Sparlupe."""
    store = DeviceStore(hass)
    if not await store.async_load() and entry.data.get(CONF_IMPORT, True):
        await store.async_import((await async_energy_sources(hass)).devices)

    coordinator = SparlupeCoordinator(hass, entry, store)
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    integration = await async_get_integration(hass, DOMAIN)
    await panel.async_register_panel(hass, str(integration.version))
    entry.async_on_unload(lambda: panel.async_remove_panel(hass))

    async def refresh(_: datetime | HomeAssistant) -> None:
        await coordinator.async_refresh()

    async def first_refresh(hass: HomeAssistant) -> None:
        # The first run reads a whole year. It must not delay the start.
        entry.async_create_background_task(hass, coordinator.async_refresh(), "sparlupe_first")

    entry.async_on_unload(async_at_started(hass, first_refresh))
    # Home Assistant writes the values of an hour shortly after it is over.
    entry.async_on_unload(async_track_time_change(hass, refresh, minute=12, second=30))
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SparlupeConfigEntry) -> bool:
    """Unload Sparlupe."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: SparlupeConfigEntry) -> None:
    """Delete the saved devices together with the integration."""
    await DeviceStore(hass).async_remove()


async def _async_update_listener(hass: HomeAssistant, entry: SparlupeConfigEntry) -> None:
    """Calculate again with changed prices, unless the page did so already."""
    if entry.runtime_data.used_settings != entry.runtime_data.settings:
        await entry.runtime_data.async_refresh()
