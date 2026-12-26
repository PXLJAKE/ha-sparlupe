"""Put measurements, devices and prices together to what the page shows."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import tzinfo
import math
from typing import Any

from .calc import (
    NAN,
    Battery,
    Clock,
    House,
    Series,
    Usage,
    base_load,
    deviation,
    known,
    not_negative,
    quality,
    solar_estimate,
    usage,
    without_occasional,
)
from .const import KIND_SOMETIMES


@dataclass(slots=True)
class Inputs:
    """Everything the report is made of."""

    first_hour: int
    tz: tzinfo
    latitude: float
    price: float
    feed_in: float
    kwp: float
    home: Series | None
    grid_in: list[Series]
    grid_out: list[Series]
    solar: list[Series]
    battery_in: list[Series]
    battery_out: list[Series]
    battery_kwh: float
    devices: list[dict[str, Any]]
    series: dict[str, Series]
    gaps: dict[str, dict[int, tuple[int, float]]] = field(default_factory=dict)
    """Per meter: first hour after a gap, last hour before it, watt-hours."""


def _number(value: float | None, digits: int = 1) -> float | None:
    if value is None or not math.isfinite(value):
        return None
    return round(value, digits)


def _total(series: list[Series], hours: int, *, late_start: bool) -> Series:
    """Add up meters. ``late_start``: something installed later counts 0 before that."""
    total = [0.0] * hours
    for one in series:
        first = next((i for i, v in enumerate(one) if not math.isnan(v)), hours)
        for i, value in enumerate(one):
            total[i] += 0.0 if late_start and i < first else value
    return total


def house_load(data: Inputs, hours: int) -> Series:
    """Consumption of the house in watts per hour."""
    if data.grid_in:
        bought = _total(data.grid_in, hours, late_start=False)
        sold = _total(data.grid_out, hours, late_start=True)
        sun = _total(data.solar, hours, late_start=True)
        charged = _total(data.battery_in, hours, late_start=True)
        drawn = _total(data.battery_out, hours, late_start=True)
        load = [
            not_negative(a - b + c - d + e)
            for a, b, c, d, e in zip(bought, sold, sun, charged, drawn, strict=True)
        ]
    else:
        load = [NAN] * hours
    if data.home is None:
        return load
    return [b if math.isnan(a) else a for a, b in zip(data.home, load, strict=True)]


def _battery(data: Inputs, hours: int) -> Battery | None:
    if not data.battery_out:
        return None
    drawn = sum(known(_total(data.battery_out, hours, late_start=True))) / 1000
    charged = sum(known(_total(data.battery_in, hours, late_start=True))) / 1000
    efficiency = min(0.97, max(0.75, drawn / charged)) if charged > 100 else 0.9
    capacity = data.battery_kwh
    if capacity <= 0:
        # Not entered in the Energy dashboard: the largest amount taken out within a day.
        out = [
            0.0 if math.isnan(v) else v for v in _total(data.battery_out, hours, late_start=True)
        ]
        capacity = max((sum(out[i : i + 24]) for i in range(0, hours, 24)), default=0) / 1000
    # Batteries keep a reserve, on average about a tenth.
    return Battery(capacity * 0.9, efficiency) if capacity > 0.2 else None


def _device_series(device: dict[str, Any], data: Inputs, hours: int) -> Series:
    """All measurements of a device, each only for the time it was plugged in."""
    result = [NAN] * hours
    for source in device["sources"]:
        values = data.series.get(source["statistic_id"])
        if values is None:
            continue
        start, end = source.get("start"), source.get("end")
        first = 0 if start is None else math.ceil(start / 3600) - data.first_hour
        last = hours if end is None else math.floor(end / 3600) - data.first_hour
        for i in range(max(0, first), min(hours, last)):
            if not math.isnan(values[i]):
                result[i] = max(0.0, values[i])
        for after, (before, energy) in data.gaps.get(source["statistic_id"], {}).items():
            begin, stop = before - data.first_hour, after - data.first_hour
            if begin < max(0, first) or stop >= min(hours, last):
                continue
            # Many appliances only report while they run. The meter reading still
            # tells how much they used, so the silence counts as switched off.
            # A device that always runs used the energy evenly.
            always = device["kind"] != KIND_SOMETIMES
            for i in range(begin + 1, stop + 1):
                result[i] = energy / (stop - begin) if always else 0.0
            if not always:
                result[stop] = energy
    return result


def _manual(kwh: float, kind: str, hours: int) -> Usage:
    watts = kwh / 8.76
    return Usage(
        hours=0,
        average=watts,
        base_share=0.0 if kind == KIND_SOMETIMES else watts,
        kwh_year=kwh,
        months=0,
        shape=[watts] * hours,
    )


def build_report(data: Inputs) -> dict[str, Any]:
    """Calculate everything. Takes well under a second on a small computer."""
    lengths = [len(s) for s in (data.home, *data.grid_in) if s is not None]
    hours = lengths[0]
    clock = Clock.build(data.first_hour, hours, data.tz)
    measured = house_load(data, hours)

    usages: dict[str, Usage] = {}
    series: dict[str, Series] = {}
    for device in data.devices:
        values = _device_series(device, data, hours)
        found = usage(values, clock, device["kind"])
        if found is None and device.get("manual_kwh"):
            found = _manual(device["manual_kwh"], device["kind"], hours)
        if found is not None:
            usages[device["id"]] = found
            series[device["id"]] = values

    kinds = {d["id"]: d["kind"] for d in data.devices}
    occasional = [
        (series[d["id"]], usages[d["id"]].base_share)
        for d in data.devices
        if d["id"] in usages
        and d["kind"] == KIND_SOMETIMES
        # Already contained in the device in front of it.
        and kinds.get(d.get("parent") or "") != KIND_SOMETIMES
    ]
    base = base_load(without_occasional(measured, occasional), clock)

    # The year to compare with: own values, gaps filled with typical ones.
    filled = usage(measured, clock, KIND_SOMETIMES)
    house: House | None = None
    solar_hours = 0
    sun: Series | None = None
    if filled is not None and data.price > 0:
        if data.solar:
            # Missing before the installation: estimated, because the question
            # is what a saved kilowatt hour is worth from now on.
            own = _total(data.solar, hours, late_start=False)
            solar_hours = len(known(own))
            peak = max(known(own), default=0) / 1000
            estimate = solar_estimate(clock, data.latitude, data.kwp or peak / 0.75)
            sun = [b if math.isnan(a) else a for a, b in zip(own, estimate, strict=True)]
        house = House(
            load=filled.shape,
            solar=sun,
            battery=_battery(data, hours),
            price=data.price,
            feed_in=data.feed_in,
            clock=clock,
        )

    shares = {key: found.base_share for key, found in usages.items()}
    for device in data.devices:
        parent = device.get("parent")
        if parent in shares and device["id"] in usages:
            shares[parent] = max(0.0, shares[parent] - usages[device["id"]].base_share)

    devices = [
        _device_report(device, usages.get(device["id"]), shares.get(device["id"]), house)
        for device in data.devices
    ]
    known_watts = sum(shares.values())
    report: dict[str, Any] = {
        "status": "ready" if base else "no_data",
        "devices": devices,
        "base": None,
        "value": None,
        "price": data.price,
        "feed_in": data.feed_in,
        "pv_kwp": data.kwp or None,
        "has_solar": bool(data.solar),
    }
    if base:
        cost = None
        if house:
            always = min(base.kwh_year, filled.kwh_year if filled else base.kwh_year) / 8.76
            cost, _ = house.money_for([min(always, v) for v in house.load])
        report["base"] = {
            "watts": _number(base.current, 0),
            "year_watts": _number(base.year, 0),
            "kwh_year": _number(base.kwh_year, 0),
            "cost_year": _number(cost, 0),
            "known": _number(known_watts, 0),
            "unknown": _number(max(0.0, base.current - known_watts), 0),
            "known_share": _number(min(100.0, known_watts / base.current * 100), 0)
            if base.current > 0
            else None,
            "too_much": known_watts > base.current * 1.05,
            "quiet_from": base.hours[0],
            "quiet_to": (base.hours[-1] + 1) % 24,
            "nights": base.nights,
            "trend": [[day, _number(watts, 0)] for day, watts in base.trend],
        }
    if house:
        months = house.value_by_month()
        grid = _total(data.grid_in, hours, late_start=False) if data.grid_in else [NAN] * hours
        complete = [
            g / 1000 if not math.isnan(m) and (not data.solar or not math.isnan(s)) else NAN
            for g, m, s in zip(
                grid,
                measured,
                _total(data.solar, hours, late_start=False),
                strict=True,
            )
        ]
        # Months are counted as own values when at least half of them was measured.
        report["value"] = {
            "months": [_number(v, 4) for v in months],
            "average": _number(house.money_for([50.0] * hours)[0] / (50 * hours / 1000), 4),
            "solar_days": solar_hours // 24,
            "check": _number(deviation(house.normal.imported, complete), 3),
        }
    return report


def _device_report(
    device: dict[str, Any], found: Usage | None, share: float | None, house: House | None
) -> dict[str, Any]:
    result = {
        **device,
        "watts": _number(share, 1),
        "average": _number(found.average, 1) if found else None,
        "kwh_year": _number(found.kwh_year, 0) if found else None,
        "hours": found.hours if found else 0,
        "quality": ("manual" if found.hours == 0 else quality(found.hours, found.months))
        if found
        else "none",
        "cost_year": None,
        "alternatives": [],
    }
    if found and house:
        result["cost_year"] = _number(house.money_for(found.shape)[0], 0)
    for option in device["alternatives"]:
        entry = dict(option)
        if found and house:
            real = option["kwh"] * (1 + option["extra"] / 100)
            saving = house.replace(found, real, option["price"])
            entry |= {
                "real_kwh": _number(real, 0),
                "saved_kwh": _number(saving.kwh, 0),
                "money": _number(saving.money, 1),
                "money_without_solar": _number(saving.money_without_solar, 1),
                "value": _number(saving.value, 4),
                "years": _number(saving.years, 1),
                "verdict": saving.verdict,
            }
        result["alternatives"].append(entry)
    return result
