"""Constants for the Proxon Control integration."""
from __future__ import annotations

DOMAIN = "proxon_control"
# the layout of the saved settings (config entry): a new major version needs a migration in async_migrate_entry, a new
# minor version only adds things older code can ignore
ENTRY_VERSION = 1
ENTRY_MINOR_VERSION = 1

# parts per million: UnitOfRatio from Home Assistant 2026.10 on, the old constant (deprecated, removed in 2027.8) before
PPM: str
try:
    from homeassistant.const import UnitOfRatio

    PPM = UnitOfRatio.PARTS_PER_MILLION
except (ImportError, AttributeError):  # older Home Assistant: the same unit text as its CONCENTRATION_PARTS_PER_MILLION
    PPM = "ppm"
MANUFACTURER = "Proxon"
MODEL = "Frischluft-Wärmetechnik"
ROOM_MODEL = "Raumbedienelement"

CONF_CONNECTION = "connection"
CONF_DEVICE_ID = "device_id"
CONF_PASSWORD = "password"
CONF_HOST = "host"
CONF_PORT = "port"
# hot water as a store for solar surplus / cheap electricity: which sensors to use (options of the integration)
CONF_SURPLUS_SENSOR = "surplus_sensor"
CONF_FEED_IN_NEGATIVE = "feed_in_negative"
CONF_PRICE_SENSOR = "price_sensor"
# hot water: the unit doesn't measure the hot-water module's power; it is estimated from whether its compressor / heater run,
# with their rated power (datasheet PROXON T300: heat pump 0.43 kW, heater 1.5 kW; BOOST heaters 4.5 or 9 kW)
CONF_WATER_PUMP_POWER = "hot_water_pump_power"
CONF_WATER_HEATER_POWER = "hot_water_heater_power"
DEFAULT_WATER_PUMP_POWER = 430
DEFAULT_WATER_HEATER_POWER = 1500
CONF_FIXED_PRICE = "fixed_price"  # ct/kWh of a fixed tariff: for the electricity cost when no price sensor is chosen
# the look of the page "Proxon": relief (stored as "soft": raised and pressed out of one surface), the control desk or the
# tile wall (rows of tiles, condensed numbers, one amber accent)
CONF_PANEL_LOOK = "panel_look"
PANEL_LOOKS = ["soft", "desk", "tiles"]
# 1.2.6b1's "Nebel" became the control desk ("Leitstand"), "Liquid Glass" (until 2.2.0) the relief
RETIRED_LOOKS = {"mist": "desk", "glass": "soft"}
DEFAULT_PANEL_LOOK = "soft"
# the relief's colour: open tab, chosen values, links and switched-on switches
CONF_RELIEF_ACCENT = "relief_accent"
RELIEF_ACCENTS = ["green", "blue", "amber", "rose"]
DEFAULT_RELIEF_ACCENT = "green"
# the rooms on the page: tiles, or one line per room (in every look)
CONF_ROOMS_SIZE = "rooms_size"
ROOMS_SIZES = ["normal", "compact"]
DEFAULT_ROOMS_SIZE = "normal"
# the tile wall: rooms as a row to swipe or all in a grid, the size of the tiles, the accent colour
CONF_TILES_LAYOUT = "tiles_layout"
TILES_LAYOUTS = ["row", "grid"]
CONF_TILES_SIZE = "tiles_size"
TILES_SIZES = ["small", "medium", "large"]
CONF_TILES_ACCENT = "tiles_accent"
TILES_ACCENTS = ["amber", "blue", "green", "rose"]
TILES_DEFAULTS = {CONF_TILES_LAYOUT: "row", CONF_TILES_SIZE: "medium", CONF_TILES_ACCENT: "amber"}
# settings of the look only: kept when a demo is switched to a real unit (everything else belonged to the simulated one)
DISPLAY_OPTIONS = (CONF_PANEL_LOOK, CONF_RELIEF_ACCENT, CONF_ROOMS_SIZE, *TILES_DEFAULTS)
# the shower supply: how warm and how much water a shower takes (an ordinary shower head: 40 °C, 8 l/min)
# the air volume of each fan level (m3/h), from the commissioning report: option key per level
CONF_AIRFLOW = "airflow_level_{}"
# a price per kWh of heat to compare with (ct/kWh, e.g. gas), set by its number entity
CONF_HEAT_COMPARE_PRICE = "heat_compare_price"
CONF_LIVING_AREA = "living_area"  # m², for the house check
# the lowest and highest target a room may be set to: {"room": [low or None, high or None]} (set on the page by an admin)
CONF_ROOM_LIMITS = "room_limits"
CONF_QUICK_ACTIONS = "quick_actions"  # the page's own quick actions (quick.py)
# a room's heating panel power (W), entered by the user: its energy is its running time x this
CONF_PANEL_POWER = "panel_power_{}"
AIRFLOW_OPTIONS = (*(CONF_AIRFLOW.format(n) for n in (1, 2, 3, 4)), CONF_HEAT_COMPARE_PRICE, CONF_LIVING_AREA, CONF_ROOM_LIMITS, CONF_QUICK_ACTIONS,
                   *(CONF_PANEL_POWER.format(i) for i in range(21)))  # 21 = ROOM_COUNT
