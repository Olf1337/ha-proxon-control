<p align="center">
  <img src="docs/logo.svg" width="128" alt="Proxon Control">
</p>

<h1 align="center">Proxon Control for Home Assistant</h1>

<p align="center">Ventilation, heat pump, rooms and hot water (T300) of your Proxon unit in Home Assistant – local, with a demo mode.</p>

<p align="center">
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Default-41BDF5" alt="HACS Default"></a>
  <a href="https://github.com/Olf1337/ha-proxon-control/releases/latest"><img src="https://img.shields.io/github/v/release/Olf1337/ha-proxon-control" alt="Release"></a>
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.3%2B-41BDF5?logo=homeassistant&amp;logoColor=white" alt="Home Assistant 2026.3+">
  <a href="https://github.com/Olf1337/ha-proxon-control/actions/workflows/validate.yml"><img src="https://github.com/Olf1337/ha-proxon-control/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="https://github.com/Olf1337/ha-proxon-control/actions/workflows/tests.yml"><img src="https://github.com/Olf1337/ha-proxon-control/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Olf1337/ha-proxon-control" alt="License MIT"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=Olf1337&amp;repository=ha-proxon-control&amp;category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open in HACS"></a>
  <a href="https://www.paypal.com/paypalme/olf1337"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-PayPal-00457C?logo=paypal&amp;logoColor=white" alt="Buy me a coffee"></a>
</p>

<p align="center"><a href="README.md">Deutsche Version</a> · <a href="#new-in-250">New in 2.5.0</a> · <a href="#installation">Installation</a> · <a href="#setup">Setup</a> · <a href="#several-units">Several units</a> · <a href="CHANGELOG.md">Changes</a></p>

Your Proxon unit (fresh-air heat technology, T300 hot-water heat pump) fully in Home Assistant – with the same login as the
Proxon app: **Device ID + password**. Local in the home network, Proxon's server as fallback.

> **See it first, then decide – demo mode:** install, choose **"Demo"** in the setup dialog. A simulated unit shows every function
> with live values: diagram, hot water, rooms, energy, review, automations, all looks. No unit, account or network needed. Connect your
> real unit later via *⋮ → Reconfigure* – the demo is removed without a trace.

<p align="center">
  <img src="docs/panel-tiles.png" width="49%" alt="Page Proxon, look Tile wall">
  <img src="docs/panel-relief.png" width="49%" alt="Page Proxon, look Relief">
</p>
<p align="center">
  <img src="docs/panel-tiles-phone.png" width="24%" alt="Tile wall on a phone">
  <img src="docs/panel-relief-phone.png" width="24%" alt="Relief on a phone">
  <img src="docs/panel-energy.png" width="49%" alt="Energy: now, running time and chart">
</p>
<p align="center">
  <img src="docs/panel-review.png" width="49%" alt="Review: year, month, savings calculator and months">
  <img src="docs/panel-kiosk.png" width="49%" alt="Wall tablet: clock, state, ventilation, hot water and rooms">
</p>
<p align="center"><sub>Taken with the built-in demo unit. The interface follows Home Assistant's language (German and English).</sub></p>

## New in 2.5.0

What has changed since 2.4.1. The full list is in the [changelog](CHANGELOG.md).

**Page "Proxon"**

- **Fold the cards:** "Show less" under "Ventilation unit" and "Hot water" leaves only the values that matter and the switch. The unit's picture, the tank and the T300's values come back with "Show more". Per user, not in the control desk.
- **Links and buttons told apart:** what opens a window (Ventilation, Heat pump, T300, History) is a link with a symbol and an arrow. What switches something is a button with a switch.
- **First visit:** every new user chooses between "Only what matters most" (rooms, hot water, fan level) and "Show everything" with the tour. To change it later: *Settings → Look → Simple view*.
- **Narrow phones:** the bar at the bottom, room tiles, the year in review and the list of all values fit the screen.

**Connection**

