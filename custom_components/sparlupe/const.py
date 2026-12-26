"""Constants for Sparlupe."""

from __future__ import annotations

DOMAIN = "sparlupe"
NAME = "Sparlupe"
PANEL_URL = "sparlupe"

CONF_PRICE = "price"
CONF_FEED_IN = "feed_in"
CONF_PV_KWP = "pv_kwp"
CONF_IMPORT = "import_devices"

# Hours of history that are used at most: one year.
YEAR_HOURS = 8760

# What a device is. This decides how its share of the base load is worked out.
KIND_COOLING = "cooling"  # fridge, freezer: runs around the clock, in cycles
KIND_ALWAYS = "always"  # server, router: runs around the clock
KIND_SOMETIMES = "sometimes"  # washing machine, air conditioner: only standby counts
KINDS = [KIND_COOLING, KIND_ALWAYS, KIND_SOMETIMES]

# Refrigerators used 16 % more in everyday use than on the energy label
# (Stiftung Warentest, average of 110 appliances). Can be changed per appliance.
DEFAULT_EXTRA = {KIND_COOLING: 16.0, KIND_ALWAYS: 0.0, KIND_SOMETIMES: 0.0}