# the monthly report on the 1st (on unless switched off) and where else it goes (a notify action, e.g. the companion app)
CONF_MONTHLY_REPORT = "monthly_report"
# the weather entity for the week ahead (empty: the first one there is)
CONF_WEATHER_ENTITY = "weather_entity"
CONF_CO2_SENSOR = "co2_sensor"  # a CO₂ sensor of Home Assistant, shown where the unit has none of its own (display only)
HA_NOTICES = "persistent_notification"  # the notify action for Home Assistant's own notices: reports are there anyway, not a target for them
CONF_REPORT_NOTIFY = "report_notify"
CONF_WEEKLY_REPORT = "weekly_report"  # a short report every Monday (on unless switched off), same notify target
CONF_SHOWER_TEMP = "shower_temperature"
CONF_SHOWER_FLOW = "shower_flow"
DEFAULT_SHOWER_TEMP = 40.0
DEFAULT_SHOWER_FLOW = 8.0
# dashboard: the rooms on the upper floor (room numbers; guessed from the names until chosen), the user's own house photo
CONF_UPPER_FLOOR = "upper_floor_rooms"
CONF_BASEMENT = "basement_rooms"
CONF_TOKEN = "token"  # access key of the bridge (optional)
# how the integration reaches the unit when logged in with Device ID + password:
# "auto" = home network first, Proxon server as fallback; "local" = home network only; "cloud" = Proxon server only
CONF_MODE = "mode"
MODES = ["auto", "local", "cloud"]
DEFAULT_MODE = "auto"
CONF_LOCAL_HOST = "local_host"  # IP address of the unit in the home network (optional; found automatically otherwise)

CONNECTION_DIRECT = "direct"
CONNECTION_BRIDGE = "bridge"
# demo mode: a simulated unit, for trying the integration without one (see demo.py). Its devices are named "Proxon Demo", so
# its entity ids (…proxon_demo_…) and their history never mix with a real unit's.
CONNECTION_DEMO = "demo"
DEMO_UNIQUE_ID = "demo"
CONF_UNIT_NAME = "unit_name"  # a further unit's own name (the first has none and is "Proxon")
DEMO_NAME = "Proxon Demo"

DEFAULT_PORT = 8765
# how often the unit is asked for its values (seconds); adjustable under "Configure" of the integration
CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 10
MIN_SCAN_INTERVAL = 5
MAX_SCAN_INTERVAL = 3600
# read only: all values are read, nothing is written to the unit (option of the integration, off by default)
CONF_READ_ONLY = "read_only"

DEFAULT_ROOM_NAMES = ["Wohnzimmer", "Schlafzimmer", "Kinderzimmer", "Küche", "Bad"]
