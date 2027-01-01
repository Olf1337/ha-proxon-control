# Changelog / Änderungen

What changed in each version of Proxon Control, newest first. The release notes on GitHub carry the same texts. /
Was sich in jeder Version geändert hat, die neueste zuerst. Die Release-Hinweise auf GitHub enthalten dieselben Texte.

## English summary

**New in 2.5.1:**
- Home network: when a reading fails, it is tried again after 4 seconds; the values stay meanwhile instead of being unavailable until the next reading (#18)
- Settings, Connection: connections nobody answered count as requests sent again, and readings without any answer are named; so far the connection could look better than it is
- Holiday: two switches instead of one; “Holiday mode” starts at once and needs no dates, “Holiday mode planned” starts at the departure and ends before the return by itself
- Dates and warm-up time can only be changed on the page while the plan is on; existing plans stay on
- Planned holiday: when the unit does not answer at the departure, what is missing is written later, with a notice when it takes longer than 15 minutes; so far it was tried only once
- Switching on “Holiday mode” on the page shows that it runs from now on, with “Undo”
- Connection type automatic: after a lost answer back to the home network after 1 minute instead of 10; longer only when it keeps failing
- Diagnostics file: list of the real dropouts with time and reason; error texts no longer contain the unit's IP address

**New in 2.5.0:** contains everything from 2.4.2b0 to 2.5.0b0:
- Cards "Ventilation unit" and "Hot water": "Show less" makes them short, "Show more" opens them again
- What opens a window is a link with a symbol and an arrow; only what switches something is a button, always with its switch
- Simple view (rooms, hot water and fan level only): also in Settings under Look; on the first visit every user chooses between it and the whole page
- Faster restart: about 2 instead of 6 seconds (measured with a simulated unit)
- Home network: Settings, Connection shows how many requests had to be sent again, with tips when there are too many; can be switched off
- "Copy report" in Settings, Connection: a short text for GitHub or the forum, without the Device ID, the login and the names of rooms
- Automatic functions: if the unit doesn't answer while a value is put back, they try again within 5 minutes; so far the raised value could stay
  - Concerns the hot water target, immersion heater, fan level, cooling and heating panel releases, quick actions, party, mould watch and window watch
  - The unit's own legionella protection is switched on again reliably
  - Holiday mode and the settings backup keep the usual values, not ones an automatic function has raised for a while
- Switching: a reading already under way no longer brings the old value back
- Changing a value and quickly back (room, hot water, fan level): the second change got lost
- Immersion heater: "Undo" works right after switching it on too
- Hot water card: the page stood still when the T300 reports no charge
- Energy and review: the running month and year stood still while the page stayed open for days; months now follow Home Assistant's time zone
- Weekly schedule: if reading it failed at the start, its entities were missing
- T300 evaporator: notice only below the T300's own defrost limit, no longer at every temperature below 0 °C
- Health check, superheat: notice only when it stays more than 3 K from its target for 30 minutes, not while defrosting
- Reports and milestones no longer come twice
- Phone: the buttons in the year and month review, the bar at the bottom, the + of a room tile and the list of all values fit narrow screens too
- English page: fan and compressor speeds in rpm

**New in 2.5.0b0 (beta):** contains everything from 2.4.2b0 to 2.4.2b3, plus a review of the whole code and all views:
- Automatic functions: if the unit doesn't answer while a value is put back, they try again every 5 minutes; so far the raised value could stay
  - Concerns the hot water target, immersion heater, fan level, cooling and heating panel releases, quick actions, party, mould watch and window watch
  - The unit's own legionella protection is switched on again reliably
  - Holiday mode and the settings backup keep the usual values, not ones an automatic function has raised for a while
- Switching: a reading already under way no longer brings the old value back
- Changing a value and quickly back (room, hot water, fan level): the second change got lost
- Immersion heater: "Undo" works right after switching it on too
- Hot water card: the page stood still when the T300 reports no charge
- Energy and review: the running month and year stood still while the page stayed open for days; months now follow Home Assistant's time zone
- Copied report: the last fault was missing 15 minutes after it ended; now with its duration and in local time, also for the T300
- Switch for sending lost requests again: the hint now says that with the Proxon server as the fallback everything goes over it for 10 minutes after a lost answer
- Phone: the buttons in the year and month review, the bar at the bottom in the control desk and the list of all values fit narrow screens
- English page: fan and compressor speeds in rpm

**New in 2.4.2b3 (beta):**
- Settings, Connection: "Copy report" copies a short text for GitHub or the forum
  - Versions, connection, requests sent again, operating mode, faults, notices and what the health check finds
  - Without the Device ID, the login and the names of rooms; the text is shown too
- Home network: Settings, Connection has a switch for sending lost requests again (on by default)
  - Off: a lost answer means this reading fails or goes over the Proxon server; nothing is counted meanwhile

**New in 2.4.2b2 (beta):**
- Faster restart: about 2 instead of 6 seconds (measured with a simulated unit)
  - Home network: the unit is first tried at its last address, it is searched for only when it doesn't answer there
  - Weekly schedule: read right after the start; its entities have their values a few seconds later
- Weekly schedule: if reading it failed at the start, its entities were missing until the integration was reloaded
- Home network: Settings, Connection shows how many requests of the last 24 hours had to be sent again, rated good, raised or too many
  - From 5 % on with tips on what to check; also a sensor "Requests sent again" and in the diagnostics
- First visit of a new user: choice between "Only what matters most" (simple view) and "Show everything" (with the tour)
- Reports and milestones came twice with `persistent_notification` as the additional target; it is no longer offered and skipped where it is set
- T300 evaporator: the notice came below 0 °C, which is normal in winter; now only when it stays below the T300's own defrost limit for 30 minutes

**New in 2.4.2b1 (beta):**
- Cards "Ventilation unit" and "Hot water": "Show less" makes them short, "Show more" opens them again
  - What stays: the values that matter and the switch; what goes: the unit's picture, the tank and the T300's values
  - For your user only; side by side on a wide screen both fold together; not in the control desk
- Rooms: "History" is a link with a symbol and an arrow, like "Ventilation" and "T300"
- Narrow phones: the + of a room tile no longer covers the target or the time; the bar at the bottom fits the screen

**New in 2.4.2b0 (beta):**
- Cards "Ventilation unit" and "Hot water": what opens a window (Ventilation, Heat pump, T300) is a link with a symbol and an arrow; only what switches something is a button, always with its switch, on a phone too
- Control desk: likewise arrows on "T300" and "History", switches on "Boost ventilation" and "Immersion heater"
- Simple view (rooms, hot water and fan level only): can now be switched on in Settings under Look as well (switch at the top), by every user
- Phone: several open windows made the start page wider than the screen

**New in 2.4.1:** contains everything from 2.4.1b0 to 2.4.1b3:
- Compact rooms: one line per room instead of tiles
  - Proxon page: Settings, Look, Room tiles
  - Dashboard cards "Proxon room" and "Proxon rooms": edit the card, Size
- Room cards: button for the room's heating panel (grey is off, coloured is on, orange is heating); "Proxon room" also shows the humidity, with a sensor of your choice
- Card "Proxon": the operating mode can be shown and changed; the card is as high as its content; the editor offers only what your unit has
- CO₂ sensor of your own for units without one: Settings, Devices & services, Proxon Control, *Configure*; display only, the unit doesn't ventilate by it
- Home network: a single lost packet no longer fails the whole reading, the request is sent again (#18)
- Switching: an older reading no longer brings the old value back for a moment; party mode and quick actions end and start the boost ventilation reliably
- Activity: a change made in Home Assistant is no longer listed as made at the unit
- Together with the integration "HA Proxon FWT 2.0 Modbus": our room card is now `custom:proxon-control-room-card`, so both work side by side
  - Existing dashboards keep working; only with both integrations change the type in the card's YAML

**New in 2.4.1b3 (beta):**
- Switching: a reading that had begun before could show the old value again until the next one
  - Party mode and quick actions could then leave the boost ventilation on or not start it again

**New in 2.4.1b2 (beta):**
- Home network: a single lost packet no longer fails the whole reading; the request is sent again, and if needed the connection is opened anew (#18)
  - So far all values were unavailable until the next reading
- CO₂ sensor of your own for units without one: Settings, Devices & services, Proxon Control, *Configure*, "CO₂ sensor (display only)"
  - The value is shown on the Proxon page and the card "Proxon"; the unit doesn't ventilate by it
- Editor of the card "Proxon": offers only what your unit has; so far CO₂ could be ticked without a sensor and nothing happened
- Activity: a change made in Home Assistant could be listed as made at the unit when the values were read at the same moment

**New in 2.4.1b1 (beta):**
- Dashboard card "Proxon": as high as its content; so far it always took five rows (compact: two), which left a gap or hid the lower part behind the next card
- Dashboard card "Proxon": the operating mode can be shown and changed (edit the card, "Show operating mode"); compact shows it, a tap opens it
- Dashboard card "Proxon", dark: the chosen fan level is easier to read in Control desk and Tile wall

**New in 2.4.1b0 (beta):**
- Rooms on the Proxon page: "Normal" or "Compact", one line per room (Settings, Look, Room tiles), in all three looks
- Dashboard cards "Proxon room" and "Proxon rooms": size "Compact", one line per room (edit the card, Size)
- Button for the room's heating panel on both cards: grey is off, coloured is on, orange is heating; can be hidden in the editor
- "Proxon room": humidity beside the temperature, with a sensor of your choice
- Room card and the integration "HA Proxon FWT 2.0 Modbus" in one Home Assistant: both had a card named `proxon-room-card`, only the one loaded first worked
  - Ours is now `custom:proxon-control-room-card`
  - Existing dashboards keep working; only with both integrations change the type in the card's YAML

**New in 2.4.0:** contains everything from 2.4.0b0 (below), plus:
- Pause automations: one button in Settings under Automations holds all automatic functions for 2 hours, until tomorrow or until you end it
  - What a function has raised goes back first; afterwards everything goes on by itself
  - The top of the page says until when, with "Resume now"
  - Keep running: quick action, party and holiday mode, "No electric heating", dew-point protection while cooling
  - Legionella protection rests as well; after more than a day the notice about a week without hot water comes despite it being switched on
  - Switch "Automations paused" and action `proxon_control.pause_automations` for automations
- Several units: the tab "Energy" compares power, room heat, COP and cost of all units for week, month and year, with the sum
- Home Assistant's Activity shows what happened as whole sentences: quick action, party and holiday mode started or ended, hot water heated (temperatures, duration, immersion heater), filter changed, fault, settings changed at the unit or in the app
  - Mould watch airs more: with the rooms, at most once a day
  - With several units under the unit's name
  - Times that change with every reading (last reading, unit clock, "Warm at", hot water full at) no longer fill the list
- Several units: a tap on the unit's name at the top of the page shows all units, whether something needs a look there, and opens their page
- Connection check: shows how long the unit itself takes to answer; so far the search (always 3 seconds) and the reading of all values were counted in

**New in 2.4.0b0 (beta):**
- Marks in the histories: the day of a room, of "All histories" and of every other value shows what happened that day: changed settings (Home Assistant or unit/app), hot water charges, faults, filter changes
- Each history shows only what concerns its value; marks close together become one with their number
- List "What happened that day" below the chart; point at or tap a mark to find its entry
- The values under the pointer in the histories now match its position exactly in Relief
- **Two units in one Home Assistant** (granny flat, semi-detached house): add another one under Devices & services, Proxon Control and give it a name
  - Each unit has a page of its own in the sidebar, with its own look and arrangement
  - Rename: under Configure of the unit, "Name of the unit", or with ⋮, Rename
  - Dashboard cards: choose the unit in the editor (shown only with several)
  - Voice commands: without a name the first unit is meant, otherwise "... in the granny flat"
  - Notices and reports name the unit
  - Your own automations with Proxon actions: with two units, choose the one you mean
  - With one unit everything stays as it was
- Several Proxon units in one network (granny flat, semi-detached house): the search tries all and uses the one that accepts your login; so far it took the first (issue 17)
- An open Proxon page no longer goes blank when the integration loads again, e.g. after a change under Configure
- Connection check: says when several units answer; another unit no longer costs you a working certificate
- History window: shows the current value again; it was written into the house check after a visit to the review
- State line and health check: warnings such as mould risk, a heating panel without effect or a stuck bypass now count, no "All good" beside them
- Demo: cost of the immersion heater only for the energy it used
- English page: column titles of the energy flow no longer in capitals, times with AM/PM fit into the room tile
- Another language chosen in Home Assistant: the page loads anew once and is complete in it
- Charts in the windows: larger labels (at least 12 px in the usual window width)
- Control room, light: stronger contrast for warnings and notes
- Phone: larger tap areas for switches between views, legends, small buttons and date fields
- "All heating panels": announced as one button by screen readers
- Wall tablet with 1024 x 600: everything on one screen

**New in 2.3.3:** Quick actions everywhere:
- Each quick action is now also a switch in Home Assistant (e.g. "Proxon Cooking"): on starts it, off ends it; for wall buttons, NFC tags, phone widgets, dashboards and automations
- The switch stays the same when the action is renamed or moved
- Wall tablet: buttons for the quick actions, with the minutes left
- Assist: "Start Cooking", "End Cooking", "Extend Cooking"
- "+15 min" extends the running action; also as the action `proxon_control.extend_quick_action`
- New dashboard card "Proxon quick actions" (`custom:proxon-quick-card`): all or chosen actions as buttons, with the minutes left and "+15 min"
- Phone message 3 minutes before a quick action ends, with "+15 min" and "End now"; chosen per action, off by default, needs the Home Assistant app
- Legionella check can be switched off: Settings, Automations, "Legionella check"; no notice and no warning in the health check then, the heating itself is unchanged
- Quick actions settings page tidied up: aligned rows, "Delete" at the bottom of each action, shorter texts
- Diagnostics no longer contain the names of phones chosen for messages
- A quick action deleted while it runs now ends; before, it went on until its time was over
- Party mode: boost ventilation could come on once more when the party ended just while it was being checked

**New in 2.3.2:** ECO Comfort mode and house check:
- "All heating panels": the switch is clearly off while only some rooms are on; the text beside it says how many
- Quick actions now also ventilate in ECO Comfort mode: the unit sets the level itself there, so level 4 (e.g. "Cooking") uses the boost ventilation, for as long as the action runs; switched off by hand it stays off
- Quick actions with level 1 to 3 say in ECO Comfort mode and during boost ventilation why they can't start, instead of showing as running without effect
- Quick actions: if a value can't be written, the action no longer stays "running"; what was already set goes back
- Mould watch now also ventilates in ECO Comfort mode: up to 15 minutes of boost ventilation every hour, from 7 to 22 h, until the room is drier; switched off by hand it pauses until the next morning
- Holiday mode: in ECO Comfort mode the page says that the unit keeps setting the ventilation itself
- "Why now?" for the ventilation in ECO Comfort mode: the level the unit chose, CO₂ and humidity against your limits
- Party mode: boost ventilation switched off by hand stays off, the rooms stay warmer
- House check: only counts the heat pump's own heat; before, the first two weeks used all heat of the supply air and gave far too high figures
- House check: easier to read (heat a day at 0 °C outside), the amount for a year only from 30 heating days
- House check: estimated KfW level on a scale (with the living area); between two levels it names both
- House check: also counts the room heating panels (power entered in the room)
- "All heating panels": as tall as "History" beside it, on one line

**New in 2.3.1:** Fixes and small changes to the new design:
- Control desk on a phone: the bar at the bottom is no longer see-through
- Wall tablet at night: dark look also with a light theme; a tap lifts the dimming, the page stays dark
- "1 point to check" now also in the tile wall and on the wall tablet instead of "All good"; a tap on the tile wall's headline opens the health check
- Tile wall: large energy figures no longer touch the line below
- History charts: "now" no longer covers the highest value
- Real minus signs; speeds, ppm, watts and percent without decimals in the favourite values
- Relief: day arrows and fan level look like the other keys
- Control desk on the wall tablet: square buttons and its own font
- Larger tap areas on a phone (close, switches, operating mode, day arrows)
- Small orange and blue text easier to read in light Control desk and Tile wall
- "All heating elements": switch in the middle while only some rooms are on
- Year and month in review: figures with their names
- Room window: temperature and target roll like on the tiles

**New in 2.3.0:** contains everything from 2.3.0b0: new look "Relief" replaces Liquid Glass and Soft and is the default (Control desk and Tile wall stay), with a colour of your choice: green, blue, copper or raspberry. New dashboard cards: room, all rooms, hot water, energy. Heating rooms and the charging tank glow, in all looks. Wall tablet: the tank with its level and shower minutes. The boost button shimmers while it is on, temperatures and targets roll to the new value (not with reduced motion), darker small text in light mode. Fixed: the control desk on a phone could be moved sideways; the wall tablet didn't use the full width with the tile wall. Demo: the health check no longer warns about frequent compressor starts and defrosts. New README pictures.

**New in 2.3.0b0 (beta):** New look "Relief" replaces Liquid Glass and Soft and is the default (whoever had one of them switches automatically; Control desk and Tile wall stay as they are): domed cards and buttons with a fine bright edge; the open tab, switches, − and + are bright keys in wells, the tab's key glides to its new place, keys press in when tapped; a room's target sits in a well between its two keys; heating rooms glow orange from below; ventilation picture, tank and charts are set into their cards; light and shadow follow the mouse; darker small text and accent colour in light mode. Applies to all tabs, windows and the dashboard card; announced in the news tour. Relief's colour can be chosen under "Look" (green, blue, copper, raspberry). New dashboard card "Proxon room": one room with temperature, target, − and +, glows while heating. New dashboard cards "Proxon rooms" (all rooms or one floor) and "Proxon hot water" (tank level, shower minutes, target; glows while heating up). New dashboard card "Proxon energy": today's electricity and heat, COP, the last seven days with the hot water's part. Heating rooms and the charging tank glow in the control desk and the tile wall too (page, wall tablet, cards). Wall tablet: the tank with its level and shower minutes, glows while heating up. The tank glows from below while it is heated, a blue shimmer runs over the boost button while it is on. Temperatures and targets roll to their new value, on the dashboard cards too (not with reduced motion). Fixed: the control desk on a phone could be moved sideways; the wall tablet didn't use the full width with the tile wall.

**New in 2.2.0:** contains everything from 2.2.0b0 to 2.2.0b3: "Why right now?" for ventilation, hot water and heat pump; savings test (ventilation level, hot-water target, night setback); hot water log; heat pump running by outdoor temperature; search in the settings; check report for setup and connection with a text to copy for an issue; new sensors. Design: rooms first, hot water card fills wide screens, tiles and buttons lean slightly towards the mouse, status in green, orange or red, shorter heat pump window and review, larger tap areas on phones. A message of its own when the unit refuses the connection (#17); a new certificate is kept for 7 days.

**New in 2.2.0b3 (beta):** Check report in the setup dialog: when the login doesn't reach the unit, it shows the search, certificate, portal and connection one by one, with a text to copy for an issue (without password, Device ID and full IP addresses; also under "Check the connection"); the certificate's age and whether the unit has ever accepted it. Savings test for the night setback: 16 days with and without in turn, in winter and comfort mode; ends when somebody changes its temperature or times, or at mould risk. Page polish: fixed text sizes with nothing below 12 px, larger tap areas on phones, aligned lists, room tiles and spacing, a shorter review (three entries per list, no empty columns in the months), the hot water card uses its full width. Rooms first on desktop and tablet too, floors side by side where they fit (your own order and the control desk stay). Hot water card fills wide screens; the switch for all panels and the history sit below the rooms there. Tiles and buttons lean slightly towards the mouse (not with reduced motion). "All good" with a green check mark, orange for a notice, red for a fault. Heat pump window half as long, details fold out. "All histories" and the 7-day forecast readable on phones. Slightly darker links in the light looks.

**New in 2.2.0b2 (beta):** Hot water log in the review tab: every heating of the tank with its duration, temperatures, estimated power and the immersion heater's part; says when the heat pump warms the tank slower than before; sensor "Last hot water charge". Running by outdoor temperature in the heat pump's sheet: hours and starts a day per 2 °C, below which temperature it runs through and from which its runs are short; sensor "Heat pump run per start". Savings test in the review tab: does another ventilation level or hot-water target really save power? Changes between the old and the new setting at noon (ventilation 16 days, hot water 24 days); result with the weather taken out, its uncertainty, euros a month, CO₂, room air and shower time; disturbed sections are done again; ends at mould risk or when somebody changes the setting; sensor "Savings test", actions `start_savings_test`, `stop_savings_test`, `finish_savings_test` (admins). Setup and connection check: a message of its own when the unit can be reached but refuses the connection (#17); a new certificate the unit has never accepted is kept for 7 days instead of 24 hours; a busy unit no longer leads to a new certificate.

**New in 2.2.0b1 (beta):** "Why right now?": the sheets of ventilation, hot water and heat pump (cooling) say which automation is at work, why and what comes next, with the way to its setting; else the weekly schedule or when it was last set. New sensors "Reason ventilation", "Reason hot water" and "Reason cooling". With a mouse, the entries of the settings list and the search results take the accent colour.

**New in 2.2.0b0 (beta):** Search in the settings: type a word (also another word for it, e.g. "power cut" or "display"), a result opens the setting and marks it; settings of the rooms and options of the integration are found with the way there. Fixed: on a phone the edge of the settings list was drawn too large.

**New in 2.1.1:** Page and dashboard card tidied: labels in normal case instead of spaced capitals (Control desk, Tile wall, energy flow); no middle dots, arrows after links or dashes in the texts; house check and milestones without a box inside the card; smallest chart type 11 px; bars and tour move without re-laying out the page, no movement with "reduce motion" in the Control desk; visible focus ring on the living area field. A room warming up shows "at 18:40" above its target. Monthly and weekly report in the same style, pointing to the Review tab. Control desk on a phone: a bar to jump between unit, air, hot water and rooms; each page only as tall as its content. Fixed: singular for one day, setting, start or difference.

**New in 2.1.0:** contains everything from 2.1.0b1 and 2.1.0b2: quick actions on the start page; save and put back the unit's settings; settings check after a power cut; review: faults, changes (put back, effect after a week), filter changes; energy flow; bypass watch, cooling dew point watch, outdoor sensor check against the weather service; copy a room plan; T300 display standby; steadier hot water full at. Fixed: room plan showed the default plan for further rooms.

**New in 2.1.0b2 (beta):** After a power cut: if the unit was unreachable for at least 5 minutes (or Home Assistant was off) and settings differ afterwards, a notice shows; the settings from before are under Settings → Back up data ("before the break") to put back or confirm with "Keep as is"; sensor "Settings changed after a break", action `keep_settings`. Outdoor sensor check: the unit's outdoor sensor against the weather service's temperature (weather entity from the options), one value an hour over 3 days, only while the fans run; 6 K warmer by day than at night: notice "does it get sun?", 4 K off for days: notice "check the sensor"; sensor "Outdoor sensor off". After a break the weekly schedule is read again at once.

**New in 2.1.0b1 (beta):** T300: display standby in minutes (menu D03) under Settings → Hot water (register address from proxon-hesp-homeassistant, untested on our unit yet). Hot water full at: steadier - middle of the last 10 minutes, rounded to 5 minutes, shown only after 2 minutes. Faults in the review tab: every fault with date, duration and what it was (last 30, kept across restarts; attribute `history` of the fault sensor). Bypass watch: a notice when the bypass flap stays closed for 6 h in 3 days although the house is warm and the fresh air cooler (summer/comfort mode), or stands open for 1 h with cold fresh air; sensor "Bypass stuck". Energy flow in the energy tab: today, week or month - power per part and the heat the recovery takes back, into heat for the rooms and the hot water; the bands widen where the heat pump multiplies. Hover: segment buttons show the accent colour. Changes in the review tab: who changed what at the unit and when - Home Assistant or somebody at a room panel, the control panel or in the app (last 100, kept across restarts); sensor "Last change". A change from outside can be put back with one tap. Room plan: copy a room's plan to other rooms. Page tour: energy, review and settings mention the new parts. Demo: a minute after the start "somebody" turns a room panel, to try putting back. Save the unit's settings (room targets, weekly schedule, mode, hot water, night setback, bypass, limits): once a week by itself, by hand under Settings → Back up data; shows the differences to now and puts them back (admins); actions `save_settings`, `restore_settings`, sensor "Settings saved". Quick actions: buttons of one's own on the start page (e.g. "Cooking": ventilation 4 for 30 min) that put back after their time what nobody else changed; editor under Settings → Quick actions (admins); actions `run_quick_action`, `stop_quick_action`, `set_quick_actions`, sensor "Quick action". Effect of a change: a week later the change log shows the power a day before/after (hot-water settings: hot-water power), with both weeks' outdoor temperature. Filter changes in the review: each with date and running time, the average and whether the last one was sooner or later. Cooling dew point watch: supply air under 1 K above the rooms' dew point for half an hour while cooling: a notice; automation "Cooling: dew point protection" pauses the cooling for an hour at a time; sensor "Cooling near the dew point". Fixed: the room plan switch didn't show a room's plan in its attributes once another room's plan existed (the page then showed the default).

**New in 2.0.6:** Fixed: the page tour stopped in the review tab with the old energy text; now one stop for energy and one for review.

**New in 2.0.5:** contains everything from 2.0.5b1 and 2.0.5b2: wall tablet view (`/proxon?kiosk`); new tab "Review" (year and month in review, savings calculator, months, house check, milestones); energy tab tidied; room limits (lowest and highest target per room); heating panel check; mould watch with the automation "more ventilation"; warm at per room; what's new as a short tour after an update; an open page reloads itself after an update; new README screenshots. Fixed: entering a heating panel's power closed the page; the page a few pixels too wide on a phone.

**New in 2.0.5b2 (beta):** Mould watch: per room the humidity at the coldest spot of its outside walls (DIN 4108-2, from the extract air's humidity and the outdoor temperature); 80 % or more for 6 hours: a notice on the page, sensor "Mould risk" per room, sensor "Indoor dew point"; automation "Mould watch: more ventilation" raises the fan level by one meanwhile and puts it back afterwards. Warm at per room: a room below its target and warming up shows when it will be there (tile "Target · 18:40", room sheet, wall tablet), from its rise now or, while its heating panel heats, from its own learned warm-up rate; sensor "Warm at" per room. Automation headings show the accent colour on hover. README: new screenshots, feature list up to date.

**New in 2.0.5b1 (beta):** Wall tablet view: the page with `?kiosk` (e.g. `/proxon?kiosk`) shows a large clock, the date, the state in two lines, ventilation − / +, the immersion heater, boost and party mode, and the rooms with their target (a tap opens the room); no tabs or settings; full screen button (screen kept on); dimmed from 10 pm to 6 am, bright for a minute after a touch; link under Settings → Look. New tab "Review": year and month in review, savings calculator, the months table, house check and milestones (5 shown, "show all" for the rest). Energy tab tidied: now and running time on top, then the chart, heater and heat recovery side by side, the week ahead; the setup hints at the end. Fixed: on a phone the page was a few pixels wider than the screen after a tab slid in from the right (it could be pushed sideways). What's new as a short tour: after an update the page shows each new thing at its place once (next, or skip); remembered per user. After an update an open page reloads by itself (once, when nothing is open) - no more browser refresh. Heating panel check: a panel heating for over 3 hours while its room doesn't get warmer shows as a notice on the page and under Repairs, sensor "Heating panel without effect" per room. Room limits: lowest and highest target per room (admins, in the room's sheet or action `set_room_limits`), for the page, card, thermostat, room plan and party mode; a target set outside them elsewhere (room panel, Proxon app) is put back. Fixed: entering a room's heating panel power closed the open page (the integration reloaded); the energy sensor now comes without a reload.

**New in 2.0.4:** House check in the energy tab: the house's heat need per degree of outdoor cold (W/K), heating limit and heat a year from the unit's days (the heat pump's heat, measured from this version on; before that the heat into the supply air), with the living area a rough class (passive house to unrenovated); sensor "House heat loss", number "Living area". Weekly report: every Monday a short notification about last week (heat, power, COP with the week before, cost, defrosts, the immersion heater); can be switched off in the options, same phone target as the monthly report, button "Send weekly report". Energy dashboard with one click: a link in the energy tab (admins, while it isn't there yet) adds the unit's electricity as individual devices - the unit with compressor and ventilation within it, the estimated hot-water heat pump and heater beside it; action `add_to_energy_dashboard`. Heater balance: the immersion heater's energy, cost, hours, starts and how much the boost caused this month - card in the energy tab (a bar per day, a hint when it ran on 4 of the last 7 days), a line in the monthly report, sensor "Immersion heater this month". Back up data: the days, comfort days and learned hot-water values as a file to download and play back (Settings → Back up data, actions `export_data` / `import_data`; playing back only adds missing days), every Monday automatically into the folder `proxon_control_backups` (the last 4). Fixed (#12): days, curves, defrosts and "heat today" were only saved when Home Assistant stopped - lost after reloading the integration, a crash or a power cut; now saved every 2 minutes and when the integration is reloaded. Hot-water boost: hot-water and heater target raised further while it heats (hot water 55 °C, heater 60 °C to keep the taps safe without a mixing valve, instead of 50 °C), put back afterwards as before.

**New in 2.0.3:** Hot-water boost: while it heats, hot-water and heater target at 50 °C (the T300 lets its heater in only then), put back afterwards; a change made meanwhile stays. Switch "Hot water heat pump" renamed "T300 running": off stops the whole hot-water module, the immersion heater too.

**New in 2.0.2:** Fixed: hot-water boost showed "Heater on" while the immersion heater's release had been taken back elsewhere (Proxon app, unit); it now sets the release again while the water is below its limit (at most every 10 minutes).

**New in 2.0.1:** Savings calculator: until there are 14 heating days it shows the days so far ("7 of 14 heating days") and why, instead of staying hidden.

**New in 2.0.0:** contains everything from 1.3.0b1 to 1.3.0b3 and 2.0.0b1: the ready-made dashboard removed (breaking, see "Upgrading to 2.0"); year and month in review with PDF, monthly report, savings calculator, milestones, week ahead, comfort balance, Assist questions, dashboard card "Proxon", room schedule, party mode, simple view, guided tour, "New in 2.0" sheet, "Check the connection"; clearer start page, sheets after Apple's motion rules, "Hot water full at" after the stopping sensor.

**New in 2.0.0b1 (beta):** Breaking: the ready-made dashboard and the action "Create dashboard" are removed (deprecated since 1.0) - the page "Proxon" replaces them; a dashboard made earlier stays and can be deleted (a notice under Repairs says so); the option "House photo" is gone. Simple view per user: only status, fan level, rooms and hot water, without technology and settings; switched on under "Customise", back with "Show all sections". Room schedule: per room a comfort and a setback temperature with up to two periods Mon–Fri and Sat–Sun; set only at the changes, changes by hand stay; paused in holiday and party mode; under Automations and as the action `proxon_control.set_room_plan`. Savings calculator in the energy tab, in the row with the year and month in review: all rooms −3 to +2 °C - what that changes in heat, power and euros a year, from the unit's own heating days. Party mode: boost ventilation and every room 1 °C warmer for 3 hours, then back by itself (changes made meanwhile stay); switch "Party mode", automation chip, by Assist ("Start the party mode"). Guided tour of the page: status, unit, hot water, rooms, energy, settings, customise - in the demo when first opened, else at the bottom of the settings and in the "New in 2.0" sheet. Milestones in the energy tab: heat, CO₂ saved, days with Proxon Control, cold days mastered, best COP day, month of comfort, days without a fault - with their day, the next with its progress; new ones as a notification (also to a phone); sensor "Milestones". Year and month in review as a PDF: all cards at once, a page per card, to share or download. Comfort balance: a new card "Feeling at home" in the year and month in review - per room the average and the share near its target, hours with a window open; sensor "Comfort yesterday". Assist (voice and chat): questions about shower time, yesterday's COP, the unit's state, the filter change, power today and next week; the fan level by a sentence - German and English, no YAML. Week ahead in the energy tab: power, heat, COP, cost and defrosts of the next 7 days from the weather forecast and the unit's own days; sensor "Power next 7 days", weather entity in the options. Month in review next to the year in review: the same cards for one month (days as bars, month COP, the month before, coldest day, defrosts, heat recovery). Monthly report on the 1st: a notification with last month's heat, power, COP, cost and the gas comparison; can be switched off, optionally to a phone; button "Send monthly report". Reviews without power statistics (or with ones starting later): power worked out from heat and COP. Review sheet: the cards follow the window's height, arrows and save (now an icon in the same row) stay in reach without scrolling. Dashboard card "Proxon" for your own dashboards: operation, values to choose, fan level 1–4, hot water; normal or compact, with an editor, no extra resource, in the page's look (Liquid Glass, Soft, Control desk, Tile wall), light and dark. "New in version 2.0": a short sheet with what's new, once per user after the update. "Check the connection" under Reconfigure: home network search, certificate, portal, home network and Proxon server one by one, with tips - also while the integration doesn't start. Notice under Repairs when the unit hasn't answered for an hour. Year in review: CO₂ compared with gas on the heat card. Hot-water sheet: which temperature stops the heat pump (learned). Year in review in the energy tab: "Your 2026" as swipeable cards - heat and year COP, power and cost (with a heat price to compare: what gas would have cost), the coldest day, defrosts, heat recovery with its best week; each card can be saved or shared as an image. Demo with a whole year of days. Fixed: COP curve, months, defrosts per day stayed empty until the compressor had run a while that day ("COP heat pump today" was unavailable, its days with it). No connection: the error names the reason for the home network and for the Proxon server (before only the server's "check your firewall").

**New in 1.3.0b3 (beta):** Fixed: "Hot water full at" followed only the middle of the tank. On units where the heat pump stops when the bottom reaches the target, it showed far too late (e.g. 2 hours with the bottom at 49.9 of 50 °C). It now follows the temperature at which this unit stopped before, until then the warmer of middle and bottom.

**New in 1.3.0b2 (beta):** Sheets (ventilation, heat pump …) after Apple's motion rules: opening without a bounce (no gap at the bottom), a bounce only after a fling; dragging starts after 8 px; a pause before letting go is no fling; a sheet grabbed again while it closes stays fully usable; with "reduce motion" a short fade in and out.

**New in 1.3.0b1 (beta):** Clearer: on a phone the ventilation and hot-water buttons as one compact row; rooms with a light tint instead of an outline (heating / too cold); headings in normal case instead of capitals; "All heating panels" as a switch beside the rooms instead of a card of its own; status dots grey while all is fine; flatter shadows on the small tiles in the Soft look.

**New in 1.2.9:** contains everything from 1.2.9b1 and 1.2.9b2: window-open detection with an automation that locks the room's heating panel meanwhile (shown as a chip); running fan level highlighted and fan power per level; health check "Filters by fan speed"; calmer start page (air quality tile, COP beside the icing, operation and health in one chip, room icons only when they mean something, compressor in the heat pump tile on a phone); "dry air" notice removed; on an iPhone the start page and energy no longer jump back up at their end, energy fits the screen width; README: tested units and a link to Proxon FWT (Modbus) for the FWT 1.0.

**New in 1.2.9b2 (beta):** Fixed: on an iPhone the start page jumped back up at its end (room tiles, icons and switches were rewritten on every update).

**New in 1.2.9b1 (beta):** README: which units (Proxon app, tested with FWT 2 and T300); Proxon FWT (Modbus) for the FWT 1.0 with Modbus bridge linked. Ventilation sheet: the running level highlighted in colour, also while the unit chooses it. The "dry air" notice at the top removed; humidity stays in the health check. Window open detected when a room cools fast (about 1 K in 10 minutes): window icon at the room, binary sensor per room; automation "Window open: no heating" locks the room's heating panel meanwhile, shown as a chip at the top while on ("all closed" / "bathroom open"). Ventilation sheet: fan power per level (supply · extract, the unit's setting). Health check: "Filters by fan speed" - how much faster the fans turn at the most used level than in their best week. Calmer start page: CO₂ and humidity as one tile "Air quality"; COP next to the icing in the heat pump tile; operation and health check as one chip; at the rooms the lock only while locked and the radiator only when the panel is released; "Ice %" right of the evaporator; on a phone the compressor speed in the heat pump tile instead of a tile of its own. Fixed: on a phone the energy page reached past the screen (the months table now scrolls inside its card). Fixed: on an iPhone the energy page jumped back up at its end (it rewrote everything on every update).

**New in 1.2.8:** contains 1.2.8b1 (new logo, icing on the start page) and: defrosts per day over the outdoor temperature in the heat pump sheet, with the last week's average, energy and cost. Notices: dry air (below the unit's humidity limit, also when the unit lowers the fans because of it), heat recovery of the last week clearly below the unit's best week. Energy tab: "Months" with outdoor temperature, heat, COP, power, cost, defrosts and heat recovery per month. Control desk shows the icing. Blueprint "Heat pump looks unusual" (many defrosts, icing without defrost, many compressor starts). English README as its own file. Health check: the status chip ("All fine" / "2 points to check") opens a list with traffic lights for fault, filters, superheat, defrosting, icing, heat recovery, fans, compressor starts, humidity, legionella and clock; also in the control desk. Sensor "Since last legionella protection (unit)" from the hot-water module's own counter. Fixed: T300 compressor and heater hours (were far too high: the counter steps in 2 hours).

**New in 1.2.8b1 (beta):** Icing on the start page while the heat pump heats: a bar in the heat pump tile and the evaporator in the diagram filling up with ice, "Ice 62 %" next to it (opens its history); "defrosting" while it thaws. New logo (heat exchanger with warm and cold air), also as the icon in HACS and Home Assistant; README head with logo and badges.

**New in 1.2.7:** contains everything from 1.2.7b1 to 1.2.7b4: customise the start page (show, hide and move sections and rooms, favourite values); room sheet with the day, heating panel energy and temperature correction; T300 sheet with its own drawing, immersion heater switch; notices bar; values from Proxon's Modbus list (real suction gas T11, condenser, evaporator, superheat, heat demand, icing and defrost settings, preheater with T8); operating hours and running time per fan level; bypass minimum fresh air and hysteresis; overdue filter: days until the unit switches itself off; "All histories" on one time axis; larger diagram on large screens; no cooling elements on heating-only units.

**New in 1.2.7b4 (beta):** Less empty space around the unit diagram: unit and hot water side by side only from a page width where both fit (open or collapsed HA sidebar taken into account), below that one under the other with a larger diagram. Wide screens: diagram cropped to the unit (larger), the four air values large in its corners. Hot water next to the unit more compact: T300 tiles without their own heading (first tile "T300"), today's running time only in the T300 sheet. New values from Proxon's Modbus list: suction gas (T11), condenser (T10), evaporator (T5, T6), evaporation temperature, superheat, heat demand, allowed compressor output; defrost pressure difference, threshold, icing in % and the unit's defrost and supply air settings; heat pump sheet with a defrost section, suction gas gauge now T11. Preheater: on/off and T8 after it (ventilation sheet, sensors). Operating hours in the heat pump sheet (heating, cooling, defrosting with its share, preheater), running time per fan level in the ventilation sheet. Filter overdue: days until the unit switches itself off (about 21 days after its reminder, users' experience), in the notices, chip, sheet and Repairs (error in the last week). Heating-only units: no cooling hours, no solar cooling. "All histories": air, refrigerant circuit, drives and power on one time axis with a shared pointer. To test: bypass minimum fresh air and hysteresis, temperature correction per room.

**New in 1.2.7b3 (beta):** Sheet "Hot water heat pump (T300)": an own drawing of the T300 after the manual's layout diagram with its values in place; today's running time and starts; a note when the evaporator is below 0 °C. Hot water card: "T300" (opens the sheet) and "Immersion heater" (switch, like boost ventilation) at the top; the heater shows "allowed" / "heating", allowing it says so with undo; tiles under "T300 heat pump" (operation with today's running time, compressor, fan, evaporator), one line on a phone; the T300's fan in the tank picture, turning while it runs, with its speed. Control desk: heater key, T300 key, compressor and fan. Notices at the top, only when needed: fault with its text (hot water module), filter due, clock off, evaporator below 0 °C for long, heater heating, compressor starting often; a tap opens the right place. Settings "Connection": path, response time, last reading, unit clock and its deviation. Hot gas, suction gas and power no longer as tiles (heat pump sheet, selectable as favourites); compressor speed and load in the diagram. Buttons that open a sheet have an arrow. Small values in °C, large numbers and − / + values in °. Phone: rooms first, then hot water, then ventilation (until moved). Large screens: page up to 1,400 px, larger diagram, unit and hot water cards end on one line. Energy without a price: one line with "Set up" instead of an empty cost card. "Outside" in the status row only while the diagram is hidden. Fixed: closing a sheet no longer makes the page jump. Fixed: long sheets can be pulled down on a phone.

**New in 1.2.7b2 (beta):** "Customise" on the start page: show or hide status row, unit, hot water, rooms, single rooms (also left out of the rooms chart) and "all heating elements"; move sections with ↑ ↓; saved per Home Assistant user; "Reset" shows everything again. Works in all four looks. Favourite values: pin values (temperatures, CO₂, shower minutes, electricity today …) as tiles at the top; a tap opens the history. Rooms ordered with ← → (also in the control desk and the rooms chart). "Customise" in the energy tab: show or hide its sections.

**New in 1.2.7b1 (beta):** Room sheet shows the room's day: temperature, target (dashed) and heating panel times; 7 days back. Day keys in the history turn accent-coloured on hover. Larger chart labels on a phone, COP curve included. "History" next to the rooms: all room temperatures over the day in one chart. Sensors "Heating panel today" (minutes, per room) and "Heating panel energy today" (kWh, with an entered power); number "Heating panel power" per room, also in the room sheet.

**New in 1.2.6:** contains everything from 1.2.6b1 to 1.2.6b10: demo mode without a unit; look chosen on the page, fourth look "Control desk"; heat pump sheet with its own button (gauges, today's cycles, defrosts, heat, COP, COP curve against the datasheet, heat price); defrost sensors (defrosting, count, time with average, energy); heat values (air volume per level, heat of exchanger and heat pump, COP, heat today, heat price and a price to compare); a tap on a value opens its day curve; values under the diagram as tiles, air volume at the supply air, accent colour on hover wherever a tap does something; "full about" also after a shower; "Last write error" says "No error"; diagnostics record switching changes with temperatures and humidity.

**New in 1.2.6b10 (beta):** COP curve in the heat pump sheet: the COP of the whole unit per day over the outdoor temperature, with the FWT 2 datasheet's curves (320 m³/h, by compressor speed). Sensor "Heat price today" (ct per kWh of the heat pump's heat, with an electricity price) and number "Heat price to compare" (e.g. gas); both in the heat pump sheet.

**New in 1.2.6b9 (beta):** "Defrost time today" has the average minutes per defrost as attributes `average_minutes` / `average_minutes_yesterday`; the heat pump sheet shows it (e.g. "avg. 8.5 min"). Heat values: sensors "Air volume", "Heat from heat pump" / "Heat from heat exchanger" (W), "Heat exchanger share" (%), "COP heat pump", "COP whole unit", today's heat (kWh) and "COP heat pump today". Numbers "Air volume level 1-4" (m³/h, from the commissioning report; estimated until entered). Air volume shown under the supply air in the diagram, heat values in the heat pump sheet. Humidity in the diagnostics recording. A "Heat pump" button next to "Ventilation" opens the heat pump sheet; the heat pump tile has an arrow and shows the COP. On a phone the air volume shows in the supply air tile.

**New in 1.2.6b8 (beta):** Defrosts marked in the heat pump sheet's day chart (blue, with a dot below). Sensor "Defrost energy today" (compressor energy while defrosting; yesterday as attribute). Heat pump sheet: defrost energy and share of running time.

**New in 1.2.6b7 (beta):** Binary sensor "Defrosting" (compressor status 4, hot gas through the solenoid valve). Sensors "Defrosts today" and "Defrost time today" (minutes; yesterday as attribute). Heat pump tile shows "defrosting", the heat pump sheet today's defrosts. Demo defrosts below 5 °C outside.

**New in 1.2.6b6 (beta):** "Ventilation" and "Boost" turn accent-coloured on hover again. Hot-water values turn accent-coloured on hover instead of underlined. Room temperatures, the − / + keys and the page tabs too.

**New in 1.2.6b5 (beta):** Values under the diagram as tiles of one size (label above value, up to four a row), on a phone also the four air temperatures. "Ventilation" and "Boost" as larger tiles with an icon, full width on a phone. "Last write error" shows "No error", "Not taken over", "Fault" or "No connection" instead of "Unknown"; the time as attribute `time`.

**New in 1.2.6b4 (beta):** A tap on a value opens its own day curve (min, max, average, value at a time, 7 days back; on/off values as bars). Chips under the diagram tappable. Compressor chip shows its load (e.g. "4,870 rpm (73 %)"). A "Ventilation" button on the unit card (and the control desk) opens level, mode and week program.

**New in 1.2.6b3 (beta):** Diagnostics record every change of compressor, valves, status words and hour counters. "Full at" also shortly before full. Old pages choosing "Mist" get the control desk. Shorter README.

**New in 1.2.6b2 (beta):** "full about" also after a shower (the middle still falls while the heat pump loads): estimated from how fast this unit's tank loads, learned from its earlier heatings and kept across restarts. A heat pump sheet (tap the compressor, a coil or the heat pump chip): its values as gauges with their usual range, and today's cycles from the history. The fourth look is now the "Control desk" instead of "Mist" (which was only a colour scheme): its own home view without cards - one desk of fields divided by fine rules: the air on the left with readouts and the level keys, the unit in the middle, the hot water on the right as a level gauge with its target, the rooms below like the channels of a mixing desk; monospaced figures, states as small lamps; light and dark; on a phone the fields are pages to swipe. A page set to "Mist" shows the control desk.

**New in 1.2.6b1 (beta):** a demo mode - in the setup dialog "Demo" sets up a simulated unit to try every function without one (values that move like a real installation's and react to changes, entities called …proxon_demo…, a note on the page); "Reconfigure" connects the real unit later and then removes everything of the demo (entities, devices, history, statistics, its settings), keeping only the look of the page. A fourth look "Mist": a quiet wash from cool blue-grey to warm greige, plain white cards with large radii, light large headings, states as pastel pills. The page's look (Liquid Glass, Soft, Mist, Tile wall and the tile wall's options) is chosen on the page itself under Settings → Look, shown at once (no longer in the integration's options). Also: in the unit's diagram a ring shows, under the mouse, which parts open their details (fans, coils, compressor, each filter, bypass flap, heat exchanger and the four air temperatures).

**New in 1.2.5:** contains everything from 1.2.5b1 to 1.2.5b7 (details in the CHANGELOG below): a clearer, larger unit diagram - the four air temperatures right at the air paths, the details as chips below, a tap on a value opens its history, described in words for screen readers, also in the tile wall; hot water: "full about 14:30" while it heats (sensor "Hot water full at" with its reasons as attributes) and a tap on the card's values opens their history; a sensor "Filters last changed"; the filter days left shown right in any unit; "Current operation" says "Off" when the unit is off; heat recovery over time in the energy tab; a blueprint "Report a fault"; on iPhones the settings no longer jump back up; README: a note on the HESP project as another way.

**New in 1.2.5b7 (beta):** the filter chip and the ventilation sheet show the right days left again ("5 days" instead of 109): Home Assistant shows the filter sensor in days, and the panel divided that by 24 once more. The unit's diagram is larger: the picture is cut close around the unit and the ventilation card takes two thirds of the width (was three fifths).

**New in 1.2.5b6 (beta):** a clearer unit diagram: the four air temperatures stand directly at the ends of the air paths, the details (heat pump, compressor, hot gas, suction gas, power, bypass, filters) sit as chips below the diagram; the callout boxes and port boxes are gone. A tap on a temperature, fan, coil, the compressor or the heat exchanger still opens its history. New README pictures.

**New in 1.2.5b5 (beta):** "full about …": a short pause of the relay (up to 10 minutes) no longer throws away what was seen;
the sensor "Hot water full at" says in its attributes why it is empty (`reason`: not_heating, too_short, not_rising,
reached, …) and what it has seen (`minutes`, `samples`, `rise_per_min`).

**New in 1.2.5b4 (beta):** "full about …" on the hot-water card now appears while the heat pump loads: the estimate takes
the slow rise of the middle temperature (about 0.03 K a minute on a real unit) over an hour; before, it waited for a
faster rise and stayed empty.

**New in 1.2.5b3 (beta):** a sensor "Filters last changed" (seen when the unit's filter hours start again after a change at
its panel; estimated until then) and a line about it in the ventilation sheet; a sensor "Hot water full at" and "full
about 14:30" on the hot-water card while the heat pump or the immersion heater heats; a tap on the hot-water
card's values (tank, middle and bottom temperature, litres, minutes, charge) opens their history.

**New in 1.2.5b2 (beta):** "Current operation" says "Off" when the unit is switched off (was "unavailable"); a tap on a
callout, port, filter or the heat exchanger in the diagram opens Home Assistant's details of that value with its history;
the diagram is described in words for screen readers; the tile wall look shows the unit's diagram too; the energy tab
shows the heat recovery over the period (daily means, average, range); a blueprint "Report a fault"; on phones the
diagram no longer runs beyond the card; new README pictures.

**New in 1.2.5b1 (beta):** on iPhones the settings no longer jump back up when you scroll to their end: live updates only
write what changed (before, every update rewrote all texts, and iOS reset the scroll position while bouncing at the end).

**New in 1.2.4:** contains everything from 1.2.4b1 to 1.2.4b3 (details in the CHANGELOG below): the unit's diagram redrawn
as the unit is built and in more detail - tinted boxes for the four airs at the connections, the housing with G4/F7
filters, fans, a counterflow heat exchanger, condenser, evaporator, compressor and bypass flap, callouts for fan speeds,
bypass, condenser, compressor and evaporator, the supply air after the exchanger as a measuring point; a compact view on
phones.

**New in 1.2.4b3 (beta):** diagram: the heat exchanger's recovery text is no longer covered by the compressor; in narrow
windows and on phones the air paths end at the picture's edge instead of running out of the card.

**New in 1.2.4b2 (beta):** the unit's diagram redrawn in more detail: tinted boxes for the four airs at the connections
(with "warmer/cooler than extract"), the housing with filters, fans, a counterflow heat exchanger, condenser, evaporator,
compressor and bypass flap, and callouts for the fans' speeds, the bypass, condenser, compressor (speed, hot gas,
power) and evaporator (suction gas, pressure); the supply air after the exchanger (T12) as a measuring point. On phones
the unit alone, the values below it.

**New in 1.2.4b1 (beta):** the unit's diagram drawn as it is built: both filters where the air enters (extract air G4,
fresh air F7) with their fans behind them, always shown with their class; the bypass shown when open (faded heat
exchanger, dashed outline, chip "Bypass open"); the heat pump's condenser and evaporator labelled (swapped while cooling).

**New in 1.2.3:** the main unit's filter reminder (0:48 bit 1) no longer counts as a fault and no longer blocks writing - it marks the filter as due (issue #8); the diagram on "Home" marks both filters (amber: change soon, red: due); a new diagnostic sensor
"Last successful reading" (stays at the last good reading while the unit doesn't answer); issue forms for bug and
compatibility reports and a SECURITY.md on GitHub; the page says when the unit has stopped answering ("No connection since …"); a blueprint "Unit not answering" notifies after a chosen time and again when it is back.

**New in 1.2.2:** a tank mixed just below the shower temperature (e.g. 41.7 °C for a shower at 42 °C) no longer shows
"0 l / 0 min": water up to 2 K below the shower counts as it is (a slightly cooler shower); the card says "warm enough to
shower" (in the 2 K below that it fades out instead of jumping). Shower temperature and flow are now also set on the page (Settings → Hot water) and as number entities, not
only under Configure. A tap on the hot-water card's running chip shows today's running time and starts; the immersion
heater's chip is red; the ready-made dashboard shows the running relays and the shower settings too.

**New in 1.2.1:** the hot-water card no longer contradicts itself ("250 l warm water" next to "0 min showering"): the
tank is estimated in layers (the top warmer than the middle, at most the target), so the shower supply doesn't drop to 0
as soon as the middle is half a degree below the shower; the litres shown are those warmer than the shower (attribute
`hot_liters` of the shower supply).

**New in 1.2.0:** contains everything from 1.2.0b1 to 1.2.0b7 (below): cooling on the page (the unit's cooling release by
hand and an automation "Cooling with solar surplus"), the panels' key lock shown in the room tiles, an automation "No
electric heating" like the unit's global heating release, sensors for the hot-water heat pump running and the immersion
heater heating, the automations tidied up in two groups each with its own switch, and a larger raw scan in the
diagnostics. New since 1.2.0b7: the current operation reads "Ventilation mode" / "Heating mode" / "Cooling mode" and the
4-way valve plain "Heating" / "Cooling" (swapped, so each name fits what it shows).

**New in 1.2.0b7 (beta):** two new sensors show whether the hot-water heat pump is running and whether the immersion
heater is heating right now; the hot-water card of the page says so too.

**New in 1.2.0b6 (beta):** every automation has its own switch and status line (solar / cheap power and legionella with
solar / planned are separate rows now); cooling with solar surplus can't be switched on without a surplus sensor, like hot
water with solar surplus; larger group headings.

**New in 1.2.0b5 (beta):** the settings, tidied up: the automations in two groups (hot water / heating & cooling), each with a
status line; the shower supply moved to "Hot water"; the cooling section lists the cooling automations with their status and
opens them; the list says which automations are on.

**New in 1.2.0b4 (beta):** the key lock is shown, not switched (the unit refuses setting it: NO_ACCESS) - a small lock
in each room tile, lit while locked; a new automation "No electric heating" works like the unit's global heating release;
the 4-way valve reads "Heating mode" / "Cooling mode".

**New in 1.2.0b3 (beta):** a key-lock switch for every room panel (in the room's device and on the room's sheet of the page),
found by comparing the raw values with the lock off and on.

**New in 1.2.0b2 (beta):** the diagnostics read a much larger range of set points and now also the data points, raw (for
the second try at finding the panels' key lock).

**New in 1.2.0b1 (beta):** cooling on the page "Proxon": a section "Cooling" with the unit's cooling release (it cools in ECO
comfort and summer) and a chip on "Home" while it is released; a new automation "Cooling with solar surplus" releases the
cooling while there is enough surplus and it is warmer inside than wished (at least 20 minutes, a release set by hand is
left alone). The diagnostics now hold every raw set point of the unit, to find the panel's key lock by comparing two
downloads.

**New in 1.1.1:** home page: the hot-water card has no empty strip below its target next to the taller ventilation
card (Glass, Soft), the unit's picture sits in the middle of a taller card, and "40 min" no longer pushes the + out of a
narrow card.

**New in 1.1.0:** contains everything from 1.1.0b1 to 1.1.0b3 (below): a third look "Tile wall", hot water as a shower
supply, the "Energy" tab compared with the period before and as a table, CSV download, "Reconfigure", new rooms without a
restart, icons for every entity (Gold), and the escaping fix from 1.0.1. New since 1.1.0b3: the shower supply counts with
your own shower (temperature and flow under Configure); a "Hot water low" sensor with its own limit, for automations; the
comparison also shows the difference in money; the tile wall can show the rooms in a grid, with small, medium or large
tiles and an amber, blue, green or rose accent (under Configure).

**New in 1.1.0b3 (beta):** hot water can be set as a shower supply (35–55 minutes, switch under Settings → Automations; the
integration picks the lowest water target that holds them); the "Energy" tab compares with the period before (a mark per
column, the difference over finished days, also in the CSV) and shows the period as a table (total, average, lowest and
highest day); tile wall: the unit's four tiles fill their card; room targets without ",0"; the unit's picture larger on
phones; the clock notice names only the control panel.

**New in 1.1.0b2 (beta):** security (also released alone as 1.0.1): entity names and options are escaped before they go into the page's markup (HACS
review); tile wall: a second tap closes an open room, its name opens the details.

**New in 1.1.0b1 (beta):** a third look "Tile wall" (a status headline, rooms as a row of tiles in their temperature's colour, a tap opens a room with − and +, a narrow display face shipped with the integration); a CSV download in the "Energy" tab; "Reconfigure" to change password, connection and address
without removing the integration; rooms connected later get their entities without a restart; better contrast, the four air
temperatures large on phones, calmer room edges and a distinct dark "Soft" look; icons from `icons.json`; bridge add-on 0.9.4.

**New in 1.0.0:** the first stable release. It contains everything from 1.0.0b1 to 1.0.0b5 (below), unchanged since
1.0.0b5. Coming from 0.24.0: a tab "Energy" and a second look "Soft" on the page "Proxon", − and + instead of sliders, side
rooms 14–26 °C, an estimate of the hot-water consumption, a fault that no longer jumps back to OK, one unit per Home
Assistant. Removed: the dashboard pictures, the action "Install glass theme" (the theme is `themes/proxon_control.yaml` in the
repository), four unchecked sensors and the heater's operating hours; "Create dashboard" is for admins only and the
ready-made dashboard is deprecated (it goes in 2.0). The helper program is built from source by GitHub Actions and only
pinned, checksum-verified Debian files are downloaded.

**New in 1.0.0b5 (beta, HACS review):** the helper program is built from `helper/` by GitHub Actions with a build attestation;
only the pinned Debian packages are downloaded (from deb.debian.org or snapshot.debian.org) and a wrong SHA-256 stops with
an error; "Create dashboard" is for admins only; the action "Install glass theme" is removed – the old dashboard's theme is
`themes/proxon_control.yaml` in the repository, to add by hand.

**New in 1.0.0b4 (beta):** the unit's picture on "Home" shows the air paths as they are on the unit: house side left (extract
air at the top, supply air at the bottom), outside right (fresh air at the top, exhaust air at the bottom).

**New in 1.0.0b3 (beta):** side rooms can be set to 14–26 °C like in the Proxon app (was 14–24 °C); the sensor
"Operating hours immersion heater" is removed (read like the hot-water compressor's hours, which were implausible on real
units; the value stays in the diagnostics).

**New in 1.0.0b2 (beta):** a side room can be set to 14 °C again: the unit takes a room offset only from −3 to +3 °C, so
for a target further away the room's base value (14–24 °C) moves, as in the Proxon app; the estimated hot-water counters
start with what already ran on the day they were installed (running time today × rated power).

**New in 1.0.0b1 (beta):** the first beta of 1.0, a two-week test before 1.0.0 (only fixes until then). In HACS: the
integration's ⋮ → *Redownload* → choose 1.0.0b1; back the same way to 0.24.0. New: a tab "Energy" on the page "Proxon"
(stacked columns per day or month, earlier periods from the statistics, costs so far and expected, power now, running
times); hot-water consumption estimated from running time and the T300 datasheet; a second look "Soft" for the page,
chosen under *Configure*; every number on the page set with − and + (no sliders), the ventilation level with four
buttons. Changed: side rooms can be set to 14–24 °C like in the Proxon app; a fault stays on until the unit has reported
none for 15 minutes (it reports a standing fault only every few minutes); "All values" scrolls on a phone; one unit per
Home Assistant. Removed: the four dashboard pictures and their light/dark option (the old dashboard keeps working without
them – run *Create dashboard* once more), four unchecked sensors; the ready-made dashboard is deprecated (it goes in 2.0).
Entities tidied with clearer names; saved settings get a migration step; quality scale Bronze and Silver.

**New in 0.24.0:** on the page "Proxon", the hot-water target and the room targets are set with − and + (a swipe while
scrolling no longer changes them); switched-on functions show as small chips in the status row of "Home" (a tap opens
their settings); a refused action (e.g. solar surplus without a sensor) shows in the page's own hint.

**New in 0.23.1:** on the page "Proxon", a long summary in the settings list (e.g. the weekly schedule) no longer widens
its row over the section beside it; it is cut with "…".

**New in 0.23.0:** the settings tab of the page "Proxon" is a list of sections with a short status each and the chosen
section beside it (on a phone: the list, and the section opened over it); the automatic functions are grouped in one
section; on a phone the tabs sit in a bar at the bottom; the humidity and CO₂ limits show the value measured now.

**New in 0.22.2:** switches on the page "Proxon" flip at once and wait for the unit (a second tap no longer switches
holiday mode back); holiday mode is switched on there only with departure and return; after an update the browser always
loads the new page; the version shows at the bottom of the settings tab.

**New in 0.22.1:** on the page "Proxon", the settings sections no longer overlap on wide screens (the weekly schedule
pushed into the column next to it); a day's phases now show below its name.

**New in 0.22.0:** a page "Proxon" of its own in the sidebar, in the liquid-glass look: the unit as a section with the air
flowing, the hot-water tank, every room (drag to set the target), cards for the functions that are running, and a tab with
all settings; legionella protection can be planned on a weekday at a time; solar / cheap-power hot water and legionella
protection with solar can only be switched on with their sensor; the ready-made dashboard is now called "Proxon Control".

**New in 0.21.0:** a holiday plan (departure and return: holiday mode switches itself on and off again a few hours
before you are back); one switch for the heating elements of all rooms; both on the start page of the dashboard.

**New in 0.20.1:** the button "set the unit's clock" is gone again: the unit refuses writing its clock over the network
(`NP_E_NO_ACCESS`); please set it at the control panel or in the Proxon app.

**New in 0.20.0:** a button to set the unit's clock from Home Assistant (removed in 0.20.1); a notice under *Repairs* when the hot water has
gone a week without 60 °C and no legionella protection is on; a time of your choice for the legionella heating when a week
brought no sun (13:00 by default); a "House" tab with the floor plan and the drawn house; rooms in
the basement as a third floor; a fixed electricity price now replaces the price sensor completely; fixes from the diagnostics
of three real units.

**New in 0.19.0:** the dashboard in the "Proxon Bento" look (rounded tiles, light and dark following the device); the
start page with the key figures in one row and every room as a tile (temperature, target -/+, heating element); the theme
comes with "create dashboard".

**New in 0.18.0:** the weekly ventilation schedule can be switched on and off as a whole; the year forecast follows the
season (the compressor weighted by the typical heating of each month); the unit as large as the house on the start page.

**New in 0.17.1:** a fixed electricity price (ct/kWh) as an option for the cost with a fixed tariff; the power right now on the
start page and at the top of the power tab.

**New in 0.17.0:** the ready-made dashboard in five tabs by task (home, hot water, optimisation, power, settings), with the
rooms' targets right on the start page, created by the action itself as the dashboard "Proxon" in the sidebar; electricity cost
per day, week, month and year; a forecast of this month's and year's consumption and cost.

**New in 0.16.0:** energy consumption per day, week, month and year (total, compressor, ventilation and electronics), and
the energy of ventilation and electronics as a counter of its own.

**New in 0.15.2:** the diagnostics download no longer contains the unit's IP address or the house photo; values of an FWT 3.0
(firmware 12) checked.

**New in 0.15.1:** a *read-only* option (show every value, never change anything on the unit; contributed by NicerDicerPro).

**New in 0.15.0:** *shower supply* (for how many minutes of showering the hot water lasts, also on the T300 picture);
*legionella protection with solar power* (the weekly heating to 60 °C on a day with solar surplus, after a week at the latest;
replaces the unit's own legionella function while on); *electricity cost* (with a price sensor in the options); a new dashboard tab
*Energy* (consumption and cost today / this week / month / year, per day and month, power, runtimes and compressor starts per day).

**New in 0.14.1:** the heat recovery sensor keeps its last measurement across a restart of Home Assistant (it can only measure
while the heat pump pauses, so in winter it stayed empty after an update).

**New in 0.14.0:** the "glass" dashboard: on tablets and computers a control panel with a schematic floor plan from above (rooms,
floors and furniture by the room names; temperature, target and a flame per room; tap a room for its thermostat), the T300 and the
functions; the theme "Proxon Glas" (frosted glass on a dark gradient) is installed by the action *Install glass theme*.

**New in 0.13.0:** a new dashboard: the house drawn isometric (ground and upper floor, ducts from the unit, every room coloured by
actual vs target with a flame while its heating element heats), the T300 drawn cut open (water coloured by its two sensors, immersion heater,
charge), a phone start page with your own house photo and the key values on it, room cards with 24-hour curves, a hot-water tab, and
an indoor average sensor. Choose the upper-floor rooms and the photo under *Configure*.

**New in 0.12.0:** heat demand per room as in the Proxon app (thermostat shows heating when the element is released and the room
too cold), "heating elements heating" with active channels, compressor power in %, device type (no cooling switch on heating-only units).

**New in 0.11.0:** automatic summer/winter switching (by the 2-day outdoor average), runtime statistics (lifetime hour counters,
starts and runtime today, short-cycling notice), night setback settings, hot-water module faults by name.

**New in 0.10.0:** power draw (total, compressor, ventilation) and energy counters (kWh) for the Energy dashboard; weekly schedule phases
across midnight are understood.

**New in 0.9.0:** stove mode, legionella protection, boost duration, filter lifetime as set at the unit, hot-water charge, heat recovery,
current operation, PV input, bypass and more diagnostics; every room as its own device (assignable to an area), the weekly schedule as time/level
settings with "copy Monday" buttons, a write guard while the unit reports a fault, a clock deviation notice, and new blueprints (stove, outdoor air,
nobody home).

**Upgrading to 2.0:** the action `proxon_control.create_dashboard` and the option "House photo" are removed; automations or scripts that call the action need changing. A dashboard made by an earlier version is no longer updated - delete it under Settings → Dashboards.

**Upgrading to 0.3.2:** room thermostats now use the modes `auto` (unit regulates the room) and `heat` (electric heating element released) instead of `off`/`heat`; up to 20 rooms are supported.

**Upgrading from 0.1.x:** rooms are now thermostats (`climate` entities). The old room numbers and switches are removed on start; update automations and dashboards that used them.

## Änderungen im Detail (deutsch)

### Neu in Version 2.5.1

- Heimnetz: Schlägt eine Abfrage fehl, wird sie nach 4 Sekunden noch einmal versucht; die Werte bleiben solange stehen und sind nicht mehr bis zur nächsten Abfrage weg (#18)
- Einstellungen, Verbindung: Auch Verbindungsversuche ohne Antwort zählen als wiederholte Anfragen, und Abfragen ganz ohne Antwort werden genannt; bisher sah die Verbindung dort besser aus, als sie ist
- Urlaub: zwei Schalter statt einem; „Urlaubsmodus“ startet sofort und braucht kein Datum, „Urlaubsmodus geplant“ startet zur Abreise und endet vor der Rückkehr von selbst
- Datum und Aufwärmzeit lassen sich auf der Seite nur ändern, wenn die Planung an ist; bestehende Pläne bleiben an
- Geplanter Urlaub: Antwortet die Anlage zur Abreise nicht, wird Fehlendes nachgeholt, mit Hinweis nach 15 Minuten; bisher gab es nur einen Versuch
- „Urlaubsmodus“ auf der Seite einschalten zeigt an, dass er ab sofort läuft, mit „Rückgängig“
- Verbindungsart automatisch: nach einer verlorenen Antwort schon nach 1 Minute zurück ins Heimnetz statt nach 10; länger nur, wenn es mehrmals nicht klappt
- Diagnose-Datei: Liste der echten Ausfälle mit Uhrzeit und Grund; Fehlertexte enthalten die IP-Adresse der Anlage nicht mehr

### Neu in Version 2.5.0

Enthält alles aus 2.4.2b0 bis 2.5.0b0:

- Karten „Lüftungsanlage“ und „Warmwasser“: „Weniger zeigen“ macht sie kurz, „Mehr zeigen“ öffnet sie wieder
- Was ein Fenster öffnet, ist ein Link mit Symbol und Pfeil; nur was etwas schaltet, ist eine Taste, immer mit Schalter
- Einfache Ansicht (nur Räume, Warmwasser und Lüfterstufe): auch in den Einstellungen unter Darstellung; beim ersten Besuch wählt jeder Benutzer zwischen ihr und der ganzen Seite
- Schnellerer Neustart: etwa 2 statt 6 Sekunden (gemessen mit einer simulierten Anlage)
- Heimnetz: Einstellungen, Verbindung zeigt, wie viele Anfragen wiederholt werden mussten, mit Tipps, wenn es zu viele sind; abschaltbar
- „Bericht kopieren“ in Einstellungen, Verbindung: ein kurzer Text für GitHub oder das Forum, ohne Device-ID, Anmeldung und Raumnamen
- Automatiken: Antwortet die Anlage beim Zurückstellen eines Werts nicht, versuchen sie es spätestens nach 5 Minuten erneut; bisher konnte der erhöhte Wert stehen bleiben
  - Betrifft Warmwasser-Soll, Heizstab, Lüfterstufe, Freigaben für Kühlung und Heizpanels, Schnellaktionen, Party, Schimmel- und Fensterwächter
  - Der Legionellenschutz der Anlage wird zuverlässig wieder eingeschaltet
  - Urlaubsmodus und Einstellungs-Sicherung merken sich die üblichen Werte, nicht die von einer Automatik vorübergehend erhöhten
- Schalten: Eine schon laufende Abfrage holt den alten Wert nicht mehr zurück
- Wert ändern und schnell wieder zurück (Raum, Warmwasser, Lüfterstufe): Die zweite Änderung ging verloren
- Heizstab: „Rückgängig“ wirkt auch direkt nach dem Einschalten
- Warmwasser-Karte: Die Seite blieb stehen, wenn die T300 keinen Ladezustand meldet
- Energie und Rückblick: Der laufende Monat und das laufende Jahr blieben stehen, wenn die Seite tagelang offen war; Monate richten sich jetzt nach der Zeitzone von Home Assistant
- Wochenprogramm: Schlug das Lesen beim Start fehl, fehlten seine Entitäten
- T300-Verdampfer: Hinweis erst unter der eigenen Abtaugrenze der T300, nicht mehr bei jeder Temperatur unter 0 °C
- Gesundheitscheck, Überhitzung: Hinweis erst, wenn sie 30 Minuten lang mehr als 3 K vom Soll abweicht, nicht beim Abtauen
- Berichte und Meilensteine kommen nicht mehr doppelt
- Handy: Die Tasten im Jahres- und Monatsrückblick, die Leiste unten, das + der Raumkachel und die Liste aller Werte passen auch auf schmale Bildschirme
- Englische Seite: Drehzahlen in rpm

### Neu in Version 2.5.0b0 (Beta)
Enthält alles aus 2.4.2b0 bis 2.4.2b3, dazu eine Durchsicht des ganzen Codes und aller Ansichten:
- Automatiken: Antwortet die Anlage beim Zurückstellen eines Werts nicht, versuchen sie es alle 5 Minuten erneut; bisher konnte der erhöhte Wert stehen bleiben
  - Betrifft Warmwasser-Soll, Heizstab, Lüfterstufe, Freigaben für Kühlung und Heizpanels, Schnellaktionen, Party, Schimmel- und Fensterwächter
  - Der Legionellenschutz der Anlage wird zuverlässig wieder eingeschaltet
  - Urlaubsmodus und Einstellungs-Sicherung merken sich die üblichen Werte, nicht die von einer Automatik vorübergehend erhöhten
- Schalten: Eine schon laufende Abfrage holt den alten Wert nicht mehr zurück
- Wert ändern und schnell wieder zurück (Raum, Warmwasser, Lüfterstufe): Die zweite Änderung ging verloren
- Heizstab: „Rückgängig“ wirkt auch direkt nach dem Einschalten
- Warmwasser-Karte: Die Seite blieb stehen, wenn die T300 keinen Ladezustand meldet
- Energie und Rückblick: Der laufende Monat und das laufende Jahr blieben stehen, wenn die Seite tagelang offen war; Monate richten sich jetzt nach der Zeitzone von Home Assistant
- Kopierter Bericht: Die letzte Störung fehlte 15 Minuten nach ihrem Ende; jetzt mit Dauer und in Ortszeit, auch für die T300
- Schalter für das Wiederholen verlorener Anfragen: Der Hinweis sagt jetzt, dass mit dem Proxon-Server als Ersatz nach einer verlorenen Antwort alles 10 Minuten lang über ihn läuft
- Handy: Die Tasten im Jahres- und Monatsrückblick, die Leiste unten im Leitstand und die Liste aller Werte passen auf schmale Bildschirme
- Englische Seite: Drehzahlen in rpm

### Neu in Version 2.4.2b3 (Beta)
- Einstellungen, Verbindung: „Bericht kopieren“ kopiert einen kurzen Text für GitHub oder das Forum
  - Versionen, Verbindung, wiederholte Anfragen, Betriebsart, Störungen, Hinweise und Auffälliges aus dem Gesundheitscheck
  - Ohne Geräte-ID, Zugangsdaten und Raumnamen; der Text wird auch angezeigt
- Heimnetz: Einstellungen, Verbindung hat einen Schalter für das Wiederholen verlorener Anfragen (ab Werk an)
  - Aus: Geht eine Antwort verloren, fällt diese Abfrage aus oder läuft über den Proxon-Server; gezählt wird solange nichts

### Neu in Version 2.4.2b2 (Beta)
- Schnellerer Neustart: etwa 2 statt 6 Sekunden (gemessen mit einer simulierten Anlage)
  - Heimnetz: Die Anlage wird zuerst unter ihrer letzten Adresse angesprochen, gesucht wird nur, wenn sie dort nicht antwortet
  - Wochenprogramm: wird gleich nach dem Start gelesen; seine Entitäten haben ihre Werte ein paar Sekunden später
- Wochenprogramm: Klappte das Lesen beim Start nicht, fehlten seine Entitäten, bis die Integration neu geladen wurde
- Heimnetz: Einstellungen, Verbindung zeigt, wie viele Anfragen der letzten 24 Stunden wiederholt werden mussten, bewertet mit gut, erhöht oder zu viele
  - Ab 5 % mit Tipps, was man prüfen kann; dazu ein Sensor „Wiederholte Anfragen“ und die Zahlen in der Diagnose
- Erster Besuch eines neuen Benutzers: Auswahl zwischen „Nur das Wichtigste“ (Einfache Ansicht) und „Alles zeigen“ (mit Rundgang)
- Berichte und Meilensteine kamen doppelt, wenn als zusätzliches Ziel `persistent_notification` eingestellt war; es wird nicht mehr angeboten und übersprungen, wo es eingestellt ist
- Verdampfer des T300: Der Hinweis kam schon unter 0 °C, das ist im Winter normal; jetzt nur noch, wenn er 30 Minuten unter der Abtau-Grenze des T300 bleibt

### Neu in Version 2.4.2b1 (Beta)
- Karten „Lüftungsanlage“ und „Warmwasser“: „Weniger zeigen“ macht sie kurz, „Mehr zeigen“ klappt sie wieder auf
  - Es bleiben die wichtigsten Werte und der Schalter; weg sind das Anlagenbild, der Speicher und die Werte der T300
  - Gilt nur für deinen Benutzer; nebeneinander auf breiten Bildschirmen klappen beide zusammen; nicht im Leitstand
- Räume: „Verlauf“ ist ein Link mit Symbol und Pfeil, wie „Lüftung“ und „T300“
- Schmale Handys: Das + einer Raumkachel verdeckt nicht mehr den Sollwert oder die Uhrzeit; die Leiste unten passt auf den Bildschirm

### Neu in Version 2.4.2b0 (Beta)

- Karten „Lüftungsanlage“ und „Warmwasser“: Was ein Fenster öffnet (Lüftung, Wärmepumpe, T300), ist ein Link mit Symbol und Pfeil; nur was schaltet, ist eine Taste, immer mit Schalter, auch am Handy
- Leitstand: ebenso Pfeile an „T300“ und „Verlauf“, Schalter an „Intensivlüftung“ und „Heizstab“
- Einfache Ansicht (nur Räume, Warmwasser und Lüftungsstufe): lässt sich jetzt auch in den Einstellungen unter Darstellung einschalten (Schalter ganz oben), von jedem Benutzer
- Handy: Mehrere offene Fenster machten die Startseite breiter als den Bildschirm

### Neu in Version 2.4.1

Enthält alles aus 2.4.1b0 bis 2.4.1b3:

- Räume kompakt: eine Zeile je Raum statt Kacheln
  - Proxon-Seite: Einstellungen, Darstellung, Raumkacheln
  - Dashboard-Karten „Proxon Raum“ und „Proxon Räume“: Karte bearbeiten, Größe
- Raum-Karten: Knopf für das Wärmeelement des Raums (grau ist aus, farbig ist ein, orange heizt); „Proxon Raum“ zeigt auch die Luftfeuchte, mit einem Sensor deiner Wahl
- Karte „Proxon“: Betriebsart anzeigen und umstellen; die Karte ist so hoch wie ihr Inhalt; der Editor bietet nur noch an, was deine Anlage hat
- Eigener CO₂-Sensor für Anlagen ohne CO₂-Fühler: Einstellungen, Geräte & Dienste, Proxon Control, *Konfigurieren*; nur Anzeige, die Anlage lüftet nicht danach
- Heimnetz: Ein einzelnes verlorenes Paket lässt nicht mehr die ganze Abfrage scheitern, die Anfrage geht noch einmal raus (#18)
- Schalten: Eine ältere Abfrage holt nicht mehr kurz den alten Wert zurück; Partymodus und Schnellaktionen beenden und starten die Intensivlüftung zuverlässig
- Aktivität: Eine Änderung aus Home Assistant erscheint nicht mehr als Änderung am Gerät
- Zusammen mit der Integration „HA Proxon FWT 2.0 Modbus“: Unsere Raum-Karte heißt jetzt `custom:proxon-control-room-card`, damit laufen beide nebeneinander
  - Bestehende Dashboards laufen weiter; nur mit beiden Integrationen den Typ im YAML der Karte ändern

### Neu in Version 2.4.1b3 (Beta)

- Schalten: Eine Abfrage, die schon vorher begonnen hatte, konnte bis zur nächsten wieder den alten Wert zeigen
  - Partymodus und Schnellaktionen konnten die Intensivlüftung dadurch anlassen oder nicht neu starten

### Neu in Version 2.4.1b2 (Beta)

- Heimnetz: Ein einzelnes verlorenes Paket lässt nicht mehr die ganze Abfrage scheitern; die Anfrage geht noch einmal raus, wenn nötig wird die Verbindung neu aufgebaut (#18)
  - Bisher waren dann alle Werte bis zur nächsten Abfrage nicht verfügbar
- Eigener CO₂-Sensor für Anlagen ohne CO₂-Fühler: Einstellungen, Geräte & Dienste, Proxon Control, *Konfigurieren*, „CO₂-Sensor (nur Anzeige)“
  - Der Wert steht auf der Proxon-Seite und der Karte „Proxon“; die Anlage lüftet nicht danach
- Editor der Karte „Proxon“: bietet nur noch an, was deine Anlage hat; bisher ließ sich CO₂ ohne Fühler anwählen, und nichts passierte
- Aktivität: Eine Änderung aus Home Assistant konnte als Änderung am Gerät erscheinen, wenn die Werte im selben Moment gelesen wurden

### Neu in Version 2.4.1b1 (Beta)

- Dashboard-Karte „Proxon“: so hoch wie ihr Inhalt; bisher nahm sie immer fünf Zeilen ein (kompakt: zwei), darunter blieb eine Lücke oder die nächste Karte verdeckte den unteren Teil
- Dashboard-Karte „Proxon“: Betriebsart anzeigen und umstellen (Karte bearbeiten, „Betriebsart zeigen“); in Kompakt steht sie als Zeile, ein Tipp öffnet sie
- Dashboard-Karte „Proxon“, dunkel: Die gewählte Lüfterstufe ist in Leitstand und Kachelwand besser lesbar

### Neu in Version 2.4.1b0 (Beta)

- Räume auf der Proxon-Seite: „Normal“ oder „Kompakt“, eine Zeile je Raum (Einstellungen, Darstellung, Raumkacheln), in allen drei Designs
- Dashboard-Karten „Proxon Raum“ und „Proxon Räume“: Größe „Kompakt“, eine Zeile je Raum (Karte bearbeiten, Größe)
- Knopf für das Wärmeelement des Raums auf beiden Karten: grau ist aus, farbig ist ein, orange heizt; im Editor ausblendbar
- „Proxon Raum“: Luftfeuchte neben der Temperatur, mit einem Sensor deiner Wahl
- Raum-Karte und die Integration „HA Proxon FWT 2.0 Modbus“ in einem Home Assistant: Beide hatten eine Karte namens `proxon-room-card`, nur die zuerst geladene ging
  - Unsere heißt jetzt `custom:proxon-control-room-card`
  - Bestehende Dashboards laufen weiter; nur mit beiden Integrationen den Typ im YAML der Karte ändern

### Neu in Version 2.4.0

Enthält alles aus 2.4.0b0 (siehe unten), dazu:

- Automatiken pausieren: ein Knopf in den Einstellungen unter Automatiken hält alle Automatiken für 2 Stunden, bis morgen oder bis zum Beenden an
  - Was eine Automatik gerade angehoben hat, geht zuerst zurück; danach läuft alles von selbst weiter
  - Oben auf der Seite steht, bis wann, mit „Jetzt fortsetzen“
  - Weiter laufen: Schnellaktion, Party- und Urlaubsmodus, „Elektrisches Heizen sperren“, Taupunkt-Schutz beim Kühlen
  - Der Legionellenschutz ruht mit; nach mehr als einem Tag kommt der Hinweis auf eine Woche ohne heißes Wasser, obwohl er eingeschaltet ist
  - Schalter „Automatiken pausiert“ und Aktion `proxon_control.pause_automations` für Automationen
- Mehrere Anlagen: Der Tab „Energie“ vergleicht Strom, Raumwärme, COP und Kosten aller Anlagen für Woche, Monat und Jahr, mit Summe
- „Aktivität“ in Home Assistant zeigt in ganzen Sätzen, was passiert ist: Schnellaktion, Partymodus und Urlaubsmodus gestartet oder beendet, Warmwasser geladen (Temperaturen, Dauer, Heizstab), Filter gewechselt, Störung, Einstellungen am Gerät oder in der App geändert
  - Schimmel-Wächter lüftet mehr: mit den Räumen, höchstens einmal am Tag
  - Bei mehreren Anlagen unter dem Namen der Anlage
  - Zeiten, die sich mit jeder Abfrage ändern (letzte Abfrage, Uhr der Anlage, „Warm um“, Warmwasser voll um), füllen die Liste nicht mehr
- Mehrere Anlagen: Antippen des Namens oben auf der Seite zeigt alle Anlagen, ob dort etwas zu prüfen ist, und öffnet ihre Seite
- Verbindungsprüfung: zeigt, wie lange die Anlage selbst zum Antworten braucht; bisher waren die Suche (immer 3 Sekunden) und das Lesen aller Werte mitgezählt

### Neu in Version 2.4.0b0 (Beta)

- Markierungen in den Verläufen: Im Tagesverlauf eines Raums, in „Alle Verläufe“ und bei allen anderen Werten steht, was an dem Tag war: verstellte Werte (Home Assistant oder Gerät/App), Warmwasserladungen, Störungen, Filterwechsel
- Jeder Verlauf zeigt nur, was seinen Wert betrifft; Markierungen dicht beieinander werden eine mit Anzahl
- Liste „Was an dem Tag war“ unter dem Diagramm; auf eine Markierung zeigen oder tippen, dann ist ihr Eintrag hervorgehoben
- Die Werte unter dem Mauszeiger passen in den Verläufen von Relief jetzt genau zur Stelle
- **Zwei Anlagen in einem Home Assistant** (Einliegerwohnung, Doppelhaus): unter Geräte & Dienste, Proxon Control einfach eine weitere hinzufügen und ihr einen Namen geben
  - Jede Anlage hat eine eigene Seite in der Seitenleiste, mit eigenem Aussehen und eigener Anordnung
  - Umbenennen: bei der Anlage unter Konfigurieren, „Name der Anlage“, oder über ⋮, Umbenennen
  - Dashboard-Karten: im Editor die Anlage wählen (nur bei mehreren sichtbar)
  - Sprachbefehle: ohne Namen ist die erste Anlage gemeint, sonst „… in der Einliegerwohnung“
  - Meldungen und Berichte nennen die Anlage
  - Eigene Automationen mit Proxon-Aktionen: bei zwei Anlagen die gemeinte auswählen
  - Mit einer Anlage bleibt alles wie bisher
- Mehrere Proxon-Anlagen im selben Netz (Einliegerwohnung, Doppelhaus): Die Suche probiert alle und nimmt die, die deine Zugangsdaten annimmt; bisher nahm sie die erste (Issue 17)
- Verbindungsprüfung: zeigt, wenn mehrere Anlagen antworten; ein funktionierendes Zertifikat geht durch eine fremde Anlage nicht mehr verloren
- Eine offene Proxon-Seite wird nicht mehr leer, wenn die Integration neu lädt, z. B. nach einer Änderung unter Konfigurieren
- Verlaufsfenster: zeigt den aktuellen Wert wieder; nach einem Besuch im Rückblick landete er im Haus-Check
- Statuszeile und Gesundheitscheck: Warnungen wie Schimmelgefahr, ein Wärmeelement ohne Wirkung oder ein klemmender Bypass zählen mit, daneben steht nicht mehr „Alles in Ordnung“
- Demo: Kosten des Heizstabs nur für den Strom, den er gebraucht hat
- Einheitliche Wörter: Wärmeelement (statt Heizpanel), Wochenprogramm der Lüftung (statt Zeitprogramm und Wochenplan), Kondensator (statt Verflüssiger), Druckgas (statt Heißgas); Entitäts-IDs bleiben gleich
- Englische Seite: Spaltentitel im Energiefluss nicht mehr in Großbuchstaben, Uhrzeiten mit AM/PM passen in die Raumkachel
- Andere Sprache in Home Assistant gewählt: Die Seite lädt einmal neu und ist dann vollständig übersetzt
- Diagramme in den Fenstern: größere Beschriftung (mindestens 12 px in üblicher Fensterbreite)
- Leitstand hell: mehr Kontrast bei Warnungen und Hinweisen
- Handy: größere Tippflächen bei Umschaltern, Legenden, kleinen Knöpfen und Datumsfeldern
- „Alle Wärmeelemente“: Vorleseprogramme lesen einen Knopf statt eines namenlosen Schalters
- Wand-Tablet mit 1024 x 600: alles auf einem Bildschirm

### Neu in Version 2.3.3

**Schnellaktionen überall**
- Jede Schnellaktion ist jetzt auch ein Schalter in Home Assistant (z. B. „Proxon Kochen“): An startet, Aus beendet; für Wandtaster, NFC-Tags, Handy-Widgets, Dashboards und Automationen
- Der Schalter bleibt derselbe, wenn die Aktion umbenannt oder verschoben wird
- Wand-Tablet: Knöpfe für die Schnellaktionen, mit Restzeit
- Assist: „Starte Kochen“, „Beende Kochen“, „Verlängere Kochen“
- „+15 min“ verlängert die laufende Aktion; auch als Aktion `proxon_control.extend_quick_action`
- Neue Dashboard-Karte „Proxon Schnellaktionen“ (`custom:proxon-quick-card`): alle oder ausgewählte Aktionen als Knöpfe, mit Restzeit und „+15 min“
- Handy-Nachricht 3 Minuten vor dem Ende einer Schnellaktion, mit „+15 min“ und „Jetzt beenden“; je Aktion wählbar, ab Werk aus, braucht die Home-Assistant-App
- Legionellen-Prüfung abschaltbar: Einstellungen, Automatiken, „Legionellen-Prüfung“; dann keine Meldung und keine Warnung im Gesundheitscheck, das Aufheizen bleibt unverändert
- Einstellungsseite der Schnellaktionen aufgeräumt: Zeilen bündig, „Löschen“ unten an jeder Aktion, kürzere Texte
- Die Diagnose enthält keine Namen der Handys mehr, die für Nachrichten gewählt sind
- Eine Schnellaktion, die gelöscht wird, während sie läuft, endet jetzt; bisher lief sie bis zum Ablauf weiter
- Partymodus: Die Intensivlüftung konnte noch einmal angehen, wenn die Party genau während der Prüfung endete

### Neu in Version 2.3.2

- „Alle Wärmeelemente“: Der Schalter steht klar auf Aus, solange nur ein Teil der Räume an ist; wie viele es sind, steht daneben
- Schnellaktionen lüften jetzt auch im ECO Komfortbetrieb: Dort regelt die Anlage die Stufe selbst, deshalb nutzt Stufe 4 (z. B. „Kochen“) die Intensivlüftung, solange die Aktion läuft; von Hand ausgeschaltet bleibt sie aus
- Schnellaktionen mit Stufe 1 bis 3 sagen im ECO Komfortbetrieb und während der Intensivlüftung, warum sie nicht starten, statt ohne Wirkung als „läuft“ zu erscheinen
- Schnellaktionen: Lässt sich ein Wert nicht schreiben, bleibt die Aktion nicht mehr auf „läuft“ stehen; bereits Gesetztes geht zurück
- Schimmel-Wächter lüftet jetzt auch im ECO Komfortbetrieb: stündlich bis zu 15 Minuten Intensivlüftung, von 7 bis 22 Uhr, bis der Raum trockener ist; von Hand ausgeschaltet pausiert er bis zum nächsten Morgen
- Urlaubsmodus: Im ECO Komfortbetrieb sagt die Seite, dass die Anlage die Lüftung weiter selbst regelt
- „Warum gerade?“ bei der Lüftung im ECO Komfortbetrieb: die Stufe, die die Anlage gewählt hat, dazu CO₂ und Feuchte mit deinen Grenzen
- Partymodus: Eine von Hand ausgeschaltete Intensivlüftung bleibt aus, die Räume bleiben wärmer
- Haus-Check: zählt nur noch die Wärme der Wärmepumpe; in den ersten zwei Wochen war es die ganze Wärme der Zuluft, die Werte waren viel zu hoch
- Haus-Check: verständlicher (Heizwärme am Tag bei 0 °C draußen), die Menge fürs Jahr erst ab 30 Heiztagen
- Haus-Check: geschätzte KfW-Stufe auf einer Skala (mit Wohnfläche); zwischen zwei Stufen nennt er beide
- Haus-Check: zählt auch die Heizpanels mit (Leistung im Raum eintragen)
- „Alle Wärmeelemente“: gleich hoch wie „Verlauf“ daneben, auf einer Linie

### Neu in Version 2.3.1

- Leitstand am Handy: Die Leiste unten ist nicht mehr durchsichtig
- Wand-Tablet nachts: dunkles Design auch bei hellem Thema; ein Tipp hebt nur die Abdunklung auf
- „1 Punkt prüfen“ steht jetzt auch in der Kachelwand und auf dem Wand-Tablet statt „Alles läuft.“; ein Tipp auf die Überschrift der Kachelwand öffnet den Gesundheitscheck
- Kachelwand: Große Energiewerte berühren die Zeile darunter nicht mehr
- Verlaufskurven: „jetzt“ verdeckt den Höchstwert nicht mehr
- Echte Minuszeichen; Drehzahl, ppm, Watt und Prozent bei den Lieblingswerten ohne Nachkommastellen
- Relief: Tagespfeile und Lüfterstufe sehen aus wie die übrigen Tasten
- Leitstand auf dem Wand-Tablet: eckige Knöpfe und eigene Schrift
- Größere Tippflächen am Handy (Schließen, Schalter, Betriebsart, Tagespfeile)
- Kleine orange und blaue Texte im hellen Leitstand und in der hellen Kachelwand besser lesbar
- „Alle Wärmeelemente“: Schalter in der Mitte, solange nur ein Teil der Räume an ist
- Jahres- und Monatsrückblick: Zahlen mit Bezeichnung
- Raum-Fenster: Temperatur und Sollwert rollen wie auf den Kacheln

### Neu in Version 2.3.0

Enthält alles aus 2.3.0b0:

- Neues Design „Relief“: ersetzt Liquid Glass und Soft und ist der Standard, der Wechsel geht automatisch. Leitstand und Kachelwand bleiben
- Farbe für Relief wählbar unter „Darstellung“: Grün, Blau, Kupfer oder Himbeere
- Heizende Räume und der ladende Speicher glühen, in allen Designs
- „Intensivlüftung“ schimmert blau, solange sie läuft
- Temperaturen und Sollwerte rollen auf den neuen Wert (nicht bei „Bewegung reduzieren“)
- Kleine Texte im hellen Modus dunkler, besser lesbar
- Neue Dashboard-Karte „Proxon Raum“: ein Raum mit Temperatur, Soll, − und +
- Neue Dashboard-Karte „Proxon Räume“: alle Räume, auf Wunsch nur ein Stockwerk
- Neue Dashboard-Karte „Proxon Warmwasser“: Füllstand, Duschminuten, Soll
- Neue Dashboard-Karte „Proxon Energie“: Strom und Wärme von heute, COP, sieben Tage mit Warmwasser-Anteil
- Wand-Tablet: Speicher mit Füllstand und Duschminuten
- Behoben: Leitstand auf dem Handy ließ sich teils seitlich verschieben
- Behoben: Wand-Tablet nutzte in der Kachelwand nicht die volle Breite
- Behoben: Demo: Gesundheitscheck meldet nicht mehr zu häufige Kompressor-Starts und Abtauungen
- README: neue Bilder, dazu eines der Dashboard-Karten

### Neu in Version 2.3.0b0 (Beta)

- Neues Design „Relief“: ersetzt Liquid Glass und Soft und ist der Standard. Wer eines davon eingestellt hatte, wechselt automatisch; Leitstand und Kachelwand bleiben, wie sie sind.
- Gewölbte Karten und Knöpfe mit feiner Lichtkante.
- Aktiver Tab, Schalter sowie − und + sind helle Tasten in Mulden. Beim Tabwechsel gleitet die Taste weiter, beim Tippen drückt sie sich ein.
- Soll-Temperatur in einer Mulde zwischen den beiden Tasten.
- Heizende Räume glühen von unten orange.
- Lüftungsbild, Speicher und Diagramme sind in die Karte eingelassen.
- Neigt sich eine Kachel zur Maus, wandern Licht und Schatten mit.
- Kleine Texte und Akzentfarbe im hellen Modus dunkler, besser lesbar.
- Farbe für Relief wählbar unter „Darstellung“: Grün, Blau, Kupfer oder Himbeere. Gilt auch für die Dashboard-Karten.
- Neue Dashboard-Karte „Proxon Raum“: ein Raum mit Temperatur, Soll, − und +. Glüht beim Heizen.
- Neue Dashboard-Karte „Proxon Räume“: alle Räume auf einmal, auf Wunsch nur ein Stockwerk.
- Neue Dashboard-Karte „Proxon Warmwasser“: Füllstand, Duschminuten, Soll mit − und +. Der Speicher glüht beim Laden.
- Neue Dashboard-Karte „Proxon Energie“: Strom und Wärme von heute, COP und die letzten sieben Tage mit Warmwasser-Anteil.
- Heizende Räume und der ladende Speicher glühen auch in Leitstand und Kachelwand, auf der Seite, dem Wand-Tablet und den Karten.
- Wand-Tablet: Speicher mit Füllstand und Duschminuten, glüht beim Laden.
- Speicher glüht von unten, solange er geladen wird.
- Knopf „Intensivlüftung“ schimmert blau, solange sie läuft.
- Temperaturen und Sollwerte rollen auf den neuen Wert, auch auf den Dashboard-Karten (nicht bei „Bewegung reduzieren“).
- Behoben: Leitstand auf dem Handy ließ sich teils seitlich verschieben.
- Behoben: Wand-Tablet nutzte in der Kachelwand nicht die volle Breite.
- Neuigkeiten-Tour zeigt die neuen Teile.

### Neu in Version 2.2.0

Enthält alles aus 2.2.0b0 bis 2.2.0b3:

- „Warum gerade?“: Lüftung, Warmwasser und Wärmepumpe zeigen, welche Automatik eingreift, warum und was danach kommt
- Spar-Versuch im Rückblick: spart eine andere Lüftungsstufe, Warmwasser-Temperatur oder die Nachtabsenkung wirklich Strom?
- Warmwasser-Protokoll: jedes Aufheizen mit Dauer, Temperaturen, geschätztem Strom und Anteil des Heizstabs
- Laufverhalten der Wärmepumpe nach Außentemperatur: Stunden und Starts am Tag
- Suche in den Einstellungen
- Prüfbericht bei der Einrichtung und bei „Verbindung prüfen“, mit Text zum Kopieren für ein Issue
- Neue Sensoren: Grund für Lüftung, Warmwasser und Kühlung, letzte Warmwasser-Ladung, Laufzeit je Start, Spar-Versuch
- Räume zuerst, auch am Desktop und Tablet (eigene Reihenfolge und Leitstand bleiben)
- Warmwasser-Karte füllt breite Bildschirme
- Kacheln und Knöpfe neigen sich leicht zur Maus (nicht bei „Bewegung reduzieren“)
- Status grün, orange oder rot
- Wärmepumpen-Fenster und Rückblick kürzer, Details zum Aufklappen
- Am Handy: größere Tippflächen, Verläufe und 7-Tage-Vorschau lesbar
- Eigene Meldung, wenn die Anlage erreichbar ist, die Verbindung aber ablehnt (#17)
- Ein neues Zertifikat bleibt 7 Tage statt 24 Stunden gespeichert

### Neu in Version 2.2.0b3 (Beta)

- **Prüfbericht bei der Einrichtung**: erreicht die Anmeldung die Anlage nicht, zeigt der Dialog Suche, Zertifikat, Portal und Verbindung einzeln
- Dazu ein Text zum Kopieren für ein Issue, ohne Passwort, Device ID und vollständige IP-Adressen; auch bei „Verbindung prüfen“
- Zeigt beim Zertifikat das Alter und ob die Anlage es schon einmal angenommen hat
- **Spar-Versuch für die Nachtabsenkung**: 16 Tage im Wechsel mit und ohne, nur im Winter- und Komfortbetrieb
- Endet, wenn jemand Nachttemperatur oder Zeiten ändert oder Schimmel droht
- **Polish der Seite**: feste Schriftstufen, nichts mehr unter 12 Pixel
- Kleine Knöpfe und Links lassen sich am Handy leichter treffen (44 Pixel hoch)
- Listen im Rückblick, Raumkacheln und Abstände in den Karten sind ausgerichtet
- Rückblick kürzer: Listen zeigen drei Einträge, die Monatstabelle lässt leere Spalten weg und passt aufs Handy
- Warmwasser nutzt am breiten Bildschirm die ganze Karte, „300 l“ im Speicher ist lesbar
- Hinweis zu den Luftmengen nur noch einmal, Minuten überall als „min“
- **Räume zuerst**, jetzt auch am Desktop und Tablet: Stockwerke nebeneinander, wenn Platz ist (eigene Reihenfolge und Leitstand bleiben)
- Warmwasser-Karte füllt breite Bildschirme: Werte, Soll und T300 neben dem Speicher
- „Alle Wärmeelemente“ und „Verlauf“ am breiten Bildschirm unter den Räumen
- Kacheln und Knöpfe neigen sich leicht zur Maus (nicht bei „Bewegung reduzieren“)
- „Alles in Ordnung“ mit grünem Haken, Hinweis orange, Störung rot
- Wärmepumpen-Fenster halb so lang: Effizienz, Abtauen, Laufzeiten und Kältekreis zum Aufklappen
- „Alle Verläufe“ und die 7-Tage-Vorschau sind am Handy lesbar
- Links und Knöpfe in den hellen Designs etwas dunkler, Gradzeichen an der richtigen Stelle

### Neu in Version 2.2.0b2 (Beta)

- **Warmwasser-Protokoll** im Rückblick: jedes Aufheizen des Speichers mit Dauer, Temperaturen, geschätztem Strom und Anteil des Heizstabs
- Hinweis dort, wenn die Wärmepumpe den Speicher langsamer erwärmt als vorher
- **Laufverhalten nach Außentemperatur** bei der Wärmepumpe: Stunden und Starts am Tag je 2 °C, unter welcher Temperatur sie durchläuft und ab wann sie nur kurz läuft
- Neue Sensoren „Letzte Warmwasser-Ladung“ und „Wärmepumpe Laufzeit je Start“
- **Spar-Versuch** im Rückblick: spart eine andere Lüftungsstufe oder Warmwasser-Temperatur wirklich Strom?
  - Wechselt mittags zwischen alter und neuer Einstellung (Lüftung 16 Tage, Warmwasser 24 Tage)
  - Ergebnis ohne Wettereinfluss, mit Unsicherheit, Euro im Monat, CO₂, Raumluft und Duschzeit
  - Gestörte Abschnitte (Urlaub, Party, Störung, Legionellenschutz) werden wiederholt
  - Endet bei Schimmelgefahr oder wenn jemand die Einstellung ändert
  - Neuer Sensor „Spar-Versuch“, Aktionen `start_savings_test`, `stop_savings_test`, `finish_savings_test` (nur Administratoren)
- Einrichtung und Verbindungsprüfung: eigene Meldung, wenn die Anlage erreichbar ist, die Verbindung aber ablehnt (#17)
- Ein neues Zertifikat, das die Anlage noch nie angenommen hat, bleibt 7 Tage statt 24 Stunden gespeichert
- Eine gerade ausgelastete Anlage führt nicht mehr zu einem neuen Zertifikat

### Neu in Version 2.2.0b1 (Beta)

- „Warum gerade?“: im Blatt von Lüftung, Warmwasser und Wärmepumpe (Kühlung) steht, welche Automatik gerade eingreift, warum und was danach passiert, mit dem Weg zur Einstellung
- Greift keine ein: eine Zeile mit Wochenprogramm oder wann und worüber zuletzt eingestellt wurde
- Neue Sensoren „Grund Lüftung“, „Grund Warmwasser“, „Grund Kühlung“
- Einstellungsliste und Treffer der Suche färben sich beim Überfahren mit der Maus

### Neu in Version 2.2.0b0 (Beta)

- Suche in den Einstellungen: Wort eintippen, ein Treffer öffnet die Einstellung und hebt sie kurz hervor
- Findet auch andere Wörter dafür, z. B. „Stromausfall“ für Daten sichern oder „Bildschirm“ für das T300-Display
- Zeigt auch den Weg zu Einstellungen im Raum und zu den Optionen der Integration (nur Admins)
- Behoben: am Handy wurde der Rand der Einstellungsliste zu groß gezeichnet

### Neu in Version 2.1.1

- Beschriftungen in normaler Schreibung statt gesperrter Großbuchstaben (Leitstand, Kachelwand, Energiefluss, Dashboard-Karte)
- Texte ohne Mittelpunkte, Gedankenstriche und Pfeile hinter Links
- Haus-Check und Meilensteine ohne Kasten in der Karte
- Kleinste Schrift in Diagrammen jetzt 11 px
- Balken und Tour bewegen sich flüssiger, im Leitstand ohne Bewegung bei „Bewegung reduzieren“
- Feld „Wohnfläche“ mit sichtbarem Fokusrahmen
- Monats- und Wochenbericht im selben Stil wie die Seite, der Hinweis führt jetzt zum Tab Rückblick
- Leitstand auf dem Handy: Leiste zum Springen zwischen Anlage, Luft, Warmwasser und Räumen, zeigt die aktuelle Seite
- Leitstand auf dem Handy: jede Seite nur so hoch wie ihr Inhalt
- Behoben: Einzahl bei einem Tag, einer Einstellung, einem Start und einem Unterschied („noch 1 Tag“)
- README mit neuen Bildern
- Raumkachel: „um 18:40“ über dem Soll, wenn der Raum gerade warm wird

### Neu in Version 2.1.0

Enthält alles aus 2.1.0b1 und 2.1.0b2:

- Schnellaktionen: eigene Knöpfe auf der Startseite (z. B. „Kochen“), stellen nach ihrer Zeit zurück
- Einstellungen der Anlage sichern und zurückholen, einmal pro Woche von selbst
- Nach einem Stromausfall: Hinweis, wenn Einstellungen anders sind; Stand von vorher zurückholen oder bestätigen
- Rückblick: Störungen, Änderungen (wer was verstellt hat, Zurückstellen, Wirkung nach einer Woche), Filterwechsel
- Energiefluss im Energie-Tab (Heute, Woche, Monat)
- Bypass-Wächter, Taupunkt-Wächter für die Kühlung, Außenfühler-Check gegen den Wetterdienst
- Raumplan auf andere Räume übertragen
- T300: Display-Standby einstellbar (an unserer Anlage noch ungetestet)
- Warmwasser voll um: ruhiger, auf 5 Minuten gerundet
- Behoben: Raum-Wochenplan zeigte für weitere Räume den Standardplan

### Neu in Version 2.1.0b2 (Beta)

- Nach einem Stromausfall: war die Anlage mindestens 5 Minuten nicht erreichbar (oder Home Assistant aus) und sind danach Einstellungen anders, erscheint ein Hinweis; der Stand von vorher liegt unter Einstellungen → Daten sichern („vor der Unterbrechung“) und lässt sich zurückholen oder mit „Passt so“ bestätigen; Sensor „Einstellungen nach Unterbrechung geändert“, Aktion `keep_settings`
- Außenfühler-Check: der Außenfühler der Anlage gegen die Temperatur des Wetterdienstes (Wetter-Entität aus den Optionen), ein Wert pro Stunde über 3 Tage, nur bei laufenden Lüftern; tagsüber 6 K wärmer als nachts → Hinweis „bekommt er Sonne?“, dauerhaft 4 K daneben → Hinweis „Fühler prüfen“; Sensor „Außenfühler weicht ab“
- Nach einer Unterbrechung wird der Lüftungs-Wochenplan gleich neu gelesen

### Neu in Version 2.1.0b1 (Beta)

- T300: Display-Standby in Minuten (Menü D03) unter Einstellungen → Warmwasser; Registeradresse aus proxon-hesp-homeassistant, an unserer Anlage noch ungetestet
- Warmwasser voll um: ruhiger – Mittel der letzten 10 Minuten, auf 5 Minuten gerundet, erst nach 2 Minuten angezeigt
- Störungen im Rückblick: jede Störung mit Datum, Dauer und was es war (die letzten 30, bleiben über Neustarts; Attribut `history` am Störungssensor)
- Bypass-Wächter: Hinweis, wenn die Bypassklappe in 3 Tagen 6 h zu bleibt, obwohl das Haus warm und die Frischluft kühler ist (Sommer/Komfort), oder 1 h bei kalter Frischluft offen steht; Sensor „Bypass klemmt“
- Energiefluss im Energie-Tab: Heute, Woche oder Monat – Strom je Teil und die Wärme der Wärmerückgewinnung, zu Wärme für Räume und Warmwasser; wo die Wärmepumpe vervielfacht, wird das Band breiter
- Umschalter (Heute/Woche/…) zeigen beim Überfahren die Akzentfarbe
- Änderungen im Rückblick: wer wann was an der Anlage verstellt hat – Home Assistant oder jemand am Raumpanel, am Bedienteil oder in der App (die letzten 100, bleiben über Neustarts); Sensor „Letzte Änderung“
- Änderung von außen mit einem Tipp zurückstellen
- Raumplan auf andere Räume übertragen
- Tour durch die Seite: Energie, Rückblick und Einstellungen nennen die neuen Teile
- Demo: eine Minute nach dem Start verstellt „jemand“ ein Raumpanel – zum Ausprobieren von Zurückstellen
- Einstellungen der Anlage sichern: Raum-Sollwerte, Lüftungs-Wochenplan, Betriebsart, Warmwasser, Nachtabsenkung, Bypass, Grenzen; einmal pro Woche von selbst, von Hand unter Einstellungen → Daten sichern; zeigt die Unterschiede zu jetzt und holt sie zurück (Admins); Aktionen `save_settings`, `restore_settings`, Sensor „Einstellungen gesichert“
- Schnellaktionen: eigene Knöpfe auf der Startseite (z. B. „Kochen“: Lüftung 4 für 30 min); setzen Lüftung, Intensivlüftung, Raum-Soll, Warmwasser oder Heizstab und stellen nach der Zeit zurück, was niemand anders verändert hat; Editor unter Einstellungen → Schnellaktionen (Admins); Aktionen `run_quick_action`, `stop_quick_action`, `set_quick_actions`, Sensor „Schnellaktion“
- Tour durch die Seite: eigener Schritt für die Schnellaktionen
- Wirkung einer Änderung: eine Woche danach steht im Änderungsprotokoll der Strom am Tag vorher/nachher (Warmwasser-Einstellungen: Warmwasser-Strom), mit der Außentemperatur beider Wochen
- Filterwechsel im Rückblick: jeder Wechsel mit Datum und Laufzeit, Schnitt und ob zuletzt früher oder später gewechselt wurde (die letzten 20, bleiben über Neustarts)
- Kühlung: Taupunkt-Wächter – kühlt die Wärmepumpe die Zuluft eine halbe Stunde bis unter 1 K an den Taupunkt der Raumluft, kommt ein Hinweis; Automatik „Kühlung: Taupunkt-Schutz“ pausiert die Kühlung dann jeweils eine Stunde; Sensor „Kühlung nahe am Taupunkt“
- Behoben: Der Schalter „Raum-Wochenplan“ zeigte den Plan eines weiteren Raums nicht in seinen Attributen (die Seite zeigte dann den Standardplan)

### Neu in Version 2.0.6

- Behoben: Die Tour zeigte im Rückblick-Tab noch den alten Energie-Text; jetzt je ein Schritt für Energie und Rückblick.

### Neu in Version 2.0.5

Enthält alles aus 2.0.5b1 und 2.0.5b2:

- Wand-Tablet-Ansicht `/proxon?kiosk`: Uhr, Zustand, Lüftung, Heizstab, Intensiv/Party, Räume; Vollbild, nachts gedimmt
- Neuer Tab „Rückblick“: Jahres- und Monatsrückblick, Spar-Rechner, Monate, Haus-Check, Meilensteine
- Energie-Tab aufgeräumt: oben Jetzt und Laufzeit, Heizstab und Wärmerückgewinnung nebeneinander
- Grenzen je Raum: niedrigstes und höchstes Soll (Admins), gilt überall
- Wärmeelement-Check: Hinweis, wenn ein Wärmeelement über 3 h heizt und der Raum nicht wärmer wird
- Schimmel-Wächter: Feuchte an der kältesten Wandstelle je Raum, Automation „mehr lüften“
- Warm um je Raum: an der Kachel „Soll · 18:40“, jeder Raum lernt sein Tempo
- Neuigkeiten als kurze Tour nach einem Update; offene Seite lädt nach einem Update von selbst neu
- README mit neuen Bildern
- Behoben: Heizpanel-Leistung eintragen schloss die Seite; Seite am Handy ein paar Pixel zu breit

### Neu in Version 2.0.5b2 (Beta)

- Schimmel-Wächter: je Raum die Feuchte an der kältesten Stelle der Außenwand (nach DIN 4108-2, aus Feuchte der Abluft und Außentemperatur)
  - 80 % oder mehr über 6 Stunden: Hinweis oben im Panel, Sensor „Schimmelgefahr“ je Raum, Sensor „Taupunkt innen“
  - Automation „Schimmel-Wächter: mehr lüften“: Lüftung solange eine Stufe höher, danach zurück
- Warm um je Raum: liegt ein Raum unter Soll und wird wärmer, steht da, wann er es erreicht
  - an der Kachel („Soll · 18:40“), im Raum-Blatt und am Wand-Tablet; Sensor „Warm um“ je Raum
  - aus dem Anstieg gerade, sonst (wenn das Wärmeelement heizt) aus dem gelernten Tempo des Raums
- Automatiken: Überschriften bekommen beim Darüberfahren die Akzentfarbe
- README: neue Bilder, Funktionsliste aktualisiert

### Neu in Version 2.0.5b1 (Beta)

- Wand-Tablet-Ansicht: die Seite mit `?kiosk` (z. B. `/proxon?kiosk`)
  - große Uhr, Datum, Zustand in zwei Zeilen
  - Lüftung − / +, Heizstab, Intensiv und Party, darunter die Räume mit Soll (antippen öffnet den Raum)
  - ohne Tabs und Einstellungen; Knopf „Vollbild“ (Bildschirm bleibt an)
  - 22–6 Uhr gedimmt, nach Berührung eine Minute hell; Link unter Einstellungen → Darstellung
- Neuer Tab „Rückblick“: Jahres- und Monatsrückblick, Spar-Rechner, Monatstabelle, Haus-Check, Meilensteine (5 sichtbar, „Alle zeigen“)
- Energie-Tab aufgeräumt
  - oben Jetzt und Laufzeit, darunter das Diagramm
  - Heizstab und Wärmerückgewinnung nebeneinander
  - Hinweise zum Einrichten gesammelt am Ende
- Behoben: am Handy war die Seite nach dem Wechsel auf einen Tab rechts davon ein paar Pixel breiter als der Bildschirm (ließ sich seitlich verschieben)
- Neuigkeiten als kurze Tour: nach einem Update zeigt die Seite einmal jede Neuerung an ihrer Stelle (Weiter oder Überspringen), je Benutzer gemerkt
- Nach einem Update lädt eine offene Seite von selbst neu (einmal, wenn nichts geöffnet ist) – kein Browser-Refresh mehr nötig
- Wärmeelement-Check: heizt ein Wärmeelement über 3 Stunden, ohne dass der Raum wärmer wird, kommt ein Hinweis
  - oben im Panel und unter Reparaturen; Sensor „Wärmeelement heizt ohne Wirkung“ je Raum
- Grenzen je Raum: niedrigstes und höchstes Soll (Admins, im Raum oder Aktion `set_room_limits`)
  - gilt für Panel, Karte, Thermostat, Raum-Wochenplan und Partymodus
  - ein Soll außerhalb, z. B. am Bediengerät oder in der Proxon-App gestellt, wird zurückgesetzt
- Behoben: Heizpanel-Leistung im Raum eintragen schloss die Seite (die Integration lud neu); der Energie-Sensor kommt jetzt ohne Neuladen

### Neu in Version 2.0.4

- Haus-Check im Energie-Tab: Wärmebedarf des Hauses je Grad Außenkälte (W/K), Heizgrenze und Heizwärme im Jahr aus den eigenen Tagen
  - aus der Wärme der Wärmepumpe (gemessen ab dieser Version), vorher aus der Wärme in die Zuluft inkl. Wärmerückgewinnung
  - mit der Wohnfläche eine grobe Einordnung (Passivhaus bis unsaniert); Sensor „Haus: Wärmeverlust“, Zahl „Wohnfläche“
- Wochenbericht: jeden Montag eine kurze Benachrichtigung zur Vorwoche
  - Wärme, Strom, COP mit Vorwoche, Kosten, Abtauen, Heizstab
  - in den Optionen abschaltbar, gleiches Handy-Ziel wie der Monatsbericht, Knopf „Wochenbericht senden“
- Energie-Dashboard per Klick: Link im Energie-Tab (für Admins, solange noch nicht eingetragen)
  - trägt den Strom der Anlage als einzelne Geräte ein: Anlage mit Kompressor und Lüftung darin, Warmwasser-Wärmepumpe und Heizstab geschätzt daneben
  - Aktion `add_to_energy_dashboard`
- Heizstab-Bilanz: Energie, Kosten, Stunden, Starts und Boost-Anteil des Heizstabs im Monat
  - Karte im Energie-Tab mit einem Balken je Tag, Hinweis wenn er an 4 der letzten 7 Tage lief
  - Zeile im Monatsbericht, Sensor „Heizstab diesen Monat“
- Daten sichern: Tageswerte, Komfort-Tage und gelernte Warmwasser-Werte als Datei
  - Einstellungen → Daten sichern: Herunterladen und Einspielen (ergänzt nur fehlende Tage), Aktionen `export_data` / `import_data`
  - jeden Montag automatisch in den Ordner `proxon_control_backups` (die letzten 4)
- Behoben (#12): Tageswerte, Kurven, Abtauen und „Wärme heute“ wurden nur beim Beenden von Home Assistant gespeichert – weg nach Neuladen der Integration, Absturz oder Stromausfall
- Jetzt alle 2 Minuten gespeichert und beim Neuladen sofort
- Warmwasser-Boost: Warmwasser-Soll solange auf den Höchstwert 55 °C, Heizstab-Soll auf 60 °C (statt beide 50 °C), danach wie bisher zurück
- Heizstab bewusst nicht auf 70 °C: heißeres Wasser verbrüht ohne Mischventil am Wasserhahn

### Neu in Version 2.0.3

- Warmwasser-Boost: solange er heizt, Warmwasser- und Heizstab-Soll auf 50 °C (erst dann nimmt die T300 den Heizstab dazu), danach zurück; Änderungen in der Zeit bleiben
- Schalter „Warmwasser-Wärmepumpe“ heißt jetzt „T300 in Betrieb“: aus stoppt das ganze Warmwasser-Modul, auch den Heizstab

### Neu in Version 2.0.2

- Behoben: Warmwasser-Boost zeigte „Heizstab an“, obwohl die Freigabe woanders zurückgenommen war (Proxon-App, Anlage)
- Jetzt gibt er den Heizstab wieder frei, solange das Wasser unter der Grenze ist (höchstens alle 10 Minuten)

### Neu in Version 2.0.1

- Spar-Rechner: bis 14 Heiztage da sind, mit Fortschritt („7 von 14 Heiztagen“) und Hinweis statt unsichtbar

### Neu in Version 2.0.0

- Enthält alles aus 1.3.0b1 bis 1.3.0b3 und 2.0.0b1
- Breaking Change: fertiges Dashboard und Aktion „Dashboard erstellen“ entfernt (siehe „Update auf 2.0“ im README)
- Jahres- und Monatsrückblick mit PDF, Monatsbericht, Spar-Rechner, Meilensteine, Wochen-Ausblick, Komfort-Bilanz
- Assist-Fragen, Dashboard-Karte „Proxon“, Raum-Wochenplan, Partymodus, einfache Ansicht, geführte Tour, „Neu in 2.0“-Blatt, „Verbindung prüfen“
- Klarere Startseite, Blätter nach Apples Bewegungsregeln, „Warmwasser voll um“ nach dem Abschalt-Fühler

### Neu in Version 2.0.0b1 (Beta)

- Breaking Change: Fertiges Dashboard und Aktion „Dashboard erstellen“ entfernt (seit 1.0 abgekündigt) – die Seite „Proxon“ ersetzt es; ein angelegtes Dashboard bleibt stehen und kann gelöscht werden (Hinweis unter Reparaturen); Option Hausfoto entfällt
- Einfache Ansicht je Benutzer: nur Status, Lüftungsstufe, Räume und Warmwasser, ohne Technik und Einstellungen; einschalten unter „Anpassen“, zurück mit „Alle Bereiche anzeigen“
- Raum-Wochenplan: je Raum Komfort- und Absenktemperatur mit bis zu zwei Zeiten Mo–Fr und Sa–So; gesetzt nur beim Wechsel, Handänderungen bleiben; pausiert im Urlaubs- und Partymodus; unter Automatiken und als Aktion `proxon_control.set_room_plan`
- Spar-Rechner im Energie-Tab, in der Zeile mit Jahres- und Monatsrückblick: alle Räume −3 bis +2 °C – was das im Jahr an Wärme, Strom und Euro ändert, gerechnet aus den eigenen Heiztagen
- Partymodus: Intensivlüftung und alle Räume 1 °C wärmer für 3 Stunden, danach von selbst zurück (Änderungen in der Zeit bleiben); Schalter „Partymodus“, Automatik-Chip, per Assist („Starte den Partymodus“)
- Geführte Tour durch die Seite: Status, Anlage, Warmwasser, Räume, Energie, Einstellungen, Anpassen – in der Demo beim ersten Öffnen, sonst unter Einstellungen ganz unten und im „Neu in 2.0“-Blatt
- Meilensteine im Energie-Tab: Wärme, CO₂ gespart, Tage mit Proxon Control, kalte Tage gemeistert, bester COP-Tag, Wohlfühlmonat, Tage ohne Störung – mit Datum, der nächste mit Fortschritt; neue als Benachrichtigung (auch aufs Handy); Sensor „Meilensteine“
- Jahres- und Monatsrückblick als PDF: alle Karten auf einmal, eine Seite je Karte, zum Teilen oder Herunterladen
- Komfort-Bilanz: neue Karte „Wohlfühlen“ im Jahres- und Monatsrückblick – je Raum Mittel und Anteil nah am Soll, Fenster-offen-Stunden; Sensor „Komfort gestern“
- Assist (Sprache und Chat): Fragen zu Duschzeit, COP gestern, Zustand, Filterwechsel, Strom heute und nächste Woche; Lüftungsstufe per Satz – deutsch und englisch, ohne YAML
- Wochen-Ausblick im Energie-Tab: Strom, Wärme, COP, Kosten und Abtauen der nächsten 7 Tage aus der Wettervorhersage und den eigenen Tagen; Sensor „Strom nächste 7 Tage“, Wetter-Entität in den Optionen wählbar
- Monatsrückblick neben dem Jahresrückblick: dieselben Karten für einen Monat (Tage als Balken, Monats-COP, Vormonat, kältester Tag, Abtauen, Wärmerückgewinnung)
- Monatsbericht am 1.: Benachrichtigung mit Wärme, Strom, COP, Kosten und Gas-Vergleich des Vormonats; abschaltbar, optional aufs Handy; Knopf „Monatsbericht senden“
- Rückblicke ohne Strom-Statistik (oder mit einer, die erst später beginnt): Strom aus Wärme und COP gerechnet
- Rückblick-Blatt: Karten passen sich der Fensterhöhe an, Pfeile und Speichern (jetzt als Symbol in derselben Zeile) bleiben ohne Scrollen erreichbar
- Dashboard-Karte „Proxon“ für eigene Dashboards: Betrieb, wählbare Werte, Lüfterstufe 1–4, Warmwasser; normal oder kompakt, mit Editor, ohne extra Ressource
  - im Look der Seite: Liquid Glass, Soft, Leitstand oder Kachelwand, hell und dunkel
- „Neu in Version 2.0“: einmal je Benutzer nach dem Update ein kurzes Blatt mit den Neuerungen
- „Verbindung prüfen“ unter Neu konfigurieren: Suche im Heimnetz, Zertifikat, Portal, Heimnetz und Proxon-Server einzeln, mit Tipps – auch wenn die Integration nicht startet
- Hinweis unter Reparaturen, wenn die Anlage eine Stunde nicht antwortet (mit dem Weg zur Verbindungsprüfung)
- Jahresrückblick: CO₂ gegenüber Gas auf der Wärme-Karte (Faktoren des Umweltbundesamts)
- Warmwasser-Blatt: bei welchem Fühler die Wärmepumpe abschaltet (gelernt)
- Jahresrückblick im Energie-Tab: „Dein Jahr 2026“ als Karten zum Wischen
  - Wärme und Jahres-COP, Strom und Kosten (mit Vergleichspreis: was Gas gekostet hätte), kältester Tag, Abtauen, Wärmerückgewinnung mit bester Woche
  - jede Karte als Bild speichern oder teilen
- Demo mit einem ganzen Jahr an Tageswerten
- Behoben: COP-Kennlinie, Monate und Abtauen je Tag blieben leer, bis der Kompressor an dem Tag eine Weile gelaufen war („COP Wärmepumpe heute“ war nicht verfügbar und mit ihm die Tage)
- Keine Verbindung: die Fehlermeldung nennt den Grund fürs Heimnetz und für den Proxon-Server (vorher nur „Firewall prüfen“ vom Server)

### Neu in Version 1.3.0b3 (Beta)

- Behoben: „Warmwasser voll um“ rechnete nur mit der Mitte des Speichers
- Bei Anlagen, deren Wärmepumpe abschaltet, wenn unten das Soll erreicht ist, kam die Zeit viel zu spät (z. B. 2 Stunden bei 49,9 von 50 °C unten)
- Jetzt zählt der Fühler, bei dem die Anlage zuletzt abgeschaltet hat; bis das gesehen ist, der wärmere von Mitte und unten

### Neu in Version 1.3.0b2 (Beta)

- Blätter (Lüftung, Wärmepumpe …) nach Apples Bewegungsregeln: Öffnen ohne Nachfedern (kein Spalt am unteren Rand), Nachfedern nur nach einem Wisch; erst ab 8 px Bewegung wird gezogen; eine Pause vor dem Loslassen zählt nicht als Wisch; ein Blatt, das man beim Schließen wieder greift, bleibt voll bedienbar; bei „Bewegung reduzieren“ kurzes Ein- und Ausblenden

### Neu in Version 1.3.0b1 (Beta)

- Übersichtlicher: auf dem Handy die Knöpfe von Lüftung und Warmwasser als eine kompakte Reihe; Räume mit leichter Farbe statt Rahmen (heizt / zu kalt); Überschriften in normaler Schreibung statt Großbuchstaben; „Alle Wärmeelemente“ als Schalter neben den Räumen statt eigener Karte; Status-Punkte grau, solange alles gut ist; flachere Schatten der kleinen Kacheln im Soft-Look

### Neu in Version 1.2.9

Die volle Version mit allem aus 1.2.9b1 und 1.2.9b2 (Details im CHANGELOG):

* **Fenster offen erkennen:** fällt die Temperatur eines Raums schnell, Fenster-Symbol am Raum und Binärsensor je Raum; Automatik „Fenster offen: Heizen sperren“ sperrt das Wärmeelement, solange das Fenster offen ist (als Chip oben).
* **Lüftung:** laufende Stufe farbig hervorgehoben; Lüfterleistung je Stufe (Einstellung der Anlage).
* **Gesundheitscheck:** „Filter laut Lüfterdrehzahl“.
* **Startseite ruhiger:** Kachel „Luftqualität“ (CO₂ und Feuchte); COP neben der Vereisung; Betrieb und Gesundheitscheck als ein Chip; Raum-Symbole nur, wenn sie etwas bedeuten; auf dem Handy Kompressor in der Wärmepumpen-Kachel.
* **Hinweis „Luft trocken“** entfernt; die Luftfeuchte steht im Gesundheitscheck.
* **iPhone:** Startseite und Energie springen am Seitenende nicht mehr nach oben; Energie passt in die Bildschirmbreite.
* **README:** getestete Anlagen; Verweis auf Proxon FWT (Modbus) für die FWT 1.0 mit Modbus Bridge.

### Neu in Version 1.2.9b2 (Beta)

- Behoben: Startseite sprang auf dem iPhone am Seitenende nach oben (Raum-Kacheln, Symbole und Schalter wurden bei jedem Update neu geschrieben)

### Neu in Version 1.2.9b1 (Beta)

- README: welche Anlagen (Proxon-App, getestet mit FWT 2 und T300); Proxon FWT (Modbus) für die FWT 1.0 mit Modbus Bridge verlinkt
- Lüftungsblatt: die laufende Stufe farbig hervorgehoben, auch wenn die Anlage sie selbst wählt
- Hinweis „Luft trocken“ oben entfernt; die Luftfeuchte steht im Gesundheitscheck
- Behoben: Energie-Seite ragte auf dem Handy rechts über den Bildschirm (Monatstabelle scrollt jetzt in ihrer Karte)
- Behoben: Energie-Seite sprang auf dem iPhone am Seitenende nach oben (sie schrieb bei jedem Update alles neu)
- Fenster offen erkennen: fällt die Temperatur eines Raums schnell (ca. 1 K in 10 Minuten), Fenster-Symbol am Raum; Binärsensor je Raum
- Automatik „Fenster offen: Heizen sperren“: sperrt das Wärmeelement des Raums, solange das Fenster offen ist, und gibt es danach wieder frei; eingeschaltet als Chip oben („alle zu“ / „Bad offen“)
- Lüftungsblatt: Lüfterleistung je Stufe (Zuluft · Abluft, Einstellung der Anlage) unter den Stufen
- Gesundheitscheck: „Filter laut Lüfterdrehzahl“ – wie viel schneller die Lüfter auf der meistgenutzten Stufe drehen als in ihrer besten Woche
- Startseite ruhiger: CO₂ und Feuchte als eine Kachel „Luftqualität“; COP neben der Vereisung in der Wärmepumpen-Kachel; Betrieb und Gesundheitscheck als ein Chip („Heizbetrieb · alles in Ordnung“); an den Räumen Schloss nur bei Tastensperre und Heizkörper nur, wenn das Wärmeelement freigegeben ist; „Eis %“ rechts am Verdampfer; auf dem Handy die Kompressor-Drehzahl in der Wärmepumpen-Kachel statt einer eigenen Kachel

### Neu in Version 1.2.8

Die volle Version mit allem aus 1.2.8b1 (neues Logo, Vereisung auf der Startseite) und dazu:

- Wärmepumpen-Blatt: Abtauen je Tag über der Außentemperatur, dazu Ø der letzten 7 Tage mit Energie und Kosten
- Hinweis „Luft trocken“: unter der Feuchte-Grenze der Anlage; auch wenn die Anlage deshalb die Lüfterstufe senkt
- Hinweis „Wärmerückgewinnung gesunken“: letzte Woche deutlich unter der besten Woche der Anlage
- Energie: „Monate“ mit Außentemperatur, Wärme, COP, Strom, Kosten, Abtauen und Wärmerückgewinnung je Monat
- Steuerpult: Vereisung
- Blueprint „Wärmepumpe auffällig“: oft Abtauen, Vereisung ohne Abtauen, viele Kompressor-Starts
- Englische README als eigene Datei
- Gesundheitscheck: Status-Chip („Alles in Ordnung“ / „2 Punkte prüfen“) öffnet eine Liste mit Ampeln für Störung, Filter, Überhitzung, Abtauen, Vereisung, Wärmerückgewinnung, Lüfter, Kompressor-Starts, Luftfeuchte, Legionellenschutz und Uhr; auch im Steuerpult
- Sensor „Seit letztem Legionellenschutz (Anlage)“ aus dem eigenen Zähler des Warmwasser-Moduls
- Behoben: Betriebsstunden von T300-Kompressor und Heizstab viel zu hoch (Zähler zählt in 2-Stunden-Schritten)

### Neu in Version 1.2.8b1 (Beta)

- Neues Logo (Wärmetauscher mit warmer und kalter Luft), auch als Icon in HACS und Home Assistant; README-Kopf mit Logo und Badges
- Vereisung auf der Startseite, solange die Wärmepumpe heizt: Leiste in der Kachel „Wärmepumpe“, Verdampfer im Schaubild füllt sich mit Eis, daneben „Eis 62 %“ (öffnet den Verlauf); beim Abtauen „taut ab“

### Neu in Version 1.2.7

Die volle Version mit allem aus 1.2.7b1 bis 1.2.7b4 (Abschnitte darunter):

* **Startseite anpassen:** Bereiche und einzelne Räume ein- und ausblenden, verschieben, Lieblingswerte als Kacheln; pro HA-Benutzer gespeichert.
* **Raum-Blatt:** Tagesverlauf mit Soll und Heizzeiten des Wärmeelements; Leistung und Energie des Wärmeelements; Temperaturkorrektur pro Raum.
* **T300-Blatt:** eigene Zeichnung mit den Werten an ihrer Stelle; Heizstab als Schalter auf der Warmwasser-Karte; T300-Lüfter im Speicherbild.
* **Hinweisleiste:** Störung, Filter, Uhr, Verdampfer unter 0 °C, Heizstab, häufige Kompressor-Starts.
* **Werte aus der Proxon-Modbus-Liste:** echtes Sauggas (T11), Kondensator, Verdampfer, Überhitzung, Wärmebedarf; Vereisung in % und Abtau-Einstellungen; Vorwärmung mit T8.
* **Betriebsstunden:** Heizen, Kühlen, Abtauen, Vorwärmung; Laufzeit je Lüfterstufe.
* **Einstellungen:** Bypass-Mindest-Frischluft und -Hysterese.
* **Filter überfällig:** Tage bis zur Abschaltung der Anlage (Erfahrungswert 21 Tage), auch unter Reparaturen.
* **Verlauf:** „Alle Verläufe“ auf einer Zeitachse; alle Raumtemperaturen in einem Diagramm.
* **Großer Bildschirm:** Seite bis 1.400 px, Schaubild größer, Luftwerte groß in den Ecken.
* **Geräte nur mit Heizen:** keine Kühl-Elemente.

### Neu in Version 1.2.7b4 (Beta)

- Weniger Leerraum um das Lüftungsschema: Gerät und Warmwasser nebeneinander erst ab genug Seitenbreite (berücksichtigt die offene oder eingeklappte HA-Seitenleiste), darunter untereinander mit größerem Schema
- Vorwärmung: an/aus und T8 danach (Lüftungsblatt, Sensoren)
- Betriebsstunden im Wärmepumpen-Blatt: Heizen, Kühlen, Abtauen (mit Anteil), Vorwärmung; Laufzeit je Lüfterstufe im Lüftungsblatt
- Filter überfällig: Tage bis zur Abschaltung der Anlage (ca. 21 Tage nach der Meldung, Erfahrungswert), in Hinweis, Chip, Blatt und Reparaturen (letzte Woche als Fehler)
- Geräte nur mit Heizen: keine Kühlstunden, kein PV-Kühlen
- „Alle Verläufe“: Luft, Kältekreis, Antriebe und Leistung auf einer Zeitachse, gemeinsamer Zeiger
- Breite Bildschirme: Schema auf das Gerät zugeschnitten (größer), die vier Luftwerte groß in den Ecken
- Warmwasser neben dem Gerät kompakter: T300-Kacheln ohne eigene Überschrift (erste Kachel „T300“), Laufzeit heute nur im T300-Blatt
- Neue Werte nach der offiziellen Proxon-Modbus-Liste: Sauggas (T11), Kondensator (T10), Verdampfer (T5, T6), Verdampfungstemperatur, Überhitzung Ist/Soll, Wärmebedarf, erlaubte Kompressorleistung
- Abtauen: Druckdifferenz am Verdampfer, Abtau-Schwelle, Vereisung in %; Einstellungen der Anlage (Start-Schwellen, Ende-Temperatur, Mindestabstand, Kompressorleistung, maximale Zuluft)
- Wärmepumpen-Blatt: Abschnitt „Abtauen“ mit Vereisung; Sauggas-Messuhr zeigt jetzt T11 (T14 misst nach dem Kondensator)
- Zum Testen: Bypass-Mindest-Frischluft und -Hysterese, Temperaturkorrektur pro Raum (ob die Anlage das annimmt, hängt von ihrer Zugriffsstufe ab)

### Neu in Version 1.2.7b3 (Beta)

- Blatt „Warmwasser-Wärmepumpe (T300)“: eigene Zeichnung des T300 nach dem Aufbauschema der Anleitung, die Werte an ihrer Stelle (Lüfter, vor Verdampfer, Verdampfer, Saugleitung, Kompressor, Ladung, Mitte, unten, Heizstab); Laufzeit und Starts heute; Hinweis bei Verdampfer unter 0 °C
- Warmwasser-Karte: oben „T300“ (öffnet das Blatt) und „Heizstab“ (Schalter wie „Intensivlüftung“)
- Heizstab: zeigt „freigegeben“ bzw. „heizt“; Freigeben meldet sich mit „Rückgängig“
- Warmwasser-Karte: Kacheln unter „T300-Wärmepumpe“: Betrieb (mit Laufzeit heute), Kompressor, Lüfter, Verdampfer; auf dem Handy eine Zeile
- Lüfter des T300 im Speicherbild: dreht sich, solange er läuft, mit Drehzahl
- Steuerpult: Taste „Heizstab“, Taste „T300“, Kompressor und Lüfter im Warmwasser-Feld
- Hinweisleiste oben, nur bei Bedarf: Störung mit Klartext (Warmwasser-Modul), Filter fällig, Uhr weicht ab, Verdampfer länger unter 0 °C, Heizstab heizt, Kompressor startet oft; ein Tipp öffnet die passende Stelle
- Einstellungen → „Verbindung“: Verbindungsweg, Antwortzeit, letzte Abfrage, Uhr der Anlage und ihre Abweichung
- Druckgas, Sauggas und Leistung nicht mehr als Kacheln (im Wärmepumpen-Blatt, als Lieblingswerte wählbar); Kompressor-Drehzahl und -Last im Schema
- Buttons, die ein Blatt öffnen, mit Pfeil
- Kleine Werte in °C, große Zahlen und Werte mit − / + in °
- Handy: Räume zuerst, dann Warmwasser, dann Lüftung (bis man selbst verschiebt)
- Großer Bildschirm: Seite bis 1.400 px breit, Lüftungsschema dadurch größer; Gerät und Warmwasser enden auf einer Linie, Warmwasser-Karte daneben kompakter
- Energie ohne Strompreis: eine Zeile mit „Einrichten“ statt leerer Kosten-Karte
- „Außen“ in der Statuszeile nur, wenn das Lüftungsschema ausgeblendet ist
- Behoben: Nach dem Schließen eines Blatts sprang die Seite nach oben, wenn die Karte darüber nur halb sichtbar war
- Behoben: Lange Blätter (z. B. Wärmepumpe) ließen sich auf dem Handy nur mit ✕ schließen; jetzt auch nach unten ziehen

### Neu in Version 1.2.7b2 (Beta)

- „Anpassen“ auf der Startseite: Statuszeile, Gerät, Warmwasser, Räume, einzelne Räume und „Wärmeelemente aller Räume“ ein- und ausblenden
- Bereiche mit ↑ ↓ verschieben
- Ausgeblendete Räume fehlen auch im Diagramm „Raumtemperaturen“
- Gespeichert pro Home-Assistant-Benutzer; „Zurücksetzen“ zeigt wieder alles
- In allen vier Looks
- Lieblingswerte: Werte (Temperaturen, CO₂, Duschminuten, Strom heute …) oben als Kacheln anheften; ein Tipp öffnet den Verlauf
- Räume mit ← → sortieren, auch im Steuerpult und im Diagramm „Raumtemperaturen“
- „Anpassen“ im Energie-Tab: Bereiche ein- und ausblenden

### Neu in Version 1.2.7b1 (Beta)

- Raum-Blatt zeigt den Tagesverlauf des Raums: Temperatur, Soll (gestrichelt) und Heizpanel-Zeiten; 7 Tage zurück
- Tages-Tasten im Verlauf beim Hovern in Akzentfarbe
- Größere Schrift in den Tagesverläufen und der COP-Kennlinie auf dem Handy
- „Verlauf“ neben den Räumen: alle Raumtemperaturen eines Tages in einem Diagramm; ein Name öffnet den Raum
- Sensor „Heizpanel heute“ pro Raum (Minuten, gestern als Attribut)
- Sensor „Heizpanel-Energie heute“ pro Raum (kWh), sobald die Leistung eingetragen ist
- Zahl „Heizpanel-Leistung“ pro Raum, auch im Raum-Blatt; der Verlauf zeigt dann die kWh

### Neu in Version 1.2.6

Die volle Version mit allem aus 1.2.6b1 bis 1.2.6b10 (Abschnitte darunter):

* **Demo ohne Anlage:** im Einrichtungsdialog „Demo“; später mit „Neu konfigurieren“ zur echten Anlage, die Demo wird dabei vollständig entfernt.
* **Design auf der Seite wählen:** unter *Einstellungen → Darstellung*; viertes Design „Leitstand“.
* **Wärmepumpen-Blatt:** Knopf „Wärmepumpe“ neben „Lüftung“; Zeigerinstrumente, Takte von heute, Abtauvorgänge, Wärme, COP, COP-Kennlinie gegen das Datenblatt, Wärmepreis.
* **Abtauen:** Binärsensor „Abtauen“, Abtauvorgänge, Abtaudauer (mit Durchschnitt) und Abtau-Energie heute; „taut ab“ in der Kachel „Wärmepumpe“.
* **Wärme:** Luftmenge pro Stufe (Einstellung, aus dem Einregulierungsprotokoll), Wärmeleistung von Wärmetauscher und Wärmepumpe, COP, Wärme heute, Wärmepreis und Vergleichspreis.
* **Verlauf:** Ein Tipp auf einen Wert öffnet seine Tageskurve (7 Tage zurück).
* **Startseite:** Werte unter dem Schaubild als gleich große Kacheln; Luftmenge an der Zuluft; Akzentfarbe beim Überfahren überall, wo ein Tipp etwas tut.
* **Warmwasser:** „voll ca.“ auch nach dem Duschen und kurz vor voll.
* **Letzter Schreibfehler:** zeigt „Kein Fehler“ statt „Unbekannt“.
* **Diagnose:** Aufzeichnung der Schaltwechsel mit Temperaturen und Luftfeuchte.

### Neu in Version 1.2.6b10 (Beta)

- **COP-Kennlinie:** im Wärmepumpen-Blatt, COP Gesamtgerät je Tag über der Außentemperatur, dazu die Kurven aus dem Datenblatt (320 m³/h, je Kompressordrehzahl).
- **Wärmepreis heute:** neuer Sensor (ct je kWh Wärme der Wärmepumpe, mit Strompreis).
- **Vergleichspreis Wärme:** neue Einstellung (z. B. Gas); steht im Wärmepumpen-Blatt neben dem Wärmepreis.

### Neu in Version 1.2.6b9 (Beta)

- **Abtaudauer heute:** Durchschnitt pro Abtauvorgang als Attribute `average_minutes` / `average_minutes_yesterday`.
- **Wärmepumpen-Blatt:** zeigt den Durchschnitt (z. B. „Ø 8,5 min“).
- **Wärme:** neue Sensoren „Luftmenge“, „Wärmeleistung Wärmepumpe“ / „Wärmeleistung Wärmetauscher“ (W), „Anteil Wärmetauscher“ (%), „COP Wärmepumpe“, „COP Gesamtgerät“, „Wärme Wärmepumpe heute“ / „Wärme Wärmetauscher heute“ (kWh), „COP Wärmepumpe heute“.
- **Luftmenge Stufe 1–4:** neue Einstellungen (m³/h, aus dem Einregulierungsprotokoll; ohne Eintrag geschätzt).
- **Schaubild:** Luftmenge unter der Zuluft („≈“ solange geschätzt).
- **Wärmepumpen-Blatt:** Abschnitt „Wärme“ mit Leistung, Anteil, COP und Wärme heute.
- **Diagnose:** Aufzeichnung enthält die Luftfeuchte.
- **Knopf „Wärmepumpe“:** neben „Lüftung“, öffnet das Wärmepumpen-Blatt.
- **Kachel „Wärmepumpe“:** mit Pfeil und COP (z. B. „heizt +21° · COP 3,8“).
- **Handy:** Luftmenge in der Kachel „Zuluft“.

### Neu in Version 1.2.6b8 (Beta)

- **Wärmepumpen-Blatt:** Abtauvorgänge im Tagesbalken blau markiert, mit Punkt darunter.
- **Abtau-Energie heute:** neuer Sensor (Energie des Kompressors beim Abtauen, gestern als Attribut).
- **Wärmepumpen-Blatt:** zeigt Abtau-Energie und Anteil an der Laufzeit.

### Neu in Version 1.2.6b7 (Beta)

- **Abtauen:** neuer Binärsensor „Abtauen“ (Kompressor-Status 4, Heißgas über das Magnetventil).
- **Abtauvorgänge heute / Abtaudauer heute:** neue Sensoren (Dauer in Minuten, gestern als Attribut).
- **Panel:** Kachel „Wärmepumpe“ zeigt „taut ab“, das Wärmepumpen-Blatt die Abtauvorgänge von heute.
- **Demo:** taut unter 5 °C Außentemperatur ab.

### Neu in Version 1.2.6b6 (Beta)

- **Knöpfe „Lüftung“ und „Intensivlüftung“:** beim Überfahren mit der Maus wieder in Akzentfarbe.
- **Warmwasser:** antippbare Werte beim Überfahren in Akzentfarbe statt unterstrichen.
- **Räume:** Temperatur und Tasten − / + beim Überfahren in Akzentfarbe (auch − / + beim Warmwasser-Soll).
- **Reiter Zuhause / Energie / Einstellungen:** beim Überfahren in Akzentfarbe.

### Neu in Version 1.2.6b5 (Beta)

- **Schaubild:** Werte darunter als gleich große Kacheln (Bezeichnung oben, Wert darunter, bis zu vier je Reihe), auf dem Handy auch die vier Lufttemperaturen; Wärmerückgewinnung nur noch am Wärmetauscher, Kompressor-Kachel nur wenn er läuft.
- **Knöpfe „Lüftung“ und „Intensivlüftung“:** größere Kacheln mit Symbol, auf dem Handy untereinander über die volle Breite.
- **Letzter Schreibfehler:** zeigt „Kein Fehler“, „Nicht übernommen“, „Störung“ oder „Keine Verbindung“ statt „Unbekannt“; Uhrzeit als Attribut `time`.

### Neu in Version 1.2.6b4 (Beta)

- **Verlauf:** Ein Tipp auf einen Wert (Schaubild, Werte darunter, Warmwasser, Leitstand, Wärmepumpen-Anzeigen) öffnet eine eigene Tageskurve: Min, Max, Ø, Wert zur Uhrzeit, 7 Tage zurück; Ein/Aus-Werte als Balken.
- **Schaubild:** Werte unter dem Schaubild (Kompressor, Druckgas, Sauggas, Leistung, Bypass, Filter, WRG, Feuchte) antippbar.
- **Kompressor:** Auslastung in Klammern, z. B. „4.870 U/min (73 %)“.
- **Knopf „Lüftung“:** auf der Anlagen-Karte und im Leitstand, öffnet Stufe, Betriebsart und Wochenprogramm.

### Neu in Version 1.2.6b3 (Beta)

- **Warmwasser voll um:** Schätzung auch kurz vor voll (Mitte und Unten fast gleich warm).
- **Darstellung:** Alte Auswahl „Nebel“ wird zum Leitstand statt einer Fehlermeldung.
- **Diagnose:** Aufzeichnung aller Wechsel von Kompressor, Ventilen, Status und Stundenzählern (mit Temperaturen), bleibt über Neustarts.
- **README:** kürzer, mit Übersicht der eingebauten Automationen.

### Neu in Version 1.2.6b2 (Beta)

- **„voll ca.“ auch nach dem Duschen:** Wird viel warmes Wasser gezapft, fließt unten kaltes nach und die Mitte fällt noch eine Weile, obwohl die Wärmepumpe schon lädt – bisher blieb „voll ca.“ dann leer („unbekannt“). Jetzt schätzt die Integration die Zeit aus der Ladegeschwindigkeit des ganzen Speichers (Mitte und Unten), die sie aus den bisherigen Ladungen dieser Anlage lernt und über einen Neustart behält (Start: 0,025 K pro Minute, wie an einer echten T300 gemessen). Sobald die Mitte wieder steigt, übernimmt die gemessene Steigung. Der Sensor „Warmwasser voll um“ sagt in seinen Attributen `reason: learned` und `estimated: true`.
- **Wärmepumpe als Instrumente:** Ein Tipp auf den Kompressor, die Register, den Chip „Wärmepumpe heizt“ oder im Leitstand auf die Zahlenzeile öffnet ein eigenes Blatt: Kompressor-Drehzahl, Leistung, „Zuluft wärmer“, Druckgas, Sauggas und Verdampferdruck als Zeigerinstrumente mit grünem üblichem Bereich (ein Richtwert); ein Wert außerhalb macht den Zeiger rot und steht oben. Darunter die Takte von heute aus dem Verlauf (Laufzeiten als Balken, Drehzahl als Kurve) mit Starts, Laufzeit, Energie und längstem Lauf. Jede Anzeige öffnet ihren Verlauf.
- **Leitstand statt Nebel:** Das vierte Design ist jetzt ein ganz anderer Aufbau statt nur einer anderen Farbe. Die Startseite ist ein Pult aus Feldern mit feinen Linien statt gestapelter Karten: links die Luft mit vier Messanzeigen, den Stufen-Tasten und der Intensivlüftung, in der Mitte die Anlage mit Wärmepumpe, Leistung, Druckgas, Sauggas und Bypass, rechts das Warmwasser als Füllstand mit Soll-Strich, „voll um“ und Soll, unten die Räume wie Kanäle eines Mischpults (Ist, Soll, Heizleuchte, − und +). Ziffern in Monospace, Zustände als kleine Leuchten, hell und dunkel. Bei mittlerer Breite rückt die Anlage nach oben, auf dem Handy sind die Felder Wisch-Seiten. Wer „Nebel“ gewählt hatte, sieht den Leitstand.

### Neu in Version 1.2.6b1 (Beta)

- **Neues Design „Nebel“:** ein ruhiger Verlauf von kühlem Blaugrau zu warmem Greige, schlichte weiße Karten mit großen Radien und kaum Schatten, große leichte Überschriften mit laufender Nummer, Werte kräftig und Einheiten klein, Zustände als Pastell-Pillen, Eingeschaltetes in dunkler Tinte. Hell und dunkel wie das Gerät, auf dem Handy wie am Rechner.
- **Design auf der Seite wählen:** Liquid Glass, Soft, Nebel oder Kachelwand – und bei der Kachelwand Anordnung, Kachelgröße und Akzentfarbe – stellt man jetzt auf der Seite „Proxon“ unter *Einstellungen → Darstellung* ein, statt im Konfigurieren-Dialog der Integration. Die Änderung ist sofort zu sehen, ohne Neuladen, und gilt für alle, die die Seite öffnen; darum können sie nur Administratoren ändern. Ein bereits gewähltes Design bleibt erhalten.
- **Demo ohne Anlage:** Im Einrichtungsdialog gibt es jetzt „Demo“. Die Integration richtet dann eine simulierte Anlage ein, mit der sich alle Funktionen und die Seite „Proxon“ ausprobieren lassen. Die Werte bewegen sich wie bei einer echten Anlage (Tagesverlauf, Wärmepumpe im Takt, Warmwasser mit Duschen morgens und abends, Räume, Filter) und reagieren auf Änderungen; es geht nichts über das Netzwerk. Die Entitäten heißen `…proxon_demo_…`, die Seite zeigt oben einen Hinweis mit dem Weg zur echten Anlage.
- **Von der Demo zur echten Anlage:** *⋮ → Neu konfigurieren* → Anmeldeart wählen und anmelden. Sobald die Anmeldung klappt, wird alles aus der Demo entfernt: Entitäten, Geräte, deren Verlauf und Langzeitstatistiken, gespeicherte Zähler und Pläne sowie die Einstellungen; nur der gewählte Look der Seite bleibt. Klappt die Anmeldung nicht, bleibt die Demo unverändert.
- Im Schaubild zeigt ein Rahmen unter dem Mauszeiger, welche Teile sich antippen lassen: Lüfter, Verflüssiger, Verdampfer, Kompressor, jeder Filter, die Bypass-Klappe, der Wärmetauscher und die vier Lufttemperaturen. Ein Klick öffnet wie bisher den Verlauf.

### Neu in Version 1.2.5

Die volle Version mit allem aus 1.2.5b1 bis 1.2.5b7 (Abschnitte darunter):

* **Schaubild der Anlage übersichtlicher und größer:** Die vier Lufttemperaturen stehen direkt an den Luftwegen, die Details (Wärmepumpe, Kompressor, Druckgas, Sauggas, Leistung, Bypass, Filter) als Chips darunter. Ein Tipp auf einen Wert öffnet seinen Verlauf; für Screenreader in Worten beschrieben; jetzt auch in der Kachelwand.
* **Warmwasser:** „voll ca. 14:30“, solange geheizt wird (Sensor „Warmwasser voll um“, der in seinen Attributen sagt, warum er gerade leer ist); ein Tipp auf die Werte der Karte öffnet ihren Verlauf.
* **Filter:** neuer Sensor „Filter gewechselt“; die Restlaufzeit stimmt jetzt in jeder Einheit (es stand „noch 5 Tage“ statt 109).
* **„Aktueller Betrieb“ zeigt „Aus“**, wenn die Anlage ausgeschaltet ist (bisher „nicht verfügbar“).
* **Wärmerückgewinnung im Verlauf** im Reiter „Energie“ und eine **Vorlage „Störung melden“**.
* **iPhone:** Die Einstellungen springen beim Scrollen nicht mehr nach oben.
* **README:** Hinweis auf das Projekt PROXON HESP als weitere Möglichkeit, die Anlage einzubinden.

### Neu in Version 1.2.5b7 (Beta)

- Der Filter-Chip und das Lüftungsblatt zeigen wieder die richtige Restlaufzeit (es stand „noch 5 Tage“ statt 109): Home Assistant zeigt den Filtersensor in Tagen an, und das Panel hat diesen Wert noch einmal durch 24 geteilt.
- Das Schaubild der Anlage ist größer: Das Bild ist eng um die Anlage zugeschnitten, und die Lüftungskarte nimmt zwei Drittel der Breite ein (bisher drei Fünftel).
- Neue Bilder in der README.

### Neu in Version 1.2.5b6 (Beta)

- Das Schaubild der Anlage ist übersichtlicher: Die vier Lufttemperaturen stehen direkt an den Enden der Luftwege, die Details (Wärmepumpe, Kompressor, Druckgas, Sauggas, Leistung, Bypass, Filter) als Chips unter dem Schaubild. Die Kästen mit Hinweislinien und die Anschlusskästen sind weg.
- Ein Tipp auf eine Temperatur, einen Lüfter, ein Register, den Kompressor oder den Wärmetauscher öffnet weiterhin den Verlauf.
- Neue Bilder in der README.

### Neu in Version 1.2.5b5 (Beta)

* **„voll ca.“ robuster und nachvollziehbar:** Eine kurze Pause der Wärmepumpe (bis 10 Minuten) verwirft die bisher
  gesehenen Werte nicht mehr. Der Sensor „Warmwasser voll um“ zeigt in seinen Attributen, warum er leer ist
  (`reason`: `not_heating` – lädt nicht, `too_short` – noch keine 15 Minuten gesehen, `not_rising` – steigt kaum,
  `reached` – Soll erreicht) und was er gesehen hat (`minutes`, `samples`, `rise_per_min` in °C pro Minute).

### Neu in Version 1.2.5b4 (Beta)

* **„voll ca.“ erscheint jetzt auch beim Laden mit der Wärmepumpe:** Die Mitte des Speichers steigt dabei nur langsam (an
  einer echten Anlage etwa 0,03 °C pro Minute, 5 °C in gut 3 Stunden, in Schritten von 0,1 °C). Die Schätzung wartete auf
  einen schnelleren Anstieg und blieb leer. Jetzt betrachtet sie die letzte Stunde und zählt auch langsames Steigen; nach
  etwa 15 Minuten Laden steht die Uhrzeit da.

### Neu in Version 1.2.5b3 (Beta)

* **Filter zuletzt gewechselt:** Ein neuer Sensor merkt sich, wann die Filter gewechselt wurden. Die Anlage sagt das nicht
  selbst, aber ihr Filter-Laufzeitzähler beginnt nach dem Bestätigen am Bedienteil wieder bei 0 – genau das erkennt die
  Integration. Bis dahin wird das Datum aus dem Zähler geschätzt (Attribut `estimated`). Im Lüftungsfenster der Seite
  (Schaubild antippen) steht „Filter gewechselt am 3. Dez. 2026 · noch 98 Tage“.
* **Warmwasser „voll ca. 14:30“:** Während Wärmepumpe oder Heizstab laden, schätzt die Integration aus dem Anstieg der
  letzten Minuten, wann das Soll erreicht ist (Sensor „Warmwasser voll um“). Auf der Warmwasser-Karte steht dann z. B.
  „Wärmepumpe läuft · voll ca. 14:30“. Die ersten Minuten nach dem Start und bei kaum steigender Temperatur bleibt es leer.
* **Warmwasser antippen:** Ein Tipp auf den Tank (Mitte), die untere Temperatur, die Liter, die Duschminuten oder den
  Ladezustand öffnet das Detailfenster von Home Assistant mit dem Verlauf – wie beim Schaubild der Lüftung. Ein Tipp auf
  den Rest der Karte öffnet wie bisher die Warmwasser-Einstellungen.

### Neu in Version 1.2.5b2 (Beta)

* **„Aktueller Betrieb“ zeigt „Aus“:** Ist die Anlage ausgeschaltet, war der Sensor „nicht verfügbar“ – jetzt steht dort
  „Aus“ (Wunsch aus dem Forum, danke Steffen).
* **Schaubild antippen:** Ein Tipp auf eine Infokarte (Lüfter, Bypass, Verflüssiger, Kompressor, Verdampfer), einen der
  vier Anschlüsse, die Filter oder den Wärmetauscher öffnet das Detailfenster von Home Assistant für diesen Wert, mit
  Verlauf. Ein Tipp auf den Rest des Schaubilds öffnet wie bisher die Lüftungseinstellungen.
* **Für Screenreader:** Das Schaubild wird in Worten beschrieben (Temperaturen, Wärmepumpe, Bypass, Filter).
* **Schaubild auch in der Kachelwand:** Dort fehlte es bisher; jetzt steht das Gerät kompakt über den vier großen Werten.
* **Wärmerückgewinnung im Verlauf:** Im Reiter „Energie“ zeigt eine neue Karte den Rückgewinnungsgrad über den gewählten
  Zeitraum – ein Punkt pro Tag (beim Jahr pro Monat), dazu Durchschnitt, niedrigster und höchster Tag. Sinkt er über
  Wochen, lohnt ein Blick auf die Filter.
* **Vorlage „Störung melden“:** Meldet sich, wenn die Anlage eine Störung meldet (nach wählbarer Zeit, Standard 2 Minuten),
  und auf Wunsch noch einmal, wenn sie behoben ist. Ein fälliger Filterwechsel löst sie nicht aus.
* **Handy:** Die Luftwege im Schaubild enden jetzt wirklich am Bildrand, statt über die Karte hinauszuragen.
* **README:** neue Bilder der Seite „Proxon“ mit dem aktuellen Schaubild in allen drei Looks.

### Neu in Version 1.2.5b1 (Beta)

* **Einstellungen springen auf dem iPhone nicht mehr nach oben:** Scrollte man in einem Bereich ganz nach unten, sprang
  die Ansicht immer wieder ein Stück zurück. Ursache: Jedes Live-Update schrieb alle Texte der Seite neu, auch wenn sie
  gleich blieben – iOS setzt dabei die Scrollposition zurück, während die Seite am Ende nachfedert. Jetzt wird nur noch
  geschrieben, was sich wirklich ändert.

### Neu in Version 1.2.4

Die volle Version mit allem aus 1.2.4b1 bis 1.2.4b3 (Abschnitte darunter) – das **Schaubild der Anlage neu und
ausführlicher**, so aufgebaut wie die Anlage selbst:

* Kästen an den vier Anschlüssen mit Abluft, Zuluft, Frischluft und Fortluft, eingefärbt nach Temperatur.
* Im Gehäuse die Filter (Abluft G4, Frischluft F7) mit den Lüftern dahinter, der Gegenstrom-Wärmetauscher, Verflüssiger,
  Verdampfer, Kompressor und die Bypass-Klappe; Filter gelb/rot, wenn ein Wechsel ansteht.
* Infokarten für die Lüfter-Drehzahlen, den Bypass, den Verflüssiger, den Kompressor (Drehzahl, Druckgas, Leistung) und den
  Verdampfer (Sauggas, Druck); die Zuluft nach dem Wärmetauscher als Messpunkt.
* Auf dem Handy nur das Gerät, die vier Werte darunter.

### Neu in Version 1.2.4b3 (Beta)

* **Schaubild:** Der Text „… % zurückgewonnen“ unter dem Wärmetauscher wird nicht mehr vom Kompressor verdeckt (der
  sitzt jetzt am unteren Rand des Gehäuses). In schmalen Fenstern und auf dem Handy enden die Luftwege am Bildrand,
  statt über die Karte hinauszuragen.

### Neu in Version 1.2.4b2 (Beta)

* **Schaubild neu und ausführlicher:** An den vier Anschlüssen stehen Kästen mit Abluft, Zuluft, Frischluft und Fortluft,
  eingefärbt nach Temperatur (mit „wärmer/kühler als Abluft“). Im Gehäuse: Filter, Lüfter, ein Gegenstrom-Wärmetauscher,
  Verflüssiger, Verdampfer, Kompressor und die Bypass-Klappe (öffnet sichtbar). Kleine Infokarten zeigen die Drehzahlen
  der Lüfter, den Bypass, den Verflüssiger („heizt Zuluft“, z. B. „+20,2° auf 48,3 °C“), den Kompressor (Drehzahl,
  Druckgas-Temperatur, Leistung) und den Verdampfer (Sauggas, Druck). Die Zuluft nach dem Wärmetauscher (Fühler T12) steht
  als Messpunkt auf der Leitung. Auf dem Handy nur das Gerät, die Werte darunter.

### Neu in Version 1.2.4b1 (Beta)

* **Schaubild der Anlage richtig aufgebaut:** Die Luft kommt oben links (Abluft) und oben rechts (Frischluft) in die
  Anlage, dort sitzt zuerst der Filter – Abluft **G4** (gröber), Frischluft **F7** (feiner) – und direkt dahinter der
  Lüfter mit seiner Drehzahl. Die Filter sind jetzt immer zu sehen, mit ihrer Klasse; gelb oder rot, wenn ein Wechsel
  ansteht. (Vorher saßen die Lüfter unten bei Zuluft und Fortluft.)
* **Wärmepumpe beschriftet:** Die beiden Balken unten sind jetzt benannt – **Verflüssiger** in der Zuluft (gibt die Wärme
  an die Zuluft ab) und **Verdampfer** in der Fortluft (holt ihr Wärme heraus); beim Kühlen tauschen sie die Rolle, die
  Namen auch. Dazwischen steht, was die Wärmepumpe gerade tut („Wärmepumpe heizt“).
* **Bypass:** Ist der Bypass offen (die Luft geht am Wärmetauscher vorbei, z. B. im Sommer), wird der Wärmetauscher blass
  und gestrichelt umrandet, und unter dem Schaubild steht der Chip „Bypass offen“.

### Neu in Version 1.2.3

* **Filter-Hinweis der Anlage ist keine Störung mehr (Issue #8):** Läuft das Filterwechsel-Intervall der Hauptanlage ab,
  setzt sie ein Bit in einem ihrer Fehlerwörter (Fehlerwort0_48, Bit 1). Das wurde bisher als Störung gewertet und hat die
  Schreibsperre ausgelöst (nur noch Aus, Lüfterstufe, Raumtemperatur). Jetzt gilt es als Wartungshinweis wie beim Filter
  des Warmwassermoduls: „Filterwechsel bald“ geht an, die Reparaturmeldung sagt „fällig“, das Schema zeigt die Filter rot –
  aber nichts wird gesperrt. Danke an baetzmr für die Meldung.
* **Filter im Schema:** Steht ein Filterwechsel an, zeigt das Luftweg-Schema auf „Zuhause“ beide Filter (Abluft und
  Frischluft) – gelb mit „Filter bald wechseln“, rot mit „Filterwechsel fällig“, sobald die Restlaufzeit 0 ist.
* **Letzte erfolgreiche Abfrage:** Ein neuer Diagnose-Sensor zeigt, wann die Anlage zuletzt vollständig geantwortet hat.
  Er bleibt auf diesem Zeitpunkt stehen, solange sie nicht antwortet – z. B. für eine Automation „Proxon antwortet seit
  30 Minuten nicht“.
* **Hinweis bei Verbindungsausfall:** Antwortet die Anlage nicht (oder seit über 15 Minuten nicht mehr vollständig),
  steht oben auf der Seite „Keine Verbindung zur Anlage seit 14:05 – die Werte sind nicht aktuell.“, und der Status zeigt
  „Keine Verbindung“ statt „Alles in Ordnung“.
* **Vorlage „Anlage antwortet nicht“:** Eine neue Automations-Vorlage meldet sich, wenn die Anlage eine wählbare Zeit
  (Standard 30 Minuten) nicht antwortet, und auf Wunsch noch einmal, wenn sie wieder da ist. Kurze Aussetzer lösen nichts
  aus. Zu finden unter *Einstellungen → Automationen & Szenen → Blueprints* nach dem Import aus dem Repository.
* **GitHub:** Formulare für Fehler- und Kompatibilitätsmeldungen und eine SECURITY.md (Sicherheitslücken vertraulich
  melden).

### Neu in Version 1.2.2

* **Kein „0 l / 0 Min.“ mehr bei fast warmem Speicher:** Ist der Speicher gleichmäßig knapp unter der Duschtemperatur
  (z. B. 41,7 °C bei Duschen mit 42 °C, während die Wärmepumpe lädt), zeigte 1.2.1 „≈ 0 l“ und „0 Min.“. Jetzt zählt
  Wasser bis 2 Grad unter der Duschtemperatur so, wie es ist – die Dusche ist dann etwas kühler, aber nicht kalt. Im
  Beispiel sind es „≈ 300 l warm genug zum Duschen“ und 35 Minuten. In den 2 Grad darunter zählt es allmählich weniger,
  statt von „voll“ auf „nichts“ zu springen.
* **Duschtemperatur und Durchfluss auf der Seite:** Beide lassen sich jetzt unter *Einstellungen → Warmwasser* mit – und
  + einstellen (und als Entitäten „Duschtemperatur“ und „Durchfluss der Dusche“), nicht mehr nur unter *Konfigurieren*.
  Duschvorrat, Liter und „Warmwasser knapp“ rechnen sofort damit, ohne Neuladen; *Konfigurieren* zeigt denselben Wert.
  Auch Hinweis und Bereich beim „Duschvorrat (Soll)“ passen sich gleich an (vorher erst nach Neuladen der Seite).
* **Laufzeit beim Antippen:** Ein Tipp auf „Wärmepumpe läuft“ oder „Heizstab heizt“ oben auf der Warmwasser-Karte zeigt
  ein paar Sekunden lang Laufzeit und Starts von heute, z. B. „heute 25 min · 2 Starts“ (noch ein Tipp: zurück).
* **Heizstab in Rot:** „Heizstab heizt“ ist rot hinterlegt statt orange – so sieht man sofort, dass gerade der teurere
  Heizstab läuft und nicht die sparsame Wärmepumpe.
* **Fertiges Dashboard ergänzt:** Der Reiter „Warmwasser“ zeigt jetzt auch „Wärmepumpe jetzt“ und „Heizstab jetzt“, unter
  den Einstellungen Duschtemperatur und Durchfluss – dieselben Infos wie auf der Seite „Proxon“.

### Neu in Version 1.2.1

* **Warmwasser-Karte stimmig:** Statt „≈ 250 l warmes Wasser“ neben „0 Min. Duschen“ zeigt die Karte jetzt die Liter,
  die **wärmer als die Duschtemperatur** sind, z. B. „≈ 75 l wärmer als 42 °C im Speicher“ (der Ladezustand steht wie
  bisher darunter).
* **Duschvorrat genauer:** Der Speicher wird in Schichten geschätzt. Oben ist das Wasser wärmer als in der Mitte (aus der
  Mitte hochgerechnet, höchstens bis zum Soll), darunter gilt die Mitte, in der unteren Hälfte der untere Fühler. So fällt
  der Duschvorrat nicht mehr auf 0, sobald die Mitte ein halbes Grad unter der Duschtemperatur liegt – im Beispiel
  (Mitte 41,5 °C, unten 36,7 °C, Soll 45 °C, Duschen bei 42 °C) sind es etwa 10 Minuten. Ein voll geladener Speicher
  ergibt dieselben Werte wie bisher; der Sensor „Duschvorrat“ hat die Liter als Attribut `hot_liters`.

### Neu in Version 1.2.0

Die volle Version mit allem aus 1.2.0b1 bis 1.2.0b7 (Abschnitte darunter) – Kühlen auf der Seite (die Kühlfreigabe der
Anlage von Hand und die Automatik „Kühlen mit PV-Überschuss“), die Tastensperre der Bedienteile als Schloss in den
Raumkacheln, die Automatik „Elektrisches Heizen sperren“ wie die globale Heizfreigabe der Anlage, Sensoren für „Warmwasser-
Wärmepumpe läuft“ und „Heizstab heizt“, die Automatiken aufgeräumt in zwei Gruppen mit je eigenem Schalter und ein
größerer Rohwert-Scan in der Diagnose. Neu seit 1.2.0b7:

* **Betrieb und Ventil passend benannt:** „Aktueller Betrieb“ zeigt jetzt **„Lüftungsbetrieb“ / „Heizbetrieb“ /
  „Kühlbetrieb“**, das 4-Wege-Ventil schlicht **„Heizen“ / „Kühlen“** (getauscht, denn das Ventil steht auf Heizen oder
  Kühlen, der Betrieb ist der Heiz- oder Kühlbetrieb). Die Zustandswerte für Automationen bleiben gleich (`heating`,
  `cooling`, `ventilation`).

### Neu in Version 1.2.0b7 (Beta)

* **Läuft gerade:** Zwei neue Sensoren zeigen, ob die **Warmwasser-Wärmepumpe läuft** und ob der **Heizstab heizt** – jetzt,
  nicht nur die Starts und Laufzeit des Tages. Beide gibt es nur mit Warmwasser-Modul (T300) und lassen sich in eigenen
  Automationen und Dashboards nutzen.
* **Warmwasser-Karte:** Oben auf der Karte steht „Wärmepumpe läuft“ oder „Heizstab heizt“, solange es so ist (heizt eine
  Automatik, steht wie bisher deren Name da).

### Neu in Version 1.2.0b6 (Beta)

* **Automatiken einheitlich:** Jede Automatik hat jetzt einen eigenen Schalter und eine Statuszeile (aus: „Aus“).
  „PV-Überschuss und günstiger Strom“ ist geteilt in **„Warmwasser mit PV-Überschuss“** und **„Warmwasser mit günstigem
  Strom“**, der Legionellenschutz in **„mit Sonne“** und **„geplant“** – statt einer „an/aus“-Markierung für zwei Funktionen.
* **Ohne Überschuss-Sensor gleich:** „Kühlen mit PV-Überschuss“ lässt sich ohne Überschuss-Sensor nicht mehr einschalten und
  zeigt denselben Hinweis wie „Warmwasser mit PV-Überschuss“ (wo der Sensor gewählt wird).
* **Überschriften:** „Warmwasser“ und „Heizen & Kühlen“ größer und mit mehr Abstand zum Rand.

### Neu in Version 1.2.0b5 (Beta)

* **Einstellungen aufgeräumt:**
  * Die *Automatiken* stehen in zwei Gruppen: **Warmwasser** (Boost, PV-Überschuss & günstiger Strom, Legionellenschutz) und
    **Heizen & Kühlen** (Elektrisches Heizen sperren, Kühlen mit PV-Überschuss, Sommer-Nachtkühlung, Sommer/Winter
    automatisch). Jede zeigt jetzt eine Statuszeile, auch „Elektrisches Heizen sperren“.
  * **„Warmwasser als Duschvorrat einstellen“** ist keine Automatik, sondern legt fest, wie die Seite das Warmwasser
    einstellt – es steht jetzt mit Soll und Hinweis-Grenze im Bereich *Warmwasser*.
  * Der Bereich **Kühlen** zeigt unter der Freigabe von Hand auch die beiden Kühl-Automatiken mit ihrem Status; ein Tipp
    öffnet sie unter *Automatiken*.
  * Die Kurzinfo zu *Automatiken* nennt, was an ist („Boost, Legionellen, Sommer/Winter“), statt „4 von 7 an“.

### Neu in Version 1.2.0b4 (Beta)

* **Tastensperre nur anzeigen:** Das Setzen aus Home Assistant lehnt die Anlage ab (`NP_E_NO_ACCESS` – wie bei der Uhr braucht
  es die Service-Berechtigung). Die Tastensperre ist deshalb jetzt eine Anzeige je Raum (Binärsensor „Tastensperre“); der
  Schalter aus 1.2.0b3 wird beim Start entfernt. Auf der Seite „Proxon“ zeigt jede Raumkachel neben dem Heizelement ein
  kleines **Schloss**: hell, solange das Bedienteil gesperrt ist, blass, wenn nicht. Im Blatt des Raums steht „Tastensperre:
  An/Aus“ (umschaltbar nur am Bedienteil).
* **Elektrisches Heizen sperren:** neue Automatik unter *Einstellungen → Automatiken* – wie die globale Heizfreigabe der Anlage
  (die ebenfalls die Service-Berechtigung braucht): Solange sie an ist, heizt kein Raum elektrisch. Wer am Bedienteil die
  Freigabe einschaltet, dem schaltet die Integration sie binnen einer Minute wieder aus. Beim Ausschalten werden die
  Freigaben von vorher wiederhergestellt; auf „Zuhause“ zeigt eine Kapsel, dass gesperrt ist. (Wunsch aus dem Forum.)
* **4-Wege-Ventil eindeutig:** zeigt „Heizbetrieb“ / „Kühlbetrieb“ statt „Heizen“ / „Kühlen“ – so ist es vom „Aktuellen
  Betrieb“ zu unterscheiden. (Wunsch aus dem Forum.)
* Automatiken, die nur aus ihrem Schalter bestehen, zeigen beim Aufklappen ihren Erklärtext.

### Neu in Version 1.2.0b3 (Beta)

* **Tastensperre je Raum:** Jedes Raumbedienteil hat jetzt den Schalter **„Tastensperre“** – im Gerät des Raums in Home
  Assistant und im Blatt des Raums auf der Seite „Proxon“ (Tipp auf den Raum). Gefunden mit den Rohwerten aus 1.2.0b2: Beim
  Sperren der Bedienteile „Kind 1“ und „Diele“ sprangen genau zwei Werte von 0 auf 1 (Sollwert-Objekt 1, Adresse 62 + Raum),
  und im Status des Bedienteils kam ein Bit dazu. Geschrieben wird wie die anderen Raumwerte; ob die Anlage das Setzen aus
  Home Assistant annimmt, zeigt der erste Test an der echten Anlage (sonst kommt eine Meldung, und nichts ändert sich).
  Die Sperre des Hauptbedienteils ist ein anderer Wert und bleibt vorerst nur lesbar („Bedienpanel gesperrt“).

### Neu in Version 1.2.0b2 (Beta)

* **Tastensperre, zweiter Versuch:** Der erste Vergleich (ohne / mit Tastensperre) zeigte in 930 Sollwerten nur die Uhrzeit.
  Die Diagnosedaten lesen jetzt deutlich mehr Sollwerte (u. a. Objekt 0 bis Adresse 999, Objekt 1 bis 299, dazu die Objekte 2
  und 8) und zusätzlich die Messwerte (`raw_datapoints`) roh aus – weiter nur lesend, ohne Raumnamen. Der Download dauert dadurch
  etwas länger.

### Neu in Version 1.2.0b1 (Beta)

* **Kühlen auf der Seite „Proxon“:** Unter *Einstellungen* gibt es den Bereich **„Kühlen“** mit dem Schalter „Kühlung
  freigegeben“. Bisher gab es ihn nur auf der Geräteseite in Home Assistant. Die Wärmepumpe kühlt im ECO-Komfort- und im
  Sommerbetrieb; in anderen Betriebsarten sagt die Kurzinfo das. Solange die Kühlung freigegeben ist, steht auf „Zuhause“
  eine Kapsel „Kühlung“ („freigegeben“ bzw. „kühlt jetzt“). (Wunsch aus dem Forum.)
* **Kühlen mit PV-Überschuss:** neue Automatik unter *Einstellungen → Automatiken*. Sie gibt die Kühlung frei, solange
  mindestens der eingestellte Überschuss da ist (Standard 1.500 W) und es innen (Abluft) wärmer als die Wunschtemperatur ist
  (Standard 24 °C) – mindestens 20 Minuten lang; nach 10 Minuten ohne Überschuss oder wenn es 0,5 °C kühler als gewünscht ist,
  geht die Freigabe wieder aus, danach 10 Minuten Pause. Nur im ECO-Komfort- und Sommerbetrieb, nicht im Urlaub. Eine von Hand
  gesetzte Freigabe lässt sie in Ruhe, und schaltet man ihre Freigabe von Hand aus, bleibt sie aus. Nutzt den
  Überschuss-Sensor, der unter *Konfigurieren* auch fürs Warmwasser gewählt wird. Neu: „Kühlen mit PV-Überschuss“ (Schalter),
  „Überschuss ab“, „Wunschtemperatur innen“ und ein Status-Sensor.
* **Tastensperre finden:** Die Diagnosedaten enthalten jetzt alle Sollwerte der Anlage roh (`raw_setpoints`, nur lesend, ohne
  Raumnamen; nicht über das Bridge-Add-on). Zwei Downloads – einer ohne, einer mit Tastensperre am Bedienteil – zeigen, wo die
  Sperre steht; dann lässt sie sich einbauen.

### Neu in Version 1.1.1

* **Zuhause ohne leere Flächen:** Neben der höheren Lüftungskarte füllt die Warmwasser-Karte ihre Höhe (Glass, Soft) – Speicher
  und Werte in der Mitte, der Sollwert unten statt eines leeren Streifens darunter. Umgekehrt sitzt das Anlagenbild mittig, wenn
  die Warmwasser-Karte höher ist.
* **Duschvorrat-Stepper passt:** „40 Min.“ braucht mehr Platz als „47°“; in einer schmalen Karte rutscht der Stepper jetzt unter
  die Beschriftung, statt das „+“ aus der Karte zu schieben.

### Neu in Version 1.1.0

Die volle Version mit allem aus 1.1.0b1 bis 1.1.0b3 (Abschnitte darunter) – drittes Design „Kachelwand“, Warmwasser als
Duschvorrat, Energie mit Vergleich, Tabelle und CSV, „Neu konfigurieren“, neue Räume ohne Neustart, Symbole für alle
Entitäten (Gold) und die Sicherheitskorrektur aus 1.0.1. Neu seit 1.1.0b3:

* **Duschvorrat nach der eigenen Dusche:** Unter *Konfigurieren* lassen sich Duschtemperatur (37–42 °C) und Durchfluss
  (5–12 l/min) einstellen. Der Sensor „Duschvorrat“, sein Sollwert und die Texte auf der Seite rechnen damit; wer z. B. mit
  einem Sparduschkopf (6 l/min) duscht, sieht realistischere Minuten. Ohne Angabe bleibt es bei 40 °C und 8 l/min.
* **„Warmwasser knapp“:** Ein neuer Sensor ist an, solange der Duschvorrat unter einer Grenze liegt (Standard 10 Minuten,
  einstellbar unter *Einstellungen → Automatiken → Duschvorrat statt Temperatur* oder als Entität „Duschvorrat: Hinweis
  unter“). Gedacht für Automationen, z. B. den Boost einschalten oder eine Nachricht aufs Handy.
* **Vergleich auch in Euro:** Neben „+12 % gegenüber Vorwoche“ steht jetzt auch der Unterschied der Kosten, z. B. „(+0,85 €)“.
* **Kachelwand einstellbar:** Unter *Konfigurieren*: Räume als Reihe zum Wischen (wie bisher) oder alle im Raster, Kacheln
  klein, mittel oder groß, Akzentfarbe Bernstein, Blau, Grün oder Rosé.
* **README:** zwei Installationswege (HACS und von Hand), die Einrichtung Schritt für Schritt mit Bildern und ein Abschnitt
  zur Qualitätssicherung. Proxon Control steht jetzt im offiziellen HACS-Katalog.

### Neu in Version 1.1.0b3 (Beta)

* **Warmwasser als Duschvorrat einstellen:** Unter *Einstellungen → Automatiken* gibt es den Schalter „Duschvorrat statt
  Temperatur“. Ist er an, stellen − und + auf „Zuhause“ Minuten Duschen ein (35–55 Min. bei 40 °C, 8 l pro Minute und
  vollem Speicher) statt Grad. Die Integration wählt dafür die niedrigste Solltemperatur, die reicht (41–54 °C), und
  schreibt sie an die Anlage. Neu dazu die Entitäten „Duschvorrat (Soll)“ und „Warmwasser als Duschvorrat einstellen“.
  (Idee aus dem Forum: 41 °C reichen manchen Haushalten, der Duschvorrat sagt aber mehr als die Temperatur.)
* **Energie: Vergleich mit dem Zeitraum davor:** Der neue Knopf neben dem CSV-Download zeigt in jeder Säule mit einem Strich,
  wie viel derselbe Tag der Vorwoche (Tag des Vormonats, Monat des Vorjahrs) brauchte, und oben die Veränderung, z. B.
  „+12 % gegenüber Vorwoche“. Gerechnet wird nur über abgeschlossene Tage, damit der angebrochene Tag nicht täuscht.
* **CSV mit Vergleich:** Ist der Vergleich an, hat die CSV-Datei eine Spalte mit dem Wert des Zeitraums davor.
* **Kachelwand:** Die vier Luft-Kacheln füllen am Computer ihre Karte neben dem Warmwasser (2 × 2), statt unten eine leere
  Fläche zu lassen.
* **Sollwerte einheitlich:** In den Raumkacheln steht „18°“ statt „18,0°“; eine Nachkommastelle nur, wo es eine gibt (18,5°).
* **Anlagenbild auf dem Handy größer:** Das Bild zeigt dort nur die Zeichnung (die Beschriftungen stehen ohnehin in den Kacheln
  darunter) und nutzt die Breite der Karte; etwa ein Fünftel größer.
* **Hinweis zur Uhr:** „Die Uhr der Anlage geht falsch“ nennt nur noch das Bedienpanel – in der Proxon-App lässt sich die Uhr
  nicht stellen (Rückmeldung aus dem Forum). Laut offizieller Registerliste geht es übers Netz nur mit Service-Berechtigung.
* **Energie: Werte als Tabelle:** Aufklappbar unter dem Diagramm je Teil und gesamt: Summe, Durchschnitt, niedrigster und
  höchster Tag (Monat) mit Datum.

### Neu in Version 1.1.0b2 (Beta)

* **Sicherheit: Namen werden nie zu HTML:** Die Seite „Proxon“ setzte Namen von Entitäten (und Auswahl-Optionen) ungeprüft
  in ihr HTML. Wer eine Entität umbenennen darf, hätte so Code in die Seite jedes Nutzers bringen können. Jetzt wird jeder
  Text aus Home Assistant vorher maskiert; ein Test prüft das mit einem präparierten Namen (aus dem HACS-Review). Für
  alle, die keine Beta nutzen, gibt es diese Korrektur allein als 1.0.1.
* **Kachelwand: Raum wieder schließen:** Ein zweiter Tipp auf einen geöffneten Raum schließt ihn wieder; die Details öffnet
  ein Tipp auf seinen Namen (mit „›“).

### Neu in Version 1.1.0b1 (Beta)

* **Drittes Design „Kachelwand“:** unter *Konfigurieren* wählbar neben Liquid Glass und Soft. Oben steht groß, ob alles läuft
  („Alles läuft.“, „Störung.“, „Filter wechseln.“) mit Betrieb, Stufe und Außentemperatur; die vier Lufttemperaturen als
  Kacheln; die Räume als Reihe von Kacheln in der Farbe ihrer Temperatur (kühl blaugrau bis warm bernstein) – ein Tipp öffnet
  den Raum mit − und +, ein zweiter seine Details. Zahlen und Überschriften in einer schmalen Schrift (Antonio, mit der
  Integration ausgeliefert, nichts wird nachgeladen), ein bernsteinfarbener Akzent, auf breiten Bildschirmen die Navigation
  links. Hell und dunkel.
* **CSV-Export im Tab „Energie“:** Der Knopf mit dem Pfeil lädt den gezeigten Zeitraum als CSV-Datei herunter, eine Zeile je
  Tag (Woche, Monat) oder Monat (Jahr) mit kWh von Kompressor, Lüftung, Warmwasser und der Summe. Auf Deutsch mit „;“ und
  Dezimalkomma, damit Excel und Numbers die Werte als Zahlen öffnen.
* **„Neu konfigurieren“:** Unter *Einstellungen → Geräte & Dienste → Proxon Control → ⋮* lassen sich Passwort, Verbindung
  und IP-Adresse (bzw. Adresse, Port und Schlüssel der Bridge) ändern, ohne die Integration zu löschen. Die Verbindung wird
  vor dem Speichern getestet; Entitäten und Verlauf bleiben.
* **Neue Räume ohne Neustart:** Ein Raum, den die Anlage erst nach dem Start meldet, bekommt beim nächsten Abruf sein
  Thermostat, seine Temperatur und sein Heizelement, und sein Gerät kommt in den gleichnamigen Bereich.
* **Lesbarer auf der Seite „Proxon“:** Hinweistexte und kleine Beschriftungen mit mindestens 4,5:1 Kontrast (vorher 2,7 bis
  3,8:1). Auf dem Handy stehen die vier Lufttemperaturen groß unter dem Anlagenbild statt winzig darin. Räume haben nur noch
  einen farbigen Rand, wenn ihr Heizelement heizt (orange) oder sie mehr als 1 °C unter dem Ziel liegen (blau). „Soft“ ist im
  Dunkeln heller und weicher und damit deutlich anders als Liquid Glass. Schalter federn nicht mehr über.
* **Symbole aus `icons.json`:** wie von Home Assistant empfohlen; sichtbar ändert sich nichts.
* **Bridge-Add-on 0.9.4:** mit denselben Korrekturen wie die Integration (nur fest eingetragene Debian-Dateien, kein
  angenommener Grundwert beim Stellen eines Raums).

### Neu in Version 1.0.0

Die erste stabile Version. Sie enthält alles aus 1.0.0b1 bis 1.0.0b5 (Abschnitte darunter), seit 1.0.0b5 unverändert.

**Wer von 0.24.0 kommt, sollte wissen:**

* **Neu:** Tab „Energie“ (Verbrauch, Kosten, Hochrechnung), zweites Design „Soft“, − und + statt Schieberegler,
  Nebenräume 14–26 °C wie in der Proxon-App, geschätzter Warmwasser-Verbrauch, eine Störung springt nicht mehr auf „OK“.
* **Entfernt:** die Dashboard-Bilder, die Aktion „Glas-Theme installieren“ (das Theme liegt als
  `themes/proxon_control.yaml` im Repository), vier ungeprüfte Sensoren und die Betriebsstunden des Heizstabs.
* **Geändert:** „Dashboard erstellen“ nur für Administratoren; das fertige Dashboard ist abgekündigt (entfällt in 2.0) –
  wer es nutzt, führt „Dashboard erstellen“ einmal aus. Eine Anlage pro Home Assistant.
* **Sicherheit:** Das Hilfsprogramm für den Weg über den Proxon-Server baut GitHub Actions aus dem Quelltext, mit
  Herkunftsnachweis; heruntergeladen werden nur fest eingetragene Debian-Dateien mit geprüfter Prüfsumme.

### Neu in Version 1.0.0b5 (Beta)

Änderungen aus dem Review für die Aufnahme in HACS:

* **Hilfsprogramm aus dem Quelltext gebaut:** Das Programm `bin/proxon-nabto-helper-linux-x86_64` (für den Weg über den
  Proxon-Server auf Home Assistant OS) baut jetzt GitHub Actions aus `helper/`, mit Herkunftsnachweis (prüfbar mit
  `gh attestation verify`).
* **Nur noch fest eingetragene Debian-Dateien:** Fehlte ein fest eingetragenes Debian-Paket, nahm die Integration bisher
  das neueste passende ohne Prüfsumme. Jetzt kommen genau diese Pakete von deb.debian.org oder unverändert aus
  snapshot.debian.org; passt die SHA-256-Prüfsumme nicht, bricht sie mit einer Meldung ab.
* **„Dashboard erstellen“ nur für Administratoren**, und die Integration schreibt keine Theme-Datei mehr in den
  Konfigurationsordner: Die Aktion „Glas-Theme installieren“ entfällt, das Theme des alten Dashboards liegt als
  `themes/proxon_control.yaml` im Repository (siehe README, Abschnitt zum alten Dashboard).

### Neu in Version 1.0.0b4 (Beta)

* **Lüftungsanlage wie gebaut:** Das Bild auf „Zuhause“ zeigt die Luftwege jetzt so, wie sie an der Anlage liegen: Hausseite
  links (Abluft oben, Zuluft unten), Außenseite rechts (Frischluft oben, Fortluft unten). Wärmepumpe und Ventilatoren sitzen
  auf Zuluft und Fortluft.

### Neu in Version 1.0.0b3 (Beta)

* **Nebenräume bis 26 °C:** wie in der Proxon-App 14–26 °C (bisher 14–24 °C). Über 24 °C bleibt der Grundwert bei 24 °C,
  die Verschiebung macht den Rest (+1 oder +2).
* **„Betriebsstunden Heizstab“ entfernt:** Der Zähler wird aus dem Warmwasser-Modul genauso gelesen wie die
  Betriebsstunden des Warmwasser-Kompressors, die an echten Anlagen unmöglich hohe Werte zeigten (mehr Stunden, als die
  Anlage alt ist). Solange das nicht geklärt ist, gibt es keinen Sensor; der Wert steht weiter in der Diagnose. Der Sensor
  verschwindet beim Start. „Heizstab Laufzeit heute“ zählt die Integration selbst und bleibt.

### Neu in Version 1.0.0b2 (Beta)

Korrekturen aus dem ersten Test der Beta an einer echten Anlage.

* **Nebenräume auf 14 °C:** In 1.0.0b1 ließ sich ein Nebenraum nicht mehr als 3 °C von seinem Grundwert entfernt stellen
  (bei Grundwert 21 °C also nicht auf 14 °C): Die Anlage nimmt die Verschiebung nur von −3 bis +3 °C an und behielt die
  alte. Jetzt wird wie in der Proxon-App der Grundwert des Raums (14–24 °C) verschoben, die Verschiebung bleibt, wo es geht.
* **Geschätzter Warmwasser-Verbrauch ab dem ersten Tag:** Der neue Zähler begann bei 0 und kannte nicht, was die
  Warmwasser-Wärmepumpe und der Heizstab am Tag der Installation schon gelaufen waren (Tab „Energie“: 0,00 kWh). Ein Zähler,
  der noch nichts gezählt hat, übernimmt jetzt beim Start die Laufzeit von heute × Nennleistung – auch bei der schon
  installierten 1.0.0b1. Frühere Tage bleiben leer, die Laufzeit kennt die Integration nur für heute und gestern.

### Neu in Version 1.0.0b1 (Beta)

Die erste Beta von 1.0: zwei Wochen Test, bis dahin nur noch Fehlerkorrekturen, dann 1.0.0.

* **Installieren und zurück:** In HACS bei Proxon Control ⋮ → *Erneut herunterladen* → Version 1.0.0b1 wählen. Zurück
  zu 0.24.0 genauso; Einstellungen und Räume bleiben erhalten, die entfernten Entitäten legt 0.24.0 wieder an.
* **Wer das alte Dashboard nutzt:** nach dem Update die Aktion „Dashboard erstellen“ einmal ausführen, damit die leeren
  Bildkarten verschwinden (siehe „Dashboard-Bilder entfernt“).


* **Keine Schieberegler mehr in den Einstellungen:** Jeder Zahlenwert auf der Seite „Proxon“ hat − und +; gedrückt halten
  wiederholt, nach kurzer Zeit schneller. Erklärung und erlaubter Bereich stehen unter der Zeile.
* **Fertiges Dashboard abgekündigt:** Die Seite „Proxon“ ersetzt das Dashboard „Proxon Control“. Es funktioniert bis
  Version 2.0 weiter; solange es existiert, steht ein Hinweis unter *Einstellungen → Reparaturen*.
* **Dashboard-Bilder entfernt:** Die vier Bilder (Anlage, Warmwasser, Haus, Grundriss) und die Option
  „Dashboard-Bilder“ hell/dunkel entfallen; die Seite „Proxon“ zeigt all das selbst. Die Bild-Entitäten werden beim Start
  gelöscht. Das alte Dashboard funktioniert weiter, aber ohne die Bilder und ohne den Tab „Haus“: die Aktion
  „Dashboard erstellen“ noch einmal ausführen, dann ist es ohne die leeren Bildkarten neu geschrieben.
* **Eine Anlage pro Home Assistant:** Eine zweite Anlage lässt sich nicht mehr hinzufügen (bei einer so zentralen Einheit wie
  der Heizung kommt die Unterstützung mehrerer Anlagen frühestens in einem späteren Release). Eine schon eingerichtete
  zweite Anlage bleibt bestehen.
* **Lüftungsstufe mit vier Tasten:** Im Sheet der Lüftungsanlage wählt man die Stufe mit „1 2 3 4“ statt mit einem
  Schieberegler; im ECO-Komfortbetrieb und während der Intensivlüftung sind die Tasten gesperrt.
* **Störung springt nicht mehr auf „OK“:** Die Anlage meldet eine bestehende Störung nur ab und zu (am echten Gerät etwa
  alle 10 Minuten für 30–90 Sekunden). Die Störung gilt jetzt, bis die Anlage 15 Minuten lang keine mehr gemeldet hat – für Sensor, Hinweis
  unter *Reparaturen* und die Seite „Proxon“. Das Attribut `last_fault` zeigt die zuletzt gemeldeten Fehlerwörter mit Zeit,
  und jede neue Störung steht mit ihren Fehlerwörtern im Log.
* **„Alle Werte“ auf dem Handy scrollbar:** Lange Sheets ließen sich per Touch nicht scrollen. Jetzt scrollt die Liste; zum
  Schließen zieht man am Griff oder am Titel nach unten.
* **Alter Raum löschbar:** Ein Raum, den die Anlage nicht mehr meldet, lässt sich auf seiner Geräteseite löschen.
* **Qualitätsstufen Bronze und Silber erfüllt:** Selbsteinschätzung in `docs/quality-scale.md`; Testabdeckung 96 % (die Tests
  auf GitHub schlagen unter 95 % fehl), neue Tests für den Weg über den Proxon-Server und die Verbindungsfehler; Änderungen
  gehen je Plattform einzeln an die Anlage (`PARALLEL_UPDATES`).
* **Neuer Tab „Energie“ auf der Seite „Proxon“:** Säulendiagramm des Verbrauchs, gestapelt aus Kompressor, Lüftung und
  Warmwasser, je Tag (Woche, Monat) oder je Monat (Jahr), mit Kosten und Hochrechnung; „‹ ›“ blättert zu früheren Zeiträumen
  (aus der Statistik von Home Assistant); ein Tipp auf eine Säule zeigt ihre Werte. Dazu Leistung jetzt und Laufzeiten von heute. Auf dem Handy ist „Energie“ der mittlere Tab in der Leiste unten.
* **Korrekturen aus dem Review vor der Beta:** Der Energie-Tab holt die Werte des laufenden Zeitraums stündlich neu (eine
  über Nacht offene Seite zeigte den Vortag sonst unvollständig), ordnet Tage und Monate nach der Zeitzone von Home
  Assistant statt der des Geräts, sagt bei einer gescheiterten Statistik-Abfrage, dass sie gescheitert ist (statt „keine
  Werte“), und rechnet Kosten mit dem Preis ihrer Zeit (Kosten-Sensor), den festen Preis nur für die Zeit davor. Ein Raum
  wird nicht mehr gegen einen angenommenen Grundwert von 20 °C gestellt, wenn sein eigener fehlt, und ein Raum-Gerät lässt
  sich nur mit einer frischen Antwort der Anlage löschen.
* **Raumtemperaturen wie in der Proxon-App:** Die Nebenräume lassen sich auf 14–24 °C stellen (das Wohnzimmer wie bisher
  10–30 °C). Bisher erlaubte die Integration nur ±3 °C um den Grundwert des Raums, bei einem Grundwert von 21 °C also
  18–24 °C – nach unten enger als die App.
* **Warmwasser-Speicher in Wasserfarbe:** Das Wasser im Speicher auf „Zuhause“ ist blau (unten tiefer, oben heller) statt
  orange, in beiden Designs, hell und dunkel; die Temperaturen stehen wie bisher als Zahlen daneben.
* **Zweites Design „Soft“ für die Seite „Proxon“:** unter *Konfigurieren* wählbar neben Liquid Glass – erhabene Karten
  und gedrückte Knöpfe, Schalter und Tasten auf einer ruhigen Fläche (angelehnt an Neumorphismus), mit vollem Textkontrast,
  feiner Kante und farbigen Zuständen; hell und dunkel. Nur Farben und Schatten ändern sich, keine Funktionen.
* **Kostenübersicht im Tab „Energie“:** bisherige Kosten für heute, diese Woche, diesen Monat und dieses Jahr und die
  voraussichtlichen für Monat und Jahr (Hochrechnung), dazu der Schnitt pro Monat und der Anteil des Warmwassers. Mit einem
  festen Strompreis werden die Kosten aller Zeiträume aus dem Verbrauch gerechnet (auch rückwirkend); mit einem
  Preis-Sensor aus den Kosten-Sensoren. Ohne Strompreis ein Hinweis, wo er eingetragen wird.
* **Warmwasser-Verbrauch geschätzt:** Die Anlage misst das Warmwasser-Modul nicht. Neue Sensoren schätzen Leistung und
  Energie von Warmwasser-Wärmepumpe und Heizstab aus ihrer Laufzeit und der Leistung laut Datenblatt T300 (430 W, 1500 W;
  unter *Konfigurieren* änderbar, z. B. 4500 oder 9000 W für BOOST). Für das Energie-Dashboard geeignet, mit „geschätzt“ im Namen.
* **Entitäten aufgeräumt vor 1.0:**
  * Neue Anzeigenamen (bestehende Entitäts-IDs bleiben): „Kompressor-Auslastung“ (statt „Kompressor-Leistung“ in %),
    „Legionellenschutz Status“, „Heizstab freigegeben“ und „Heizstab bis“ (statt „E-Heizstab / Boost“), „Kühlung
    freigegeben“, „Legionellenschaltung der Anlage“.
  * Entfernt (alle standardmäßig aus): „T14 Sauggas (ungeprüft)“, „Betriebsstunden Warmwasser-Kompressor (ungeprüft)“,
    „Status Kompressor“, „Status Ventilatoren“. Vorhandene verschwinden beim Start; die Werte stehen weiter in der Diagnose.
* **Vorbereitung auf 1.0:** Gespeicherte Einstellungen bekommen einen Migrationsschritt; Tests halten Entitäten, Aktionen,
  Optionen und Vorlagen fest und öffnen die Seite „Proxon“ in einem echten Browser (dabei gefunden und behoben: eine Ansicht
  konnte nach dem Tab-Wechsel ein paar Pixel verschoben stehen bleiben).

### Neu in Version 0.24.0

* **Sollwerte mit − und + statt Wischen:** Auf der Seite „Proxon“ war die ganze Warmwasser-Karte ein Schieberegler –
  ein leicht schräges Wischen beim Scrollen auf dem Handy hat die Warmwasser-Solltemperatur verstellt (z. B. auf 52 oder
  55 °C). Jetzt ändern Warmwasser-Karte, ihr Sheet und die Einstellungen den Sollwert nur mit − und + (1 °C je Tipp,
  mehrere Tipps werden einmal gesendet). Die Raum-Kacheln und ihre Sheets genauso, in Schritten des Thermostats. Ein
  Tipp auf die Karte oder Kachel öffnet wie bisher die Details.
* **Eingeschaltete Funktionen in der Statuszeile:** Oben auf „Zuhause“ steht jede eingeschaltete Funktion als kleine
  Kapsel neben Außentemperatur und Betrieb – mit dem Wichtigsten in wenigen Wörtern, z. B. „Urlaub ab So., 16:52“,
  „Legionellenschutz So., 14:00“ oder „Sommer/Winter Winter“. Arbeitet eine Funktion gerade, ist sie farbig hinterlegt
  und hat einen pulsierenden Punkt. Ein Tipp öffnet ihre Einstellung. Bisher erschien eine Funktion nur, während sie
  heizte oder kühlte, und dann als große Karte mit Schalter.
* **Hinweise im Design der Seite:** Wird eine Aktion abgelehnt – z. B. PV-Überschuss ohne gewählten Sensor –, erscheint
  der Hinweis unten auf der Seite wie der Hinweis zur Urlaubsplanung, nicht mehr als Fehlermeldung von Home Assistant.

### Neu in Version 0.23.1

* **Seite „Proxon“, Tab „Einstellungen“:** Eine lange Kurzinfo in der Liste (z. B. das Wochenprogramm mit zwei Phasen)
  machte ihre Zeile breiter als die Liste, so dass sie über den Bereich daneben ragte. Jetzt bleibt die Zeile in der
  Liste, und die Kurzinfo endet mit „…“.

### Neu in Version 0.23.0

* **Seite „Proxon“, Tab „Einstellungen“ neu geordnet:** Wie die Einstellungen auf iPad und Mac stehen links die Bereiche
  (Lüftung, Wochenprogramm, Urlaub, Warmwasser, Automatiken, Nachtabsenkung), jeder mit Symbol und einer Kurzinfo –
  z. B. die Messwerte von jetzt, der geplante Urlaub, die Solltemperatur oder wie viele Automatiken laufen. Rechts steht
  nur der gewählte Bereich. Auf dem Handy erscheint zuerst die Liste, ein Tipp öffnet den Bereich, „‹ Einstellungen“
  (oder ein zweiter Tipp auf den Tab) führt zurück.
* **Automatiken zusammengefasst:** Warmwasser-Boost, PV-Überschuss und günstiger Strom, Legionellenschutz,
  Nachtkühlung und Sommer/Winter stehen in einem Bereich; jede Zeile zeigt Status und Schalter, die Grenzwerte klappen
  erst beim Antippen auf.
* **Tabs unten auf dem Handy:** „Zuhause“ und „Einstellungen“ sitzen auf schmalen Bildschirmen in einer Leiste am
  unteren Rand, wo der Daumen hinkommt. Die Seite hält oben Abstand zur Statusleiste (in der Companion-App lag die
  Kopfzeile bisher darunter).
* **Grenzwert Feuchte und CO₂ mit dem Wert von jetzt:** Unter beiden Grenzwerten steht die aktuelle Messung, und eine
  Markierung auf dem Schieberegler zeigt, wo sie liegt (CO₂ nur, wenn ein Fühler Werte liefert).

### Neu in Version 0.22.2

* **Schalter auf der Seite „Proxon“:** Ein Schalter springt beim Tippen sofort um und zeigt „wird eingeschaltet …“, bis
  die Anlage es bestätigt; weitere Tipps werden solange ignoriert. Bisher zeigte er bis zur Bestätigung den alten Zustand –
  beim Urlaubsmodus, der viele Werte schreibt und an einer echten Anlage eine Weile braucht, schaltete ein zweites Tippen
  ihn wieder zurück.
* **Urlaubsmodus nur mit Abreise und Rückkehr:** Auf der Seite „Proxon“ lässt er sich erst einschalten, wenn Abreise und
  Rückkehr eingetragen sind (Rückkehr in der Zukunft, nach der Abreise); sonst ein Hinweis, und das fehlende Feld ist
  gleich ausgewählt. Automationen und die Urlaubs-Vorlagen schalten weiter wie bisher.
* **Nach einem Update lädt der Browser sicher die neue Seite** (bisher konnte er die alte behalten, so dass z. B. die
  Korrektur aus 0.22.1 nicht ankam). Unten im Tab „Einstellungen“ steht jetzt die installierte Version.

### Neu in Version 0.22.1

* **Seite „Proxon“, Tab „Einstellungen“:** Auf breiten Bildschirmen überlappten sich die Abschnitte – lange
  Tageszusammenfassungen im Wochenprogramm schoben die Karte unter die Spalte daneben („Urlaub“). Jetzt bleibt jeder
  Abschnitt in seiner Spalte, und die Phasen eines Tages stehen vollständig unter dem Wochentag.

### Neu in Version 0.22.0: eigene Seite „Proxon“, Legionellenschutz planen

* **Neue Seite „Proxon“ in der Seitenleiste** – eine eigene Oberfläche im „Liquid Glass“-Look (durchscheinende Flächen,
  hell und dunkel wie Home Assistant), die nach dem Update ohne weiteres Zutun erscheint:
  * **Zuhause:** oben Außentemperatur, Betrieb und „Alles in Ordnung“ (oder Störung / Filter); darunter eine Karte für
    jede Funktion, die *gerade läuft* (Urlaubsmodus, PV-Überschuss, günstiger Strom, Warmwasser-Boost,
    Legionellenschutz, Nachtkühlung) – ihr Schalter beendet sie, mit „Rückgängig“.
  * **Lüftungsanlage im Schnitt:** vier Luftkanäle, eingefärbt nach ihren Temperaturen, die Luft strömt je nach Stufe,
    die Lüfter drehen nach ihrer Drehzahl, die Wärmepumpe zeigt, ob sie heizt, kühlt oder aus ist; Kompressor,
    Wärmerückgewinnung, CO₂ und Feuchte darunter. Direkter Schalter für die **Intensivlüftung** mit Restzeit. Antippen:
    Stufe (rastet ein; im ECO-Komfortbetrieb ausgegraut, da regelt die Anlage selbst), Betriebsart, „Alle Werte“.
  * **Warmwasser als großer Speicher:** 300 Liter mit Wasserstand und Schichten, die Fühler an ihrer Stelle, daneben
    Liter warmes Wasser, Duschvorrat und Temperatur; das Soll lässt sich direkt auf der Karte ziehen.
  * **Räume nach Geschossen:** Temperatur, Soll (zur Seite ziehen, rastet ein), Heizpanel; darüber der Schalter
    „Wärmeelemente aller Räume“ (Rückgängig stellt jeden Raum wieder so ein, wie er war).
  * **„Alle Werte“** bei Lüftung und Warmwasser: jede Entität dieses Teils, gruppiert und live, antippen zeigt den
    Verlauf; dazu „Gerät in Home Assistant öffnen“.
  * **Tab „Einstellungen“:** Lüftung (Grenzwerte mit Erklärung), Wochenprogramm (pro Tag drei Phasen, Montag kopieren),
    Urlaub, Warmwasser, Warmwasser-Boost, PV-Überschuss und günstiger Strom, Legionellenschutz, Nachtkühlung,
    Sommer/Winter automatisch, Nachtabsenkung – jeweils mit dem, was die Funktion gerade tut.
  * Bewegung wie bei Apple: Federn, Ziehen mit Schwung, nichts davon mit „Bewegung reduzieren“.
* **Das fertige Dashboard heißt jetzt „Proxon Control“** (ein bestehendes „Proxon“ wird beim Start umbenannt, ein selbst
  gewählter Titel bleibt), damit „Proxon“ nicht zweimal in der Seitenleiste steht.
* **Legionellenschutz planen:** neuer Schalter mit Wochentag und Uhrzeit – heizt jede Woche dann auf 60 °C, mit oder
  ohne Sonne (ausgelassen, wenn das Wasser am Tag davor schon so heiß war). Nur eine der beiden Varianten ist an.
* **Ohne Sensor kein stilles Nichtstun mehr:** „Warmwasser mit PV-Überschuss“ und „Legionellenschutz mit Sonne“ lassen
  sich ohne Überschuss-Sensor nicht einschalten, „Warmwasser mit günstigem Strom“ nicht ohne Strompreis-Sensor oder mit
  festem Preis – eine Meldung sagt, wo der Sensor gewählt wird.

### Neu in Version 0.21.0: Urlaubsplan, Wärmeelemente aller Räume

* **Urlaubsplan:** Am Gerät Proxon gibt es **„Urlaubsplan: Abreise“** und **„Urlaubsplan: Rückkehr“** (Datum und
  Uhrzeit). Zur Abreise geht der Urlaubsmodus selbst an, vor der Rückkehr wieder aus – so viele Stunden vorher, wie unter
  **„Urlaubsplan: vor der Rückkehr aufwärmen“** eingestellt (voreingestellt 6), damit Haus und Wasser warm sind. Danach ist
  der Plan gelöscht. Wer früher zurückkommt und den Urlaubsmodus selbst ausschaltet, beendet den Plan damit ebenfalls.
  Der Knopf **„Urlaubsplan löschen“** nimmt einen Plan zurück, bevor er beginnt. Am Schalter „Urlaubsmodus“ zeigen die
  Attribute `plan_on_at` und `plan_off_at`, wann er schaltet. Geprüft wird einmal pro Minute.
* **Wärmeelemente aller Räume:** ein Schalter, der die Wärmeelemente aller Räume auf einmal freigibt oder sperrt (z. B.
  im Frühjahr). Er ist an, wenn alle freigegeben sind; die Attribute zeigen, welche Räume an und aus sind. Geschrieben
  werden nur die Räume, die anders stehen – wie beim Umschalten im Thermostat des Raums. (Idee aus ha-lan-proxon 2.8.1.)
* **Dashboard:** Auf „Zuhause“ stehen Abreise und Rückkehr direkt beim Urlaubsmodus und der Schalter für alle
  Wärmeelemente über den Räumen; unter *Einstellungen* der ganze Urlaubsplan. Zum Übernehmen „Dashboard erstellen“
  ausführen.

### Neu in Version 0.20.1

* **Knopf „Uhr der Anlage stellen“ entfernt:** Die Anlage lässt das Stellen ihrer Uhr über das Netz nicht zu (sie antwortet
  mit `NP_E_NO_ACCESS`). Der Knopf verschwindet beim Start von selbst. Die Uhr bitte am Bedienpanel oder in der Proxon-App
  stellen; der Hinweis unter *Reparaturen* sagt wieder genau das.

### Neu in Version 0.20.0: Uhr stellen, Legionellen-Hinweis, Haus-Tab, Keller

* **Uhr der Anlage stellen:** Der Knopf **„Uhr der Anlage stellen“** (unter *Konfiguration* des Geräts) überträgt Datum und
  Uhrzeit von Home Assistant auf die Anlage. Geschrieben wird nur, was abweicht; kurz vor einem Minutenwechsel wartet er die
  neue Minute ab. Wichtig, weil Wochenprogramm und Nachtabsenkung nach der Uhr der Anlage laufen. Der Hinweis „Die Uhr der
  Anlage geht falsch“ unter *Reparaturen* verweist jetzt auf den Knopf.
* **Hinweis zum Legionellenschutz:** War das Warmwasser 7 Tage lang nicht mindestens 60 °C heiß und ist weder die
  Legionellenschaltung der Anlage noch „Legionellenschutz mit Sonne“ eingeschaltet, erscheint ein Hinweis unter
  *Einstellungen → Reparaturen*. Er verschwindet von selbst, sobald eine der beiden eingeschaltet ist oder das Wasser heiß
  genug war. Besonders wichtig mit einer Zirkulationspumpe. Die 7 Tage zählen ab dem Update.
* **Legionellenschutz mit Sonne – Uhrzeit ohne Sonne:** Kam eine Woche lang keine Sonne, heizt er jetzt nicht mehr zu
  der Minute, in der die Woche um ist (das konnte mitten in der Nacht sein), sondern an diesem Tag zu einer wählbaren
  Uhrzeit: **„Legionellenschutz: ohne Sonne um“**, voreingestellt 13:00 (mittags reicht oft noch etwas Sonne; nachts
  passt für einen günstigen Nachttarif). Im Dashboard unter *Optimierung → Legionellenschutz mit Sonne*.
* **Neuer Tab „Haus“** im Dashboard: oben der Grundriss (alle Geschosse), darunter das gezeichnete Haus; jeder Raum
  gefärbt nach Ist gegenüber Soll, antippen öffnet seinen Thermostat. Zum Übernehmen „Dashboard erstellen“ ausführen.
* **Keller:** Unter *Proxon Control → Konfigurieren* gibt es **„Räume im Keller“**. Räume mit Namen wie Keller,
  Hobbyraum oder Werkstatt werden dort vorausgewählt. Kellerräume stehen auf der Startseite unter eigener Überschrift und im
  Grundriss als drittes Geschoss (im gezeichneten Haus nicht).
* **Fester Strompreis hat Vorrang:** Ist ein fester Preis eingetragen, gilt er für alle Kosten; ein Strompreis-Sensor wird
  dann ganz ignoriert (auch für „Warmwasser mit günstigem Strom“, ein fester Tarif hat keine günstigen Stunden).
* **Korrekturen aus den Diagnosedateien dreier Anlagen** (danke an alle, die eine geschickt haben):
  * „Wärmebedarf“ der Räume (zu kalt / passt / wärmer) kommt jetzt nur aus Ist gegenüber Soll. Der „LED“-Wert der
    Raumbedienteile ist das am Bedienteil eingestellte Soll, kein Wärmebedarf.
  * **„Betriebsstunden Warmwasser-Kompressor“** (auf allen Anlagen etwa doppelt so viele Stunden wie die ganze Anlage) und
    **„T14 Sauggas“** sind standardmäßig ausgeblendet und tragen „(ungeprüft)“ im Namen. Sie lassen sich unter den
    Entitäten wieder einblenden.

### Neu in Version 0.19.0: Dashboard im Bento-Look

* **Theme „Proxon Bento“** mit hellem und dunklem Modus: helle, stark gerundete Kacheln mit grünem Akzent, nachts
  Graphit. Es folgt automatisch dem Hell/Dunkel des Geräts; im Profil lässt es sich fest wählen (z. B. für ein
  Wandtablet). „Proxon Glas“ bleibt zur Auswahl im Profil. „Dashboard erstellen“ installiert die Themes selbst; die Bilder
  folgen jetzt ebenfalls dem Gerät (die frühere feste Einstellung „dunkel“ wird dabei zurückgesetzt).
* **Startseite „Zuhause“ neu:**
  * oben die wichtigsten Werte in einer Reihe: Außen, Innen und Warmwasser mit dem Verlauf des letzten Tages, die
    Leistung jetzt (auf dem Handy zu zweit),
  * die Lüftung (Stufe, Betriebsart, Intensivlüftung, Urlaubsmodus, Zeitprogramm) und die Automatiken mit ihrem Status,
  * **jeder Raum als eigene Kachel:** die Temperatur groß, das Soll mit − / +, das Heizelement; antippen öffnet den
    Thermostat,
  * die Anlage, Warmwasser kurz und die Luft.

  Grundriss und gezeichnetes Haus stehen nicht mehr auf der Startseite (die Bilder gibt es weiter als Entitäten).
* Die Aktion „Glas-Theme installieren“ heißt jetzt „Dashboard-Theme installieren“ (der Name für Automationen bleibt
  `install_glass_theme`).

Zum Übernehmen nach dem Update „Dashboard erstellen“ ausführen.

### Neu in Version 0.18.0

* **Zeitprogramm global an/aus:** Der Schalter **„Zeitprogramm Lüftung“** schaltet das ganze Wochenprogramm der Lüftung ein
  oder aus (wie „Zeitprogramm An/Aus“ am Bedienteil); die eingestellten Phasen bleiben dabei erhalten. Er ersetzt die
  bisherige reine Anzeige „Zeitprogramm aktiv“, die beim Start entfernt wird. Im Dashboard unter *Einstellungen →
  Wochenprogramm Lüftung*. (Geschrieben wie die übrigen Werte des Zeitprogramms; bitte einmal am Bedienteil oder in der App
  prüfen, ob das Umschalten ankommt.)
* **Jahres-Hochrechnung nach Jahreszeit:** Lüftung und Elektronik werden gleichmäßig hochgerechnet, der Kompressor nach dem
  typischen Heizbedarf jedes Monats (Heizgradtage eines durchschnittlichen deutschen Jahres) gewichtet. Ein paar gezählte
  Wintertage ergeben so kein ganzes Jahr Winter mehr. Die Kosten fürs Jahr: diese Energie zum bisherigen Durchschnittspreis.
  Die Hochrechnung für den Monat bleibt linear.
* **Dashboard:** Auf „Zuhause“ steht das Bild der Anlage so groß wie das Haus darunter. Zum Übernehmen „Dashboard
  erstellen“ noch einmal ausführen.

### Neu in Version 0.17.1

* **Fester Strompreis:** Unter *Geräte & Dienste → Proxon Control → Konfigurieren* lässt sich ein fester Preis in ct/kWh
  eintragen (z. B. 32,5). Damit gibt es die Stromkosten (gesamt, heute, Woche, Monat, Jahr, Hochrechnung) auch ohne
  dynamischen Tarif. Ist zusätzlich ein Strompreis-Sensor gewählt, zählt der Sensor. Die Kosten zählen ab dem Eintragen.
* **Leistung jetzt im Dashboard:** im Strom-Tab ganz oben (gesamt mit der letzten Stunde, Kompressor, Lüftung und
  Elektronik) und auf „Zuhause“ bei den Temperaturen. Zum Übernehmen „Dashboard erstellen“ noch einmal ausführen.

### Neu in Version 0.17.0: Dashboard nach Aufgaben, Kosten und Hochrechnung

* **Das fertige Dashboard in fünf Tabs**, je einer für eine Aufgabe:
  1. **Zuhause:** Lüftung bedienen (Stufe, Betriebsart, Intensivlüftung, Urlaubsmodus), Warmwasser kurz, jeder Raum mit
     Soll +/− und der Kurve der letzten 24 Stunden, Grundriss und gezeichnetes Haus, die wichtigsten Temperaturen und die
     Anlage. Auf dem Handy zuerst das Hausfoto (oder der Grundriss).
  2. **Warmwasser:** der T300 im Schnitt, alles zum Einstellen, was die Automatiken gerade tun.
  3. **Optimierung:** jede Automatik (Solar/günstiger Strom, Boost, Legionellenschutz mit Sonne, Nachtkühlung,
     Sommer/Winter, Nachtabsenkung) mit Schalter, Status und Grenzwerten.
  4. **Strom:** Verbrauch und Kosten nach Zeitraum, Aufteilung Kompressor / Lüftung und Elektronik, Hochrechnung, Balken
     pro Tag und Monat, Laufzeiten.
  5. **Einstellungen:** Lüftungs-Grenzwerte, Wochenprogramm, Wärmeelemente, Werte der Anlage, Diagnose.

  Der bisherige Tab „Haus“ entfällt (das gezeichnete Haus steht jetzt auf „Zuhause“).
* **„Dashboard erstellen“ legt das Dashboard selbst an:** Die Aktion legt das Dashboard **„Proxon“** in der Seitenleiste an
  (`/proxon-dashboard`) und schreibt es bei jedem weiteren Aufruf neu – Kopieren und Einfügen entfällt. Achtung: Was darin von
  Hand geändert wurde, wird dabei ersetzt. Wer lieber selbst einfügt, wählt die Option „Nur zum Einfügen“ (wie bisher).
  Dein bisheriges, selbst eingefügtes Dashboard bleibt unverändert; es kann gelöscht werden, wenn „Proxon“ passt.
* **Stromkosten heute, diese Woche, diesen Monat und dieses Jahr** (mit Strompreis-Sensor in den Optionen).
* **Hochrechnung** für diesen Monat und dieses Jahr, für Verbrauch und Kosten: Was bisher gezählt wurde, im gleichen Tempo
  auf den ganzen Zeitraum hochgerechnet. Sie erscheint nach 12 Stunden (Monat) bzw. 3 Tagen (Jahr) Zählzeit; ist erst
  mitten im Zeitraum mitgezählt worden, wird ab da gerechnet. Eine Schätzung: Das Wetter des restlichen Zeitraums
  entscheidet.

### Neu in Version 0.16.0: Energieverbrauch nach Zeitraum

* **Verbrauch heute, diese Woche, diesen Monat und dieses Jahr** als eigene Sensoren, jeweils für
  * den **gesamten** Verbrauch der Anlage,
  * den **Kompressor** (die Wärmepumpe der Lüftungsanlage: Heizen und Kühlen der Zuluft),
  * **Lüftung und Elektronik** (neu auch als fortlaufender Zähler „… gesamt“).

  Gesamt ist Kompressor plus Lüftung und Elektronik. Der Warmwasserspeicher T300 meldet keine Leistung und ist nicht
  enthalten. Die Zeiträume richten sich nach der Ortszeit (die Woche beginnt am Montag) und fangen jeweils wieder bei 0 an;
  nach einem Neustart zählen sie weiter. Direkt nach dem Update beginnen sie bei 0, die Kacheln im Energie-Tab zeigen
  weiterhin die Werte aus der Statistik von Home Assistant.
* Die fortlaufenden Zähler heißen jetzt „Energieverbrauch gesamt“ und „Energieverbrauch Kompressor gesamt“ (nur der
  angezeigte Name; Entity-IDs, Automationen und Dashboards bleiben gleich).
* Energie-Tab: Die Balken pro Tag zeigen zusätzlich Lüftung und Elektronik (Dashboard neu erstellen).

### Neu in Version 0.15.2

* **Diagnose ohne IP-Adresse:** Die IP-Adresse der Anlage (und das Hausfoto) werden aus dem Diagnose-Download entfernt.
  Bisher blieb die eingetragene Heimnetz-Adresse darin stehen. Wer schon eine Diagnosedatei öffentlich geteilt hat:
  Es ist nur die interne Adresse im Heimnetz, von außen nicht erreichbar.
* **FWT 3.0 (Firmware 12):** Mit der Diagnose einer FWT 3.0 geprüft: Werte, Räume und Verbindung im Heimnetz passen. Die
  Raumpanels melden dort im LED-Feld einen anderen Wert als die FWT 2.0; ob ein Raum zu kalt ist, wird dann wie beim
  Wohnzimmer aus Temperatur und Soll bestimmt.

### Neu in Version 0.15.1: Nur lesen

* **Option „Nur lesen“** (beigetragen von NicerDicerPro): Alle Werte werden wie gewohnt gelesen, aber Home Assistant ändert nichts an der
  Anlage. Jede Änderung wird mit einer Meldung abgelehnt, die automatischen Funktionen bleiben untätig. Einzuschalten unter *Geräte &
  Dienste → Proxon Control → Konfigurieren*. Mehr unter „Nur lesen“ weiter unten.
* Hinweis für Home Assistant in Docker Desktop: dort die IP-Adresse der Anlage eintragen (siehe Fehlersuche).

### Neu in Version 0.15.0: Duschvorrat, Legionellenschutz mit Sonne, Energie-Tab

* **Duschvorrat** (Sensor, auch im T300-Bild): Für wie viele Minuten Duschen das Warmwasser noch reicht (40 °C an der
  Brause, 8 Liter pro Minute), in 5-Minuten-Schritten. Gerechnet aus den Fühlern Mitte und unten: die obere Hälfte des
  Speichers mit der Temperatur in der Mitte, die untere mit der unten; nur Wasser über 40 °C zählt. Eine Schätzung, denn der
  Speicher hat oben keinen Fühler.
* **Legionellenschutz mit Sonne** (Schalter, Status-Sensor): Einmal pro Woche muss das Warmwasser auf 60 °C. Statt der
  eigenen Legionellenschaltung der Anlage (feste Uhrzeit, oft mit Netzstrom) heizt der Heizstab an einem Tag mit
  Solarüberschuss:
  * Ab dem 5. Tag nach dem letzten Mal wird auf Sonne gewartet. Der Überschuss muss 10 Minuten über der Schwelle von
    „Solar-Warmwasser“ liegen.
  * Nach 7 Tagen heizt er trotzdem.
  * Dafür wird der Heizstab-Sollwert auf 60 °C gesetzt und der Heizstab eingeschaltet. Fertig ist er, wenn die Mitte 60 °C
    erreicht, spätestens nach 4 Stunden (dann neuer Versuch nach 12 Stunden). Danach werden Sollwert und Heizstab wieder
    wie vorher eingestellt.
  * Wird das Wasser von allein so heiß, zählt das auch.
  * Pause im Urlaubsmodus.
  * Solange der Schalter an ist, ist die Legionellenschaltung der Anlage aus; beim Ausschalten wird sie wieder eingeschaltet,
    wenn sie vorher an war.
* **Stromkosten** (Sensor, nur wenn in den Optionen ein Strompreis-Sensor gewählt ist): Was die Anlage gekostet hat,
  aufsummiert aus Leistung × Preis im jeweiligen Moment.
* **Neuer Dashboard-Tab „Energie“** im Glas-Design:
  * Verbrauch und Kosten heute, diese Woche, diesen Monat und dieses Jahr,
  * Balken pro Tag (30 Tage) und pro Monat,
  * die Leistung der letzten 24 Stunden,
  * Laufzeiten und Kompressor-Starts pro Tag.

  Die Balken füllen sich mit der Zeit: Home Assistant legt die Tageswerte stündlich an. Zum Übernehmen das Dashboard neu
  erstellen (Aktion „Dashboard erstellen“ und den Inhalt im Raw-Konfigurationseditor ersetzen).

### Neu in Version 0.14.1

* **Wärmerückgewinnung bleibt nach einem Neustart erhalten.** Der Sensor kann nur messen, wenn der Kompressor steht (sonst
  wärmt die Wärmepumpe die Zuluft mit). Im Winter läuft er fast durchgehend, deshalb blieb der Sensor nach einem Neustart von
  Home Assistant (z. B. nach einem Update) lange leer. Jetzt wird der letzte Messwert samt Zeitpunkt übernommen. Ob gerade
  gemessen werden kann, zeigt das Attribut `measuring_now`.

### Neu in Version 0.14.0: Glas-Dashboard mit Grundriss

![Startseite auf Tablet und Computer](docs/dashboard-glass.png)

* **Startseite auf Tablet und Computer** (ab 1024 px Breite) als Bedientafel:
  * links Außentemperatur mit Verlauf, Zu-, Ab- und Fortluft, Strom heute, Leistung, Wärmerückgewinnung und Filter,
  * in der Mitte der **Grundriss von oben**,
  * rechts der T300 mit Solltemperatur,
  * darunter die Funktionen als große Kacheln und die Räume mit ihren Kurven.

  Ist weniger Platz, ordnen sich die Abschnitte selbst um (drei oder zwei Spalten).
* **Der Grundriss ist schematisch gezeichnet**, nicht dein echter Grundriss: Größe, Boden (Holz, Fliesen, Stein) und Möbel jedes Raums
  ergeben sich aus seinem Namen (Wohnzimmer mit Sofa und Esstisch, Schlafzimmer mit Bett, Bad mit Wanne …), dazu Wände mit Türen und
  Fenstern, Erd- und Obergeschoss untereinander. Auf jedem Raum stehen Ist, Soll und die Flamme, solange sein Wärmeelement heizt; zu
  kalte Räume sind blau, zu warme orange umrandet. **Jeder Raum lässt sich antippen** und öffnet sein Thermostat.
* **Auf dem Handy** bleibt die Startseite aus 0.13.0: dein Hausfoto (ohne Foto jetzt der Grundriss), die Raumkarten, die Funktionen.
* **Glas-Look für das ganze Dashboard:** neues Theme „Proxon Glas“ (Milchglas-Karten auf dunklem Farbverlauf). Installiert wird es mit
  der Aktion **„Proxon Control: Glas-Theme installieren“** (*Entwicklerwerkzeuge → Aktionen*). Sie legt das Theme im Ordner `themes`
  ab, lädt die Themes neu und stellt die Dashboard-Bilder auf dunkel. Alle Reiter des fertigen Dashboards nutzen das Theme.
  * Kopfzeile und Seitenleiste bleiben im normalen Theme. Auf einem Wandtablet wählst du „Proxon Glas“ im Profil, dann ist alles im
    Glas-Look.
  * Lädt Home Assistant den Ordner `themes` nicht, sagt die Antwort der Aktion, welche Zeile in `configuration.yaml` fehlt
    (`themes: !include_dir_merge_named themes` unter `frontend:`; in der Standard-Konfiguration ist sie schon da).
* Oben auf der Startseite: Betriebsart, Lüftungsstufe, Verbindung und Störung als Plaketten. Neues Bild-Entity „Bild Grundriss“.

![Handy: Startseite und Warmwasser](docs/dashboard-glass-phone.png)

**Nach dem Update:**
1. Home Assistant **neu starten** (erst dann ist der neue Code aktiv).
2. Einmal die Aktion **„Proxon Control: Glas-Theme installieren“** ausführen.
3. Das Dashboard neu erzeugen: „Proxon Control: Dashboard erstellen“ → Antwort kopieren → im Dashboard ✏️ → ⋮ →
   *Raw-Konfigurationseditor* → Inhalt ersetzen.

### Neu in Version 0.13.0: Neues Dashboard mit Haus im Schnitt und T300

![Haus und Anlage](docs/dashboard-preview.png)

* **Haus isometrisch:** Erdgeschoss vorne, Obergeschoss dahinter, jeder Raum mit Ist- und Solltemperatur, gefärbt nach Ist gegenüber Soll
  (blau zu kalt, grün passt, orange zu warm) und mit flackernder Flamme, solange sein Wärmeelement heizt. Im Technikraum stehen die
  Lüftungsanlage und der T300; von dort laufen die Zuluftleitungen in jeden Raum (auch hinauf ins Obergeschoss) und die Abluft zurück –
  die Luft strömt, solange die Lüftung läuft. Bei vielen Räumen wählt die Integration selbst Raster und Beschriftungsgröße, damit sich
  nichts überdeckt. **Jeder Raum lässt sich antippen** und öffnet sein Thermostat.
* **T300 im Schnitt:** der Speicher aufgeschnitten, das Wasser gefärbt nach den beiden Fühlern (Mitte, unten), Wärmetauscher-Wendel,
  Heizstab (glüht, solange sein Relais an ist), Lüfter der Wärmepumpe (dreht sich, solange der Verdichter läuft), daneben Soll, Ist,
  Ladezustand und Heizstab.
* **Startseite fürs Handy:** oben **dein eigenes Hausfoto** mit Außen-, Innen- und Warmwassertemperatur und dem aktuellen Betrieb
  darauf (ohne Foto das gezeichnete Haus), darunter jeder Raum als Karte mit seiner Temperaturkurve der letzten 24 Stunden – nach Etagen
  getrennt, antippen öffnet das Thermostat –, daneben Lüftung, Betriebsart, Warmwasser und die Funktionen.
* **Vier Reiter:** *Zuhause*, *Haus* (Haus und Anlage groß, Wärmeelemente je Raum, Werte der Anlage), *Warmwasser* (T300, Betriebsart
  und Solltemperatur, Verlauf der letzten 24 Stunden, Schalter) und *Einstellungen* wie bisher.
* **Neuer Sensor „Innen (Mittel)“:** die mittlere Temperatur aller Räume mit Bedienteil.
* **Neue Einstellungen** unter *Proxon Control → Konfigurieren*: **Räume im Obergeschoss** (vorausgewählt nach den Namen wie Schlaf- oder
  Kinderzimmer – nichts auswählen bei einem Bungalow) und **Hausfoto** (z. B. `/config/www/proxon/haus.jpg` ablegen und
  `/local/proxon/haus.jpg` eintragen).

![Startseite und Warmwasser auf dem Handy](docs/dashboard-phone.png)

**Dashboard aktualisieren:** *Entwicklerwerkzeuge → Aktionen* → „Proxon Control: Dashboard erstellen“ → Antwort kopieren → im Dashboard
✏️ → ⋮ → *Raw-Konfigurationseditor* → Inhalt ersetzen. Der Verlauf in den Raumkarten und auf der Warmwasser-Seite braucht die
Verlauf-Integration (ist bei normalen Installationen dabei).

### Neu in Version 0.12.3

* **„Heizt“ wie die Anlage es entscheidet:** Die Anlage schaltet ein freigegebenes Wärmeelement zu, wenn der Raum um ihre
  *Einschaltschwelle* unter dem Sollwert liegt, und erst wieder ab, wenn er bis auf die *Ausschaltschwelle* aufgeholt hat. Beide Schwellen
  werden jetzt gelesen (Diagnose-Sensoren „Wärmeelemente Einschaltschwelle / Ausschaltschwelle“, Proxons Modbus-Liste 4x0317/4x0318), und der
  Sensor „Wärmeelement“ rechnet damit (Attribute `below_target` und `decided_by`). Liefert die Anlage keine plausiblen Schwellen, zählt wie
  bisher die Anzeige des Raum-Bedienteils.

### Neu in Version 0.12.2

* **Wärmeelement je Raum mit drei Zuständen:** neuer Sensor „Wärmeelement“ im Gerät jedes Raums – *Nicht freigegeben*, *Bereit*
  (freigegeben, der Raum braucht keine Wärme) oder *Heizt* (freigegeben und der Raum zu kalt, wie die Proxon-App es zeigt). Welches Relais
  wirklich schaltet, meldet die Anlage nur je Kanal, nicht je Raum.
* Die Thermostat-Modi heißen jetzt **„Wärmeelement aus“** und **„Wärmeelement freigegeben“** (vorher „Automatik (Wärmepumpe)“ und
  „Mit Wärmeelement“) – die Wärmepumpe regelt in beiden Fällen weiter.

### Neu in Version 0.12.1 (Verbesserungen aus einer Code-Prüfung)

* Die **Filter-Erinnerung des Warmwasser-Moduls** gilt nicht mehr als Störung: Sie steht weiter im Sensor „Störung“ (Attribut
  `hot_water_module`), sperrt aber keine Änderungen mehr und erzeugt keinen Störungs-Hinweis.
* **Wochenprogramm kopieren** übernimmt jetzt auch Phasen über Mitternacht (z. B. 21:01–06:00), die die Anlage schon gespeichert hat.
* **Sommer/Winter-Automatik:** Eine von Hand gewählte Betriebsart (Bedienpanel, App oder Home Assistant) bleibt 12 Stunden bestehen,
  statt gleich zurückgestellt zu werden.
* **„Heimnetz zuerst“:** Fällt nach einem kurzen Aussetzer im Heimnetz auch der Proxon-Server aus, wird das Heimnetz trotzdem versucht –
  die Anlage bleibt erreichbar.
* Der Schlüssel des Heimnetz-Zertifikats wird von Anfang an nur für den eigenen Benutzer lesbar angelegt.
* Die Raumnamen werden nur noch etwa alle 5 Minuten gelesen (bei neuen Räumen sofort) – weniger Anfragen an die Anlage.
* Für Entwickler: Codeprüfung mit Ruff, mypy und Bandit läuft bei jeder Änderung mit; Testwerkzeuge sind festgelegt und werden über Dependabot aktuell gehalten.

### Neu in Version 0.12.0

* **Wärmebedarf je Raum wie in der Proxon-App:** Jedes Raum-Bedienteil meldet, ob der Raum zu kalt, am Sollwert oder wärmer ist
  (Attribut `heat_demand` am Thermostat). Ist das Wärmeelement freigegeben und der Raum zu kalt, zeigt das Thermostat „Heizt“ und das
  Hausbild die Flamme – wie die App. (Beim zentralen Bedienteil wird dafür Ist- mit Soll-Temperatur verglichen.)
* **„Wärmeelemente heizen“:** ob die elektrischen Wärmeelemente gerade wirklich heizen, mit den eingeschalteten Kanälen K1–K10 als Attribut
  (welcher Kanal zu welchem Raum gehört, steht im Verkabelungsplan der Anlage).
* **Kompressor-Leistung** in % und **Gerätetyp** (nur Heizen / Heizen und Kühlen); bei Anlagen ohne Kühlung entfällt der Kühlschalter.
* Idee und Bedeutung der Werte nach dem Projekt [ha-modbus-proxon](https://github.com/charly166/ha-modbus-proxon) (kein Code übernommen).

### Neu in Version 0.11.0

* **Automatische Sommer/Winter-Umschaltung** (Schalter, standardmäßig aus): Die Integration wechselt die Betriebsart nach der mittleren
  Außentemperatur der letzten zwei Tage – unter „Winter unter“ (Standard 14 °C) auf Winter, über „Sommer über“ (Standard 17 °C) auf Sommer,
  dazwischen bleibt alles, höchstens alle 12 Stunden ein Wechsel. Nur wenn die Anlage in Sommer oder Winter läuft; ECO Komfort, Aus,
  Ofenbetrieb und Urlaub bleiben unberührt. Die Außentemperaturen werden schon gesammelt, solange der Schalter aus ist.
* **Laufzeit-Statistik:** Betriebsstunden der Anlage einzeln (Kompressor Heizen / Kühlen, Abtauen, Vorwärmung, jede Lüftungsstufe;
  Warmwasser-Kompressor und Heizstab) und für heute Starts und Laufzeit von Kompressor, Warmwasser-Kompressor und Heizstab (gestern als
  Attribut). Startet der Kompressor an einem Tag 30-mal oder öfter, erscheint ein Hinweis unter *Reparaturen* (Takten).
* **Nachtabsenkung** der Anlage: an/aus, Beginn, Ende und Nachttemperatur ablesen und einstellen (eigenes Zeitprogramm der Anlage).
* **Störungen des Warmwasser-Moduls im Klartext** (z. B. „Filter wechseln“, „Niederdruck“, „Fühler T20 (Speicher unten)“) – im Sensor
  „Störung“ (Attribut `hot_water_module`) und im Hinweis unter *Reparaturen*. Für die Hauptanlage nennt Proxons Liste keine Texte.
* Adressen aus Proxons Modbus-Liste (FWT 2.0). Die Nachtabsenkung schreibt nach demselben Schema wie das Wochenprogramm; jede Änderung
  wird von der Anlage zurückgelesen und sonst als Fehler gemeldet.

### Neu in Version 0.10.0

* **Stromverbrauch der Anlage:** Leistungsaufnahme gesamt, des Kompressors und von Lüftung und Elektronik (W), direkt von der Anlage gemessen,
  und daraus **Energieverbrauch** gesamt und Kompressor (kWh). Die kWh-Sensoren lassen sich im **Energie-Dashboard** unter
  *Einzelne Geräte* eintragen. Das Warmwasser-Modul ist darin nicht enthalten. (Adressen aus Proxons Modbus-Liste, an einer echten Anlage geprüft.)
* **Wochenprogramm: Phasen über Mitternacht** (z. B. 21:01–06:00, an der Anlage eingestellt) werden jetzt richtig verstanden. Bisher ließ sich
  an solchen Tagen keine Phase ändern. Neue Phasen über Mitternacht legt die Integration weiterhin nicht selbst an.
* Die Arbeitszahl (COP) aus der Modbus-Liste meldet die Anlage über das Netz nicht (bleibt 0); sie wird daher nicht angeboten.

### Neu in Version 0.9.1

* **„Aktueller Betrieb“ korrigiert:** Die in 0.9.0 gelesene Adresse blieb an einer echten Anlage auf „Lüften“, obwohl der Kompressor lief.
  Der Wert ergibt sich jetzt aus Kompressor und 4-Wege-Ventil und stimmt damit immer.
* **Prüfwerte in der Diagnose-Datei:** Einige Werte aus Proxons Modbus-Liste (Leistungsaufnahme, Luftmenge, Arbeitszahl, Störungs-Sammelmeldung)
  werden zusätzlich gelesen und nur in die Diagnose-Datei geschrieben (`Pruefwert_DP0_…`). Damit lässt sich an einer echten Anlage klären, welche
  Adresse was enthält, bevor daraus Sensoren werden.

### Neu in Version 0.9.0

**Neue Einstellungen und Werte** (Adressen wie im Projekt [ha-lan-proxon](https://github.com/Fummy1990/ha-lan-proxon) dokumentiert):

* **Ofenbetrieb** als Betriebsart: Bei Kamin oder Kaminofen hält die Anlage einen leichten Überdruck, damit kein Rauch in den Raum gezogen wird.
* **Legionellenschaltung** des Warmwasser-Moduls als Schalter, **Dauer der Intensivlüftung** einstellbar.
* **Filter-Restlaufzeit nach der Standzeit, die an der Anlage eingestellt ist** (3–8 Monate). Bisher wurde fest mit 6 Monaten gerechnet –
  wer eine kürzere Standzeit eingestellt hat, bekam den Hinweis „Filterwechsel bald nötig“ zu spät.
* **Warmwasser unten** (zweiter Fühler im Speicher) und daraus der **Warmwasser-Ladezustand** in % (geschätzt).
* **Aktueller Betrieb** (Lüften / Heizen / Kühlen), aus Kompressor und 4-Wege-Ventil (wie die Statuszeile der App).
* **Wärmerückgewinnung** in %: wie viel Wärme der Wärmetauscher aus der Abluft zurückholt. Messbar nur, wenn die Wärmepumpe aus und der Bypass
  zu ist und außen und innen mindestens 5 °C Unterschied herrschen; dazwischen bleibt der letzte Messwert stehen. Sinkt der Wert über die Zeit,
  sind oft Filter oder Wärmetauscher verschmutzt.
* **PV-Eingang** des Warmwasser-Moduls (freigegeben, Signal Heizstab / Wärmepumpe), **Bypass**, **Erdwärmetauscher**, Magnetventil, Bedienpanel gesperrt.
* Diagnose: Temperaturen und Druck des Kältekreises, Ventile, Schieberposition, Firmware des Warmwasser-Moduls (Statuswörter abgeschaltet, bei Bedarf einschalten).

**Bedienung und Sicherheit:**

* **Jeder Raum ist ein eigenes Gerät** („Proxon Schlafzimmer“) mit Thermostat und Temperatur. Gibt es einen Bereich mit dem Namen des Raums, landet
  das Gerät beim ersten Start automatisch dort; sonst einfach im Gerät den Bereich wählen. Danach klappt z. B. „Schlafzimmer auf 21 Grad“ per Sprache.
  Die Entitäts-IDs bleiben gleich.
* **Wochenprogramm als Eingabefelder:** je Wochentag ein Gerät „Proxon Zeitprogramm Montag“ … mit Beginn, Ende und Lüftungsstufe jeder Phase,
  dazu die Knöpfe „Montag → Dienstag bis Freitag“ und „Montag → alle Tage“. Es gelten dieselben Regeln der Anlage wie bisher; eine ausgeschaltete
  Phase kann frei vorbereitet werden.
* **Schutz bei Störung:** Meldet die Anlage eine Störung, schreibt die Integration nur noch Harmloses (Ausschalten, Lüftungsstufe, Raumtemperaturen).
  Der Sensor **Letzter Schreibfehler** zeigt, wann und warum eine Änderung nicht übernommen wurde.
* **Uhr der Anlage:** Sensor „Uhrabweichung“ und ein Hinweis unter *Reparaturen*, wenn die Uhr mehr als 10 Minuten falsch geht
  (das Wochenprogramm richtet sich nach ihr; stellen lässt sie sich nur an der Anlage oder in der App).

**Neue Blueprints** (*Einstellungen → Automationen → Blueprints → Blueprint importieren*, Adresse der Datei in `blueprints/automation/proxon_control/`):

* **Kaminofen** (`stove_mode.yaml`): Ofen brennt → Ofenbetrieb, danach zurück in die gewählte Betriebsart.
* **Schlechte Außenluft** (`outdoor_air.yaml`): Pollen, Feinstaub, Rauch über der Grenze → Lüftung Stufe 1, danach wieder normal.
* **Niemand zu Hause** (`nobody_home.yaml`): Lüftung Stufe 1, beim Heimkommen wieder normal.
* **Bad nach dem Duschen** (`humidity_boost.yaml`, erweitert): startet die Intensivlüftung jetzt auf Wunsch erneut, solange es noch zu feucht ist.

Hinweis: Ofenbetrieb, Legionellenschaltung und Dauer der Intensivlüftung schreiben in die Anlage. Die Adressen sind bei ha-lan-proxon an einer Anlage
mit Firmware 7.4 / Warmwasser-Modul 3.5 geprüft; jede Änderung wird – wie immer – von der Anlage zurückgelesen und sonst als Fehler gemeldet.

### Neu in Version 0.8.0: Direkt im Heimnetz, auch auf dem Raspberry Pi

* **Heimnetz zuerst, Proxon-Server als Ausweichweg.** Die Integration spricht die Anlage direkt im Heimnetz an (UDP-Port 5570, reines Python, keine
  Nabto-Bibliothek, kein Hilfsprogramm). Antwortet sie dort nicht, geht es über den Proxon-Server weiter; nach 10 Minuten wird das Heimnetz erneut versucht.
* **Raspberry Pi und andere ARM-Systeme** werden unterstützt (über das Heimnetz). Die Proxon-Bridge ist dafür nicht mehr nötig.
* **Verbindung wählbar** beim Einrichten und unter *Konfigurieren*: „Heimnetz zuerst“ (Standard), „Nur Heimnetz“, „Nur Proxon-Server“. Optional die
  IP-Adresse der Anlage, falls sie nicht automatisch gefunden wird (anderes Subnetz/VLAN).
* **Zertifikat einmalig:** Beim ersten Verbinden im Heimnetz holt die Integration – wie die Original-App beim ersten Anmelden – mit Device ID und Passwort
  ein Zertifikat vom Proxon-Portal. Danach braucht die Heimnetz-Verbindung kein Internet mehr. Der Schlüssel bleibt auf Ihrem Home Assistant
  (`/config/proxon_control/local/`). Die Anlage selbst muss das Zertifikat einmal online gelernt haben.
* **Verbindungsweg exakt:** Läuft die Verbindung über das Heimnetz, zeigt der Diagnose-Sensor das sicher an (Attribut `estimated: false`);
  über den Proxon-Server bleibt er geschätzt.
* Bestehende Installationen nutzen nach dem Update automatisch „Heimnetz zuerst“.
* Das Heimnetz-Protokoll folgt dem Projekt [ha-lan-proxon](https://github.com/Fummy1990/ha-lan-proxon) (MIT-Lizenz, siehe [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)) – danke!

### Neu in Version 0.6.0 / 0.7.0

#### Dashboard mit Bildern von Anlage, Warmwasser und Haus

Die Integration zeichnet drei Bilder aus den aktuellen Werten – als Bild-Entitäten, die sich mit den Werten aktualisieren:

* **Anlage:** Kreuzstrom-Wärmetauscher mit den vier Luftströmen (Außen-, Zu-, Ab-, Fortluft), Lüftern, Filter und Wärmepumpe. Die Lüfter drehen sich,
  solange die Lüftung läuft (schneller bei höherer Stufe), die Luft strömt durch die Kanäle, der Wärmepumpen-Lüfter dreht sich, wenn der Kompressor läuft.
  Darunter: Filter-Restlaufzeit und – wenn eingeschaltet – Nachtkühlung, Intensivlüftung oder eine Störung.
* **Warmwasser:** der T300 im Schnitt (seit 0.13.0, siehe oben), mit Heizstab, Wärmepumpe und – wenn eingeschaltet – Solar-/Strompreis-Warmwasser und Boost.
* **Haus:** isometrisch mit Erd- und Obergeschoss (seit 0.13.0, siehe oben) – gefärbt nach Ist gegenüber Soll (blau zu kalt, grün passt, orange zu warm),
  mit flackernder Flamme, solange das Wärmeelement des Raums heizt.

Die Bilder haben keinen eigenen Hintergrund und passen sich **hell/dunkel** an (wie das anzeigende Gerät; fest hell oder dunkel unter
*Proxon Control → Konfigurieren → Dashboard-Bilder*). Neue Temperaturen werden höchstens einmal pro Minute gezeichnet (sonst würden die Animationen
ständig neu starten), Umschalten (Betriebsart, Stufe, Heizstab, Funktionen) sofort.

**Das fertige Dashboard** (nur eingebaute Karten) hat seit 0.13.0 vier Reiter (*Zuhause*, *Haus*, *Warmwasser*, *Einstellungen*, siehe oben).
**Die Bilder lassen sich antippen:** die Anlage öffnet die Lüftung, der Speicher das Warmwasser, **jeder Raum sein Thermostat** (Solltemperatur,
Wärmeelement). Die Funktionen (Solar-Warmwasser, Günstiger Strom, Nachtkühlung, Warmwasser-Boost, Urlaubsmodus, Intensivlüftung) zeigen neben An/Aus,
was sie gerade tun – z. B. „Ein · Heizt mit Solarstrom“. Der Urlaubsmodus fragt vor dem Umschalten nach. Unter *Einstellungen* stehen alle
Schwellwerte mit +/–, das Wochenprogramm der Lüftung (Montag–Sonntag), die Laufzeiten und die Diagnose.

Auf breiten Bildschirmen zwei Spalten, auf dem Handy alles untereinander.

**Einrichten (ab 0.17.0 mit einem Klick):** *Entwicklerwerkzeuge → Aktionen* → **„Proxon Control: Dashboard erstellen“** → *Aktion
ausführen*. Das Dashboard **„Proxon“** erscheint in der Seitenleiste (Adresse `/proxon-dashboard`). Nach einem Update mit neuem
Dashboard-Aufbau die Aktion einfach noch einmal ausführen: Das Dashboard wird neu geschrieben – **was du darin von Hand geändert
hast, wird dabei ersetzt.** Wer es anpassen will, legt sich am besten eine Kopie an (im Dashboard ✏️ → ⋮ → *Dashboard kopieren*)
oder nutzt die Option **„Nur zum Einfügen“**: Dann liefert die Aktion das Dashboard als Antwort (sie beginnt mit `views:`), zum
Einfügen im *Raw-Konfigurationseditor* eines eigenen Dashboards (✏️ → ⋮ → *Raw-Konfigurationseditor* → Inhalt ersetzen).

Das Dashboard enthält die tatsächlichen Entitäts-IDs deiner Anlage (auch mit Bereichs-Präfix wie `hwr_`) und nur das, was deine Anlage hat.
Eine zweite Proxon-Anlage bekommt ein eigenes Dashboard.

#### Warmwasser als Speicher für Solarstrom und günstigen Strom

Der Warmwasserspeicher wird zur „Batterie“: Bei Solarüberschuss oder günstigem Strom hebt die Integration den Warmwasser-Sollwert an
(z. B. 46 → 55 °C), die Warmwasser-Wärmepumpe heizt den Speicher mit diesem Strom auf. Danach wird der vorherige Sollwert wiederhergestellt.

**Einrichten:** *Geräte & Dienste → Proxon Control → Konfigurieren* – dort den Sensor für den **Solarüberschuss** (eingespeiste Leistung in W/kW,
z. B. Netzleistung des Wechselrichters oder Smart Meters; Haken setzen, wenn Einspeisung negativ angezeigt wird) und/oder den Sensor für den
**Strompreis** (dynamischer Tarif, ct/kWh, €/kWh oder €/MWh, z. B. EPEX Spot, Tibber, Nord Pool) auswählen.

**Bedienen** auf der Geräteseite „Proxon“ (unter *Konfiguration*):

| Entität | |
|---|---|
| **Solar-Warmwasser** (Schalter) | Solarüberschuss nutzen an/aus |
| **Solar-Überschuss ab** (W) | ab wie viel eingespeister Leistung geheizt wird (Standard 1500 W) |
| **Günstiger Strom – Warmwasser** (Schalter) | günstigen Strom nutzen an/aus |
| **Strompreis bis** (ct/kWh) | bis zu welchem Preis geheizt wird (Standard 10 ct/kWh) |
| **Warmwasser-Speichertemperatur** (°C) | auf welche Temperatur der Speicher dann geheizt wird (40–55 °C, Standard 55 °C) |
| **Warmwasser-Energiemanager** (Sensor) | was gerade passiert: Aus, Wartet, Startet gleich, Heizt mit Solarstrom, Heizt mit günstigem Strom, Pause, Gesperrt – mit Überschuss, Preis und Starts heute als Attribute |

**Schutz der Anlage** (das Warmwasser-Modul braucht für jede Änderung eine Weile, häufiges Umschalten ist nicht gut):
* Solarüberschuss muss **10 Minuten** über der Schwelle liegen, bevor geheizt wird (Wolken lösen nichts aus). Günstiger Strom startet sofort.
* Während des Heizens verbraucht die Wärmepumpe selbst einen Teil des Überschusses – deshalb wird weitergeheizt, solange noch eingespeist wird,
  und erst nach **10 Minuten Netzbezug** bzw. 10 Minuten zu teurem Strom beendet, frühestens nach **30 Minuten** Laufzeit.
* Nach einem Ende **30 Minuten Pause**, höchstens **6 Starts pro Tag**.
* Nichts passiert, wenn die Warmwasser-Wärmepumpe aus ist oder der Urlaubsmodus läuft. Hat jemand den Sollwert zwischendurch selbst geändert,
  wird er am Ende nicht überschrieben. Schalter aus = sofort zurück zum vorherigen Sollwert.

#### Sommer-Nachtkühlung

Kühlt das Haus im Sommer kostenlos mit kühler Außenluft – nur mit den Sensoren der Anlage (Außenluft T3, Raumluft/Abluft T7), ohne fremde Geräte.

| Entität | |
|---|---|
| **Sommer-Nachtkühlung** (Schalter) | an/aus |
| **Nachtkühlung Wunschtemperatur** (°C) | ab welcher Raumtemperatur gekühlt wird (Standard 22 °C) |
| **Nachtkühlung Lüftungsstufe** (2–4) | Stufe beim Kühlen (Standard 3) |
| **Sommer-Nachtkühlung** (Sensor) | was gerade passiert, mit Innen-/Außentemperatur und vorheriger Stufe |

* **Kühlen:** innen wärmer als die Wunschtemperatur und außen mindestens 3 °C kühler → Lüftung auf die Kühlstufe. Gekühlt wird weiter bis 0,5 °C unter der
  Wunschtemperatur, solange es außen mindestens 1 °C kühler ist.
* **Hitzeschutz:** innen wärmer als gewünscht und außen wärmer als innen (heißer Tag) → Stufe 1, damit möglichst wenig Hitze hereinkommt.
* Sonst wird die Stufe von vorher wiederhergestellt.
* **Schutz:** Eine neue Situation muss 15 Minuten anhalten, die Stufe ändert sich höchstens alle 15 Minuten.
* Nur in der Betriebsart **Sommer** (in ECO Komfort wählt die Anlage die Stufe selbst, im Winter soll nicht gekühlt werden); pausiert während
  Urlaubsmodus und Intensivlüftung. Wie stark die Kühlung wirkt, hängt davon ab, ob die Anlage im Sommer die Wärmerückgewinnung umgeht (Bypass).

#### Warmwasser-Boost

| Entität | |
|---|---|
| **Warmwasser-Boost** (Schalter) | an/aus |
| **Warmwasser-Boost unter** (°C) | Schwellwert (Standard 40 °C) |
| **Warmwasser-Boost** (Sensor) | was gerade passiert, mit Warmwasser-Temperatur |

* Fällt das Warmwasser unter den Schwellwert, wird der **E-Heizstab** zugeschaltet, bis der Schwellwert wieder erreicht ist – dann wieder aus.
* Ausgeschaltet wird der Heizstab nur, wenn der Boost ihn eingeschaltet hat; ein von Hand eingeschalteter Heizstab bleibt unberührt.
* **Schutz:** mindestens 10 Minuten an und danach 10 Minuten Pause, damit er nicht taktet, wenn die Temperatur um den Schwellwert pendelt.
* **Inaktiv im Urlaubsmodus.** Hinweis: Der Heizstab heizt höchstens bis zu seiner eigenen Solltemperatur (*Immersion / boost temperature*) –
  sie sollte über dem Boost-Schwellwert liegen.

### Neu in Version 0.5.0

* **Störung und Filterwechsel als Hinweis.** Ein neuer Sensor „Störung“ wertet die Fehlerwörter der Anlage aus (bekannte harmlose Hinweis-Bits ausgenommen).
  Störung und bald fälliger Filterwechsel erscheinen außerdem unter *Einstellungen → Reparaturen* und verschwinden von selbst wieder.
* **Urlaubsmodus** (Schalter): wie in der Proxon-App – Lüftung Stufe 1, Wohnzimmer 18 °C, übrige Räume auf ihren niedrigsten Wert (−3 °C), Wärmeelemente aus,
  Warmwasser-Wärmepumpe aus. Die vorherigen Werte werden gespeichert (auch über einen Neustart hinweg) und beim Ausschalten wiederhergestellt: zuerst die
  Warmwasser-Wärmepumpe, dann der E-Heizstab, dann der Rest. Die Betriebsart „Urlaub“ (5) der Anlage selbst wird bewusst nicht gesetzt – Proxon hat sie in der App
  abgeschaltet, ihre Wirkung ist unbekannt. Das Ein- und Ausschalten kann wegen des Warmwasser-Moduls bis zu zwei Minuten dauern.
* **Antwortzeit und Verbindungsweg** (Diagnose): wie schnell die Anlage antwortet, und daraus geschätzt, ob die Daten im Heimnetz, direkt über das Internet oder über
  den Vermittlungsserver von Nabto laufen. Nabto verrät den Weg für diese Abfragen nicht, deshalb ist es eine Schätzung (unter 15 ms Heimnetz, unter 60 ms direkt).
* **Raspberry Pi:** Die Proxon-Bridge läuft jetzt auch als normaler Docker-Container auf einem anderen x86-64-Rechner (z. B. NAS) – mit Zugriffsschlüssel.
  Siehe „Raspberry Pi“ unten.
* **Automationsvorlagen** (Blueprints) zum Importieren mit einem Klick:

  | Vorlage | | |
  |---|---|---|
  | Intensivlüftung bei hoher Luftfeuchte (Bad, Küche) | [![Vorlage importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FOlf1337%2Fha-proxon-control%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fproxon_control%2Fhumidity_boost.yaml) | Schaltet die Intensivlüftung ein, wenn ein Feuchtesensor eine Weile über der Grenze liegt |
  | Erinnerung an den Filterwechsel | [![Vorlage importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FOlf1337%2Fha-proxon-control%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fproxon_control%2Ffilter_reminder.yaml) | Benachrichtigung o. ä., sobald der Filterwechsel fällig ist, danach täglich |
  | Urlaubsmodus, wenn niemand zu Hause ist | [![Vorlage importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FOlf1337%2Fha-proxon-control%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fproxon_control%2Faway_holiday.yaml) | Urlaubsmodus nach X Stunden Abwesenheit an, beim Heimkommen wieder aus |

Die Adressen der Fehlerwörter und der Ablauf des Urlaubsmodus stammen – wie die Regeln des Wochenprogramms – aus dem Projekt
[ha-lan-proxon](https://github.com/Fummy1990/ha-lan-proxon) (MIT-Lizenz), dort an einer echten Anlage ermittelt.

### Neu in Version 0.4.0: Wochenprogramm

* **Anzeigen:** Für jeden Wochentag ein Sensor `sensor.proxon_zeitprogramm_<tag>` mit den Phasen des Tages, dazu „Zeitprogramm aktiv“ und die Uhr der Anlage
  (das Programm läuft nach dieser Uhr). Das Programm wird alle 5 Minuten gelesen, nicht bei jeder Abfrage.
* **Bearbeiten** unter *Entwicklerwerkzeuge → Aktionen* oder in Automationen/Skripten/Dashboard-Knöpfen:
  * `proxon_control.set_schedule_phase` – Tag, Phase 1–3, Beginn, Ende, Stufe 1–4 (0 = Phase aus).
  * `proxon_control.copy_schedule_day` – z. B. Montag auf Dienstag–Freitag. Alle Zieltage werden vorher geprüft; geht es bei einem nicht, wird nichts geschrieben.
* **Regeln der Anlage** werden vor dem Schreiben geprüft, mit verständlicher Fehlermeldung:
  Ende nach Beginn (keine Phase über Mitternacht), keine Überschneidung und mindestens eine Minute zwischen Phasen, eine gerade laufende Phase nur in der Stufe
  (mit mindestens 10 Minuten Abstand zu Beginn und Ende), Zeiten nur für Phasen, die frühestens in 2 Stunden beginnen (nach der Uhr der Anlage).
  Jeder geschriebene Wert wird zurückgelesen.
* **Dashboard-Karte:** [`lovelace/zeitprogramm.yaml`](lovelace/zeitprogramm.yaml) – die ganze Woche auf einen Blick, mit Knopf „Montag auf Di–Fr kopieren“.
* Ob das Programm überhaupt läuft („Zeitprogramm aktiv“), lässt sich nur an der Anlage bzw. in der App umschalten.

Adressen und Regeln des Wochenprogramms stimmen mit der Proxon-App überein; die Regeln wurden vom Projekt
[ha-lan-proxon](https://github.com/Fummy1990/ha-lan-proxon) (MIT-Lizenz) an einer echten Anlage ermittelt und dokumentiert – danke dafür.

### Neu in Version 0.3.2

* **Mehr als fünf Räume.** Bisher wurden nur Wohnzimmer + 4 Nebenräume angelegt. Jetzt kommen alle Räume, die die Anlage als angeschlossen meldet
  (bis zu 20 Nebenräume) – auch wenn die Nummern Lücken haben. Abgefragt werden nur diese Räume, die Abfrage bleibt also klein.
* **Thermostat-Modi passen jetzt zur Anlage.** „Automatik (Wärmepumpe)“: Die Anlage regelt den Raum selbst auf seinen Sollwert. „Mit Wärmeelement“: zusätzlich
  das elektrische Wärmeelement des Raums freigegeben. Bisher hieß der erste Modus „Aus“, obwohl der Raum weiter geheizt wird. Einen echten Aus-Modus gibt es nicht.
  **Automationen, die `climate.turn_off` / `turn_on` oder den Modus „off“ benutzt haben, bitte auf „auto“ / „heat“ umstellen.**
* **„Heizt gerade“ korrigiert.** Was die Anlage gerade macht (Heizen / Kühlen / nur Lüften / Aus), kommt jetzt aus Kompressor und 4-Wege-Ventil – wie die
  Statuszeile der Proxon-App. Der bisher benutzte Raum-Statuswert bedeutet an einer echten Anlage etwas anderes.

### Neu in Version 0.3.0

* **Lüftung als Ventilator.** Lüftungsstufe und Intensivlüftung in einer Entität (`fan.…`) – mit Ventilator-Karte im Dashboard und per Sprache steuerbar
  („Stell die Lüftung auf 75 %“ = Stufe 3). In ECO Komfort und während der Intensivlüftung wählt die Anlage die Stufe selbst; dann zeigt der Ventilator die tatsächliche Stufe.
* **Warmwasser als Warmwasserbereiter.** Temperatur und Heizquelle in einer Entität (`water_heater.…`) statt verteilt auf Zahl und zwei Schalter.
* **Diagnose herunterladen.** *Einstellungen → Geräte & Dienste → Proxon Control → ⋮ → Diagnose herunterladen* liefert die Rohwerte der letzten Abfrage.
  Device ID, Passwort, Bridge-Adresse und Raumnamen sind darin entfernt. Bitte bei Fehlermeldungen (Issues) mitschicken.

Die bisherigen Schieberegler und Schalter für Lüftungsstufe, Intensivlüftung, Warmwasser-Temperatur, Wärmepumpe und E-Heizstab bleiben erhalten –
bestehende Automationen funktionieren weiter.

### Neu in Version 0.2.0

* **Räume als eigene Thermostate.** Jeder Raum ist jetzt ein Thermostat (statt einer Zahl plus einem Schalter) – das passt zu den Home-Assistant-Karten und
  Automationen für Heizung. Das Wärmeelement des Raums ist der Thermostat-Modus „Heizen“/„Aus“. Die alten Raum-Zahlen und Raum-Schalter aus Version 0.1 werden beim
  Start automatisch entfernt; Automationen oder Dashboards, die sie benutzt haben, müssen auf das Thermostat umgestellt werden.
* **Schreiben mit Zurücklesen.** Nach jeder Änderung liest die Integration den Wert von der Anlage zurück (bis zu dreimal, falls sie einen Moment braucht) und
  zeigt erst dann „geändert“. Übernimmt die Anlage einen Wert nicht, kommt eine Fehlermeldung („Die Anlage hat … nicht übernommen: gewünscht …, sie meldet …“),
  und die Anzeige zeigt den Wert, den die Anlage wirklich hat – nicht den gewünschten.
* **Einstellbares Abfrageintervall.** Unter *Geräte & Dienste → Proxon Control → Konfigurieren* lässt sich einstellen, wie oft die Anlage abgefragt wird
  (5 bis 3600 Sekunden, Standard 10). Beim Bridge-Add-on gibt es dieselbe Einstellung („poll_seconds“).
* **Nur lesen.** Unter *Geräte & Dienste → Proxon Control → Konfigurieren* lässt sich „Nur lesen“ einschalten (Standard: aus). Dann werden alle Werte wie
  gewohnt gelesen, aber nichts an der Anlage geändert: jede Änderung aus Home Assistant (Entitäten, Aktionen, Urlaubsmodus) wird mit einer Meldung
  abgelehnt, Warmwasser-Speicher, Nachtkühlung, Warmwasser-Boost, Sommer/Winter-Automatik und Legionellenschutz mit Sonne bleiben untätig. Gedacht zum
  Ausprobieren (Werte erst mit der App vergleichen) oder wenn die Anlage nur über das Bedienteil / die App bedient werden soll. Am besten einschalten,
  solange keine dieser Funktionen gerade etwas verstellt hat: Was sie gerade geändert haben (z. B. ein angehobenes Warmwasser-Soll), bleibt so, bis
  „Nur lesen“ wieder aus ist.
