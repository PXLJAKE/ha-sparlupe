"""Tests with a real recorder and a real Energy dashboard."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.sparlupe.history import History
from custom_components.sparlupe.report import Inputs, _device_series
from custom_components.sparlupe.store import guess_kind

from .conftest import add_energy, async_wait_recording_done


def device(entry: MockConfigEntry, name: str) -> dict[str, Any]:
    return next(d for d in entry.runtime_data.data["devices"] if d["name"] == name)


async def test_report_and_sensors(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    data = entry.runtime_data.data
    assert data["status"] == "ready"
    # Hours before the meter existed stay unknown, they are not 0 W.
    assert data["base"]["year_watts"] == pytest.approx(600, abs=2)
    assert data["base"]["nights"] <= 20
    # 600 W at night, minus nothing: the washing machine only counts as standby.
    assert data["base"]["watts"] == pytest.approx(600, abs=2)
    assert device(entry, "Server")["kind"] == "always"
    assert device(entry, "Server")["watts"] == pytest.approx(100, abs=1)
    assert device(entry, "Waschmaschine")["watts"] == pytest.approx(2, abs=0.1)
    assert data["base"]["known"] == pytest.approx(102, abs=1)
    assert data["base"]["unknown"] == pytest.approx(498, abs=3)
    assert len(data["value"]["months"]) == 12
    assert data["value"]["check"] is not None
    assert float(hass.states.get("sensor.sparlupe_base_load").state) == pytest.approx(600, abs=2)
    assert hass.states.get("sensor.sparlupe_base_load_known").state == "17.0"
    assert (
        hass.states.get("sensor.sparlupe_base_load_cost_per_year").attributes["unit_of_measurement"]
        == hass.config.currency
    )
    assert hass.states.get("sensor.sparlupe_value_of_a_saved_kwh") is not None


async def test_unload(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED
    assert await hass.config_entries.async_remove(entry.entry_id)


async def test_moving_plug(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """One plug, two devices, each keeps its own measurement."""
    now = dt_util.utcnow()
    call = hass.services.async_call
    await call(
        "sparlupe",
        "set_device",
        {"name": "Kühlschrank", "sensor": "sensor.plug_power", "since": now - timedelta(hours=60)},
        blocking=True,
    )
    fridge = device(entry, "Kühlschrank")
    assert fridge["kind"] == "cooling"
    assert fridge["hours"] == 59
    assert fridge["quality"] == "usable"
    assert fridge["kwh_year"] == pytest.approx(60 * 8.76, abs=1)

    await call(
        "sparlupe",
        "set_device",
        {
            "name": "Gefriertruhe",
            "sensor": "sensor.plug_power",
            "since": now - timedelta(hours=10),
        },
        blocking=True,
    )
    assert device(entry, "Kühlschrank")["hours"] == 49
    assert device(entry, "Gefriertruhe")["quality"] == "rough"


async def test_alternative(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    call = hass.services.async_call
    await call(
        "sparlupe", "set_device", {"name": "Alter Kühlschrank", "kwh_year": 400}, blocking=True
    )
    for price in (500, 269):
        await call(
            "sparlupe",
            "set_alternative",
            {"device": "alter kühlschrank", "name": "Neu", "kwh_year": 100, "price": price},
            blocking=True,
        )
    options = device(entry, "Alter Kühlschrank")["alternatives"]
    assert len(options) == 1
    assert options[0]["price"] == 269
    assert options[0]["real_kwh"] == 116
    assert options[0]["saved_kwh"] == 284
    assert 0 < options[0]["money"] < options[0]["money_without_solar"]
    assert options[0]["years"] == pytest.approx(269 / options[0]["money"], abs=0.1)
    with pytest.raises(ServiceValidationError):
        await call(
            "sparlupe",
            "set_alternative",
            {"device": "nichts", "name": "Neu", "kwh_year": 100, "price": 1},
            blocking=True,
        )


async def test_page_commands(
    hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    client = await hass_ws_client(hass)

    async def ask(kind: str, **data: Any) -> dict[str, Any]:
        await client.send_json_auto_id({"type": f"sparlupe/{kind}", **data})
        return await client.receive_json()

    report = (await ask("report"))["result"]
    assert report["currency"] == hass.config.currency
    server = next(d for d in report["devices"] if d["name"] == "Server")
    sensors = (await ask("sensors"))["result"]
    assert "sensor.plug_power" in [s["statistic_id"] for s in sensors]

    blocked = await ask(
        "save_device",
        device={
            "name": "Doppelt",
            "kind": "always",
            "sources": [{"statistic_id": "sensor.server_power"}],
        },
    )
    assert blocked["error"]["code"] == "sensor_in_use"

    behind = await ask(
        "save_device",
        device={
            "name": "Router",
            "kind": "always",
            "sources": [{"statistic_id": "sensor.plug_power"}],
            "parent": server["id"],
        },
    )
    devices = {d["name"]: d for d in behind["result"]["devices"]}
    assert devices["Server"]["watts"] == pytest.approx(40, abs=1)
    assert devices["Router"]["watts"] == pytest.approx(60, abs=1)

    circle = await ask(
        "save_device",
        device={
            "id": server["id"],
            "name": "Server",
            "kind": "always",
            "sources": [{"statistic_id": "sensor.server_power"}],
            "parent": devices["Router"]["id"],
        },
    )
    assert circle["error"]["code"] == "circle"
    assert (await ask("save_device", device={"name": ""}))["error"]["code"] == "invalid"

    left = (await ask("delete_device", device_id=server["id"]))["result"]
    assert "Server" not in [d["name"] for d in left["devices"]]
    assert next(d for d in left["devices"] if d["name"] == "Router")["parent"] is None


async def test_devices_survive_a_restart(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await hass.services.async_call(
        "sparlupe", "set_device", {"name": "Truhe", "kwh_year": 200}, blocking=True
    )
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    names = [d["name"] for d in entry.runtime_data.data["devices"]]
    assert names == ["Server", "Waschmaschine", "Truhe"]


async def test_setup_assistant(hass: HomeAssistant, energy: None) -> None:
    flow = await hass.config_entries.flow.async_init("sparlupe", context={"source": "user"})
    assert flow["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"price": 0.35, "feed_in": 0.08, "import_devices": False}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done(wait_background_tasks=True)
    entry = result["result"]
    assert entry.runtime_data.data["devices"] == []

    options = await hass.config_entries.options.async_init(entry.entry_id)
    done = await hass.config_entries.options.async_configure(
        options["flow_id"], {"price": 0.4, "feed_in": 0.08}
    )
    assert done["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.runtime_data.data["price"] == 0.4


async def test_setup_without_energy_dashboard(hass: HomeAssistant) -> None:
    await async_setup_component(hass, "energy", {})
    flow = await hass.config_entries.flow.async_init("sparlupe", context={"source": "user"})
    assert flow["type"] is FlowResultType.ABORT
    assert flow["reason"] == "no_energy_dashboard"


def test_guess_kind() -> None:
    assert guess_kind("Kühlschrank oben") == "cooling"
    assert guess_kind("Server + Netzwerk") == "always"
    assert guess_kind("Waschmaschine") == "sometimes"


async def test_meter_that_is_silent_when_off(hass: HomeAssistant) -> None:
    """One reading of 0.8 kWh every two days must not become 0.8 kWh every hour."""

    def running(start: Any) -> bool:
        return int(start.timestamp()) // 3600 % 48 < 2

    add_energy(hass, "sensor.washer", lambda s: 400 if running(s) else 0, only=running)
    await async_wait_recording_done(hass)
    history = History(hass)
    now = dt_util.utcnow()
    for later in (0, 1):  # Read in full, then only the newest hours.
        await history.async_update(now + timedelta(hours=later), ["sensor.washer"])
        data = Inputs(
            first_hour=history.first_hour,
            tz=dt_util.UTC,
            latitude=50,
            price=0.3,
            feed_in=0,
            kwp=0,
            home=None,
            grid_in=[],
            grid_out=[],
            solar=[],
            battery_in=[],
            battery_out=[],
            battery_kwh=0,
            devices=[],
            series={"sensor.washer": history.series("sensor.washer")},
            gaps=history.gaps,
        )
        source = {"statistic_id": "sensor.washer", "start": None, "end": None}
        for kind in ("sometimes", "always"):
            values = _device_series({"kind": kind, "sources": [source]}, data, 8760)
            measured = [v for v in values if v == v]
            assert len(measured) >= 17 * 24
            assert sum(measured) / len(measured) == pytest.approx(800 / 48, rel=0.1)
            assert (sorted(measured)[len(measured) // 2] == 0) == (kind == "sometimes")


async def test_change_prices_on_the_page(
    hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    client = await hass_ws_client(hass)
    coordinator = entry.runtime_data
    await client.send_json_auto_id(
        {"type": "sparlupe/save_prices", "price": 0.5, "feed_in": 0.1, "pv_kwp": None}
    )
    answer = await client.receive_json()
    assert answer["success"]
    assert answer["result"]["price"] == 0.5
    assert answer["result"]["feed_in"] == 0.1
    assert answer["result"]["pv_kwp"] is None
    assert max(v for v in answer["result"]["value"]["months"] if v) <= 0.51
    assert entry.options["price"] == 0.5
    # The page keeps working with the same data, nothing is reloaded.
    assert entry.runtime_data is coordinator

    await client.send_json_auto_id({"type": "sparlupe/save_prices", "price": 0})
    assert not (await client.receive_json())["success"]

    hass.config_entries.async_update_entry(entry, options={**entry.options, "price": 0.25})
    await hass.async_block_till_done()
    assert entry.runtime_data.data["price"] == 0.25
