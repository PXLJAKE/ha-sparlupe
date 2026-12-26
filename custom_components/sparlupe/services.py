"""Actions to add devices without the page, e.g. from a script."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.util import dt as dt_util
import voluptuous as vol

from .const import DOMAIN, KINDS
from .coordinator import SparlupeCoordinator
from .store import guess_kind

SET_DEVICE = vol.Schema(
    {
        vol.Required("name"): cv.string,
        vol.Optional("kind"): vol.In(KINDS),
        vol.Optional("sensor"): cv.string,
        vol.Optional("since"): cv.datetime,
        vol.Optional("until"): cv.datetime,
        vol.Optional("kwh_year"): vol.All(vol.Coerce(float), vol.Range(min=0)),
    }
)
SET_ALTERNATIVE = vol.Schema(
    {
        vol.Required("device"): cv.string,
        vol.Required("name"): cv.string,
        vol.Required("kwh_year"): vol.All(vol.Coerce(float), vol.Range(min=0)),
        vol.Required("price"): vol.All(vol.Coerce(float), vol.Range(min=0)),
        vol.Optional("extra"): vol.All(vol.Coerce(float), vol.Range(min=-90, max=300)),
    }
)


def get_coordinator(hass: HomeAssistant) -> SparlupeCoordinator | None:
    """The running instance, if any."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0].runtime_data if entries else None


def _require(hass: HomeAssistant) -> SparlupeCoordinator:
    if (coordinator := get_coordinator(hass)) is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_set_up")
    return coordinator


async def _async_save(coordinator: SparlupeCoordinator, device: dict[str, Any]) -> None:
    try:
        await coordinator.store.async_save_device(device)
    except vol.Invalid as err:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="invalid_device",
            translation_placeholders={"reason": str(err)},
        ) from err
    await coordinator.async_refresh()


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the actions."""

    async def set_device(call: ServiceCall) -> None:
        coordinator = _require(hass)
        found = coordinator.store.find(call.data["name"])
        device: dict[str, Any] = dict(found) if found else {"name": call.data["name"]}
        if "kind" in call.data or not found:
            device["kind"] = call.data.get("kind") or guess_kind(call.data["name"])
        if "kwh_year" in call.data:
            device["manual_kwh"] = call.data["kwh_year"]
        if sensor := call.data.get("sensor"):
            source: dict[str, Any] = {"statistic_id": sensor, "start": None, "end": None}
            for key, name in (("since", "start"), ("until", "end")):
                if moment := call.data.get(key):
                    source[name] = dt_util.as_utc(moment).timestamp()
            others = [
                s
                for s in device.get("sources", [])
                if (s["statistic_id"], s.get("start")) != (sensor, source["start"])
            ]
            device["sources"] = [*others, source]
        await _async_save(coordinator, device)

    async def set_alternative(call: ServiceCall) -> None:
        coordinator = _require(hass)
        if (found := coordinator.store.find(call.data["device"])) is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_device",
                translation_placeholders={"device": call.data["device"]},
            )
        option: dict[str, Any] = {
            "name": call.data["name"],
            "kwh": call.data["kwh_year"],
            "price": call.data["price"],
        }
        if "extra" in call.data:
            option["extra"] = call.data["extra"]
        others = [a for a in found["alternatives"] if a["name"] != option["name"]]
        await _async_save(coordinator, {**found, "alternatives": [*others, option]})

    async_register_admin_service(hass, DOMAIN, "set_device", set_device, SET_DEVICE)
    async_register_admin_service(hass, DOMAIN, "set_alternative", set_alternative, SET_ALTERNATIVE)