- **Faster restart:** about 2 instead of 6 seconds (measured with a simulated unit). The unit is first tried at its last address and searched for only when it doesn't answer there. The weekly schedule follows a few seconds later.
- **Requests sent again:** *Settings → Connection* shows how many requests in the home network had to be sent again in the last 24 hours, with a rating and, from 5 % on, tips. Also as a sensor.
- **Can be switched off:** with "Send lost requests again", on by default. When it is off, a lost answer means this reading fails or goes over the Proxon server.
- **Copy report:** *Settings → Connection* copies a short text for GitHub or the forum: versions, connection, operating mode, faults, notices and health check. Without the Device ID, the login and the names of rooms.

**Automations**

- **Values go back reliably:** if the unit doesn't answer while a value is put back, it is tried again within 5 minutes. So far the hot water target, for example, could stay raised. Applies to hot water, immersion heater, fan level, cooling, heating locks, quick actions and party mode.
- **The unit's own legionella protection:** is always switched on again after a run of the automation.
- **Holiday mode and saved settings:** keep the usual values, not the ones raised for a while.

**Operation and display**

- **Quickly there and back:** changing a room, the hot water or the fan level and setting it back at once no longer loses the second change. "Undo" for the immersion heater works immediately.
- **Running month and year:** updated every hour, even when the page stays open on the wall tablet for days.

**Fewer false alarms**

- **T300 evaporator:** a notice only when it stays below the T300's defrost limit for 30 minutes. Below 0 °C is normal in winter.
- **Superheat:** a notice in the health check only when it is far from its target for 30 minutes, not while defrosting.
- **Reports and milestones:** no longer come twice.

## Features

- **Own page "Proxon"** – tabs Home, Energy, Review, Settings; the unit as an animated diagram.
  Three looks (Relief in four colours, Control desk, Tile wall), light and dark, phone to desktop. Rooms as tiles or compact as lines.
- **Every room a thermostat** – current, target, heating element, one device per room (assignable to an area).
- **Warm at** – a room below its target shows on its tile when it will be there; each room learns its pace.
- **Room limits** – lowest and highest target (admins), e.g. children's room up to 22 °C; a target outside them is put back.
- **Window open** – seen from the falling temperature, sensor per room.
- **Why right now?** – ventilation, hot water and cooling say which automation is at work, why and what comes next.
- **Marks in the histories** – the day of a room and of every other value shows what happened: changed settings (and from where),
  hot water charges, faults, filter changes.
- **Mould watch** – per room the humidity at the coldest spot of its walls; a notice when at risk, more ventilation if you like.
- **Heating panel check** – a notice when a panel heats for over 3 h and the room doesn't get warmer.
- **Ventilation as a fan** – level 1–4, boost ventilation, operating mode, view and edit the weekly program.
- **Quick actions** – buttons of your own like "Cooking": they set a few values and put them back after their time; also as switches in Home Assistant
  (wall button, NFC tag, phone widget), as a dashboard card, on the wall tablet and by voice. On request a phone message 3 minutes before the end.
- **Hot water** – temperature, charge, warm litres, **shower minutes**, "full at".
- **Heater balance** – the immersion heater's energy, cost, hours and boost share per month.
- **Heat pump** – speed, power, hot gas, evaporator pressure as gauges, today's cycles and running times, icing and defrosts
  per day, operating hours, running by outdoor temperature.
- **Energy** – now and running time, per day, week, month, year; forecast, comparison, CSV export, costs, week ahead.
- **Energy dashboard with one click** – adds the unit's electricity to Home Assistant's energy dashboard.
- **Review** – its own tab:
  - year and month in review as swipeable cards: heat, COP, CO₂ against gas, cost, coldest day, defrosts, heat recovery,
    comfort per room; as pictures or a PDF
  - savings calculator: what 1 °C less (or more) changes in power and euros a year
  - months with COP, power, cost, defrosts and heat recovery
  - house check: heat need per degree (W/K), heating limit, with the living area a rough class
  - milestones: heat, CO₂ saved, cold days, best COP, days without a fault
  - hot water log: every heating with its duration, temperatures, power and the heater's part
  - savings test: tries another ventilation level, another hot-water target or the night setback and takes the weather out of the result
