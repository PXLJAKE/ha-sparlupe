"""Commands of the Sparlupe page (administrators only)."""

from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.components.recorder.statistics import async_list_statistic_ids
from homeassistant.core import HomeAssistant, callback
import voluptuous as vol

from .const import DOMAIN
from .services import get_coordinator


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the commands."""
    for command in (ws_report, ws_sensors, ws_save_device, ws_delete_device):
        websocket_api.async_register_command(hass, command)


@callback
def _send_report(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg_id: int
) -> None:
    coordinator = get_coordinator(hass)
    if coordinator is None:
        connection.send_error(msg_id, "not_set_up", "Sparlupe is not set up")
        return
    report = coordinator.data or {"status": "loading"}
    if not coordinator.last_update_success:
        report = {"status": "error", "error": str(coordinator.last_exception)}
    connection.send_result(msg_id, {**report, "currency": hass.config.currency})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/report"})
@websocket_api.require_admin
@callback
def ws_report(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Send the current report."""
    _send_report(hass, connection, msg["id"])


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/sensors"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_sensors(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """List every sensor that measures power or energy and has a history."""
    result = []
    for item in await async_list_statistic_ids(hass):
        kind = item.get("unit_class")
        if kind not in ("power", "energy") or (kind == "energy" and not item.get("has_sum")):
            continue
        state = hass.states.get(item["statistic_id"])
        result.append(
            {
                "statistic_id": item["statistic_id"],
                "name": (state.name if state else item.get("name")) or item["statistic_id"],
                "kind": kind,
                "state": state.state if state else None,
                "unit": state.attributes.get("unit_of_measurement") if state else None,
            }
        )
    result.sort(key=lambda s: (s["kind"] != "power", s["name"].lower()))
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/save_device", vol.Required("device"): dict}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save_device(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Add or change a device and send the new report."""
    if (coordinator := get_coordinator(hass)) is None:
        connection.send_error(msg["id"], "not_set_up", "Sparlupe is not set up")
        return
    try:
        await coordinator.store.async_save_device(msg["device"])
    except vol.Invalid as err:
        code = err.error_message if err.error_message in ("sensor_in_use", "circle") else "invalid"
        connection.send_error(msg["id"], code, str(err))
        return
    await coordinator.async_refresh()
    _send_report(hass, connection, msg["id"])


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/delete_device", vol.Required("device_id"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_delete_device(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Remove a device and send the new report."""
    if (coordinator := get_coordinator(hass)) is None:
        connection.send_error(msg["id"], "not_set_up", "Sparlupe is not set up")
        return
    await coordinator.store.async_delete_device(msg["device_id"])
    await coordinator.async_refresh()
    _send_report(hass, connection, msg["id"])
