"""Setup dialog: log in with Device ID + password (like the original app) - home network and/or Proxon server -, or use the bridge add-on."""
from __future__ import annotations

from collections.abc import Mapping
import logging
import platform
from typing import Any

from homeassistant.config_entries import SOURCE_RECONFIGURE, ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlowWithReload
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
)
from homeassistant.loader import async_get_integration
import voluptuous as vol

from .api import MODE_LOCAL, AuthError, BridgeApi, HybridApi, ProxonError, RefusedError, TokenError, connect
from .check import render, report, run_check
from .const import (
    AIRFLOW_OPTIONS,
    CONF_BASEMENT,
    CONF_CO2_SENSOR,
    CONF_CONNECTION,
    CONF_DEVICE_ID,
    CONF_FEED_IN_NEGATIVE,
    CONF_FIXED_PRICE,
    CONF_HOST,
    CONF_LOCAL_HOST,
    CONF_MODE,
    CONF_MONTHLY_REPORT,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_PRICE_SENSOR,
    CONF_READ_ONLY,
    CONF_REPORT_NOTIFY,
    CONF_SCAN_INTERVAL,
    CONF_SHOWER_FLOW,
    CONF_SHOWER_TEMP,
    CONF_SURPLUS_SENSOR,
    CONF_TOKEN,
    CONF_UNIT_NAME,
    CONF_UPPER_FLOOR,
    CONF_WATER_HEATER_POWER,
    CONF_WATER_PUMP_POWER,
    CONF_WEATHER_ENTITY,
    CONF_WEEKLY_REPORT,
    CONNECTION_BRIDGE,
    CONNECTION_DEMO,
    CONNECTION_DIRECT,
    DEFAULT_MODE,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SHOWER_FLOW,
    DEFAULT_SHOWER_TEMP,
    DEFAULT_WATER_HEATER_POWER,
    DEFAULT_WATER_PUMP_POWER,
    DEMO_NAME,
    DEMO_UNIQUE_ID,
    DISPLAY_OPTIONS,
    DOMAIN,
    ENTRY_MINOR_VERSION,
    ENTRY_VERSION,
    HA_NOTICES,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    MODES,
)
from .demo_reset import async_clear_demo, kept_options
from .entity import guess_floor, house_rooms, room_name
from .nabto import library_supported
from .units import cleaned, name_error, several, title_error, unit_title, usual_title

_LOGGER = logging.getLogger(__name__)


def mode_selector() -> SelectSelector:
    """Home network first / home network only / Proxon server only. Without Nabto's library: home network only."""
    options = MODES if library_supported() else [MODE_LOCAL]
    return SelectSelector(SelectSelectorConfig(options=options, mode=SelectSelectorMode.LIST, translation_key=CONF_MODE))


UNIT_TITLE = "unit_title"  # field of the "Configure" dialog: kept as the entry's title, not as an option