- **Reports** – the monthly report on the 1st, the weekly report every Monday, to your phone if you like.
- **Wall tablet** – its own view `/proxon?kiosk`: clock, state, ventilation, tank level, heater, boost/party, rooms; full screen, dimmed at night.
- **Dashboard card** – "Proxon" for your own dashboards, normal or compact; plus "Proxon room", "Proxon rooms" and "Proxon hot water".
- **Activity** – Home Assistant shows in whole sentences what happened: quick action started, hot water heated, filter changed, fault, change made at the unit.
- **Pause automations** – hold all automatic functions for 2 hours, until tomorrow or until you end it, e.g. for a service visit.
- **Several units** – e.g. main house and granny flat in one Home Assistant, each with a page of its own, compared in the tab "Energy" ([more](#several-units)).
- **Simple view** – for housemates or kids: only rooms, hot water and the fan level (per user, offered on the first visit, otherwise under "Customise" or in the settings under "Look").
- **Fold the cards** – "Ventilation unit" and "Hot water" short or in full, per user.
- **Tour and what's new** – a guided tour of the page; after an update it shows each new thing once at its place.
- **Notices** – filter change (with the days until the unit switches off), fault, clock off, missing legionella protection,
  unit offline, heating panel without effect, falling heat recovery.
- **Back up data** – the days as a file to download and play back, every Monday automatically into `proxon_control_backups`.
- **Every change is read back** – what you see is what the unit actually took over.

<p align="center"><img src="docs/jahresrueckblick.png" width="100%" alt="Year in review: cards for the year, heat, coldest day and heat recovery"></p>

## Dashboard card

- Card "Proxon" for your own dashboards: edit dashboard → add card → Proxon.
- Shows operation, values to choose (outdoor, supply, extract, COP, CO₂, humidity, power), fan level 1–4 and hot water, optionally the operating mode to change (`mode: true`).
- Size normal or compact, in the page's look (Relief, Control desk, Tile wall); comes with the integration, no resource needed. A tap opens the "Proxon" page.

```yaml
type: custom:proxon-card
size: normal        # or compact
show: [aussen, zuluft, cop]
```

<p align="center"><img src="docs/dashboard-cards.png" width="100%" alt="Dashboard cards: energy, hot water and rooms"></p>

- Card "Proxon room": one room with temperature, target, − and +. Button for the heating panel, humidity if you like. Glows while heating, a tap opens the thermostat.

```yaml
type: custom:proxon-control-room-card
room: 1             # number of the room, a list in the editor
name: Living room   # optional
size: normal        # or compact: one line
element: true       # button for the heating panel
humidity: sensor.living_room_humidity     # optional
```

- Card "Proxon rooms": all rooms at once, by floor or only one of them, normal or compact.

```yaml
type: custom:proxon-rooms-card
floor: all          # or "0" (ground floor), "1" (upper floor), "-1" (basement)
size: normal        # or compact: one line per room
```

- Card "Proxon hot water": tank level, shower minutes, temperatures, target with − and +. The tank glows while heating up.

```yaml
type: custom:proxon-water-card
name: Hot water     # optional
```

- Card "Proxon energy": today's electricity and heat, COP of the heat pump, electricity of the last seven days with the hot water's part.

```yaml
type: custom:proxon-energy-card
name: Energy        # optional
```

- Card "Proxon quick actions": your quick actions as buttons, with the minutes left and "+15 min". All or only some, chosen in the editor.

```yaml
type: custom:proxon-quick-card
name: Kitchen       # optional; choose the actions in the editor
```

## Assist (voice and chat)

No YAML, German and English, for example:

- "How long can I shower?"
- "What was the COP yesterday?"
- "How is the ventilation doing?"
- "When is the filter change due?"
- "Set the ventilation to level 3"
- "How much power did the unit use today?" · "How will next week be?"
- "Start the party mode" · "Party mode off"
- "Start Cooking" · "End Cooking" · "Extend Cooking" (the names of your quick actions)

## Automations – built in, no YAML

Switch them on and off under *Settings → Automations* on the page "Proxon":

| Automation | What it does |
|---|---|
| Hot water with solar surplus | heats the tank higher while there is solar power left |
| Hot water with cheap power | heats at a low electricity price (dynamic tariff) |
| Hot-water boost | the immersion heater helps when the hot water falls below a limit (hot-water target 55 °C and heater target 60 °C meanwhile) |
| Shower supply instead of temperature | target in minutes of showering instead of degrees |
| Legionella protection with sun / planned | 60 °C, preferably with solar power or at a fixed time |
| Legionella check | tells when the hot water hasn't reached 60 °C for 7 days (on by default, can be switched off) |
| Cooling with solar surplus | releases cooling when there is solar power left and it is too warm |
| Summer night cooling | ventilates more when it is cooler outside; heat protection when it is warmer outside |
| Summer/winter automatically | switches the operating mode by outdoor temperature |
| Window open: no heating | locks a room's heating panel while a window is open there |
| Mould watch: more ventilation | fans one level up while a room is too humid at the coldest spot of its walls |
| Block electric heating | no room heats electrically; afterwards the old releases apply again |
| Holiday at once or planned | at once by switch or with departure and return; everything is restored afterwards |
| Room schedule | per room comfort and setback times (Mon–Fri, Sat–Sun); changes by hand stay until the next switch |
| Party mode | boost ventilation and every room 1 °C warmer for 3 hours, then back by itself |

Plus **blueprints**: report a fault, unit offline, filter reminder, heat pump looks unusual, shower/humidity boost, nobody home,
away, stove mode, outdoor air.

## Installation

1. In HACS (from Home Assistant 2026.11: *Settings → Marketplace*) search for **Proxon Control** → download.
2. Restart Home Assistant.

Without HACS: copy `custom_components/proxon_control` from the [latest release](https://github.com/Olf1337/ha-proxon-control/releases/latest)
to `/config/custom_components/`, restart.

**Updating to 2.0:** the ready-made dashboard and the action `proxon_control.create_dashboard` are gone – the page "Proxon"
replaces them. Delete a dashboard made earlier under *Settings → Dashboards*.

## Setup

*Settings → Devices & services → Add integration → **Proxon Control***

- **With Device ID + password** – enter the data from the Proxon app, done. The unit is found in the home network automatically.
- **Demo** – a simulated unit to try everything, without a network. Connect the real unit later under *⋮ → Reconfigure*; the demo
  is then removed completely.
- **Bridge** – only for special cases (see below).

Afterwards there is the device "Proxon", each room as its own device and the page **"Proxon"** in the sidebar.
Electricity price, polling interval, sensors for solar and price, your own CO₂ sensor (display only, for units without one): *Configure*. Password or connection: *⋮ → Reconfigure*.

## Several units

For a granny flat or a semi-detached house: several Proxon units in one Home Assistant (from 2.4.0).

<p align="center">
  <img src="docs/units-main.png" width="49%" alt="Page of the main house in the look Relief, both units in the sidebar">
  <img src="docs/units-flat.png" width="49%" alt="Page of the granny flat in the look Tile wall">
</p>

- **Add:** *Settings → Devices & services → Add integration → Proxon Control*, with Device ID and password of the further unit and a name.
- **A page of its own** in the sidebar, with its own look and arrangement.
- **Switch:** tap the name at the top of the page. The list also shows whether a unit needs a look.
- **Rename:** under *Configure* of the unit, "Name of the unit", or *⋮ → Rename*. The page's address and the entities stay the same.
- **Dashboard cards:** choose the unit in the editor.
- **Voice:** without a name the first unit is meant, otherwise "Set the ventilation to level 3 in the granny flat".
- **Notices and reports** name the unit.
- **Your own automations:** choose the unit in Proxon actions.
- So far tested with simulated units only, feedback is welcome as an [issue](https://github.com/Olf1337/ha-proxon-control/issues).

<p align="center"><img src="docs/units-cards.png" width="100%" alt="Dashboard cards of the main house and the granny flat side by side"></p>

<img src="docs/setup-5-second-unit.png" width="520" alt="Setup of the second unit with the field for its name">

## Requirements

- A Proxon unit that works with the Proxon app (Device ID + password). Tested with FWT 2 and T300.
  For the FWT 1.0 with Modbus bridge see [Other options](#notes).
- Home Assistant **2026.3** or newer.
- **Home network:** works everywhere, including Raspberry Pi. UDP port 5570 to the unit.
- **Proxon server (fallback):** only Linux x86-64 (including Home Assistant OS on Intel/AMD) and macOS on Apple silicon – for it the
  integration downloads Nabto's library once (with checksum). Raspberry Pi: home network only.

## Quality

- Every beta runs on a real unit (FWT with T300) before it becomes a version.
- Over 400 automatic tests (including browser tests of the page), at least 95 % coverage; hassfest, HACS, mypy, ruff, bandit.
- In the official HACS catalogue; quality scale Gold (self-assessment: [docs/quality-scale.md](docs/quality-scale.md)).

## Limits

- The unit's clock can only be set at its control panel.
- CO₂ limit only with a CO₂ sensor; CO₂ and humidity limits only act in ECO comfort mode.
- In the home network the data is unencrypted (that is how the unit works) – use it only in trusted networks.

## Special case: bridge

Only needed when Home Assistant runs on ARM **and** the unit is in another network.

- **Add-on (amd64):** *Settings → Add-ons → Repositories* → this repository → install "Proxon Bridge", enter Device ID, password and
  access key (`token`).
- **Docker on x86-64:** fill in [`proxon_bridge/docker-compose.yml`](proxon_bridge/docker-compose.yml), `docker compose up -d`.

In the integration then choose "Through the Proxon Bridge add-on" with address, port `8765` and the same key.

## Troubleshooting

- **Check the connection:** *Proxon Control → ⋮ → Reconfigure → Check the connection* tests the home network search, certificate,
  home network and Proxon server one by one, with tips – also while the integration doesn't start. After an hour without an
  answer, a notice shows under *Repairs*.
- **Single readings fail:** on the Proxon page, *Settings → Connection* shows how many requests in the home network had to be sent again, with tips when there are too many. Sending them again can be switched off there too.
- **Unit not found in the home network:** give it a fixed IP address in the router and enter it under *Configure*; don't block UDP 5570.
- **Several Proxon units in one network:** the search uses the one that accepts your login. If that doesn't work, enter the IP address of your own unit. To use both: [Several units](#several-units).
- **Docker Desktop (Windows/macOS):** broadcasts don't get through – enter the unit's IP address.
- **Login fails:** the dialog shows what works and what doesn't, with a text to copy. More is under *Settings → System → Logs* and in `/config/proxon_control/helper.log`.
- **Give feedback:** on the Proxon page, *Settings → Connection → Copy report* copies a short text with versions, connection, faults and notices, without the Device ID and the names of rooms.
- **Report a problem:** an [issue](https://github.com/Olf1337/ha-proxon-control/issues) with this report and the diagnostics (*Proxon Control → ⋮ → Download diagnostics*;
  without password and IP address). While the integration doesn't start there are no diagnostics – use the report from *Check the connection* and the debug log
  (*⋮ → Logs → Enable debug logging*, *Reload*, switch it off after 1–2 minutes).

## Removal

*Settings → Devices & services → Proxon Control → ⋮ → Delete*, then remove it in HACS and restart.
Optionally delete `/config/proxon_control/`.

## Notes

Unofficial – not made or endorsed by Proxon or Nabto. Talks to the unit the same ways as the Proxon app; if the makers change
their service, the server path can stop working. Home network protocol after [ha-lan-proxon](https://github.com/Fummy1990/ha-lan-proxon)
(MIT, [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). The helper for the server path is only built by GitHub Actions from `helper/`
(verifiable with `gh attestation verify … --repo Olf1337/ha-proxon-control`).

**Other options:**
- Listen on the HESP bus without a Modbus module: **PROXON HESP for Home Assistant** (DNier/proxon-hesp-homeassistant on GitHub).
- **FWT 1.0 with Modbus bridge** (Modbus TCP or RTU): [Proxon FWT (Modbus)](https://github.com/bertel2020/HA-Proxon_FWT) by bertel2020.

Changes: [CHANGELOG.md](CHANGELOG.md)
