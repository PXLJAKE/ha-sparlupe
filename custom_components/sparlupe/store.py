"""Devices, their measurements and possible replacements."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
import voluptuous as vol

from .const import DEFAULT_EXTRA, DOMAIN, KIND_ALWAYS, KIND_COOLING, KIND_SOMETIMES, KINDS

STORAGE_VERSION = 1

_POSITIVE = vol.All(vol.Coerce(float), vol.Range(min=0, max=1_000_000))

SOURCE = vol.Schema(
    {
        vol.Required("statistic_id"): vol.All(str, vol.Length(min=3)),
        vol.Optional("start"): vol.Any(None, vol.Coerce(float)),
        vol.Optional("end"): vol.Any(None, vol.Coerce(float)),
    }
)
ALTERNATIVE = vol.Schema(
    {
        vol.Optional("id"): str,
        vol.Required("name"): vol.All(str, vol.Strip, vol.Length(min=1, max=80)),
        vol.Required("kwh"): _POSITIVE,
        vol.Required("price"): _POSITIVE,
        vol.Optional("extra"): vol.All(vol.Coerce(float), vol.Range(min=-90, max=300)),
    }
)
DEVICE = vol.Schema(
    {
        vol.Optional("id"): str,
        vol.Required("name"): vol.All(str, vol.Strip, vol.Length(min=1, max=80)),
        vol.Required("kind"): vol.In(KINDS),
        vol.Optional("sources", default=list): [SOURCE],
        vol.Optional("manual_kwh"): vol.Any(None, _POSITIVE),
        vol.Optional("parent"): vol.Any(None, str),
        vol.Optional("alternatives", default=list): [ALTERNATIVE],
    }
)

_COOLING_WORDS = ("kühl", "gefrier", "kuehl", "fridge", "freezer", "refrigerator", "cooler")
_ALWAYS_WORDS = (
    "server",
    "netzwerk",
    "network",
    "router",
    "nas",
    "switch",
    "modem",
    "access point",
)


def guess_kind(name: str) -> str:
    """Suggest what a device is from its name."""
    lowered = name.lower()
    if any(word in lowered for word in _COOLING_WORDS):
        return KIND_COOLING
    if any(word in lowered for word in _ALWAYS_WORDS):
        return KIND_ALWAYS
    return KIND_SOMETIMES


class DeviceStore:
    """The list of devices, kept in the Home Assistant storage."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Prepare the storage file."""
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, DOMAIN)
        self.devices: list[dict[str, Any]] = []

    async def async_load(self) -> bool:
        """Load the devices. Returns False when nothing was saved yet."""
        data = await self._store.async_load()
        self.devices = list(data["devices"]) if data else []
        return data is not None

    async def async_remove(self) -> None:
        """Delete the storage file."""
        await self._store.async_remove()

    async def _async_save(self) -> None:
        await self._store.async_save({"devices": self.devices})

    def find(self, key: str) -> dict[str, Any] | None:
        """Find a device by id or name."""
        lowered = key.strip().lower()
        return next(
            (d for d in self.devices if d["id"] == key or d["name"].lower() == lowered), None
        )

    async def async_save_device(self, data: dict[str, Any]) -> dict[str, Any]:
        """Add or change a device."""
        device: dict[str, Any] = DEVICE(data)
        device.setdefault("id", uuid4().hex[:12])
        for option in device["alternatives"]:
            option.setdefault("id", uuid4().hex[:12])
            option.setdefault("extra", DEFAULT_EXTRA[device["kind"]])
        if device.get("parent") and self._in_circle(device["id"], device["parent"]):
            raise vol.Invalid("circle")
        # A plug measures one device at a time. Plugged in somewhere else, the
        # measurement of the previous device ends there and stays valid.
        for source in device["sources"]:
            if source.get("end") is None:
                self._end_elsewhere(device["id"], source)
        for index, existing in enumerate(self.devices):
            if existing["id"] == device["id"]:
                self.devices[index] = device
                break
        else:
            self.devices.append(device)
        await self._async_save()
        return device

    def _in_circle(self, device_id: str, parent: str) -> bool:
        seen = {device_id}
        current: str | None = parent
        while current:
            if current in seen:
                return True
            seen.add(current)
            found = next((d for d in self.devices if d["id"] == current), None)
            current = found.get("parent") if found else None
        return False

    def _end_elsewhere(self, device_id: str, source: dict[str, Any]) -> None:
        for other in self.devices:
            if other["id"] == device_id:
                continue
            for used in other["sources"]:
                if used["statistic_id"] != source["statistic_id"] or used.get("end") is not None:
                    continue
                if source.get("start") is None:
                    raise vol.Invalid("sensor_in_use")
                used["end"] = source["start"]

    async def async_delete_device(self, device_id: str) -> None:
        """Remove a device. Devices behind it stand on their own again."""
        self.devices = [d for d in self.devices if d["id"] != device_id]
        for device in self.devices:
            if device.get("parent") == device_id:
                device["parent"] = None
        await self._async_save()

    async def async_import(self, consumption: list[dict[str, Any]]) -> None:
        """Take over the devices of the Energy dashboard."""
        by_statistic: dict[str, str] = {}
        for item in consumption:
            statistic_id = item.get("stat_rate") or item["stat_consumption"]
            name = item.get("name") or statistic_id
            device = {
                "id": uuid4().hex[:12],
                "name": name[:80],
                "kind": guess_kind(name),
                "sources": [{"statistic_id": statistic_id, "start": None, "end": None}],
                "manual_kwh": None,
                "parent": None,
                "alternatives": [],
            }
            by_statistic[item["stat_consumption"]] = device["id"]
            self.devices.append(device)
        for item in consumption:
            parent = by_statistic.get(item.get("included_in_stat") or "")
            if parent:
                child = next(
                    d for d in self.devices if d["id"] == by_statistic[item["stat_consumption"]]
                )
                child["parent"] = parent
        await self._async_save()