class ProxonOptionsFlow(OptionsFlowWithReload):
    """"Configure" dialog: how often the unit is asked for its values, and whether Home Assistant may change anything."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            data: dict[str, Any] = {CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL])}
            title = None
            if self._renamable:
                title = cleaned(user_input.get(UNIT_TITLE))
                if not title:  # empty: the first name again
                    title = usual_title(self.config_entry)
                elif title == unit_title(self.hass, self.config_entry):
                    title = None
                elif wrong := title_error(self.hass, title, self.config_entry):
                    return self._form(user_input, {UNIT_TITLE: wrong})
            if user_input.get(CONF_READ_ONLY):
                data[CONF_READ_ONLY] = True
            for key in (CONF_SURPLUS_SENSOR, CONF_PRICE_SENSOR):
                if user_input.get(key):
                    data[key] = user_input[key]
            if user_input.get(CONF_FEED_IN_NEGATIVE):
                data[CONF_FEED_IN_NEGATIVE] = True
            if (price := user_input.get(CONF_FIXED_PRICE)) and float(price) > 0:
                data[CONF_FIXED_PRICE] = float(price)
            for key, default in ((CONF_WATER_PUMP_POWER, DEFAULT_WATER_PUMP_POWER), (CONF_WATER_HEATER_POWER, DEFAULT_WATER_HEATER_POWER)):
                if user_input.get(key) and int(user_input[key]) != default:  # kept only when it differs from the datasheet
                    data[key] = int(user_input[key])
            # the page's look is chosen on the page itself (Settings → Look): kept as it is
            data.update({k: v for k, v in self.config_entry.options.items() if k in DISPLAY_OPTIONS})
            # the air volumes of the fan levels are set by their number entities: kept as they are
            data.update({k: v for k, v in self.config_entry.options.items() if k in AIRFLOW_OPTIONS})
            for key, usual in ((CONF_SHOWER_TEMP, DEFAULT_SHOWER_TEMP), (CONF_SHOWER_FLOW, DEFAULT_SHOWER_FLOW)):
                if user_input.get(key) is not None and float(user_input[key]) != usual:
                    data[key] = float(user_input[key])
            rooms = self._rooms()
            for key, floor in ((CONF_UPPER_FLOOR, 1), (CONF_BASEMENT, -1)):  # kept only when it differs from the guess
                if rooms and key in user_input:
                    chosen = sorted(set(user_input[key]) & set(rooms), key=int)
                    if chosen != self._guess(rooms, floor):
                        data[key] = chosen
            if user_input.get(CONF_MONTHLY_REPORT, True) is False:
                data[CONF_MONTHLY_REPORT] = False
            if user_input.get(CONF_WEEKLY_REPORT, True) is False:
                data[CONF_WEEKLY_REPORT] = False
            if user_input.get(CONF_WEATHER_ENTITY):
                data[CONF_WEATHER_ENTITY] = user_input[CONF_WEATHER_ENTITY]
            if user_input.get(CONF_CO2_SENSOR):
                data[CONF_CO2_SENSOR] = user_input[CONF_CO2_SENSOR]
            target = (user_input.get(CONF_REPORT_NOTIFY) or "").strip().removeprefix("notify.")
            if target and target != HA_NOTICES:
                data[CONF_REPORT_NOTIFY] = target
            if self._login:  # kept only where it differs from the setup (an empty address: find the unit automatically)
                setup = self.config_entry.data
                mode, host = user_input.get(CONF_MODE, DEFAULT_MODE), (user_input.get(CONF_LOCAL_HOST) or "").strip()
                if mode != (setup.get(CONF_MODE) or DEFAULT_MODE):
                    data[CONF_MODE] = mode
                if host != (setup.get(CONF_LOCAL_HOST) or ""):
                    data[CONF_LOCAL_HOST] = host
            if title:
                self.hass.config_entries.async_update_entry(self.config_entry, title=title)
            return self.async_create_entry(data=data)
        return self._form()

    def _form(self, user_input: dict[str, Any] | None = None, errors: dict[str, str] | None = None) -> ConfigFlowResult:
        connection = (
            {
                vol.Required(CONF_MODE, default=DEFAULT_MODE): mode_selector(),
                vol.Optional(CONF_LOCAL_HOST): str,
            }
            if self._login
            else {}
        )
        rooms = self._rooms()
        house: dict[Any, Any] = {}
        if rooms:  # which rooms lie upstairs and in the basement (the rooms on the page "Proxon")
            for key in (CONF_UPPER_FLOOR, CONF_BASEMENT):
                house[vol.Optional(key)] = SelectSelector(SelectSelectorConfig(
                    options=[SelectOptionDict(value=i, label=name) for i, name in rooms.items()], multiple=True,
                    mode=SelectSelectorMode.LIST,
                ))
        # a CO₂ sensor of the house, only offered where the unit has none of its own
        co2: dict[Any, Any] = {} if self._own_co2 else {
            vol.Optional(CONF_CO2_SENSOR): EntitySelector(EntitySelectorConfig(domain="sensor", device_class="carbon_dioxide"))}
        name: dict[Any, Any] = {vol.Optional(UNIT_TITLE): str} if self._renamable else {}
        schema = vol.Schema(
            {
                **name,
                **connection,
                # read only: show all values, never change anything on the unit
                vol.Optional(CONF_READ_ONLY, default=False): BooleanSelector(),
                vol.Required(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): NumberSelector(
                    NumberSelectorConfig(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL, step=1, unit_of_measurement="s", mode=NumberSelectorMode.BOX)
                ),
                # hot water as a store for solar surplus / cheap electricity
                vol.Optional(CONF_SURPLUS_SENSOR): EntitySelector(EntitySelectorConfig(domain="sensor", device_class="power")),
                vol.Optional(CONF_FEED_IN_NEGATIVE, default=False): BooleanSelector(),
                vol.Optional(CONF_PRICE_SENSOR): EntitySelector(EntitySelectorConfig(domain="sensor")),
                # a fixed tariff: the price for the electricity cost when no price sensor is chosen
                vol.Optional(CONF_FIXED_PRICE): NumberSelector(
                    NumberSelectorConfig(min=0, max=200, step=0.01, unit_of_measurement="ct/kWh", mode=NumberSelectorMode.BOX)
                ),
                # the hot-water module's power for its estimated consumption (datasheet T300 as default)
                vol.Optional(CONF_WATER_PUMP_POWER, default=DEFAULT_WATER_PUMP_POWER): NumberSelector(
                    NumberSelectorConfig(min=100, max=2000, step=10, unit_of_measurement="W", mode=NumberSelectorMode.BOX)
                ),
                vol.Optional(CONF_WATER_HEATER_POWER, default=DEFAULT_WATER_HEATER_POWER): NumberSelector(
                    NumberSelectorConfig(min=500, max=9000, step=100, unit_of_measurement="W", mode=NumberSelectorMode.BOX)
                ),
                # the shower supply: how warm and how much water a shower takes here
                vol.Optional(CONF_SHOWER_TEMP, default=DEFAULT_SHOWER_TEMP): NumberSelector(
                    NumberSelectorConfig(min=37, max=42, step=0.5, unit_of_measurement="°C", mode=NumberSelectorMode.BOX)
                ),
                vol.Optional(CONF_SHOWER_FLOW, default=DEFAULT_SHOWER_FLOW): NumberSelector(
                    NumberSelectorConfig(min=5, max=12, step=0.5, unit_of_measurement="l/min", mode=NumberSelectorMode.BOX)
                ),
                # the weather forecast for the week ahead (empty: the first weather entity there is)
                vol.Optional(CONF_WEATHER_ENTITY): EntitySelector(EntitySelectorConfig(domain="weather")),
                **co2,
                # the monthly report on the 1st, and a notify action to send it to as well
                vol.Optional(CONF_MONTHLY_REPORT, default=True): BooleanSelector(),
                vol.Optional(CONF_WEEKLY_REPORT, default=True): BooleanSelector(),
                vol.Optional(CONF_REPORT_NOTIFY): SelectSelector(SelectSelectorConfig(
                    options=sorted(s for s in self.hass.services.async_services_for_domain("notify") if s != HA_NOTICES), custom_value=True, mode=SelectSelectorMode.DROPDOWN,
                )),
                **house,
            }
        )
        current = {**self.config_entry.data, **self.config_entry.options}
        current.pop(CONF_PASSWORD, None)
        current[UNIT_TITLE] = unit_title(self.hass, self.config_entry)
        for key, floor in ((CONF_UPPER_FLOOR, 1), (CONF_BASEMENT, -1)):
            if rooms and key not in current:
                current[key] = self._guess(rooms, floor)
        if user_input:
            current.update(user_input)
        return self.async_show_form(step_id="init", data_schema=self.add_suggested_values_to_schema(schema, current), errors=errors)

    @property
    def _renamable(self) -> bool:
        """The only unit is simply "Proxon"; names matter with several (or once one was given at the setup)."""
        return several(self.hass) or bool(self.config_entry.data.get(CONF_UNIT_NAME))

    @property
    def _own_co2(self) -> bool:
        """The unit measures CO₂ itself (without a sensor it reports 0 ppm)."""
        return bool((getattr(getattr(self.config_entry, "runtime_data", None), "data", None) or {}).get("CurrentCO2"))

    def _rooms(self) -> dict[str, str]:
        """Room number -> name of the rooms with a thermostat (empty while the integration isn't loaded)."""
        coordinator = getattr(self.config_entry, "runtime_data", None)
        data = getattr(coordinator, "data", None) or {}
        return {str(i): room_name(i, data) for i in house_rooms(data)} if data else {}

    def _guess(self, rooms: dict[str, str], floor: int = 1) -> list[str]:
        return [i for i, name in rooms.items() if guess_floor(name) == floor]

    @property
    def _login(self) -> bool:
        """Logged in with Device ID + password (not through the bridge, not the demo)."""
        return self.config_entry.data.get(CONF_CONNECTION) not in (CONNECTION_BRIDGE, CONNECTION_DEMO)


class ProxonConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = ENTRY_VERSION
    MINOR_VERSION = ENTRY_MINOR_VERSION
    _tried: dict[str, Any] | None = None  # what was entered when the login failed, offered again

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> ProxonOptionsFlow:
        return ProxonOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="user", menu_options=[CONNECTION_DIRECT, CONNECTION_BRIDGE, CONNECTION_DEMO])

    async def async_step_demo(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The demo: a simulated unit, to look at everything without one. Switched to a real unit later with "Reconfigure"."""
        await self.async_set_unique_id(DEMO_UNIQUE_ID)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            data = {CONF_CONNECTION: CONNECTION_DEMO}
            if self._others():  # beside a real unit: with a name, so its page doesn't take the address /proxon
                if name_error(self.hass, DEMO_NAME):
                    return self.async_abort(reason="already_configured")
                data[CONF_UNIT_NAME] = DEMO_NAME
            return self.async_create_entry(title=DEMO_NAME, data=data)
        return self.async_show_form(step_id="demo", data_schema=vol.Schema({}))

    async def _test(self, api: HybridApi | BridgeApi, local_only: bool = False) -> str | None:
        try:
            await self.hass.async_add_executor_job(api.test)
        except AuthError:
            return "invalid_auth"
        except TokenError:
            return "invalid_token"
        except ProxonError as err:
            _LOGGER.warning("Proxon connection test failed: %s", err)
            if isinstance(err, RefusedError):
                return "refused_local"
            return "cannot_connect_local" if local_only else "cannot_connect"
        except Exception:  # noqa: BLE001 - shown as a generic error in the dialog
            _LOGGER.exception("Unexpected error while testing the Proxon connection")
            return "unknown"
        finally:
            await self.hass.async_add_executor_job(api.close)
        return None

    def _login_api(self, device: str, password: str, mode: str, host: str | None) -> HybridApi:
        return connect(device, password, self.hass.config.path(DOMAIN), mode, host, library_supported())

    async def _checked(self, step_id: str, api: HybridApi, device: str) -> ConfigFlowResult:
        """The connection check's result, readable and as a text to copy."""
        lang = self.hass.config.language or "en"
        steps, closing = await self.hass.async_add_executor_job(
            lambda: run_check(api, device, self.hass.config.path(DOMAIN), lang, failures=api.failures))
        version = (await async_get_integration(self.hass, DOMAIN)).version
        about = [f"Proxon Control {version}, Home Assistant {HA_VERSION}, {platform.system()} {platform.machine()}, {api.mode}"]
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema({vol.Optional("report", description={"suggested_value": report(steps, closing, lang, device, about)}):
                                    TextSelector(TextSelectorConfig(multiline=True))}),
            description_placeholders={"result": render(steps, closing, lang)})

    async def async_step_login_failed(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The login didn't reach the unit: which part worked and which didn't. Then back to the login, as it was filled in."""
        return await self.async_step_direct()

    async def async_step_direct(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Device ID + password. Where Nabto's library doesn't exist (e.g. Raspberry Pi), the home network only."""
        errors: dict[str, str] = {}
        cloud_possible = library_supported()
        if user_input is not None:
            device = user_input[CONF_DEVICE_ID].strip()
            mode = user_input.get(CONF_MODE, DEFAULT_MODE) if cloud_possible else MODE_LOCAL
            host = (user_input.get(CONF_LOCAL_HOST) or "").strip()
            demo = self._demo_entry()
            if demo is None:
                await self.async_set_unique_id(device.lower())
                self._abort_if_unique_id_configured()
            elif any(e.unique_id == device.lower() for e in self._others()):
                return self.async_abort(reason="already_configured")
            named, wrong = self._named(user_input)
            if wrong:
                return self._direct_form(user_input, {CONF_UNIT_NAME: wrong})
            api = self._login_api(device, user_input[CONF_PASSWORD], mode, host)
            err = await self._test(api, local_only=api.cloud is None)
            if err is None:
                data = {CONF_CONNECTION: CONNECTION_DIRECT, CONF_DEVICE_ID: device, CONF_PASSWORD: user_input[CONF_PASSWORD], CONF_MODE: mode, **named}
                title = named.get(CONF_UNIT_NAME) or f"Proxon {device}"
                if host:
                    data[CONF_LOCAL_HOST] = host
                if demo is not None:
                    return await self._async_leave_demo(demo, device.lower(), title, data)
                return self.async_create_entry(title=title, data=data)
            if err in ("cannot_connect", "cannot_connect_local", "refused_local"):
                self._tried = user_input
                return await self._checked("login_failed", api, device)
            errors["base"] = err
        return self._direct_form(user_input, errors)

    def _direct_form(self, user_input: dict[str, Any] | None, errors: dict[str, str]) -> ConfigFlowResult:
        cloud_possible = library_supported()
        fields: dict[Any, Any] = {**self._name_field(), vol.Required(CONF_DEVICE_ID): str, vol.Required(CONF_PASSWORD): str}
        if cloud_possible:
            fields[vol.Required(CONF_MODE, default=DEFAULT_MODE)] = mode_selector()
        fields[vol.Optional(CONF_LOCAL_HOST)] = str
        return self.async_show_form(
            step_id="direct" if cloud_possible else "local",
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), user_input or self._tried),
            errors=errors,
        )

    async def async_step_local(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The same dialog on systems without Nabto's library (form shown with its own explanation)."""
        return await self.async_step_direct(user_input)

    async def async_step_bridge(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host, port = user_input[CONF_HOST].strip(), user_input[CONF_PORT]
            token = (user_input.get(CONF_TOKEN) or "").strip()
            demo = self._demo_entry()
            unique_id = f"bridge-{host}-{port}".lower()
            if demo is None:
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()
            elif any(e.unique_id == unique_id for e in self._others()):
                return self.async_abort(reason="already_configured")
            named, wrong = self._named(user_input)
            err = None if wrong else await self._test(BridgeApi(host, port, token))
            if wrong:
                errors[CONF_UNIT_NAME] = wrong
            elif err is None:
                data = {CONF_CONNECTION: CONNECTION_BRIDGE, CONF_HOST: host, CONF_PORT: port, **named}
                title = named.get(CONF_UNIT_NAME) or "Proxon (Bridge)"
                if token:
                    data[CONF_TOKEN] = token
                if demo is not None:
                    return await self._async_leave_demo(demo, unique_id, title, data)
                return self.async_create_entry(title=title, data=data)
            else:
                errors["base"] = err
        schema = vol.Schema(
            {
                **self._name_field(),
                vol.Required(CONF_HOST, default="homeassistant.local"): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
                vol.Optional(CONF_TOKEN, default=""): str,
            }
        )
        return self.async_show_form(step_id="bridge", data_schema=self.add_suggested_values_to_schema(schema, user_input), errors=errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change how the unit is reached without removing it: password, connection and IP address (Device ID + password), or
        address, port and access key (bridge). The Device ID stays, so entities and history stay too. Tested before saving."""
        entry = self._get_reconfigure_entry()
        if entry.data.get(CONF_CONNECTION) == CONNECTION_DEMO:
            return await self.async_step_reconfigure_demo()
        if entry.data.get(CONF_CONNECTION) == CONNECTION_BRIDGE:
            return await self.async_step_reconfigure_bridge(user_input)
        # Device ID + password: change the connection, or check it (also while the integration doesn't load)
        return self.async_show_menu(step_id="reconfigure", menu_options=["reconfigure_login", "check"],
                                    description_placeholders={"device_id": entry.data.get(CONF_DEVICE_ID, "")})

    async def async_step_check(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Each way to the unit on its own (home network search, certificate, portal, home network, Proxon server), with tips."""
        if user_input is not None:
            return await self.async_step_reconfigure()  # back to the menu
        entry = self._get_reconfigure_entry()
        current = {**entry.data, **entry.options}
        api = self._login_api(entry.data[CONF_DEVICE_ID], entry.data[CONF_PASSWORD], current.get(CONF_MODE) or DEFAULT_MODE,
                              current.get(CONF_LOCAL_HOST))
        try:
            return await self._checked("check", api, entry.data[CONF_DEVICE_ID])
        finally:
            await self.hass.async_add_executor_job(api.close)

    async def async_step_reconfigure_login(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Password, connection and IP address of a Device ID login; tested before saving."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        cloud_possible = library_supported()
        current = {**entry.data, **entry.options}
        if user_input is not None:
            password = user_input.get(CONF_PASSWORD) or entry.data[CONF_PASSWORD]  # empty: keep the one saved
            mode = user_input.get(CONF_MODE, DEFAULT_MODE) if cloud_possible else MODE_LOCAL
            host = (user_input.get(CONF_LOCAL_HOST) or "").strip()
            api = self._login_api(entry.data[CONF_DEVICE_ID], password, mode, host)
            err = await self._test(api, local_only=api.cloud is None)
            if err is None:
                data = {**entry.data, CONF_PASSWORD: password, CONF_MODE: mode}
                data.pop(CONF_LOCAL_HOST, None)
                if host:
                    data[CONF_LOCAL_HOST] = host
                # the same settings kept in the options (Configure) would hide the new ones
                options = {k: v for k, v in entry.options.items() if k not in (CONF_MODE, CONF_LOCAL_HOST)}
                self.hass.config_entries.async_update_entry(entry, options=options)
                return self.async_update_reload_and_abort(entry, data=data)
            errors["base"] = err
        fields: dict[Any, Any] = {vol.Optional(CONF_PASSWORD): str}
        if cloud_possible:
            fields[vol.Required(CONF_MODE, default=current.get(CONF_MODE) or DEFAULT_MODE)] = mode_selector()
        fields[vol.Optional(CONF_LOCAL_HOST)] = str
        suggested = user_input or {CONF_LOCAL_HOST: current.get(CONF_LOCAL_HOST, "")}
        return self.async_show_form(
            step_id="reconfigure_login",
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), suggested),
            description_placeholders={"device_id": entry.data.get(CONF_DEVICE_ID, "")},
            errors=errors,
        )

    async def async_step_reconfigure_demo(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The demo: connect the real unit instead (Device ID + password, or the bridge) - the same dialogs as the setup."""
        return self.async_show_menu(step_id="reconfigure_demo", menu_options=[CONNECTION_DIRECT, CONNECTION_BRIDGE])

    async def async_step_reconfigure_bridge(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            host, port = user_input[CONF_HOST].strip(), user_input[CONF_PORT]
            token = (user_input.get(CONF_TOKEN) or "").strip()
            unique_id = f"bridge-{host}-{port}".lower()
            if any(e.unique_id == unique_id for e in self._async_current_entries() if e.entry_id != entry.entry_id):
                return self.async_abort(reason="already_configured")
            err = await self._test(BridgeApi(host, port, token))
            if err is None:
                data = {CONF_CONNECTION: CONNECTION_BRIDGE, CONF_HOST: host, CONF_PORT: port}
                if token:
                    data[CONF_TOKEN] = token
                if name := entry.data.get(CONF_UNIT_NAME):
                    data[CONF_UNIT_NAME] = name
                return self.async_update_reload_and_abort(entry, unique_id=unique_id, data=data)
            errors["base"] = err
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT): int,
                vol.Optional(CONF_TOKEN): str,
            }
        )
        suggested = user_input or {CONF_HOST: entry.data.get(CONF_HOST), CONF_PORT: entry.data.get(CONF_PORT, DEFAULT_PORT),
                                   CONF_TOKEN: entry.data.get(CONF_TOKEN, "")}
        return self.async_show_form(step_id="reconfigure_bridge", data_schema=self.add_suggested_values_to_schema(schema, suggested), errors=errors)

    def _others(self) -> list[ConfigEntry]:
        """The units already set up (without the one this flow changes)."""
        own = self._get_reconfigure_entry().entry_id if self.source == SOURCE_RECONFIGURE else None
        return [e for e in self._async_current_entries(include_ignore=False) if e.entry_id != own]

    def _name_field(self) -> dict[Any, Any]:
        """A further unit needs a name: its page, devices and notices carry it."""
        return {vol.Required(CONF_UNIT_NAME): str} if self._others() else {}

    def _named(self, user_input: dict[str, Any]) -> tuple[dict[str, str], str | None]:
        """The name to store (nothing for the only unit), or what is wrong with it."""
        if not self._others():
            return {}, None
        name = cleaned(user_input.get(CONF_UNIT_NAME))
        return {CONF_UNIT_NAME: name}, name_error(self.hass, name, self._demo_entry())

    def _demo_entry(self) -> ConfigEntry | None:
        """The demo being switched to a real unit (this flow is its "Reconfigure"), else None."""
        if self.source != SOURCE_RECONFIGURE:
            return None
        entry = self._get_reconfigure_entry()
        return entry if entry.data.get(CONF_CONNECTION) == CONNECTION_DEMO else None

    async def _async_leave_demo(self, entry: ConfigEntry, unique_id: str, title: str, data: dict[str, Any]) -> ConfigFlowResult:
        """The real unit's login worked: clear everything of the demo, then set the entry up again with the real unit.
        Only the look of the page stays (see demo_reset)."""
        options = kept_options(entry)
        await async_clear_demo(self.hass, entry)
        self.hass.config_entries.async_update_entry(entry, options=options)
        return self.async_update_reload_and_abort(entry, unique_id=unique_id, title=title, data=data, reason="demo_switched")

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            current = {**entry.data, **entry.options}
            api = self._login_api(entry.data[CONF_DEVICE_ID], user_input[CONF_PASSWORD], current.get(CONF_MODE) or DEFAULT_MODE, current.get(CONF_LOCAL_HOST))
            err = await self._test(api, local_only=api.cloud is None)
            if err is None:
                return self.async_update_reload_and_abort(entry, data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD]})
            errors["base"] = err
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): str}),
            description_placeholders={"device_id": entry.data.get(CONF_DEVICE_ID, "")},
            errors=errors,
        )
