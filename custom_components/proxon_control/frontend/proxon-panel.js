// Proxon Control: the "Proxon" page in the sidebar. A web component without a build step and without libraries.
// It reads the unit's entities live from Home Assistant (`hass`) and changes them only through their normal actions.
// Motion follows Apple's fluid-interface rules: springs (damping ratio + response) that start from the value on screen,
// 1:1 dragging with momentum projection and rubber-banding, and no animation at all with "reduce motion".
// The page's configuration (entity IDs by unique-id suffix, rooms with their floor) comes from panel.py.

const TEXT = {
  de: {
    title: "Zuhause", outside: "Außen", op: "Betrieb", ok: "Alles in Ordnung", fault: "Störung", filter: "Filter bald wechseln",
    heroOk: "Alles läuft.", heroFault: "Störung.", heroFilter: "Filter wechseln.", heroLevel: "Stufe {n}", heroOut: "außen {v}",
    unit: "Lüftungsanlage", boost: "Intensivlüftung", left: "noch {m} min", leftSoon: "endet gleich", level: "Stufe", levelBoost: "4 (Intensiv)",
    lookL: { look: "Design", tiles_layout: "Räume", tiles_size: "Kachelgröße", tiles_accent: "Akzentfarbe", relief_accent: "Farbe", rooms_size: "Raumkacheln" },
    lookO: { soft: "Relief", desk: "Leitstand", tiles: "Kachelwand", row: "Reihe", grid: "Raster", small: "Klein", medium: "Mittel", large: "Groß", amber: "Bernstein", blue: "Blau", green: "Grün", rose: "Rosé", normal: "Normal", compact: "Kompakt" }, reliefO: { amber: "Kupfer", rose: "Himbeere" },
    lookHint: "Design, Farbe und Raumkacheln gelten für alle, die die Seite öffnen.", lookTiles: "Kachelwand",
    ev: { title: "Was an dem Tag war", from: "{s} von {a} auf {b}", to: "{s} auf {b}", is: "{s} {b}", charge: "Warmwasser geladen, {a} auf {b} °C", fault: "Störung: {f}", filter: "Filter gewechselt", until: "bis {t}", on: "läuft", many: "{a} bis {b}, {n} Einträge" },
    hist: { today: "Heute", yesterday: "Gestern", earlier: "früherer Tag", later: "späterer Tag", min: "Min", max: "Max", avg: "Ø", on: "an", times: "{n}-mal",
      none: "Für diesen Tag ist kein Verlauf aufgezeichnet.", ha: "In Home Assistant öffnen", load: "Verlauf wird geladen …" },
    hps: { eff: "Wärme und Effizienz", running: "Laufzeiten", thaw: { t: "Abtauen je Tag", y: "Abtauungen", note: "{n} {n|Tag|Tage}, letzte 7 Tage Ø {a} Abtauungen und {k} kWh am Tag{c}", cost: ", {v}",
        empty: "Noch keine Tage. Die Kurve füllt sich mit jedem Tag, an dem die Wärmepumpe läuft." },
      rp: { t: "Laufverhalten nach Außentemperatur", y: "Stunden am Tag", tip: "{a} bis {b} °C: {h} h am Tag, {n} {n|Start|Starts} am Tag{r}", run: ", je Lauf {m} min", through: "Läuft unter {t} °C fast durch.", short: "Ab {t} °C kurze Läufe, im Schnitt unter 30 Minuten.",
        mid: "Balken: Laufzeit am Tag. Zahl darüber: Starts am Tag. Aus {n} {n|Tag|Tagen}.", empty: "Noch zu wenig Daten. Je Temperaturbereich braucht es 6 Stunden." },
      hrs: { t: "Betriebsstunden", heat: "Heizen", cool: "Kühlen", thaw: "Abtauen", pre: "Vorwärmung", share: "{p} % der Heizzeit" },
      ok: "alle Werte im üblichen Bereich", high: "{n} über dem üblichen Bereich", low: "{n} unter dem üblichen Bereich", idle: "Kompressor steht", comp: "Kompressor", load: "{n} % Leistung", power: "Leistung", powerSub: "Kompressor", warmer: "Zuluft wärmer", cooler: "Zuluft kühler", hot: "Druckgas", hotSub: "hinter dem Kompressor", suc: "Sauggas", sucSub: "nach dem Verdampfer", sucSh: "Überhitzung {v} K", defrost: "Abtauen", ice: "Vereisung", iceSub: "Druckdifferenz am Verdampfer {p} Pa, abgetaut wird ab {s} Pa", iceSet: "Start bei {a}–{b} Pa (je nach Luftmenge), Ende bei Verdampfer {t}, frühestens alle {m} min, Kompressor dabei {c} %", supplyMax: "Zuluft höchstens {t} (Einstellung der Anlage)", p: "Verdampferdruck", pSub: "Fortluft {v}", today: "Takte heute", starts: "Starts", run: "Laufzeit", energy: "Energie", longest: "längster Lauf", heat: "Wärme", curve: "COP-Kennlinie", curveNote: "COP Gesamtgerät je Tag über der Außentemperatur. Punkte: deine Tage ({n}), hohl: heute. Linien: Datenblatt bei 320 m³/h, je Kompressordrehzahl (U/min)", curveEmpty: "Die Punkte kommen mit den Tagen: einer je Tag, sobald der Kompressor eine Weile gelaufen ist. Linien: Datenblatt bei 320 m³/h.", price: "Wärmepreis heute", compare: "(Vergleich {v} ct)", hx: "Wärmetauscher", hpHeat: "Wärmepumpe", fromHx: "aus dem Wärmetauscher", cop: "COP Wärmepumpe", copAll: "COP Gesamtgerät", todayHeat: "Wärme heute", copDay: "COP Wärmepumpe heute", flow: "gerechnet mit {v} m³/h", flowEst: "gerechnet mit geschätzten {v} m³/h. Echte Luftmenge in den Einstellungen unter Lüftung eintragen", defrost: "Abtauen", share: "{n} % der Laufzeit", avg: "Ø {n} min", now: "jetzt", noHist: "Für heute ist noch kein Verlauf aufgezeichnet.", note: "Grün ist der übliche Bereich, ein Richtwert, Proxon nennt dafür keine Grenzen. Ein Tipp auf eine Anzeige öffnet ihren Verlauf.", hm: "{h} h {m} min", m: "{m} min" },
    dk: { air: "Luft", water: "Warmwasser", rooms: "Räume, Ist / Soll", op: "Betrieb", fault: "Störung", none: "keine", on: "ja", filter: "Filter", outside: "Außen", level: "Stufe", boost: "Intensivlüftung", extract: "Abluft aus den Räumen", supply: "Zuluft in die Räume", fresh: "Frischluft von außen", exhaust: "Fortluft nach außen", rec: "Rückgew.", hum: "Feuchte", hp: "Wärmepumpe", power: "Leistung", hot: "Druckgas", suc: "Sauggas", bypass: "Bypass", mid: "Mitte", bottom: "Unten", charge: "Ladung", shower: "Duschen", warm: "Warm", full: "Voll um", target: "Soll", loads: "lädt", heater: "Heizstab", idle: "steht", days: "{n} T", unit: "Anlage", rpm: "U/min", jump: "Springen zu" },
    demo: "Demo: alle Werte sind simuliert, es ist keine Anlage verbunden.", demoLink: "Echte Anlage verbinden",
    tapUnit: "antippen zum Einstellen", tapValues: "Wert antippen: Verlauf", filterDue: "Filterwechsel fällig", bypass: "Bypass", bypassOn: "offen", offline: "Keine Verbindung zur Anlage seit {t}. Die Werte sind nicht aktuell.", offlineNow: "Keine Verbindung zur Anlage. Die Werte sind nicht aktuell.", noConn: "Keine Verbindung", filterSoon: "Filter bald wechseln", pumpRuns: "Wärmepumpe läuft", heaterRuns: "Heizstab heizt", runToday: "heute {h}{s}", runTap: "Antippen: Laufzeit heute", fullAt: "voll ca. {t}", fresh: "Frischluft", supply: "Zuluft", extract: "Abluft", exhaust: "Fortluft",
    out: "Außen", house: "Haus", fanSupply: "Zuluftlüfter", fanExhaust: "Abluftlüfter", recovery: "Wärmerückgewinnung",
    unitSay: "Abluft {a}, Zuluft {z}, Frischluft {r}, Fortluft {o}. {h}. {b}. {f}.", filterOk: "Filter in Ordnung", filterSince: "Filter gewechselt am {d}", filterSinceEst: "Filter gewechselt etwa am {d}", filterLeft: "noch {n} {n|Tag|Tage}", filterChip: "Filter", power: "Leistung", hx: "Wärmetauscher", condenser: "Kondensator", evaporator: "Verdampfer", extractFan: "Abluftlüfter", supplyFan: "Zuluftlüfter", extractFilter: "Abluftfilter", freshFilter: "Frischluftfilter", bypassOff: "zu", heatsSupply: "heizt Zuluft", coolsSupply: "kühlt Zuluft", coolsExhaust: "kühlt Fortluft", warmsExhaust: "wärmt Fortluft", hpOff: "aus", hotGas: "Druckgas", suction: "Sauggas", recBack: "{n} % zurückgewonnen", relWarmer: "wärmer als Abluft", relCooler: "kühler als Abluft", stepTo: "{d} auf {v}", heatPump: "Wärmepumpe", hpHeats: "Wärmepumpe heizt", hpCools: "Wärmepumpe kühlt", hpIdle: "Wärmepumpe aus", hpHeatsShort: "heizt", hpCoolsShort: "kühlt", hpDefrost: "taut ab", hpDefrosts: "Wärmepumpe taut ab",
    compressor: "Kompressor", compOff: "aus", humidity: "Feuchte",
    water: "Warmwasser", shower: "Reicht für ca. {m} min Duschen", middle: "Mitte", min: "min",
    litersSub: "warmes Wasser im Speicher", litersHot: "warm genug zum Duschen", showerSub: "Duschen bei {t} °C", bottom: "Unten", target: "Soll", showerTarget: "Duschvorrat", charge: "Ladezustand",
    floors: { "0": "Erdgeschoss", "1": "Obergeschoss", "-1": "Keller" }, rooms: "Räume", sent: "✓ gesendet", allEl: "Wärmeelemente aller Räume", allElShort: "Alle Wärmeelemente", roomsHist: "Verlauf", edit: "Anpassen", editDone: "Fertig", editHint: "Bereiche ein- und ausblenden, mit ↑ ↓ verschieben, gilt für deinen Benutzer", editReset: "Zurücksetzen", editResetDone: "Ansicht zurückgesetzt", editOff: "ausgeblendet", editShow: "Einblenden", editHide: "Ausblenden", editUp: "Nach oben", editDown: "Nach unten", editEmpty: "Alle Bereiche sind ausgeblendet.", blocks: { status: "Statuszeile", unit: "Gerät", water: "Warmwasser", rooms: "Räume", favs: "Lieblingswerte", chart: "Verbrauch" }, editHintE: "Bereiche ein- und ausblenden, gilt für deinen Benutzer", editLeft: "Nach links", editRight: "Nach rechts", al: { rec: "Wärmerückgewinnung gesunken: 7 Tage Ø {a} % statt {b} %. Filter und Wärmetauscher prüfen", t300: "Störung am Warmwasser-Modul: {t}", unit: "Störung an der Anlage: Details", filter: "Filter wechseln: fällig", clock: "Uhr der Anlage weicht um {n} min ab. Am Bedienpanel stellen", ice: "Verdampfer des T300 seit {n} min unter seiner Abtau-Grenze von {g} °C, er könnte vereisen", rod: "Heizstab heizt, braucht mehr Strom", cycling: "Kompressor startet oft: {n} Starts heute", bypassClosed: "Bypass bleibt zu, obwohl das Haus warm und die Luft draußen kühler ist. Klappe prüfen oder „Bypass: Mindest-Frischluft“ ansehen", bypassOpen: "Bypass steht bei kalter Frischluft offen. Klappe prüfen", coolDew: "Zuluft nur {m} K über dem Taupunkt: Kondenswasser möglich. Kühlung etwas zurücknehmen oder den Taupunkt-Schutz einschalten", holiday: "Urlaubsmodus: {n} {n|Wert ist|Werte sind} noch nicht an der Anlage angekommen, wird weiter versucht", coolDewPaused: "Zuluft zu nah am Taupunkt: Kühlung für eine Stunde pausiert", mold: "Schimmelgefahr {r}: an kalten Ecken über 80 % Feuchte. Stoßlüften oder etwas wärmer stellen", panel: "Wärmeelement {r}: heizt seit über 3 h, der Raum wird nicht wärmer", outage: "Nach der Unterbrechung am {d} {n|ist|sind} {n} {n|Einstellung|Einstellungen} anders als vorher. Ansehen", outdoorSun: "Außenfühler tagsüber {k} K wärmer als der Wetterdienst. Bekommt er Sonne?", outdoorOff: "Außenfühler misst seit Tagen {k} K {w} als der Wetterdienst. Fühler prüfen", warmer: "mehr", colder: "weniger", label: "Hinweise" }, favPick: "Werte wählen", t3: { title: "Warmwasser-Wärmepumpe (T300)", open: "T300", head: "T300-Wärmepumpe", run: "Betrieb", rodAllowed: "freigegeben", rodOnDone: "Heizstab freigegeben, heizt bei Bedarf, braucht mehr Strom", airIn: "Luft ein", airOut: "Luft aus", fan: "Lüfter", pre: "vor Verdampfer", evap: "Verdampfer", suction: "Saugleitung", comp: "Kompressor", middle: "Mitte", bottom: "unten", charge: "Ladung", rod: "Heizstab", hot: "Warmwasser", cold: "Kaltwasser", coil: "Kondensator", hpRuns: "Wärmepumpe heizt", rodRuns: "Heizstab heizt", both: "Wärmepumpe und Heizstab heizen", idle: "steht", today: "Heute", hp: "Wärmepumpe", on: "heizt", off: "aus", ice: "Verdampfer unter {g} °C: Ab hier taut der T300 ab. Bleibt es lange so, kann der Verdampfer vereisen.", note: "Eigene Zeichnung nach dem Aufbauschema der Anleitung. Ein Wert öffnet seinen Verlauf.", all: "Alle Werte" }, favSub: "erscheinen oben auf der Startseite, ein Tipp auf einen Wert dort öffnet seinen Verlauf", favNone: "Noch keine Lieblingswerte. Mit „Werte wählen“ heftest du Werte hier an.", favK: { T3Frischluft: "Außenluft", T1Zuluft: "Zuluft", T7Abluft: "Abluft", T4Fortluft: "Fortluft", CurrentCO2: "CO₂", LuftfeuchteRel: "Luftfeuchte", Waermerueckgewinnung: "Wärmerückgewinnung", LuftmengeAktuell: "Luftmenge", IstLuefterstufe: "Lüfterstufe", FilterRestStunden: "Filter-Restzeit", DrehzahlKompressor: "Kompressor", LeistungGesamt: "Leistung gesamt", LeistungKompressor: "Leistung Kompressor", T13Kompressor: "Druckgas", T11Sauggas: "Sauggas", DruckVerdampfer: "Sauggasdruck", Vereisung: "Vereisung", T10Kondensator: "Kondensator", COPWaermepumpe: "COP Wärmepumpe", COPWaermepumpeHeute: "COP heute", EnergieGesamtHeute: "Strom heute", WaermeWaermepumpeHeute: "Wärme der Wärmepumpe heute", KompressorLaufzeitHeute: "Kompressor-Laufzeit heute", WarmwasserIstTemperatur: "Warmwasser Mitte", WarmwasserUntenTemperatur: "Warmwasser unten", WarmwasserDuschminuten: "Duschminuten", WarmwasserLadezustand: "Speicher-Ladung" }, roomsHistTitle: "Raumtemperaturen", roomsHistSub: "alle Räume über den Tag, ein Name öffnet den Raum", panelPower: "Leistung des Wärmeelements", tempCorr: "Temperaturkorrektur", tempCorrSub: "Einstellung des Bedienteils: wird zur gemessenen Temperatur addiert", panelPowerSub: "vom Typenschild, für die Energie", warmAt: "warm ca. {t}", targetAt: "um {t}", limits: "Grenzen", limitsSub: "niedrigstes und höchstes Soll, für alle, leer: keine", limLow: "von", limHigh: "bis", notSet: "nicht eingetragen", allOn: "{a} von {b} Räumen an",
    allOff: "Wärmeelemente aller Räume aus", allOnDone: "Wärmeelemente aller Räume an",
    element: { off: "Wärmeelement aus", ready: "Wärmeelement bereit", heating: "Wärmeelement heizt" },
    ventilation: "Lüftung", mode: "Betriebsart", boostSub: "läuft {m} Minuten, dann zurück", waterTarget: "Solltemperatur",
    pump: "T300 in Betrieb", pumpSub: "aus: das ganze Warmwasser-Modul steht, auch der Heizstab", heater: "Heizstab", heaterSub: "schneller, braucht mehr Strom",
    now: "Jetzt", range: "{a} bis {b} °C in {s}-°C-Schritten", released: "Wärmeelement freigegeben",
    releasedSub: "heizt elektrisch zu, wenn der Raum zu kalt ist", winOpen: "Fenster offen (die Temperatur fällt schnell)", keyLock: "Tastensperre", keyLockSub: "nur am Bedienteil umschaltbar", keyLockOn: "Tastensperre an", keyLockOff: "Tastensperre aus",
    more: "Alle Werte", device: "Gerät in Home Assistant öffnen", groups: { temp: "Temperaturen", meas: "Messwerte", state: "Zustände", set: "Einstellungen" },
    tl: { title: "Verlauf: alles", sub: "Luft, Kältekreis, Antriebe und Leistung auf einer Zeitachse", open: "Alle Verläufe",
      groups: { air: "Luft", circ: "Kältekreis", drive: "Antriebe", power: "Leistung" },
      s: { hot: "Druckgas", pre: "vor Kondensator", suc: "Sauggas", evap: "Verdampfer", sup: "Zuluft", ext: "Abluft", comp: "Kompressor", all: "Gesamt", vent: "Lüftung" } },
    ice: "Vereisung", iceShort: "Eis {n} %", airq: "Luftqualität",
    ps: { title: "Automatiken pausieren", text: "Hält alle Automatiken an, als wären sie ausgeschaltet, etwa für den Kundendienst oder zum Ausprobieren. Danach laufen sie von selbst weiter. Schnellaktion, Party, Urlaub und „Elektrisches Heizen sperren“ laufen weiter, auch der Taupunkt-Schutz beim Kühlen.",
      h2: "2 Stunden", tomorrow: "bis morgen 6 Uhr", open: "bis ich sie beende", on: "Automatiken pausiert", until: "Automatiken pausiert bis {t}", go: "Jetzt fortsetzen", held: "Pausiert", leg: "Auch der Legionellenschutz ruht so lange. Eine Pause sollte deshalb nicht länger als ein paar Tage dauern." },
    cu: { title: "Anlagen im Vergleich", per: { week: "Woche", month: "Monat", year: "Jahr" }, head: ["Anlage", "Strom", "Raumwärme", "COP", "Kosten"], sum: "Zusammen", hint: "Strom mit Warmwasser, Raumwärme aus Wärmepumpe und Wärmerückgewinnung.",
      since: "{u} zählt erst seit {d}.", worse: "{a} macht aus einer Kilowattstunde Strom weniger Wärme als {b} (COP {x} statt {y})." },
    un: { title: "Anlagen", sub: "Antippen öffnet die Seite der Anlage", here: "diese Seite", gone: "keine Verbindung", pick: "andere Anlage wählen" },
    hc: { title: "Gesundheitscheck", sub: "Alles, was die Anlage gerade misst, in einem Blick", ok: "alles im grünen Bereich", warn: "{n} Punkte prüfen", warn1: "1 Punkt prüfen",
      off: "–", hint: "Grenzen sind Richtwerte aus Proxons Modbus-Liste und Erfahrung, keine Herstellerangaben. Ein Tipp öffnet den Verlauf.",
      fault: ["Störung", "keine", "Störung meldet die Anlage"], filter: ["Filter", "noch {n} {n|Tag|Tage}", "bald wechseln", "fällig: Abschaltung in {n} {n|Tag|Tagen}"],
      sh: ["Überhitzung", "{v} K (Soll {s} K)", "seit über 30 min weit vom Soll", "nur beim Heizen, nicht beim Abtauen", "schwankt im Betrieb"],
      thaw: ["Abtauen", "{n}-mal in {h} h Lauf", "ungewöhnlich oft"], ice: ["Vereisung", "{n} %", "über der Schwelle, ohne abzutauen"],
      rec: ["Wärmerückgewinnung", "{n} %", "7 Tage Ø {a} % statt {b} %"], fans: ["Lüfter", "Zuluft {a}, Abluft {b} U/min", "laufen {n} % auseinander"],
      starts: ["Kompressor-Starts", "{n} heute", "taktet", "startet oft"], clock: ["Uhr der Anlage", "stimmt", "{n} min daneben"],
      hum: ["Luftfeuchte", "{n} %", "trocken", "feucht"], leg: ["Legionellenschutz (Anlage)", "vor {n} {n|Tag|Tagen}", "länger als 7 Tage her", "Prüfung ausgeschaltet"],
      t300: ["Warmwasser-Verdampfer", "{n} °C", "lange unter der Abtau-Grenze"],
      fanRise: ["Filter laut Lüfterdrehzahl", "+{n} %", "Lüfter drehen schneller als mit sauberem Filter", "sammelt noch Daten (einige Wochen)"] },
    filterStop: "Abschaltung in {n} {n|Tag|Tagen}", levelHours: "Laufzeit je Stufe", fanSet: "Lüfterleistung je Stufe, Zuluft / Abluft (Einstellung der Anlage)", levelShare: "Stufe {l}", preOn: "Vorwärmung an", preOff: "Vorwärmung aus", preT8: "nach Vorwärmung {v}",
    close: "Schließen", warmer: "Wärmer", colder: "Kälter", more: "Mehr", less: "Weniger", undo: "Rückgängig",
    unavailable: "nicht erreichbar", nowLabel: "Jetzt", switchingOn: "wird eingeschaltet …", switchingOff: "wird ausgeschaltet …",
    holidayNow: "Urlaubsmodus läuft ab sofort",
    holidayDates: "Bitte Abreise und Rückkehr eintragen.", holidayWaits: "Beginnt am {a} und endet am {b} von selbst.", holidayRuns: "Läuft und endet am {b} von selbst.",
    holidayShort: "Die Reise ist kürzer als die Aufwärmzeit. So startet der Urlaubsmodus nicht.",
    holidayOrder: "Die Rückkehr liegt vor der Abreise. Bitte die Daten prüfen.", home: "Zuhause", energy: "Energie", review: "Rückblick", settings: "Einstellungen", status: "Status",
    stopBottom: "Die Wärmepumpe schaltet ab, wenn unten das Soll erreicht ist (gelernt). Danach richtet sich „voll um“.",
    stopMid: "Die Wärmepumpe schaltet ab, wenn die Mitte das Soll erreicht (gelernt). Danach richtet sich „voll um“.",
    stopUnknown: "Noch nicht gesehen, bei welchem Fühler die Wärmepumpe abschaltet. Bis dahin rechnet „voll um“ mit dem wärmeren.",
    fold: { less: "Weniger zeigen", more: "Mehr zeigen" },
    report: { go: "Bericht kopieren", label: "Bericht", hint: "Kurzer Text für GitHub oder das Forum: Versionen, Verbindung, Störungen und Hinweise. Ohne Geräte-ID, Zugangsdaten und Raumnamen.",
      done: "Bericht kopiert. Du kannst ihn jetzt einfügen.", byHand: "Kopieren ging hier nicht. Bitte den Text markieren und kopieren.",
      way: "Verbindung", ways: { local: "Heimnetz", cloud: "Proxon-Server", demo: "Demo-Anlage", bridge: "Bridge-Add-on" }, mode: "Betriebsart", faults: "Störungen", last: "Letzte Störung", notes: "Hinweise", none: "keine", yes: "ja", room: "Raum" },
    link: { label: "Wiederholte Anfragen", day: "In den letzten 24 Stunden", val: "{r} von {n}, {l}", good: "gut", some: "erhöht", many: "zu viele", wait: "wird noch gezählt", off: "ausgeschaltet", short: "viele Anfragen wiederholt",
      why: { some: "Ab und zu geht im Heimnetz eine Antwort der Anlage verloren. Die Anfrage wird dann wiederholt.", many: "Im Heimnetz gehen viele Antworten der Anlage verloren. Einzelne Abfragen können deshalb ausfallen." },
      failed: ["1 Abfrage blieb ganz ohne Antwort", "{n} Abfragen blieben ganz ohne Antwort"], failedShort: "ohne Antwort: {n}",
      tips: ["Läuft noch etwas, das mit der Anlage spricht, zum Beispiel eine zweite Proxon-Integration? Zum Test abschalten.", "Anderes LAN-Kabel und anderen Anschluss am Switch probieren.", "Hängt die Anlage über WLAN oder Powerline am Netz? Ein Kabel ist zuverlässiger."] },
    first: { title: "Wie viel möchtest du sehen?", sub: "Gilt nur für dich. Ändern kannst du das jederzeit in den Einstellungen unter „Darstellung“.",
      simple: ["Nur das Wichtigste", "Räume, Warmwasser und Lüftungsstufe"], all: ["Alles zeigen", "Auch Anlage, Energie, Rückblick und Einstellungen"] },
    simple: { text: "Nur Räume, Warmwasser und Lüftungsstufe. Gilt nur für dich.", on: "Einfache Ansicht", off: "Alle Bereiche anzeigen", fan: "Lüftung", boost: "Intensiv", auto: "Die Anlage wählt die Stufe gerade selbst." },
    rp: { copy: "Auf andere Räume übertragen", copyTo: "Diesen Plan übernehmen für:", copyAll: "Alle", copyGo: "Übertragen", copied: "Plan auf {n} Räume übertragen", comfort: "Komfort", eco: "Absenkung", wd: "Mo–Fr", we: "Sa–So", add: "+ Zeit", none: "ganztags Absenkung", saved: "Gespeichert",
      hint: "In den Zeiten gilt Komfort, sonst Absenkung. Am Bedienteil geänderte Werte bleiben bis zum nächsten Wechsel. Pausiert im Urlaubs- und Partymodus.", paused: "pausiert (Urlaub oder Party)" },
    find: { ph: "Einstellung suchen", none: "Nichts gefunden. Versuch es mit einem anderen Wort.", count: "{n} Treffer", room: "Zuhause, dann den Raum antippen", opts: "Optionen der Integration in Home Assistant",
      words: { copy: "Issue GitHub Forum Fehler melden Rückmeldung Diagnose", auto: "Pause anhalten Kundendienst Wartung stoppen", data: "Stromausfall Backup Sicherung wiederherstellen zurückholen exportieren importieren", look: "Design Aussehen Farbe Thema Wand-Tablet", quick: "Knopf Taste Schalter Taster NFC Widget Sprache Kochen Handy Nachricht Benachrichtigung", holiday: "Abwesend Ferien Reise", water: "Speicher Boiler Dusche", vent: "Luft Lüfter Ventilator", schedule: "Zeitplan Wochenplan", rplan: "Zeitplan Raumplan Heizzeiten", conn: "Netzwerk Internet Heimnetz", night: "Absenkung Schlafen", coolrel: "Klima Sommer", heatlock: "Wärmeelement Heizpanel", window: "Lüften offen", mold: "Feuchte Schimmel", legcheck: "Meldung Warnung abschalten Legionellenprüfung", cooldew: "Kondenswasser Feuchte", party: "Gäste Besuch", solar: "Photovoltaik Sonne Solar", pvcool: "Photovoltaik Sonne Solar", price: "Tarif Tibber", T300DisplayStandby: "Bildschirm Standby Speicher T300" },
      rooms: [["Grenzen für das Soll", "niedrigstes höchstes Raum Kinderzimmer"], ["Leistung des Wärmeelements", "Watt Heizpanel Verbrauch"]],
      options: [["Wetter für den Wochen-Ausblick", "Außenfühler Außentemperatur Wetterdienst Entität"], ["Fester Strompreis", "Kosten Euro Cent"], ["Sensor für den Strompreis", "Tarif Tibber"], ["Sensor für Solarüberschuss", "Photovoltaik PV Einspeisung"], ["Räume im Obergeschoss oder Keller", "Etage Stockwerk Geschoss"], ["Monatsbericht und Wochenbericht", "Benachrichtigung Handy senden"], ["Verbindung und IP-Adresse", "Heimnetz Bridge Cloud"], ["Abfrageintervall", "Sekunden aktualisieren"], ["Nur lesen", "Schreiben sperren"], ["Leistung von Warmwasser-Wärmepumpe und Heizstab", "Watt"]] },
    news: { step: "Neu: {n} von {m}", skip: "Überspringen", updated: "Neue Version. Die Seite lädt neu …",
      items: { warm: ["Warm um", "Liegt ein Raum unter seinem Soll und wird wärmer, steht an der Kachel, wann er es erreicht (z. B. „um 18:40“). Jeder Raum lernt dafür, wie schnell er warm wird."],
        cooldew: ["Kühlung: Taupunkt-Schutz", "Kühlt die Wärmepumpe die Zuluft bis knapp an den Taupunkt der Raumluft, kann sich Kondenswasser an Kanälen und Auslässen bilden. Eine halbe Stunde unter 1 K Abstand: Hinweis oben; eingeschaltet pausiert die Kühlung dann jeweils eine Stunde."],
        mold: ["Schimmel-Wächter", "Berechnet je Raum die Feuchte an der kältesten Wandstelle. Wird es dort über Stunden zu feucht, kommt oben ein Hinweis; eingeschaltet lüftet die Anlage solange mehr, im ECO-Komfortbetrieb mit kurzen Stößen Intensivlüftung."],
        rooms: ["Räume: Grenzen und Wärmeelement-Check", "Im Raum antippen: niedrigstes und höchstes Soll festlegen (Admins), z. B. Kinderzimmer bis 22 °C. Heizt ein Wärmeelement stundenlang ohne Wirkung, steht das oben als Hinweis."],
        review: ["Neuer Tab Rückblick", "Jahres- und Monatsrückblick, Spar-Rechner, Monate, Haus-Check und Meilensteine stehen jetzt hier."],
        energy: ["Energie aufgeräumt", "Oben Jetzt und Laufzeit, darunter das Diagramm; Heizstab und Wärmerückgewinnung nebeneinander."],
        kiosk: ["Wand-Tablet", "Eine eigene Ansicht für ein Tablet an der Wand: Uhr, Zustand, Lüftung, Heizstab und Räume. Hier öffnen."],
        t300: ["Display des Speichers", "Wann das Display des Warmwasserspeichers ausgeht, jetzt hier einstellbar."],
        faults: ["Störungen im Rückblick", "Jede Störung mit Datum, Dauer und was es war, auch die, die nachts von selbst wieder weg waren."],
        bypass: ["Bypass-Wächter", "Bleibt die Bypassklappe zu, obwohl das Haus warm und es draußen kühler ist, oder steht sie bei Kälte offen, erscheint ein Hinweis."],
        flow: ["Energiefluss", "Wohin der Strom geht und wie viel Wärme daraus wird, mit dem, was die Wärmerückgewinnung gratis zurückholt. Heute, Woche oder Monat."],
        changes: ["Änderungen im Rückblick", "Wer wann was an der Anlage verstellt hat: Home Assistant oder jemand am Raumpanel, am Bedienteil oder in der App. Eine Änderung von außen lässt sich mit einem Tipp zurückstellen."],
        rpcopy: ["Raumplan übertragen", "Den Wochenplan eines Raums mit einem Tipp für andere Räume übernehmen."],
        quick: ["Schnellaktionen", "Eigene Knöpfe, z. B. „Kochen“: setzen ein paar Werte und stellen sie nach der Zeit von selbst zurück. Anlegen in den Einstellungen unter Schnellaktionen."],
        snap: ["Einstellungen sichern", "Raum-Sollwerte, Wochenplan, Warmwasser und mehr, jede Woche von selbst gesichert. Nach einem Service-Besuch mit einem Tipp zurückholen."],
        fx: ["Wirkung einer Änderung", "Eine Woche nach einer Änderung steht darunter, wie viel Strom am Tag danach gebraucht wurde, im Vergleich zur Woche davor, mit dem Wetter."],
        fwlog: ["Filterwechsel", "Jeder Filterwechsel mit Datum und Laufzeit, dazu wie oft im Schnitt gewechselt wird."],
        find: ["Suche in den Einstellungen", "Tipp ein Wort ein, z. B. „Display“, „Bypass“ oder „Stromausfall“. Ein Treffer öffnet die Einstellung; was woanders liegt, steht mit dem Weg dabei."],
        why: ["Warum gerade?", "Tipp auf Lüftung, Warmwasser oder Wärmepumpe: Greift eine Automatik ein, steht dort welche, warum und was danach passiert, mit dem Weg zu ihrer Einstellung."],
        wlog: ["Warmwasser-Protokoll", "Jedes Aufheizen des Speichers mit Dauer, Temperaturen, geschätztem Strom und dem Anteil des Heizstabs."],
        runs: ["Laufverhalten", "Tipp auf die Wärmepumpe: Unter „Laufzeiten“ steht, bei welcher Außentemperatur sie durchläuft und ab wann sie nur kurz läuft."],
        trial: ["Spar-Versuch", "Findet heraus, ob eine andere Lüftungsstufe oder Warmwasser-Temperatur bei dir wirklich Strom spart. Die Anlage wechselt dafür zwei bis drei Wochen lang mittags hin und her."],
        trialn: ["Spar-Versuch: Nachtabsenkung", "Misst, ob die Nachtabsenkung bei dir Strom spart oder ob das Aufheizen am Morgen alles wieder verbraucht."],
        relief: ["Neues Aussehen: Relief", "Gewölbte Karten, helle Tasten in Mulden, und heizende Räume glühen von unten. Relief ersetzt Liquid Glass und Soft; hier wählst du auch Leitstand oder Kachelwand."],
        accent: ["Farbe wählen", "Relief gibt es in Grün, Blau, Kupfer und Himbeere. Die Farbe gilt auch für die Dashboard-Karten."],
        roomcard: ["Neue Karten fürs Dashboard", "Räume, Warmwasser und Energie gibt es jetzt als Karten: Dashboard bearbeiten, Karte hinzufügen, nach „Proxon“ suchen."],
        ktank: ["Speicher auf dem Wand-Tablet", "Das Wand-Tablet zeigt jetzt den Speicher: Füllstand und Duschminuten. Beim Laden glüht er."],
        quickall: ["Schnellaktionen überall", "Jede ist jetzt auch ein Schalter in Home Assistant: für Wandtaster, NFC-Tag, Handy-Widget und Automationen. „Starte Kochen“ geht per Sprache, auf dem Wand-Tablet gibt es Knöpfe, und „+15 min“ verlängert die laufende."],
        quickcard: ["Karte für Schnellaktionen", "Deine Schnellaktionen als Knöpfe auf jedem Dashboard, mit Restzeit und „+15 min“. Dashboard bearbeiten, Karte hinzufügen, nach „Proxon“ suchen."],
        quicktell: ["Nachricht vor dem Ende", "Auf Wunsch meldet sich dein Handy 3 Minuten bevor eine Schnellaktion endet. In der Nachricht kannst du verlängern oder gleich beenden. Hier je Aktion einstellen."],
        legcheck: ["Legionellen-Prüfung abschaltbar", "Die Meldung, wenn das Warmwasser eine Woche nicht 60 °C erreicht hat, lässt sich hier ausschalten."],
        marks: ["Markierungen in den Verläufen", "Im Verlauf eines Raums und in allen anderen Verläufen steht jetzt, was an dem Tag war: verstellte Werte, Warmwasserladungen, Störungen, Filterwechsel. Raum antippen und nach unten blättern."],
        units: ["Zwei Anlagen in einem Home Assistant", "Für Einliegerwohnung oder Doppelhaus: Eine zweite Anlage bekommt eine eigene Seite in der Seitenleiste. Hinzufügen unter Einstellungen, Geräte & Dienste, Proxon Control."],
        unitsw: ["Zwischen Anlagen wechseln", "Auf den Namen der Anlage oben tippen: Die Auswahl zeigt alle Anlagen und ob bei einer etwas zu prüfen ist."],
        pause: ["Automatiken pausieren", "Ein Knopf hält alle Automatiken für 2 Stunden, bis morgen oder bis zum Beenden an. Oben auf der Seite steht dann, bis wann."],
        cmpunits: ["Anlagen im Vergleich", "Strom, Raumwärme, COP und Kosten aller Anlagen nebeneinander, für Woche, Monat und Jahr."],
        roomrow: ["Raum-Karten: kompakt und mit Wärmeelement", "Die Karten „Proxon Raum“ und „Proxon Räume“ fürs Dashboard gibt es auch als eine Zeile je Raum. Ein Knopf schaltet das Wärmeelement, dazu auf Wunsch die Luftfeuchte. Umschalten: Karte bearbeiten, Größe."],
        roomsize: ["Räume auch als Zeilen", "Unter Darstellung lassen sich die Raumkacheln auf „Kompakt“ stellen: eine Zeile je Raum, mit − und + direkt daneben. Das gilt in allen drei Designs."],
        cardmode: ["Karte „Proxon“ mit Betriebsart", "Auf der Dashboard-Karte „Proxon“ lässt sich die Betriebsart anzeigen und umstellen: Karte bearbeiten, „Betriebsart zeigen“. Ihre Höhe richtet sich jetzt nach dem Inhalt."],
        co2own: ["Eigener CO₂-Sensor", "Deine Anlage hat keinen CO₂-Fühler? Wähle einen Sensor aus Home Assistant: Einstellungen, Geräte & Dienste, Proxon Control, Konfigurieren. Der Wert steht dann hier und auf der Karte „Proxon“. Die Lüftung richtet sich nicht danach."],
        simpleset: ["Lieber weniger auf der Seite?", "Unter Darstellung schaltest du die „Einfache Ansicht“ ein: nur Räume, Warmwasser und Lüftungsstufe. Sie gilt nur für dich, zurück geht es unten auf der Seite."],
        fold: ["Karten einklappen", "Mit „Weniger zeigen“ werden die Karten „Lüftungsanlage“ und „Warmwasser“ kurz: nur noch das Wichtigste und der Schalter. Das gilt nur für dich, „Mehr zeigen“ klappt sie wieder auf."],
        linkq: ["Wie gut ist die Verbindung?", "Geht im Heimnetz eine Antwort der Anlage verloren, wird noch einmal gefragt. Hier steht, wie oft das vorkommt, und was du prüfen kannst, wenn es zu viel wird."],
        report: ["Bericht kopieren", "Für eine Rückmeldung auf GitHub oder im Forum: ein kurzer Text mit Versionen, Verbindung, Störungen und Hinweisen. Ohne Geräte-ID, Zugangsdaten und Raumnamen."],
        resend: ["Anfragen wiederholen: an oder aus", "Kommt im Heimnetz keine Antwort, fragt die Integration noch einmal. Hier kannst du das ausschalten, zum Beispiel um dein Netz zu testen."],
        trip: ["Urlaub: sofort oder geplant", "„Urlaubsmodus“ startet sofort. „Urlaubsmodus geplant“ startet zur Abreise und endet vor der Rückkehr von selbst."],
        activity: ["Proxon in „Aktivität“", "Home Assistant zeigt unter Aktivität jetzt ganze Sätze: Schnellaktion gestartet, Warmwasser geladen, Filter gewechselt, Störung, Änderung am Gerät."],
        dknav: ["Leitstand: Sprungleiste", "Direkt zu Anlage, Luft, Warmwasser oder Räumen springen. Die Leiste zeigt auch, wo du gerade bist."],
        outage: ["Nach einem Stromausfall", "War die Anlage länger nicht erreichbar und sind danach Einstellungen anders, erscheint ein Hinweis. Der Stand von vorher steht hier und lässt sich zurückholen."],
        outdoor: ["Außenfühler-Check", "Der Außenfühler der Anlage wird mit dem Wetterdienst verglichen. Misst er über Tage daneben oder wird er nur tagsüber warm (Sonne), erscheint ein Hinweis."] } },
    // why a value is as it is now: [title, facts ("|" between lines; a line with a missing value is left out)]
    why: { title: "Warum gerade?", open: "Zur Einstellung „{s}“", at: "um {t}", day: "am {d} um {t}", ha: "Über Home Assistant eingestellt, {w}", other: "Am Gerät oder in der App eingestellt, {w}",
      schedule: "Nach Wochenprogramm bis {u}",
      fan: { auto: { t: "Die Anlage wählt die Stufe selbst, gerade Stufe {l}", co2: "CO₂ {v} ppm, Grenze {g} ppm", co2Hi: "CO₂ {v} ppm, über deiner Grenze von {g} ppm. Dann lüftet sie stärker", hum: "Feuchte {v} %, Grenze {g} %", humLo: "Feuchte {v} %, unter deiner Grenze von {g} %. Dann lüftet sie schwächer, damit die Luft nicht zu trocken wird" }, mold_air: ["Der Schimmel-Wächter lüftet kurz durch", "{r}: {h} % Feuchte an der kältesten Wandstelle|Intensivlüftung bis {u}"], mold: ["Der Schimmel-Wächter lüftet eine Stufe höher", "{r}: {h} % Feuchte an der kältesten Wandstelle|Danach zurück auf Stufe {b}"],
        night_cooling: ["Die Nachtkühlung lüftet mit kühler Außenluft", "Innen {i}°, außen {o}°|Danach zurück auf Stufe {b}"],
        heat_protection: ["Der Hitzeschutz lüftet nur auf Stufe 1", "Außen {o}°, innen {i}°|Danach zurück auf Stufe {b}"],
        party: ["Der Partymodus lüftet stärker", "Bis {u}"], holiday: ["Im Urlaubsmodus läuft die Lüftung auf Stufe 1", "Bis {u}"],
        quick: ["Die Schnellaktion „{n}“ läuft", "Bis {u}|Danach zurück auf Stufe {b}"],
        trial: ["Ein Spar-Versuch wechselt mittags die Stufe", "Nächster Wechsel {u}|Vor dem Versuch war Stufe {b} eingestellt"] },
      water: { solar: ["Mehr Warmwasser, weil Sonnenstrom übrig ist", "Überschuss gerade {v} W|Seit {s}|Danach zurück auf {b}°"],
        price: ["Mehr Warmwasser, weil der Strom gerade günstig ist", "Preis gerade {v} ct/kWh|Seit {s}|Danach zurück auf {b}°"],
        boost: ["Der Boost heizt mit dem Heizstab", "Warmwasser war unter {l}°|Seit {s}|Danach zurück auf {b}°"],
        legionella: ["Der Legionellenschutz heizt auf 60°", "Seit {s}|Danach geht der Heizstab wieder in den Zustand von vorher"],
        holiday: ["Im Urlaubsmodus ist das Warmwasser aus", "Bis {u}"], quick: ["Die Schnellaktion „{n}“ läuft", "Bis {u}|Danach zurück auf {b}°"],
        trial: ["Ein Spar-Versuch wechselt mittags die Temperatur", "Nächster Wechsel {u}|Vor dem Versuch waren {b}° eingestellt"] },
      cool: { dew_point: ["Die Kühlung pausiert, sonst könnte Tauwasser entstehen", "Zuluft war nur {m} K über dem Taupunkt|Bis {u}"],
        solar: ["Kühlen, weil Sonnenstrom übrig ist", "Überschuss gerade {v} W|Seit {s}"] } },
    tour: { start: "Tour durch die Seite", step: "{n} von {m}", next: "Weiter", back: "Zurück", done: "Fertig", skip: "Beenden",
      steps: [["Alles auf einen Blick", "Hier steht, ob alles läuft. Echte Probleme erscheinen darüber als Hinweis, auch geänderte Einstellungen nach einem Stromausfall oder ein falsch messender Außenfühler."],
        ["Räume", "Jeder Raum mit Ist und Soll. Antippen öffnet den Raum mit Thermostat und Wärmeelement."],
        ["Die Anlage", "Die Luftwege mit ihren Temperaturen. Ein Wert öffnet seinen Verlauf; oben stellst du Lüftung, Wärmepumpe und Intensivlüftung. Greift eine Automatik ein, steht dort auch, warum."],
        ["Warmwasser", "Temperatur, Duschzeit und wann der Speicher voll ist. Antippen zum Einstellen."],
        ["Springen im Leitstand", "Anlage, Luft, Warmwasser und Räume liegen nebeneinander. Wischen oder hier antippen."],
        ["Energie", "Was die Anlage gerade braucht und wie lange sie läuft, darunter Verbrauch, der Energiefluss vom Strom zur Wärme, Kosten, Heizstab, Wärmerückgewinnung und der Ausblick auf die Woche."],
        ["Rückblick", "Jahr und Monate, Spar-Rechner, Spar-Versuch, Haus-Check und Meilensteine. Weiter unten: jede Störung, wer wann was verstellt hat (mit der Wirkung danach; eine Änderung von außen lässt sich zurückstellen), das Warmwasser-Protokoll und die Filterwechsel."],
        ["Einstellungen", "Mit Suche oben. Automatiken, Warmwasser, Zeitplan und Raumpläne (auf andere Räume übertragbar), Urlaub, eigene Schnellaktionen, die Sicherung der Anlagen-Einstellungen und das Design der Seite."],
        ["Schnellaktionen", "Eigene Knöpfe wie „Kochen“: setzen ein paar Werte und stellen sie nach der Zeit von selbst zurück. Ein Tipp auf die laufende beendet sie, „+15 min“ verlängert sie."],
        ["Anpassen", "Bereiche ein- und ausblenden und verschieben. Gilt für deinen Benutzer. Die Tour findest du in den Einstellungen ganz unten."]] },
    sv: { title: "Spar-Rechner", ask: "Alle Räume", less: "kühler", more: "wärmer", same: "wie jetzt", year: "im Jahr", kwh: "kWh Strom im Jahr",
      saveW: "weniger", costW: "mehr", sub: "Wärme {h} kWh, Strom {p} kWh, {r} % {w} Strom", subNo: "Wärme {h} kWh, {r} % {w} Strom", noPrice: "mit Strompreis in Euro",
      hint: "aus {n} Heiztagen, {k} kWh Wärme je Grad und Tag",
      none: "Der Rechner braucht zwei Wochen Heiztage. Er füllt sich von selbst.", wait: "{n} von 14", waitU: "Heiztagen",
      flat: "Die Heiztage waren bisher zu gleich. Der Rechner braucht auch kältere oder mildere Tage." },
    data: { text: "Tageswerte (Wärme, COP, Abtauen, Heizstab), Komfort-Tage und gelernte Warmwasser-Werte als Datei, z. B. für eine Neuinstallation. Ohne Zugangsdaten.",
      save: "Herunterladen", load: "Einspielen", auto: "Automatisch jeden Montag in den Ordner proxon_control_backups von Home Assistant (die letzten 4). Einspielen ergänzt nur fehlende Tage.",
      done: "Eingespielt: {n} {n|Tag|Tage}, {c} Komfort-Tage ergänzt", bad: "Die Datei ist keine Sicherung von Proxon Control." },
    kiosk: { fan: "Lüftung", less: "Stufe niedriger", more: "Stufe höher", water: "Warmwasser", rod: "Heizstab", air: "Kurz mehr Luft", boost: "Intensiv", party: "Party",
      full: "Vollbild", exit: "Normale Ansicht", level: "Lüftung Stufe {n}", levelBoost: "Intensivlüftung", shower: "Warmwasser für {m} min", auto: "die Anlage wählt die Stufe",
      out: "Außen {v}", full_at: "voll ca. {t}", rodRuns: "Heizstab heizt", rodAllowed: "Heizstab freigegeben, heizt bei Bedarf", target: "Soll {v}", heats: "heizt", link: "Wand-Tablet", linkSub: "Uhr, Zustand und die wichtigsten Knöpfe im Vollbild, nachts gedimmt", open: "Öffnen" },
    edash: { text: "Den Strom der Anlage auch im Energie-Dashboard von Home Assistant sehen?", go: "Eintragen",
      done: "Eingetragen: {n} Zähler, im Energie-Dashboard unter „Einzelne Geräte“", there: "Schon im Energie-Dashboard eingetragen" },
    house: { title: "Haus-Check", per: "Heizwärme am Tag, wenn es draußen 0 °C hat",
      deg: "Je Grad kälter etwa {k} kWh mehr, je Grad wärmer weniger.", limit: "Ab etwa {l} °C draußen muss nicht mehr geheizt werden.",
      yearEst: "In einem durchschnittlichen Jahr wären das etwa {y} kWh.", yearOwn: "In den letzten zwölf Monaten waren es {y} kWh.", yearSoon: "Die Menge fürs ganze Jahr folgt ab 30 Heiztagen, vorher wäre sie geraten.",
      area: "Wohnfläche", areaPh: "z. B. 140", load: "Heizlast {w} W/m² bei −12 °C", loadYear: "{h} kWh/m² im Jahr", wait: "{n} von 14", waitU: "Heiztagen",
      kfw: "Geschätzt {a}", between: "Geschätzt zwischen {a} und {b}", scale: ["Passiv", "KfW 40", "KfW 55", "KfW 70", "saniert", "Altbau"],
      cls: { passive: "Passivhaus", kfw40: "KfW 40", kfw55: "KfW 55", kfw70: "KfW 70", renovated: "teilsaniertem Altbau", old: "unsaniertem Altbau" }, clsOne: { renovated: "teilsanierter Altbau", old: "unsanierter Altbau" },
      kfwHint: "Die KfW-Stufe ist aus der gemessenen Heizlast geschätzt und kein Nachweis. Offiziell vergleicht die KfW Dämmung und Energiebedarf mit einem Referenzhaus.",
      panels: { counted: "Gezählt ist, was Wärmepumpe und Wärmeelemente abgeben, ohne Wärmerückgewinnung, Kamin, Sonne und Warmwasser.",
        soon: "Gezählt ist nur die Wärmepumpe. Die Wärmeelemente kommen dazu, sobald genug Tage mit ihnen erfasst sind. Bis dahin kann dein Haus besser aussehen, als es ist.",
        power: "Die Wärmeelemente fehlen noch, deshalb kann dein Haus besser aussehen, als es ist. Tippe auf den Raum und trage die Leistung seines Wärmeelements ein, dann zählen sie mit." },
      hint: "Aus {n} Heiztagen berechnet (Fachwert: {w} W/K).",
      noArea: "Mit der Wohnfläche siehst du, welcher KfW-Stufe das etwa entspricht.",
      none: "Zeigt bald, wie viel Heizwärme dein Haus bei Kälte braucht. Dafür zählt die Anlage zwei Wochen lang die Wärme der Wärmepumpe, von selbst.",
      spread: "Genug Tage sind da, aber alle waren ähnlich kalt. Sobald das Wetter um mindestens 4 Grad schwankt, erscheint das Ergebnis." },
    rodb: { title: "Heizstab", month: "Heizstab im {m}", sub: "{n} {n|Start|Starts} in {h} h", boost: "davon Boost {p} %", none: "lief diesen Monat nicht", plain: "ohne Boost", withBoost: "mit Boost",
      often: "Lief an {n} der letzten 7 Tage. Die Wärmepumpe schafft das Soll allein nicht, oder der Boost springt oft an." },
    flow: { title: "Energiefluss", per: { day: "Heute", week: "Woche", month: "Monat" }, sub: { day: "Wärme für die Räume heute, aus {e} kWh Strom", week: "Wärme für die Räume diese Woche, aus {e} kWh Strom", month: "Wärme für die Räume diesen Monat, aus {e} kWh Strom" },
      times: "{x}-mal so viel Wärme wie Strom.", free: "{p} % davon holt die Wärmerückgewinnung gratis aus der Abluft zurück.", cop: "Wärmepumpe COP", water: "Warmwasser", cost: { day: "Kosten heute", week: "Kosten diese Woche", month: "Kosten diesen Monat" },
      colL: "Strom und Abluft", colR: "Wärme", gratis: "gratis", none: "Noch keine Werte für diesen Zeitraum. Die Wärme zählt die Integration ab heute.",
      n: { wrg: "Wärmerückgewinnung", wrgS: "Abluft", comp: "Kompressor", fan: "Lüftung", wwp: "Warmwasser-WP", wwpS: "Speicher-WP", rod: "Heizstab", rooms: "Räume", water: "Warmwasser", waterE: "Strom" } },
    tr: { title: "Spar-Versuch", text: "Lohnt sich eine andere Einstellung bei dir? Die Anlage wechselt mittags zwischen beiden hin und her, und die Seite rechnet das Wetter heraus.",
      kinds: { ventilation: "Lüftung", water: "Warmwasser", night: "Nachtabsenkung" }, level: "Stufe {n}",
      night: ["ohne Nachtabsenkung", "mit Nachtabsenkung"], nightVs: ["ohne statt mit Nachtabsenkung", "mit statt ohne Nachtabsenkung"], nightCol: ["Ohne", "Mit"], nightKeep: ["Nachtabsenkung aus", "Nachtabsenkung an"], nights: "Nachts", nightAt: "{t}, {s} bis {e} Uhr",
      nightLess: "{b} etwa {d} kWh am Tag weniger", nightMore: "{b} etwa {d} kWh am Tag mehr", now: "Jetzt", test: "Ausprobieren", less: "weniger", more: "mehr",
      change: "Wechsel", daily: "jeden Tag um 12 Uhr", every: "alle {n} Tage um 12 Uhr", span: "Dauer", days: "{n} {n|Tag|Tage}", what: "Gemessen",
      whatV: "Strom für Kompressor, Lüftung und Wärmeelemente", whatW: "Strom für Warmwasser, geschätzt", note: "Gestörte Abschnitte werden wiederholt, dann dauert es länger. Der Legionellenschutz bleibt unberührt.",
      start: "Versuch starten", started: "Spar-Versuch gestartet", stop: "Beenden und zurückstellen", stopped: "Spar-Versuch beendet", versus: "{b} statt {a}",
      begins: "Beginnt {w}", running: "Gerade {v}, bis {w}", paused: "Pausiert: {r}. Weiter ab dem nächsten Mittag ohne Störung.", waiting: "Weiter {w}", progress: "{n} von {m} Abschnitten fertig, noch etwa {d} {d|Tag|Tage}", again: "{n} {n|Abschnitt|Abschnitte} wiederholt",
      later: "Das Ergebnis kommt am Ende, ein Zwischenstand würde anfangs oft täuschen.",
      blocked: "Gerade nicht möglich: {r}.",
      why: { read_only: "nur Lesen ist eingestellt", held: "die Automatiken sind pausiert", fault: "die Anlage meldet eine Störung", holiday: "der Urlaubsmodus ist an", party: "der Partymodus ist an", mode: "die Lüftungsstufe lässt sich nur im Sommer- und Winterbetrieb wählen",
        schedule: "das Wochenprogramm der Lüftung ist an", cooling: "Nachtkühlung oder Hitzeschutz ist aktiv", mold: "in einem Raum droht Schimmel", water_off: "das Warmwasser ist aus", surplus: "Warmwasser mit Sonnenstrom oder günstigem Strom ist an",
        boost: "der Warmwasser-Boost heizt", legionella: "der Speicher ist noch heiß vom Legionellenschutz", quick: "eine Schnellaktion läuft", putting_back: "der alte Wert wird noch zurückgestellt", no_heating: "die Nachtabsenkung lässt sich nur im Winter- und Komfortbetrieb vergleichen", no_night: "Beginn und Ende der Nachtabsenkung sind gleich", too_warm: "draußen ist es zu warm, es wird kaum geheizt", missing: "der Wert fehlt" },
      ended: { changed: "Vorzeitig beendet: Jemand hat die Einstellung geändert. Sie bleibt, wie sie jetzt ist.", changed_night: "Vorzeitig beendet: Jemand hat Temperatur oder Zeiten der Nachtabsenkung geändert. Ob sie an ist, gilt wieder wie vor dem Versuch.", mold: "Vorzeitig beendet: In einem Raum droht Schimmel. Die alte Einstellung gilt wieder.", disturbed: "Vorzeitig beendet: Der Versuch wurde zu oft gestört. Die alte Einstellung gilt wieder." },
      saves: "{b} spart etwa {d} kWh am Tag", costs: "{b} braucht etwa {d} kWh am Tag mehr", unclear: "Kein klarer Unterschied", few: "Zu wenige Abschnitte für ein Ergebnis", range: "Unsicherheit {r} kWh", month: "bei diesem Wetter rund {e} im Monat",
      measured: "Gemessen {d} kWh am Tag {w}, Unsicherheit {r} kWh", tip: "{v}: {k} kWh bei {t}°", axis: "kWh am Tag je nach Außentemperatur", axis0: "kWh am Tag",
      rows: { kwh: "Strom am Tag", co2: "CO₂ im Schnitt", room: "Raumluft im Schnitt", shower: "Duschzeit im Schnitt", panel_h: "Wärmeelemente ohne eingetragene Leistung" }, same: "bei gleichem Wetter",
      keep: "{v} behalten", stay: "Bei {v} bleiben", extend: "{n} Tage verlängern", close: "Schließen", done: "{v} bleibt eingestellt", extended: "Spar-Versuch verlängert",
      last: "Letzter Versuch, {v}: {r}." },
    wl: { title: "Warmwasser-Protokoll", avg: "Letzte 30 Tage: {n} {n|Ladung|Ladungen}, im Schnitt {h} und {k} kWh{c}", cost: ", {v}", rod: "Heizstab bei {n} dabei", none: "Noch keine Ladung seit {d}. Jede kommt von selbst dazu.",
      speed: "Die Wärmepumpe erwärmt den Speicher zuletzt um {v}° je Stunde.", slower: "Die Wärmepumpe erwärmt den Speicher zuletzt nur noch um {v}° je Stunde, vorher waren es {b}°.",
      temps: "{a} auf {b}, {h}", with: "Heizstab {h}", cut: "unvollständig", on: "läuft", hm: "{h} h {m} min", m: "{m} min", hint: "Strom geschätzt aus Laufzeit und eingestellter Leistung." },
    fw: { title: "Filterwechsel", avg: "im Schnitt alle {n} Tage", sooner: "zuletzt früher gewechselt als sonst", later: "zuletzt später gewechselt als sonst", usual: "zuletzt wie üblich", after: "nach {n} {n|Tag|Tagen}", hours: "{n} h" },
    qa: { title: "Schnellaktionen", text: "Eigene Knöpfe für die Startseite: Sie setzen ein paar Werte und stellen sie nach der Zeit zurück. Jede ist auch ein Schalter in Home Assistant und hört auf ihren Namen: „Starte Kochen“.",
      add: "+ Neue Schnellaktion", save: "Speichern", saved: "Schnellaktionen gespeichert", none: "Noch keine Schnellaktion.", newName: "Neue Aktion", name: "Name", minutes: "Minuten", minShort: "min (0 = offen)",
      drop: "Löschen", item: "Was", value: "Wert", step: "+ Schritt", unstep: "Schritt entfernen", left: "noch {n} min", on: "läuft", end: "Beenden", min: "{n} min", edit: "Bearbeiten",
      started: "{a} läuft, {n} min", startedOpen: "{a} läuft, bis zum Beenden", ended: "{a} beendet. Werte zurückgestellt",
      more: "+15 min", moreLabel: "{a} 15 Minuten verlängern", longer: "{a} läuft 15 Minuten länger",
      tell: "Nachricht 3 min vor Ende", tellOff: "keine", tellNone: "Für eine Handy-Nachricht vor dem Ende muss ein Handy mit der Home-Assistant-App angemeldet sein.", tellHint: "Die Nachricht kommt aufs Handy, mit den Knöpfen „+15 min“ und „Jetzt beenden“. Offene Aktionen und solche bis 3 Minuten schicken keine." },
    snap: { title: "Einstellungen der Anlage", text: "Raum-Sollwerte, Lüftungs-Wochenprogramm, Betriebsart, Warmwasser, Nachtabsenkung, Bypass und Grenzen, einmal pro Woche von selbst gesichert, hier auch von Hand. Antippen zeigt, was sich seitdem geändert hat.",
      save: "Jetzt sichern", saved: "Einstellungen gesichert", none: "Noch keine Sicherung.", auto: "automatisch", manual: "von Hand", outage: "vor der Unterbrechung", keep: "Passt so", kept: "Einstellungen bleiben wie jetzt", n: "{n} {n|Unterschied|Unterschiede}", same: "wie jetzt", differs: "anders als jetzt",
      back: "Zurückholen", sure: "{n} {n|Einstellung|Einstellungen} zurückschreiben?", go: "Ja, zurückholen", no: "Abbrechen", done: "Einstellungen zurückgeholt", dataTitle: "Gelernte Daten" },
    ch: { title: "Änderungen", count: "{n} seit {d}", none: "Keine Änderung seit {d}.", ha: "Home Assistant", other: "Gerät oder App", on: "an", off: "aus", level: "Stufe {n}", room: "{r} Soll", fx: "Strom danach {b} statt {a} kWh am Tag ({p} %)", fxWater: "Warmwasser-Strom danach {b} statt {a} kWh am Tag ({p} %)", fxWeather: "außen {b}° statt {a}°", fxWeatherBig: "außen {b}° statt {a}°, kaum vergleichbar",
      schedule: "Wochenprogramm Lüftung", scheduleDay: "Wochenprogramm Lüftung {d}", changed: "geändert", back: "Zurückstellen auf {v}", backSay: "{s} zurückstellen auf {v}", backDone: "Zurückgestellt auf {v}",
      names: { Betriebsart: "Betriebsart", Luefterstufe: "Lüftung", Intensivlueftung: "Intensivlüftung", SollWassertemperatur: "Warmwasser Soll", T300Betriebsart: "Warmwasser-Wärmepumpe", "E-Heizstab": "Heizstab", "Soll-E-Heizstab-Temperatur": "Heizstab bis", GlobalKuehlungFreigabe: "Kühlung", Legionellenfunktion: "Legionellenschaltung", NachtabsenkungAktiv: "Nachtabsenkung", NachtabsenkungTemperatur: "Nachtabsenkung auf", ZeitprogrammAktiv: "Wochenprogramm", BypassMinFrischluft: "Bypass: Mindest-Frischluft", GrenzwertCO2: "CO₂-Grenze", GrenzwertFeuchte: "Feuchte-Grenze", T300DisplayStandby: "Display aus nach" } },
    fl: { title: "Störungen", count: "{n} seit {d}", none: "Keine Störung seit {d}.", open: "läuft", min: "{n} min", h: "{n} h", d: "{n} {n|Tag|Tage}", t300: "Warmwasser", unit: "Anlage, Code {c}", unit0: "Anlage" },
    ms: { title: "Meilensteine", count: "{n} erreicht", all: "Alle {n} zeigen", fewer: "Weniger zeigen", next: "Als Nächstes: {l}", heat: "{v} kWh Wärme", co2: "{v} CO₂ gespart", days: "{v} Tage mit Proxon Control",
      cold: "{v} °C gemeistert", cop: "Bester Tag: COP {v}", comfort: "Wohlfühlmonat {v}", calm: "{v} Tage ohne Störung" },
    ol: { title: "Die nächsten 7 Tage", total: "{v} kWh Strom", heat: "Wärme {v} kWh", cost: "Kosten {v}", thaw: "etwa {n}-mal abtauen",
      hint: "Geschätzt aus der Wettervorhersage ({w}) und {n} eigenen Tagen unter 16 °C.", demo: "simuliert" },
    nw: { title: "Neu in Version {v}", sub: "Einmal kurz, was dazugekommen ist.", year: "Jahresrückblick ansehen", ok: "Verstanden", notes: "Alle Änderungen",
      items: [["Jahres- und Monatsrückblick", "Dein Jahr und jeder Monat in Karten: Wärme, COP, Strom und Kosten, kältester Tag, Abtauen, CO₂ gegenüber Gas. Als Bild teilen. Unter Rückblick. Am 1. kommt der Monatsbericht als Benachrichtigung."],
        ["Dashboard-Karte", "„Proxon“ für eigene Dashboards: Betrieb, Temperaturen, Lüfterstufe, Warmwasser. Dashboard bearbeiten → Karte hinzufügen → Proxon."],
        ["Verbindung prüfen", "Prüft Heimnetz und Proxon-Server einzeln, mit Tipps. Geräte & Dienste → Proxon Control → Neu konfigurieren."],
        ["Wochen-Ausblick und Assist", "Strom und Wärme der nächsten 7 Tage aus der Wettervorhersage, unter Energie. Und Assist versteht z. B. „Wie lange kann ich noch duschen?“ oder „Stelle die Lüftung auf Stufe 3“."]] },
    yr: { label: "Jahresrückblick", title: "Dein Jahr {y}", open: "Ansehen", sHeat: "Wärme", sCold: "kältester Tag", since: "seit {d}, {n} {n|Tag|Tage}", none: "Der Rückblick füllt sich mit jedem Tag. Ab einer Woche gibt es ihn.",
      cover: "mit deiner Proxon", heat: "Wärme ins Haus", gasEq: "so viel wie etwa {g} m³ Erdgas", cop: "Jahres-COP {c}", copSub: "aus 1 kWh Strom wurden {c} kWh Wärme",
      bestMonth: "bester Monat: {m} mit COP {c}", money: "Strom und Kosten", power: "Strom der Anlage", from: "ab {m}", cost: "Stromkosten {v}",
      gas: "Mit Wärme zu {p} ct/kWh (Vergleichspreis) hätte das {v} gekostet", less: "{v} weniger", noCmp: "Mit einem Vergleichspreis Wärme in den Einstellungen steht hier der Vergleich, z. B. mit Gas.",
      noStats: "Strom und Kosten kommen aus den Statistiken von Home Assistant. Für dieses Jahr gibt es dort noch nichts.",
      cold: "Der kälteste Tag", coldSub: "{d}, im Schnitt draußen", coldCop: "COP an dem Tag: {c}, Wärme {k} kWh", warm: "Wärmster Tag: {d} mit {t}",
      thaw: "Abtauen", thawN: "{n}×", thawSub: "abgetaut, {k} kWh Strom dafür", thawMax: "Die meisten am {d}: {n}×", thawNone: "Kein einziges Mal abgetaut.",
      comf: "Wohlfühlen", comfSub: "der Zeit nah am Soll (−0,5 bis +1 K)", comfWin: "Fenster offen: {h} h, am längsten {r}",
      rec: "Wärmerückgewinnung", recSub: "im Schnitt zurückgewonnen", recBest: "Beste Woche ab {d}: {v} %", recNone: "Noch keine Messung. Sie läuft nur, solange die Wärmepumpe steht.",
      save: "Als Bild speichern", pdf: "Alle Karten als PDF", prev: "Zurück", next: "Weiter", slide: "Karte {n} von {m}", foot: "Proxon Control {y}",
      co2: "etwa {v} CO₂ weniger als mit Gas",
      powerEst: "Strom der Anlage, aus Wärme und COP gerechnet", mLabel: "Monatsrückblick", mTitle: "Dein {y}", mNoStats: "Strom und Kosten kommen aus den Statistiken von Home Assistant. Für diesen Monat gibt es dort noch nichts.", mCop: "Monats-COP {c}", prevMonth: "Vormonat: COP {c}, {k} kWh Wärme", bestDay: "bester Tag: {d} mit COP {c}",
      mDays: "{n} von {o} Tagen", mSoFar: "bisher {n} von {o} Tagen", mNone: "Den Monatsrückblick gibt es, sobald ein Monat eine Woche hat.",
      hint: "Aus den Tageswerten der Integration; Strom und Kosten aus den Statistiken von Home Assistant. CO₂: Erdgas 0,201 kg, Strommix 0,363 kg je kWh (Umweltbundesamt)." },
    e: { months: "Monate", monHead: ["Monat", "Außen", "Wärme", "COP", "Strom", "Kosten", "Abtauen", "WRG"],
      monNone: "Füllt sich mit jedem Tag (ab Version 1.2.8).", monHint: "Wärme, COP, Abtauen und Wärmerückgewinnung zählt die Integration je Tag; Strom und Kosten aus den Statistiken von Home Assistant.",
      usage: "Verbrauch", today: "Heute", week: "Diese Woche", runtime: "Laufzeit heute", recovery: "Wärmerückgewinnung", recSpan: "niedrigster Tag {a} %, höchster {b} %", recNone: "Für diesen Zeitraum gibt es noch keine Werte.", recHint: "Gemessen nur, solange die Wärmepumpe steht und der Bypass zu ist. Sinkt der Wert über Wochen, lohnt ein Blick auf die Filter.", per: { week: "Woche", month: "Monat", year: "Jahr" },
      earlier: "Früher", later: "Später", cmp: "Mit dem Zeitraum davor vergleichen", vs: "{v} gegenüber {p}", prevName: { week: "Vorwoche", month: "Vormonat", year: "Vorjahr" },
      table: "Werte als Tabelle", tSum: "Summe", tAvgDay: "Ø Tag", tAvgMonth: "Ø Monat", tMin: "Min.", tMax: "Max.", tTotal: "Gesamt", csv: "Als CSV herunterladen", csvDate: "Datum", csvMonth: "Monat", csvTotal: "Summe", csvPrev: { week: "Vorwoche", month: "Vormonat", year: "Vorjahr" }, failed: "Die Statistik von Home Assistant ist gerade nicht erreichbar. Gleich noch einmal versuchen.", cost: "Kosten", running: "Bisher", expected: "Voraussichtlich", fc: "{p} (Hochrechnung)",
      avgMonth: "Im Schnitt pro Monat", ofWater: "davon Warmwasser {v}",
      noPriceLine: "Kosten: dafür einen Strompreis eintragen (fest oder als Sensor).", setUp: "Einrichten", noPrice: "Für die Kosten unter Einstellungen → Geräte & Dienste → Proxon Control → Konfigurieren einen Strompreis eintragen (fest oder als Sensor).", none: "Für diesen Zeitraum gibt es noch keine Werte. Home Assistant speichert sie erst, seit es die Energie-Zähler gibt.", yesterday: "gestern {v}", forecast: "Hochrechnung {v}",
      comp: "Kompressor", vent: "Lüftung & Elektronik", water: "Warmwasser (geschätzt)", pump: "Warmwasser-Wärmepumpe", heater: "Heizstab",
      start: "1 Start", starts: "{n} Starts", prev: "Jahr davor", next: "Jahr danach", sofar: "bisher",
      empty: "Für {y} gibt es noch keine Werte. Home Assistant speichert sie erst, seit es die Energie-Zähler gibt.",
      note: "Kompressor und Lüftung misst die Anlage. Warmwasser ist geschätzt: Laufzeit von Wärmepumpe und Heizstab × ihre Leistung laut Datenblatt (einstellbar unter Konfigurieren)." },
    days: ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"], phase: "Phase {n}", from: "von", to: "bis", lvl: "Stufe",
    daysShort: ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
    hint: {
      SchimmelLueften: "Im Sommer- und Winterbetrieb eine Stufe höher. Im ECO-Komfortbetrieb wählt die Anlage die Stufe selbst, deshalb dort von 7 bis 22 Uhr stündlich bis zu 15 min Intensivlüftung.",
      Urlaubsmodus: "Startet sofort, ohne Datum. Lüftung auf Stufe 1, Räume kühler, Warmwasser aus. Im ECO-Komfortbetrieb regelt die Anlage die Lüftung weiter selbst.",
      UrlaubGeplant: "Startet zur Abreise und endet vor der Rückkehr von selbst.",
      GrenzwertCO2: "Darüber lüftet die Anlage im ECO-Komfortbetrieb stärker (nur mit CO₂-Fühler).",
      VergleichspreisWaerme: "Was eine kWh Wärme anders kosten würde, z. B. Gas oder Fernwärme. Das Wärmepumpen-Blatt stellt den Wärmepreis daneben. 0 = kein Vergleich.",
      LuftmengeStufe1: "Die Luftmengen aller vier Stufen stehen im Einregulierungsprotokoll vom Einbau. Ohne Eintrag geschätzt; Wärmeleistung und COP rechnen damit.",
      GrenzwertFeuchte: "Darunter lüftet die Anlage im ECO-Komfortbetrieb schwächer, damit die Luft nicht zu trocken wird.",
      LegionellenGeplant: "Heizt jede Woche am gewählten Tag zur gewählten Uhrzeit auf 60 °C, mit oder ohne Sonne.",
      LegionellenPruefung: "Meldet, wenn das Warmwasser 7 Tage nicht 60 °C erreicht hat und kein Legionellenschutz an ist. Aus heißt: keine Meldung und keine Warnung im Gesundheitscheck. Am Aufheizen selbst ändert der Schalter nichts.",
      LegionellenSonne: "Heizt einmal pro Woche auf 60 °C, bevorzugt mit Solarüberschuss.",
      DuschvorratSoll: "Auf „Zuhause“ stellen − und + dann Minuten Duschen statt Grad ein ({t} °C, {f} l pro Minute, voller Speicher). Die Integration wählt dafür die niedrigste Solltemperatur, die reicht.",
      DuschvorratGrenze: "Darunter ist „Warmwasser knapp“ an, z. B. für eine Automation, die den Boost einschaltet oder eine Nachricht schickt.",
      DuschTemperatur: "So warm, wie hier geduscht wird. Duschvorrat, Liter und „Warmwasser knapp“ rechnen damit.",
      DuschDurchfluss: "Wie viel Wasser der Duschkopf gibt: ein Sparduschkopf etwa 6 l/min, ein normaler 8, eine Regendusche 10–12.",
      PreisSchwelle: "Heizt bis zur Temperatur, die bei „Warmwasser mit PV-Überschuss“ unter „Speichern bis“ steht.",
      GlobalKuehlungFreigabe: "Die Wärmepumpe kühlt nur im ECO-Komfort- und im Sommerbetrieb; in den anderen Betriebsarten bleibt die Freigabe ohne Wirkung.",
      AnfragenWiederholen: "Kommt im Heimnetz keine Antwort, fragt die Integration noch einmal. Aus heißt: Geht eine Antwort verloren, fällt diese Abfrage aus. Ist der Proxon-Server als Ersatz eingerichtet, läuft danach alles 10 Minuten lang über ihn. Gezählt wird solange nichts.",
      FensterHeizsperre: "Fällt die Temperatur in einem Raum schnell (ca. 1 K in 10 Minuten), gilt das Fenster als offen: das Wärmeelement des Raums wird gesperrt und danach wieder freigegeben. Ohne Fensterkontakt. Erkannt am Bedienteil des Raums.",
      HeizenSperren: "Wie die globale Heizfreigabe der Anlage: Solange es an ist, heizt kein Raum elektrisch. Wer am Bedienteil die Freigabe einschaltet, dem schaltet die Integration sie binnen einer Minute wieder aus. Beim Ausschalten werden die Freigaben von vorher wiederhergestellt.",
      PVKuehlSchwelle: "Gibt die Kühlung frei, solange so viel PV-Überschuss da ist und es innen (Abluft) wärmer als gewünscht ist; mindestens 20 Minuten, nach 10 Minuten ohne Überschuss wieder aus. Eine von Hand gesetzte Freigabe bleibt unberührt. Braucht den Überschuss-Sensor unter Konfigurieren.",
    },
    copyWeekdays: "Montag → Dienstag bis Freitag", copyAll: "Montag → alle Tage", span: "{a} bis {b}", sure: "Wirklich? Nochmal tippen", empty: "keine Phase",
    failed: "Das hat nicht geklappt ({a}).", yes: "An", no: "Aus", noPlan: "Kein Plan", planned: "Geplant: {a} bis {b}", onUntil: "An bis {d}", nOn: "{a} von {b} an", sections: "Bereiche",
    s: {
      auto: "Automatiken", quick: "Schnellaktionen", data: "Daten sichern", look: "Darstellung", vent: "Lüftung", schedule: "Wochenprogramm Lüftung", holiday: "Urlaub", water: "Warmwasser", boost: "Warmwasser-Boost",
      solar: "Warmwasser mit PV-Überschuss", price: "Warmwasser mit günstigem Strom", legsun: "Legionellenschutz mit Sonne", legplan: "Legionellenschutz geplant", legcheck: "Legionellen-Prüfung", LegionellenPruefung: "Prüfen und melden", cooling: "Sommer-Nachtkühlung",
      season: "Sommer/Winter automatisch", night: "Nachtabsenkung", conn: "Verbindung", Antwortzeit_path: "Verbindungsweg", AnfragenWiederholen: "Verlorene Anfragen wiederholen", Antwortzeit: "Antwortzeit", LetzteAbfrage: "Letzte Abfrage", Uhr: "Uhr der Anlage", UhrAbweichung: "Abweichung der Uhr", BypassMinFrischluft: "Bypass: Mindest-Frischluft", BypassHysterese: "Bypass-Hysterese", heating: "Heizen", shower: "Duschvorrat statt Temperatur", coolrel: "Kühlen", pvcool: "Kühlen mit PV-Überschuss", party: "Partymodus", Partymodus: "Partymodus an", rplan: "Raum-Wochenplan", RaumWochenplan: "Raum-Wochenplan an", heatlock: "Elektrisches Heizen sperren", HeizenSperren: "Elektrisches Heizen sperren", window: "Fenster offen: Heizen sperren", mold: "Schimmel-Wächter: mehr lüften", cooldew: "Kühlung: Taupunkt-Schutz", KuehlTaupunktSchutz: "Kühlung pausieren, wenn es zu feucht wird", FensterHeizsperre: "Wärmeelement bei offenem Fenster sperren",
      GlobalKuehlungFreigabe: "Kühlung freigegeben", PVKuehlung: "Kühlen mit PV an", PVKuehlSchwelle: "Überschuss ab", PVKuehlWunsch: "Wunschtemperatur innen",
      DuschvorratModus: "Warmwasser als Duschvorrat einstellen", DuschvorratSoll: "Duschvorrat (Soll)", DuschvorratGrenze: "Hinweis „Warmwasser knapp“ unter", DuschTemperatur: "Duschtemperatur", DuschDurchfluss: "Durchfluss der Dusche",
      IntensivlueftungsDauer: "Dauer der Intensivlüftung", VergleichspreisWaerme: "Vergleichspreis Wärme", LuftmengeStufe1: "Luftmenge Stufe 1", LuftmengeStufe2: "Luftmenge Stufe 2", LuftmengeStufe3: "Luftmenge Stufe 3", LuftmengeStufe4: "Luftmenge Stufe 4", GrenzwertCO2: "Grenzwert CO₂", GrenzwertFeuchte: "Grenzwert Feuchte",
      ZeitprogrammAktiv: "Wochenprogramm an", Urlaubsmodus: "Urlaubsmodus", UrlaubGeplant: "Urlaubsmodus geplant", UrlaubAb: "Abreise", UrlaubBis: "Rückkehr",
      UrlaubVorlauf: "Vor der Rückkehr aufwärmen", UrlaubsplanLoeschen: "Urlaubsplan löschen", SollWassertemperatur: "Solltemperatur",
      T300Betriebsart: "T300 in Betrieb", "E-Heizstab": "Heizstab freigegeben", "Soll-E-Heizstab-Temperatur": "Heizstab bis",
      Legionellenfunktion: "Legionellenschaltung der Anlage", T300DisplayStandby: "Display aus nach", WarmwasserBoost: "Boost an", BoostGrenze: "Boost unter",
      SolarWarmwasser: "Mit PV-Überschuss heizen", SolarSchwelle: "Überschuss ab", PreisWarmwasser: "Mit günstigem Strom heizen",
      PreisSchwelle: "Strompreis unter", SpeicherTemperatur: "Speichern bis", LegionellenSonne: "Legionellenschutz mit Sonne",
      LegionellenZeit: "Ohne Sonne um", LegionellenGeplant: "Legionellenschutz planen", LegionellenTag: "Tag",
      LegionellenPlanZeit: "Uhrzeit", Nachtkuehlung: "Nachtkühlung an", KuehlWunsch: "Wunschtemperatur innen", KuehlStufe: "Kühlstufe",
      SaisonAutomatik: "Automatisch umschalten", SaisonWinterUnter: "Winter unter", SaisonSommerUeber: "Sommer über",
      NachtabsenkungAktiv: "Nachtabsenkung an", NachtabsenkungTemperatur: "Nachttemperatur", NachtabsenkungStart: "Beginn",
      NachtabsenkungEnde: "Ende", WaermeelementeAlle: "Wärmeelemente aller Räume",
    }, levelAuto: "Im ECO-Komfortbetrieb und während der Intensivlüftung wählt die Anlage die Stufe selbst.",
    fn: {
      holiday: ["Urlaubsmodus", "Lüftung Stufe 1, Räume kühler", "bis {d}", "Räume kühler, die Lüftung regelt die Anlage selbst"],
      solar: ["PV-Überschuss", "heizt das Warmwasser auf {t} °C"],
      price: ["Günstiger Strom", "heizt das Warmwasser auf {t} °C"],
      boostww: ["Warmwasser-Boost", "Heizstab an, bis {t} °C erreicht sind"],
      legionella: ["Legionellenschutz", "heizt das Warmwasser auf 60 °C"],
      cooling: ["Nachtkühlung", "kühlt mit Stufe {l}"],
      season: ["Sommer/Winter automatisch"],
      window: ["Fenster offen: Heizen sperren", "offen: {r}. Wärmeelement gesperrt, bis es wieder wärmer wird", "alle Fenster zu"],
      mold: ["Schimmel-Wächter: mehr lüften", "Gefahr: {r}. Lüftung eine Stufe höher, bis es trockener ist", "keine Gefahr", "Gefahr: {r}. Von 7 bis 22 Uhr stündlich bis zu 15 min Intensivlüftung, bis es trockener ist", "Gefahr: {r}. In dieser Betriebsart lüftet der Wächter nicht"],
      cooldew: ["Kühlung: Taupunkt-Schutz", "Zuluft nahe am Taupunkt: Kühlung pausiert für eine Stunde", "Abstand zum Taupunkt reicht"],
      heatlock: ["Elektrisch heizen gesperrt"],
      party: ["Partymodus", "Intensivlüftung, alle Räume 1 °C wärmer", "bis {d}, dann zurück"],
      coolrel: ["Kühlung", "kühlt jetzt", "freigegeben"],
      pvcool: ["Kühlen mit PV-Überschuss"],
    }, fnOn: "eingeschaltet", autoGroup: { water: "Warmwasser", climate: "Heizen & Kühlen" }, autoShort: { cooldew: "Taupunkt", mold: "Schimmel", boost: "Boost", solar: "PV-Warmwasser", price: "Günstiger Strom", legsun: "Legionellen (Sonne)", legplan: "Legionellen (geplant)", legcheck: "Legionellen-Prüfung", party: "Party", rplan: "Raumplan", heatlock: "Heizen gesperrt", window: "Fenster", pvcool: "PV-Kühlen", cooling: "Nachtkühlung", season: "Sommer/Winter" }, autoNone: "keine an", autoMore: "und {n} weitere", autoOn: { heatlock: "Gesperrt: kein Raum heizt elektrisch" }, coolOnly: "kühlt nur im ECO-Komfort / Sommer", fnPlanned: "geplant ab {d}", fnNext: "{s}, nächster Lauf {d}",
    chip: { winOpen: "{r} offen", winClosed: "alle zu", moldRisk: "Gefahr: {r}", moldNone: "keine Gefahr", holiday: "Urlaub", season: "Sommer/Winter", heat: "heizt auf {t}°", boost: "heizt bis {t}°", cool: "kühlt, Stufe {l}", hot: "heizt auf 60°", from: "ab {d}", until: "bis {d}" },
  },
  en: {
    title: "Home", outside: "Outside", op: "Mode", ok: "All good", fault: "Fault", filter: "Filter change soon",
    heroOk: "All good.", heroFault: "Fault.", heroFilter: "Change the filter.", heroLevel: "level {n}", heroOut: "outside {v}",
    unit: "Ventilation unit", boost: "Boost ventilation", left: "{m} min left", leftSoon: "ending now", level: "Level", levelBoost: "4 (boost)",
    lookL: { look: "Design", tiles_layout: "Rooms", tiles_size: "Tile size", tiles_accent: "Accent colour", relief_accent: "Colour", rooms_size: "Room tiles" },
    lookO: { soft: "Relief", desk: "Control desk", tiles: "Tile wall", row: "Row", grid: "Grid", small: "Small", medium: "Medium", large: "Large", amber: "Amber", blue: "Blue", green: "Green", rose: "Rose", normal: "Normal", compact: "Compact" }, reliefO: { amber: "Copper", rose: "Raspberry" },
    lookHint: "Design, colour and room tiles apply to everyone who opens the page.", lookTiles: "Tile wall",
    ev: { title: "What happened that day", from: "{s} from {a} to {b}", to: "{s} to {b}", is: "{s} {b}", charge: "Hot water heated, {a} to {b} °C", fault: "Fault: {f}", filter: "Filters changed", until: "until {t}", on: "ongoing", many: "{a} to {b}, {n} entries" },
    hist: { today: "Today", yesterday: "Yesterday", earlier: "earlier day", later: "later day", min: "Min", max: "Max", avg: "Avg", on: "on", times: "{n} times",
      none: "No history recorded for this day.", ha: "Open in Home Assistant", load: "Loading history …" },
    hps: { eff: "Heat and efficiency", running: "Running times", thaw: { t: "Defrosts per day", y: "defrosts", note: "{n} {n|day|days}, last 7 days avg. {a} defrosts and {k} kWh a day{c}", cost: ", {v}",
        empty: "No days yet. The curve fills with every day the heat pump runs." },
      rp: { t: "Running by outdoor temperature", y: "hours a day", tip: "{a} to {b} °C: {h} h a day, {n} {n|start|starts} a day{r}", run: ", {m} min per run", through: "Runs almost without a stop below {t} °C.", short: "Short runs from {t} °C, under 30 minutes on average.",
        mid: "Bars: running time a day. Number above: starts a day. From {n} {n|day|days}.", empty: "Not enough data yet. Each temperature range needs 6 hours." },
      hrs: { t: "Operating hours", heat: "Heating", cool: "Cooling", thaw: "Defrosting", pre: "Preheater", share: "{p} % of the heating time" },
      ok: "all values in their usual range", high: "{n} above its usual range", low: "{n} below its usual range", idle: "Compressor idle", comp: "Compressor", load: "{n} % load", power: "Power", powerSub: "compressor", warmer: "Supply warmer", cooler: "Supply cooler", hot: "Hot gas", hotSub: "after the compressor", suc: "Suction gas", sucSub: "after the evaporator", sucSh: "superheat {v} K", defrost: "Defrost", ice: "Icing", iceSub: "pressure difference at the evaporator {p} Pa, defrosting starts at {s} Pa", iceSet: "starts at {a}–{b} Pa (by air volume), ends at evaporator {t}, at most every {m} min, compressor {c} % meanwhile", supplyMax: "supply air at most {t} (setting of the unit)", p: "Evaporator pressure", pSub: "exhaust {v}", today: "Cycles today", starts: "Starts", run: "Running", energy: "Energy", longest: "longest run", heat: "Heat", curve: "COP curve", curveNote: "COP of the whole unit per day over the outdoor temperature. Dots: your days ({n}), hollow: today. Lines: datasheet at 320 m³/h, by compressor speed (rpm)", curveEmpty: "The dots come with the days: one a day, once the compressor has run a while. Lines: datasheet at 320 m³/h.", price: "Heat price today", compare: "(compare {v} ct)", hx: "Heat exchanger", hpHeat: "Heat pump", fromHx: "from the heat exchanger", cop: "COP heat pump", copAll: "COP whole unit", todayHeat: "Heat today", copDay: "COP heat pump today", flow: "counted with {v} m³/h", flowEst: "counted with an estimated {v} m³/h. Enter the real air volume in Settings under Ventilation", defrost: "Defrosts", share: "{n} % of running time", avg: "avg. {n} min", now: "now", noHist: "No history recorded for today yet.", note: "Green is the usual range - a guide only, Proxon gives no limits. A tap on a gauge opens its history.", hm: "{h} h {m} min", m: "{m} min" },
    dk: { air: "Air", water: "Hot water", rooms: "Rooms, actual / target", op: "Operation", fault: "Fault", none: "none", on: "yes", filter: "Filter", outside: "Outside", level: "Level", boost: "Boost ventilation", extract: "Extract from the rooms", supply: "Supply into the rooms", fresh: "Fresh from outside", exhaust: "Exhaust to outside", rec: "Recovery", hum: "Humidity", hp: "Heat pump", power: "Power", hot: "Hot gas", suc: "Suction", bypass: "Bypass", mid: "Middle", bottom: "Bottom", charge: "Charge", shower: "Showers", warm: "Warm", full: "Full at", target: "Target", loads: "heating", heater: "heater", idle: "idle", days: "{n} d", unit: "Unit", rpm: "rpm", jump: "Jump to" },
    demo: "Demo: all values are simulated, no unit is connected.", demoLink: "Connect your unit",
    tapUnit: "tap to adjust", tapValues: "tap a value: history", filterDue: "Filter change due", bypass: "Bypass", bypassOn: "open", offline: "No connection to the unit since {t}. The values are not current.", offlineNow: "No connection to the unit. The values are not current.", noConn: "No connection", filterSoon: "Filter change soon", pumpRuns: "Heat pump running", heaterRuns: "Heater heating", runToday: "today {h}{s}", runTap: "Tap: running time today", fullAt: "full about {t}", fresh: "Fresh air", supply: "Supply", extract: "Extract", exhaust: "Exhaust",
    out: "Outside", house: "House", fanSupply: "Supply fan", fanExhaust: "Extract fan", recovery: "Heat recovery",
    unitSay: "Extract {a}, supply {z}, fresh air {r}, exhaust {o}. {h}. {b}. {f}.", filterOk: "Filters fine", filterSince: "Filters changed on {d}", filterSinceEst: "Filters changed around {d}", filterLeft: "{n} {n|day|days} left", filterChip: "Filters", power: "Power", hx: "Heat exchanger", condenser: "Condenser", evaporator: "Evaporator", extractFan: "Extract fan", supplyFan: "Supply fan", extractFilter: "Extract filter", freshFilter: "Fresh-air filter", bypassOff: "closed", heatsSupply: "heats supply air", coolsSupply: "cools supply air", coolsExhaust: "cools exhaust air", warmsExhaust: "warms exhaust air", hpOff: "off", hotGas: "Hot gas", suction: "Suction gas", recBack: "{n} % recovered", relWarmer: "warmer than extract", relCooler: "cooler than extract", stepTo: "{d} to {v}", heatPump: "Heat pump", hpHeats: "Heat pump heating", hpCools: "Heat pump cooling", hpIdle: "Heat pump off", hpHeatsShort: "heating", hpCoolsShort: "cooling", hpDefrost: "defrosting", hpDefrosts: "Heat pump defrosting",
    compressor: "Compressor", compOff: "off", humidity: "Humidity",
    water: "Hot water", shower: "Enough for about {m} min of showering", middle: "Middle", min: "min",
    litersSub: "of warm water in the tank", litersHot: "warm enough to shower", showerSub: "of showering at {t} °C", bottom: "Bottom", target: "Target", showerTarget: "Shower supply", charge: "Charge",
    floors: { "0": "Ground floor", "1": "Upper floor", "-1": "Basement" }, rooms: "Rooms", sent: "✓ sent", allEl: "Heating elements of all rooms", allElShort: "All heating panels", roomsHist: "History", edit: "Customise", editDone: "Done", editHint: "Show or hide sections, move them with ↑ ↓, saved for your user", editReset: "Reset", editResetDone: "View reset", editOff: "hidden", editShow: "Show", editHide: "Hide", editUp: "Move up", editDown: "Move down", editEmpty: "All sections are hidden.", blocks: { status: "Status row", unit: "Unit", water: "Hot water", rooms: "Rooms", favs: "Favourite values", chart: "Consumption" }, editHintE: "Show or hide sections, saved for your user", editLeft: "Move left", editRight: "Move right", al: { rec: "Heat recovery dropped: 7 days avg. {a} % instead of {b} %. Check filters and heat exchanger", t300: "Hot water module fault: {t}", unit: "Unit fault: details", filter: "Change the filters: due", clock: "The unit's clock is {n} min off. Set it at its control panel", ice: "T300 evaporator below its defrost limit of {g} °C for {n} min, it may ice up", rod: "Immersion heater heating, uses more power", cycling: "Compressor starts often: {n} starts today", bypassClosed: "Bypass stays closed although the house is warm and it is cooler outside. Check the flap or “Bypass: minimum fresh air”", bypassOpen: "Bypass open with cold fresh air. Check the flap", coolDew: "Supply air only {m} K above the dew point: water can condense. Cool a little less or switch on the dew point protection", holiday: "Holiday mode: {n} {n|value has|values have} not reached the unit yet, still trying", coolDewPaused: "Supply air too close to the dew point: cooling paused for an hour", mold: "Mould risk {r}: over 80 % humidity at cold corners. Air the room briefly or set it a little warmer", panel: "Heating panel {r}: heating for over 3 h, the room isn't getting warmer", outage: "After the break on {d}, {n} {n|setting differs|settings differ} from before. Have a look", outdoorSun: "Outdoor sensor {k} K warmer than the weather service by day. Does it get sun?", outdoorOff: "Outdoor sensor {k} K {w} than the weather service for days. Check the sensor", warmer: "warmer", colder: "colder", label: "Notices" }, favPick: "Choose values", t3: { title: "Hot water heat pump (T300)", open: "T300", head: "T300 heat pump", run: "Operation", rodAllowed: "allowed", rodOnDone: "Immersion heater allowed. Heats when needed, uses more power", airIn: "Air in", airOut: "Air out", fan: "Fan", pre: "before evaporator", evap: "Evaporator", suction: "Suction line", comp: "Compressor", middle: "Middle", bottom: "bottom", charge: "Charge", rod: "Heating rod", hot: "Hot water", cold: "Cold water", coil: "Condenser", hpRuns: "Heat pump heating", rodRuns: "Heating rod heating", both: "Heat pump and heating rod heating", idle: "idle", today: "Today", hp: "Heat pump", on: "heating", off: "off", ice: "Evaporator below {g} °C: from here the T300 defrosts. If it stays there long, the evaporator can ice up.", note: "Own drawing after the manual's layout diagram. A value opens its history.", all: "All values" }, favSub: "shown at the top of the start page, a tap on one there opens its history", favNone: "No favourite values yet. Pin values here with “Choose values”.", favK: { T3Frischluft: "Outdoor air", T1Zuluft: "Supply air", T7Abluft: "Extract air", T4Fortluft: "Exhaust air", CurrentCO2: "CO₂", LuftfeuchteRel: "Humidity", Waermerueckgewinnung: "Heat recovery", LuftmengeAktuell: "Air volume", IstLuefterstufe: "Fan level", FilterRestStunden: "Filter time left", DrehzahlKompressor: "Compressor", LeistungGesamt: "Power total", LeistungKompressor: "Compressor power", T13Kompressor: "Hot gas", T11Sauggas: "Suction gas", DruckVerdampfer: "Suction pressure", Vereisung: "Icing", T10Kondensator: "Condenser", COPWaermepumpe: "COP heat pump", COPWaermepumpeHeute: "COP today", EnergieGesamtHeute: "Electricity today", WaermeWaermepumpeHeute: "Heat pump heat today", KompressorLaufzeitHeute: "Compressor running today", WarmwasserIstTemperatur: "Hot water middle", WarmwasserUntenTemperatur: "Hot water bottom", WarmwasserDuschminuten: "Shower minutes", WarmwasserLadezustand: "Tank charge" }, roomsHistTitle: "Room temperatures", roomsHistSub: "all rooms over the day, a name opens the room", panelPower: "Heating panel power", tempCorr: "Temperature correction", tempCorrSub: "setting of the room panel: added to the measured temperature", panelPowerSub: "from the type plate, for the energy", warmAt: "warm about {t}", targetAt: "at {t}", limits: "Limits", limitsSub: "lowest and highest target, for everyone, empty: none", limLow: "from", limHigh: "to", notSet: "not entered", allOn: "{a} of {b} rooms on",
    allOff: "Heating elements of all rooms off", allOnDone: "Heating elements of all rooms on",
    element: { off: "Heating panel off", ready: "Heating panel ready", heating: "Heating panel heating" },
    ventilation: "Ventilation", mode: "Operating mode", boostSub: "runs {m} minutes, then back", waterTarget: "Target temperature",
    pump: "T300 running", pumpSub: "off: the whole hot-water module stops, the heater too", heater: "Immersion heater", heaterSub: "faster, uses more power",
    now: "Now", range: "{a} to {b} °C in {s} °C steps", released: "Heating panel enabled",
    releasedSub: "heats electrically when the room is too cold", winOpen: "Window open (the temperature falls fast)", keyLock: "Key lock", keyLockSub: "set at the room panel only", keyLockOn: "Key lock on", keyLockOff: "Key lock off",
    more: "All values", device: "Open the device in Home Assistant", groups: { temp: "Temperatures", meas: "Readings", state: "States", set: "Settings" },
    tl: { title: "History: everything", sub: "Air, refrigerant circuit, drives and power on one time axis", open: "All histories",
      groups: { air: "Air", circ: "Refrigerant circuit", drive: "Drives", power: "Power" },
      s: { hot: "Hot gas", pre: "before condenser", suc: "Suction gas", evap: "Evaporator", sup: "Supply", ext: "Extract", comp: "Compressor", all: "Total", vent: "Ventilation" } },
    ice: "Icing", iceShort: "Ice {n} %", airq: "Air quality",
    ps: { title: "Pause automations", text: "Holds all automatic functions as if they were switched off, for a service visit or to try something. Afterwards they go on by themselves. Quick action, party, holiday and “No electric heating” keep running, and so does the dew-point protection while cooling.",
      h2: "2 hours", tomorrow: "until tomorrow 6 am", open: "until I end it", on: "Automations paused", until: "Automations paused until {t}", go: "Resume now", held: "Paused", leg: "Legionella protection rests as well. A pause should therefore not last longer than a few days." },
    cu: { title: "Units compared", per: { week: "Week", month: "Month", year: "Year" }, head: ["Unit", "Power", "Room heat", "COP", "Cost"], sum: "Together", hint: "Power includes hot water, room heat comes from heat pump and heat recovery.",
      since: "{u} has only been counting since {d}.", worse: "{a} makes less heat from a kilowatt hour of power than {b} (COP {x} instead of {y})." },
    un: { title: "Units", sub: "Tap one to open its page", here: "this page", gone: "no connection", pick: "choose another unit" },
    hc: { title: "Health check", sub: "Everything the unit measures right now, at a glance", ok: "all in the green", warn: "{n} points to check", warn1: "1 point to check",
      off: "–", hint: "Limits are guide values from Proxon's Modbus list and experience, not the maker's figures. A tap opens the history.",
      fault: ["Fault", "none", "the unit reports a fault"], filter: ["Filters", "{n} {n|day|days} left", "change soon", "due: shutdown in {n} {n|day|days}"],
      sh: ["Superheat", "{v} K (target {s} K)", "far from its target for over 30 min", "only while heating, not while defrosting", "varies while running"],
      thaw: ["Defrosting", "{n} times in {h} h running", "unusually often"], ice: ["Icing", "{n} %", "above the threshold without defrosting"],
      rec: ["Heat recovery", "{n} %", "7 days avg. {a} % instead of {b} %"], fans: ["Fans", "supply {a}, extract {b} rpm", "{n} % apart"],
      starts: ["Compressor starts", "{n} today", "short-cycling", "starts often"], clock: ["Unit clock", "correct", "{n} min off"],
      hum: ["Humidity", "{n} %", "dry", "humid"], leg: ["Legionella protection (unit)", "{n} {n|day|days} ago", "more than 7 days ago", "check switched off"],
      t300: ["Hot water evaporator", "{n} °C", "below the defrost limit for long"],
      fanRise: ["Filters by fan speed", "+{n} %", "fans turn faster than with clean filters", "still collecting data (some weeks)"] },
    filterStop: "shutdown in {n} {n|day|days}", levelHours: "Running time per level", fanSet: "Fan power per level, supply / extract (the unit's setting)", levelShare: "Level {l}", preOn: "Preheater on", preOff: "Preheater off", preT8: "after the preheater {v}",
    close: "Close", warmer: "Warmer", colder: "Colder", more: "More", less: "Less", undo: "Undo",
    unavailable: "unavailable", nowLabel: "Now", switchingOn: "switching on …", switchingOff: "switching off …",
    holidayNow: "Holiday mode runs from now on",
    holidayDates: "Please enter departure and return.", holidayWaits: "Starts on {a} and ends on {b} by itself.", holidayRuns: "Running, ends on {b} by itself.",
    holidayShort: "The trip is shorter than the warm-up time, so holiday mode will not start.",
    holidayOrder: "The return is before the departure. Please check the dates.", home: "Home", energy: "Energy", review: "Review", settings: "Settings", status: "Status",
    stopBottom: "The heat pump stops when the bottom reaches the target (learned), and \"full at\" follows it.",
    stopMid: "The heat pump stops when the middle reaches the target (learned), and \"full at\" follows it.",
    stopUnknown: "Not seen yet which temperature stops the heat pump, until then \"full at\" uses the warmer one.",
    fold: { less: "Show less", more: "Show more" },
    report: { go: "Copy report", label: "Report", hint: "A short text for GitHub or the forum: versions, connection, faults and notices. Without the Device ID, the login and the names of rooms.",
      done: "Report copied. You can paste it now.", byHand: "Copying didn't work here. Please select the text and copy it.",
      way: "Connection", ways: { local: "home network", cloud: "Proxon server", demo: "demo unit", bridge: "bridge add-on" }, mode: "Operating mode", faults: "Faults", last: "Last fault", notes: "Notices", none: "none", yes: "yes", room: "Room" },
    link: { label: "Requests sent again", day: "In the last 24 hours", val: "{r} of {n}, {l}", good: "good", some: "raised", many: "too many", wait: "still counting", off: "switched off", short: "many requests sent again",
      why: { some: "Now and then an answer of the unit gets lost in the home network. The request is then sent again.", many: "Many answers of the unit get lost in the home network. Single readings may fail because of it." },
      failed: ["1 reading stayed without any answer", "{n} readings stayed without any answer"], failedShort: "without an answer: {n}",
      tips: ["Is something else talking to the unit, a second Proxon integration for example? Switch it off for a test.", "Try another network cable and another port on the switch.", "Is the unit connected over Wi-Fi or powerline? A cable is more reliable."] },
    first: { title: "How much would you like to see?", sub: "For your user only. You can change it at any time in the settings under \"Look\".",
      simple: ["Only what matters most", "Rooms, hot water and fan level"], all: ["Show everything", "Also the unit, energy, review and settings"] },
    simple: { text: "Only rooms, hot water and the fan level. For your user only.", on: "Simple view", off: "Show all sections", fan: "Ventilation", boost: "Boost", auto: "The unit chooses the level itself right now." },
    rp: { copy: "Copy to other rooms", copyTo: "Use this plan for:", copyAll: "All", copyGo: "Copy", copied: "Plan copied to {n} rooms", comfort: "Comfort", eco: "Setback", wd: "Mon–Fri", we: "Sat–Sun", add: "+ period", none: "setback all day", saved: "Saved",
      hint: "Comfort within the periods, setback otherwise. A change at the room panel stays until the next switch. Paused in holiday and party mode.", paused: "paused (holiday or party)" },
    find: { ph: "Search settings", none: "Nothing found. Try another word.", count: "{n} {n|result|results}", room: "Home, then tap the room", opts: "Options of the integration in Home Assistant",
      words: { copy: "issue GitHub forum report a problem feedback diagnostics", auto: "pause hold service technician stop", data: "power cut backup restore put back export import", look: "design appearance colour color theme wall tablet", quick: "button switch NFC widget voice cooking phone message notification", holiday: "away vacation travel", water: "tank boiler shower", vent: "air fan", schedule: "time plan weekly", rplan: "time plan heating times", conn: "network internet", night: "setback sleep", coolrel: "climate summer", heatlock: "heating panel", window: "open airing", mold: "humidity mould mold", cooldew: "condensation humidity", party: "guests", solar: "photovoltaic sun solar", pvcool: "photovoltaic sun solar", price: "tariff tibber", T300DisplayStandby: "screen standby tank T300" },
      rooms: [["Limits for the target", "lowest highest room children"], ["Heating panel power", "watt consumption"]],
      options: [["Weather for the week ahead", "outdoor sensor temperature entity"], ["Fixed electricity price", "cost euro cent"], ["Electricity price sensor", "tariff tibber"], ["Solar surplus sensor", "photovoltaic pv feed-in"], ["Rooms on the upper floor or in the basement", "upstairs storey"], ["Monthly and weekly report", "notification phone send"], ["Connection and IP address", "home network bridge cloud"], ["Query interval", "polling seconds refresh"], ["Read only", "lock writing"], ["Power of the hot-water heat pump and immersion heater", "watt"]] },
    news: { step: "New: {n} of {m}", skip: "Skip", updated: "New version. The page reloads …",
      items: { warm: ["Warm at", "A room below its target and warming up shows on its tile when it will be there (e.g. \"at 18:40\"). Each room learns how fast it warms up."],
        cooldew: ["Cooling: dew point protection", "When the heat pump cools the supply air down close to the dew point of the rooms' air, water can condense on ducts and outlets. Under 1 K for half an hour: a notice at the top; switched on, the cooling then pauses for an hour at a time."],
        mold: ["Mould watch", "Works out the humidity at the coldest spot of each room's walls. Too humid there for hours: a notice at the top; switched on, the unit ventilates more meanwhile, in ECO comfort mode with short bursts of boost ventilation."],
        rooms: ["Rooms: limits and heating panel check", "Tap a room: set its lowest and highest target (admins), e.g. children's room up to 22 °C. A heating panel heating for hours without effect shows as a notice at the top."],
        review: ["New tab Review", "Year and month in review, savings calculator, months, house check and milestones are here now."],
        energy: ["Energy tidied up", "Now and running time on top, the chart below; heater and heat recovery side by side."],
        kiosk: ["Wall tablet", "A view of its own for a tablet on the wall: clock, state, ventilation, heater and rooms. Open it here."],
        t300: ["Tank display", "When the hot-water tank's display goes dark, now set here."],
        faults: ["Faults in the review", "Every fault with date, duration and what it was, also those that went away by themselves at night."],
        bypass: ["Bypass watch", "If the bypass flap stays closed although the house is warm and it is cooler outside, or stands open in the cold, a notice shows."],
        flow: ["Energy flow", "Where the power goes and how much heat it becomes, with what the heat recovery takes back for free. Today, week or month."],
        changes: ["Changes in the review", "Who changed what at the unit, and when: Home Assistant or somebody at a room panel, the control panel or in the app. A change from outside can be put back with one tap."],
        rpcopy: ["Copy a room plan", "Use one room's weekly plan for other rooms with one tap."],
        quick: ["Quick actions", "Buttons of your own, e.g. “Cooking”: they set a few values and put them back after their time. Set them up in the settings under Quick actions."],
        snap: ["Save settings", "Room targets, weekly schedule, hot water and more, saved by itself every week. Put back with one tap after a service visit."],
        fx: ["Effect of a change", "A week after a change it shows how much power a day was used afterwards, against the week before, with the weather."],
        fwlog: ["Filter changes", "Every filter change with date and running time, and how often they are changed on average."],
        find: ["Search in the settings", "Type a word, e.g. “display”, “bypass” or “power cut”. A result opens the setting; what is set elsewhere shows the way there."],
        why: ["Why right now?", "Tap ventilation, hot water or the heat pump: while an automation is at work, it says which one, why and what comes next, with the way to its setting."],
        wlog: ["Hot water log", "Every heating of the tank with its duration, temperatures, estimated power and the immersion heater's part."],
        runs: ["How it runs", "Tap the heat pump: “Running times” shows at which outdoor temperature it runs through and from when its runs are short."],
        trial: ["Savings test", "Finds out whether another ventilation level or hot-water temperature really saves power in your house. For two to three weeks the unit changes between the two at noon."],
        trialn: ["Savings test: night setback", "Measures whether the night setback saves power in your house, or whether heating up in the morning uses it all again."],
        relief: ["New look: Relief", "Domed cards, bright keys in wells, and heating rooms glow from below. Relief replaces Liquid Glass and Soft; choose Control desk or Tile wall here too."],
        accent: ["Choose the colour", "Relief comes in green, blue, copper and raspberry. The colour applies to the dashboard cards too."],
        roomcard: ["New dashboard cards", "Rooms, hot water and energy now come as cards: edit dashboard, add card, search for \"Proxon\"."],
        ktank: ["The tank on the wall tablet", "The wall tablet now shows the tank: its level and the shower minutes. It glows while heating up."],
        quickall: ["Quick actions everywhere", "Each is now also a switch in Home Assistant: for wall buttons, NFC tags, phone widgets and automations. Say “Start Cooking”, use the buttons on the wall tablet, and extend the running one with “+15 min”."],
        quickcard: ["Card for quick actions", "Your quick actions as buttons on any dashboard, with the time left and “+15 min”. Edit dashboard, add card, search for “Proxon”."],
        quicktell: ["Message before the end", "If you like, your phone tells you 3 minutes before a quick action ends. Extend it or end it right from the message. Set it here for each action."],
        legcheck: ["Legionella check can be switched off", "The notice when the hot water hasn't reached 60 °C for a week can be switched off here."],
        marks: ["Marks in the histories", "The history of a room and all other histories now show what happened that day: changed settings, hot water charges, faults, filter changes. Tap a room and scroll down."],
        units: ["Two units in one Home Assistant", "For a granny flat or a semi-detached house: a second unit gets a page of its own in the sidebar. Add it under Settings, Devices & services, Proxon Control."],
        unitsw: ["Switch between units", "Tap the unit's name at the top: the list shows all units and whether one of them needs a look."],
        pause: ["Pause automations", "One button holds all automatic functions for 2 hours, until tomorrow or until you end it. The top of the page says until when."],
        cmpunits: ["Units compared", "Power, room heat, COP and cost of all units side by side, for week, month and year."],
        roomrow: ["Room cards: compact and with the heating panel", "The dashboard cards \"Proxon room\" and \"Proxon rooms\" also come as one line per room. A button switches the heating panel, humidity is optional. To change: edit the card, Size."],
        roomsize: ["Rooms as lines, too", "Under Look the room tiles can be set to \"Compact\": one line per room, with − and + right beside it. It works in all three looks."],
        cardmode: ["Card \"Proxon\" with the operating mode", "The dashboard card \"Proxon\" can show and change the operating mode: edit the card, \"Show operating mode\". It is now as high as its content."],
        co2own: ["Your own CO₂ sensor", "Your unit has no CO₂ sensor? Choose one from Home Assistant: Settings, Devices & services, Proxon Control, Configure. The value is then shown here and on the card \"Proxon\". The ventilation does not follow it."],
        simpleset: ["Rather less on the page?", "Under Look you switch on the \"Simple view\": only rooms, hot water and the fan level. It is for your user only, the way back is at the bottom of the page."],
        fold: ["Fold the cards", "\"Show less\" makes the cards \"Ventilation unit\" and \"Hot water\" short: only what matters most and the switch. It is for your user only, \"Show more\" opens them again."],
        linkq: ["How good is the connection?", "When an answer of the unit gets lost in the home network, it is asked again. Here you see how often that happens, and what to check when it gets too much."],
        report: ["Copy report", "For feedback on GitHub or in the forum: a short text with versions, connection, faults and notices. Without the Device ID, the login and the names of rooms."],
        resend: ["Send requests again: on or off", "When no answer comes in the home network, the integration asks once more. Here you can switch that off, for example to test your network."],
        trip: ["Holiday: at once or planned", "“Holiday mode” starts at once. “Holiday mode planned” starts at the departure and ends before the return by itself."],
        activity: ["Proxon in Activity", "Under Activity, Home Assistant now shows whole sentences: quick action started, hot water heated, filter changed, fault, change made at the unit."],
        dknav: ["Control desk: jump bar", "Go straight to unit, air, hot water or rooms. The bar also shows where you are."],
        outage: ["After a power cut", "If the unit was unreachable for a while and settings differ afterwards, a notice shows. The settings from before are listed here and can be put back."],
        outdoor: ["Outdoor sensor check", "The unit's outdoor sensor is compared with the weather service. If it is off for days or gets warm only by day (sun), a notice shows."] } },
    why: { title: "Why right now?", open: "To the setting “{s}”", at: "at {t}", day: "on {d} at {t}", ha: "Set through Home Assistant {w}", other: "Set at the unit or in the app {w}",
      schedule: "By the weekly schedule until {u}",
      fan: { auto: { t: "The unit chooses the level itself, level {l} right now", co2: "CO₂ {v} ppm, limit {g} ppm", co2Hi: "CO₂ {v} ppm, above your limit of {g} ppm. It ventilates more then", hum: "Humidity {v} %, limit {g} %", humLo: "Humidity {v} %, below your limit of {g} %. It ventilates less then, so the air doesn't get too dry" }, mold_air: ["The mould watch airs for a moment", "{r}: {h} % humidity at the coldest spot of the walls|Boost ventilation until {u}"], mold: ["The mould watch ventilates one level higher", "{r}: {h} % humidity at the coldest spot of the walls|Then back to level {b}"],
        night_cooling: ["Night cooling ventilates with cool outdoor air", "Inside {i}°, outside {o}°|Then back to level {b}"],
        heat_protection: ["Heat protection ventilates at level 1 only", "Outside {o}°, inside {i}°|Then back to level {b}"],
        party: ["Party mode ventilates more", "Until {u}"], holiday: ["In holiday mode the ventilation runs at level 1", "Until {u}"],
        quick: ["The quick action “{n}” is running", "Until {u}|Then back to level {b}"],
        trial: ["A savings test changes the level at noon", "Next change {u}|Before the test it was level {b}"] },
      water: { solar: ["More hot water because of spare solar power", "Surplus now {v} W|Since {s}|Then back to {b}°"],
        price: ["More hot water because power is cheap now", "Price now {v} ct/kWh|Since {s}|Then back to {b}°"],
        boost: ["The boost heats with the immersion heater", "Hot water was below {l}°|Since {s}|Then back to {b}°"],
        legionella: ["The legionella protection heats to 60°", "Since {s}|Then the immersion heater goes back to how it was"],
        holiday: ["In holiday mode the hot water is off", "Until {u}"], quick: ["The quick action “{n}” is running", "Until {u}|Then back to {b}°"],
        trial: ["A savings test changes the temperature at noon", "Next change {u}|Before the test it was {b}°"] },
      cool: { dew_point: ["Cooling is paused, else water could condense", "Supply air was only {m} K above the dew point|Until {u}"],
        solar: ["Cooling because of spare solar power", "Surplus now {v} W|Since {s}"] } },
    tour: { start: "Tour of the page", step: "{n} of {m}", next: "Next", back: "Back", done: "Done", skip: "End",
      steps: [["Everything at a glance", "Here you see whether everything runs. Real problems show above it as a notice, also settings changed after a power cut or an outdoor sensor measuring wrong."],
        ["Rooms", "Every room with current and target. A tap opens the room with its thermostat and heating panel."],
        ["The unit", "The air paths with their temperatures. A value opens its history; at the top you set ventilation, heat pump and boost. While an automation is at work, it also says why."],
        ["Hot water", "Temperature, shower time and when the tank is full. Tap to set it."],
        ["Jump in the control desk", "Unit, air, hot water and rooms lie side by side. Swipe, or tap here."],
        ["Energy", "What the unit uses right now and how long it runs, below it consumption, the energy flow from power to heat, cost, heater, heat recovery and the week ahead."],
        ["Review", "Year and months, savings calculator, savings test, house check and milestones. Further down: every fault, who changed what when (with its effect afterwards; a change from outside can be put back), the hot water log and the filter changes."],
        ["Settings", "With a search at the top. Automations, hot water, schedule and room plans (can be copied to other rooms), holidays, your own quick actions, the unit's settings backup and the page's look."],
        ["Quick actions", "Buttons of your own like “Cooking”: they set a few values and put them back after their time. A tap on the running one ends it, “+15 min” extends it."],
        ["Customise", "Show, hide and move sections. Saved for your user. You find the tour again at the bottom of the settings."]] },
    sv: { title: "Savings calculator", ask: "All rooms", less: "cooler", more: "warmer", same: "as now", year: "a year", kwh: "kWh of power a year",
      saveW: "less", costW: "more", sub: "Heat {h} kWh, power {p} kWh, {r} % {w} power", subNo: "Heat {h} kWh, {r} % {w} power", noPrice: "in euros with a power price",
      hint: "from {n} heating days, {k} kWh of heat per degree and day",
      none: "The calculator needs two weeks of heating days. It fills up by itself.", wait: "{n} of 14", waitU: "heating days",
      flat: "The heating days were too alike so far. The calculator needs colder or milder ones too." },
    data: { text: "Days (heat, COP, defrosts, immersion heater), comfort days and learned hot-water values as a file, e.g. for a new installation. No login data.",
      save: "Download", load: "Play back", auto: "Automatically every Monday into Home Assistant's folder proxon_control_backups (the last 4). Playing back only adds missing days.",
      done: "Played back: {n} {n|day|days}, {c} comfort days added", bad: "The file is no Proxon Control backup." },
    kiosk: { fan: "Ventilation", less: "Lower level", more: "Higher level", water: "Hot water", rod: "Immersion heater", air: "More air for a while", boost: "Boost", party: "Party",
      full: "Full screen", exit: "Normal view", level: "Ventilation level {n}", levelBoost: "Boost ventilation", shower: "Hot water for {m} min", auto: "the unit chooses the level",
      out: "Outside {v}", full_at: "full about {t}", rodRuns: "heater heating", rodAllowed: "heater allowed, heats when needed", target: "target {v}", heats: "heating", link: "Wall tablet", linkSub: "Clock, state and the main buttons full screen, dimmed at night", open: "Open" },
    edash: { text: "See the unit's electricity in Home Assistant's energy dashboard too?", go: "Add",
      done: "Added: {n} meters, in the energy dashboard under “Individual devices”", there: "Already in the energy dashboard" },
    house: { title: "House check", per: "of heat a day when it is 0 °C outside",
      deg: "About {k} kWh more per degree colder, less per degree warmer.", limit: "From about {l} °C outside no heating is needed any more.",
      yearEst: "In an average year that would be about {y} kWh.", yearOwn: "In the last twelve months it was {y} kWh.", yearSoon: "The amount for a whole year follows from 30 heating days, before that it would be a guess.",
      area: "Living area", areaPh: "e.g. 140", load: "Heating load {w} W/m² at −12 °C", loadYear: "{h} kWh/m² a year", wait: "{n} of 14", waitU: "heating days",
      kfw: "Estimated {a}", between: "Estimated between {a} and {b}", scale: ["Passive", "KfW 40", "KfW 55", "KfW 70", "renovated", "old"],
      cls: { passive: "passive house", kfw40: "KfW 40", kfw55: "KfW 55", kfw70: "KfW 70", renovated: "partly renovated old building", old: "unrenovated old building" }, clsOne: {},
      kfwHint: "The KfW level is estimated from the measured heating load and proves nothing. Officially KfW compares insulation and energy demand with a reference house.",
      panels: { counted: "What the heat pump and the room heating panels give off counts, without heat recovery, a stove, the sun and hot water.",
        soon: "Only the heat pump counts. The room heating panels follow once enough days with them are recorded. Until then your house can look better than it is.",
        power: "The room heating panels are still missing, so your house can look better than it is. Tap the room and enter its heating panel's power, then they count too." },
      hint: "Worked out from {n} heating days (technical value: {w} W/K).",
      noArea: "Enter the living area to see which KfW level that is about like.",
      none: "Will show how much heat your house needs in the cold. For this the unit counts the heat pump's heat for two weeks, by itself.",
      spread: "There are enough days, but all were about equally cold. The result appears once the weather varies by at least 4 degrees." },
    rodb: { title: "Immersion heater", month: "Immersion heater in {m}", sub: "{n} {n|start|starts} in {h} h", boost: "boost {p} % of it", none: "didn't run this month", plain: "without boost", withBoost: "with boost",
      often: "Ran on {n} of the last 7 days. The heat pump alone doesn't reach the target, or the boost starts often." },
    flow: { title: "Energy flow", per: { day: "Today", week: "Week", month: "Month" }, sub: { day: "Heat for the rooms today, from {e} kWh of power", week: "Heat for the rooms this week, from {e} kWh of power", month: "Heat for the rooms this month, from {e} kWh of power" },
      times: "{x} times as much heat as power.", free: "{p} % of it the heat recovery takes back from the extract air for free.", cop: "Heat pump COP", water: "Hot water", cost: { day: "Cost today", week: "Cost this week", month: "Cost this month" },
      colL: "Power and extract air", colR: "Heat", gratis: "free", none: "No values for this period yet. The integration counts the heat from today on.",
      n: { wrg: "Heat recovery", wrgS: "Extract air", comp: "Compressor", fan: "Ventilation", wwp: "Hot-water HP", wwpS: "Tank HP", rod: "Heater", rooms: "Rooms", water: "Hot water", waterE: "power" } },
    tr: { title: "Savings test", text: "Is another setting worth it in your house? The unit changes between the two at noon, and the page takes the weather out of the figures.",
      kinds: { ventilation: "Ventilation", water: "Hot water", night: "Night setback" }, level: "level {n}",
      night: ["without night setback", "with night setback"], nightVs: ["without instead of with night setback", "with instead of without night setback"], nightCol: ["Without", "With"], nightKeep: ["Night setback off", "Night setback on"], nights: "At night", nightAt: "{t}, {s} to {e}",
      nightLess: "{b} about {d} kWh a day less", nightMore: "{b} about {d} kWh a day more", now: "Now", test: "Try", less: "less", more: "more",
      change: "Changes", daily: "every day at 12:00", every: "every {n} days at 12:00", span: "Takes", days: "{n} {n|day|days}", what: "Measured",
      whatV: "Power for compressor, ventilation and heating panels", whatW: "Power for hot water, estimated", note: "Disturbed sections are done again, then it takes longer. The legionella protection isn't touched.",
      start: "Start the test", started: "Savings test started", stop: "End and put back", stopped: "Savings test ended", versus: "{b} instead of {a}",
      begins: "Begins {w}", running: "Now {v}, until {w}", paused: "Paused: {r}. Goes on from the next noon without a disturbance.", waiting: "Goes on {w}", progress: "{n} of {m} sections done, about {d} {d|day|days} left", again: "{n} {n|section|sections} done again",
      later: "The result comes at the end, an early one would often mislead.",
      blocked: "Not possible right now: {r}.",
      why: { read_only: "read only is set", held: "the automations are paused", fault: "the unit reports a fault", holiday: "holiday mode is on", party: "party mode is on", mode: "the ventilation level can only be chosen in summer and winter mode",
        schedule: "the weekly ventilation schedule is on", cooling: "night cooling or heat protection is at work", mold: "a room is at risk of mould", water_off: "the hot water is off", surplus: "hot water with solar or cheap power is on",
        boost: "the hot-water boost is heating", legionella: "the tank is still hot from the legionella protection", quick: "a quick action is running", putting_back: "the old value is still being put back", no_heating: "the night setback can only be compared in winter and comfort mode", no_night: "the night setback starts and ends at the same time", too_warm: "it is too warm outside, there is hardly any heating", missing: "the value is missing" },
      ended: { changed: "Ended early: somebody changed the setting. It stays as it is now.", changed_night: "Ended early: somebody changed the temperature or times of the night setback. Whether it is on is as before the test again.", mold: "Ended early: a room is at risk of mould. The old setting is back.", disturbed: "Ended early: the test was disturbed too often. The old setting is back." },
      saves: "{b} saves about {d} kWh a day", costs: "{b} uses about {d} kWh a day more", unclear: "No clear difference", few: "Too few sections for a result", range: "Uncertainty {r} kWh", month: "in this weather about {e} a month",
      measured: "Measured {d} kWh a day {w}, uncertainty {r} kWh", tip: "{v}: {k} kWh at {t}°", axis: "kWh a day by outdoor temperature", axis0: "kWh a day",
      rows: { kwh: "Power a day", co2: "CO₂ on average", room: "Room air on average", shower: "Shower time on average", panel_h: "Heating panels without a power entered" }, same: "in the same weather",
      keep: "Keep {v}", stay: "Stay with {v}", extend: "Extend by {n} days", close: "Close", done: "{v} stays set", extended: "Savings test extended",
      last: "Last test, {v}: {r}." },
    wl: { title: "Hot water log", avg: "Last 30 days: {n} {n|charge|charges}, {h} and {k} kWh on average{c}", cost: ", {v}", rod: "heater helped in {n}", none: "No charge yet since {d}. Each one is added by itself.",
      speed: "The heat pump lately warms the tank by {v}° an hour.", slower: "The heat pump lately warms the tank by only {v}° an hour, before it was {b}°.",
      temps: "{a} to {b}, {h}", with: "heater {h}", cut: "incomplete", on: "running", hm: "{h} h {m} min", m: "{m} min", hint: "Power estimated from running time and the rated power set." },
    fw: { title: "Filter changes", avg: "every {n} days on average", sooner: "changed sooner than usual last time", later: "changed later than usual last time", usual: "as usual last time", after: "after {n} {n|day|days}", hours: "{n} h" },
    qa: { title: "Quick actions", text: "Buttons of your own for the start page: they set a few values and put them back after their time. Each is also a switch in Home Assistant and listens to its name: “Start Cooking”.",
      add: "+ New quick action", save: "Save", saved: "Quick actions saved", none: "No quick action yet.", newName: "New action", name: "Name", minutes: "Minutes", minShort: "min (0 = open)",
      drop: "Delete", item: "What", value: "Value", step: "+ Step", unstep: "Remove step", left: "{n} min left", on: "running", end: "End", min: "{n} min", edit: "Edit",
      started: "{a} running, {n} min", startedOpen: "{a} running, until ended", ended: "{a} ended. Values put back",
      more: "+15 min", moreLabel: "Extend {a} by 15 minutes", longer: "{a} runs 15 minutes longer",
      tell: "Message 3 min before end", tellOff: "none", tellNone: "A phone message before the end needs a phone with the Home Assistant app signed in.", tellHint: "The message goes to the phone, with the buttons “+15 min” and “End now”. Open-ended actions and those up to 3 minutes send none." },
    snap: { title: "The unit's settings", text: "Room targets, weekly ventilation schedule, mode, hot water, night setback, bypass and limits, saved by itself once a week, here also by hand. A tap shows what changed since.",
      save: "Save now", saved: "Settings saved", none: "No snapshot yet.", auto: "automatic", manual: "by hand", outage: "before the break", keep: "Keep as is", kept: "Settings stay as they are", n: "{n} {n|difference|differences}", same: "as now", differs: "differs from now",
      back: "Put back", sure: "Write {n} {n|setting|settings} back?", go: "Yes, put back", no: "Cancel", done: "Settings put back", dataTitle: "Learned data" },
    ch: { title: "Changes", count: "{n} since {d}", none: "No change since {d}.", ha: "Home Assistant", other: "Unit or app", on: "on", off: "off", level: "level {n}", room: "{r} target", fx: "power after {b} instead of {a} kWh a day ({p} %)", fxWater: "hot-water power after {b} instead of {a} kWh a day ({p} %)", fxWeather: "outside {b}° instead of {a}°", fxWeatherBig: "outside {b}° instead of {a}°, hardly comparable",
      schedule: "Ventilation schedule", scheduleDay: "Ventilation schedule {d}", changed: "changed", back: "Put back to {v}", backSay: "Put {s} back to {v}", backDone: "Put back to {v}",
      names: { Betriebsart: "Mode", Luefterstufe: "Ventilation", Intensivlueftung: "Boost ventilation", SollWassertemperatur: "Hot water target", T300Betriebsart: "Hot-water heat pump", "E-Heizstab": "Immersion heater", "Soll-E-Heizstab-Temperatur": "Heater up to", GlobalKuehlungFreigabe: "Cooling", Legionellenfunktion: "Legionella function", NachtabsenkungAktiv: "Night setback", NachtabsenkungTemperatur: "Night setback to", ZeitprogrammAktiv: "Weekly schedule", BypassMinFrischluft: "Bypass: minimum fresh air", GrenzwertCO2: "CO₂ limit", GrenzwertFeuchte: "Humidity limit", T300DisplayStandby: "Display off after" } },
    fl: { title: "Faults", count: "{n} since {d}", none: "No fault since {d}.", open: "ongoing", min: "{n} min", h: "{n} h", d: "{n} {n|day|days}", t300: "Hot water", unit: "Unit, code {c}", unit0: "Unit" },
    ms: { title: "Milestones", count: "{n} reached", all: "Show all {n}", fewer: "Show fewer", next: "Next: {l}", heat: "{v} kWh of heat", co2: "{v} CO₂ saved", days: "{v} days with Proxon Control",
      cold: "{v} °C mastered", cop: "Best day: COP {v}", comfort: "Month of comfort {v}", calm: "{v} days without a fault" },
    ol: { title: "The next 7 days", total: "{v} kWh of power", heat: "Heat {v} kWh", cost: "Cost {v}", thaw: "about {n} defrosts",
      hint: "Estimated from the weather forecast ({w}) and {n} of your own days below 16 °C.", demo: "simulated" },
    nw: { title: "New in version {v}", sub: "A quick look at what's new.", year: "View the year in review", ok: "Got it", notes: "All changes",
      items: [["Year and month in review", "Your year and every month as cards: heat, COP, power and cost, coldest day, defrosts, CO₂ against gas. Share them as pictures. Under Review. On the 1st the monthly report comes as a notification."],
        ["Dashboard card", "“Proxon” for your own dashboards: operation, temperatures, fan level, hot water. Edit dashboard → Add card → Proxon."],
        ["Check the connection", "Tests the home network and the Proxon server one by one, with tips. Devices & services → Proxon Control → Reconfigure."],
        ["Week ahead and Assist", "Power and heat of the next 7 days from the weather forecast, under Energy. And Assist understands e.g. “How long can I shower?” or “Set the ventilation to level 3”."]] },
    yr: { label: "Year in review", title: "Your {y}", open: "View", sHeat: "heat", sCold: "coldest day", since: "since {d}, {n} {n|day|days}", none: "The review fills up day by day. It is ready after a week.",
      cover: "with your Proxon", heat: "Heat for the house", gasEq: "about as much as {g} m³ of natural gas", cop: "Year COP {c}", copSub: "1 kWh of power became {c} kWh of heat",
      bestMonth: "Best month: {m} with COP {c}", money: "Power and cost", power: "Power of the unit", from: "from {m}", cost: "Power cost {v}",
      gas: "Heat at {p} ct/kWh (compare price) would have cost {v}", less: "{v} less", noCmp: "With a heat price to compare in the settings, the comparison (e.g. with gas) shows here.",
      noStats: "Power and cost come from Home Assistant's statistics. There is nothing for this year yet.",
      cold: "The coldest day", coldSub: "{d}, outside on average", coldCop: "COP that day: {c}, heat {k} kWh", warm: "Warmest day: {d} at {t}",
      thaw: "Defrosting", thawN: "{n}×", thawSub: "defrosted, {k} kWh of power for it", thawMax: "Most on {d}: {n}×", thawNone: "Not a single defrost.",
      comf: "Feeling at home", comfSub: "of the time near the target (−0.5 to +1 K)", comfWin: "Windows open: {h} h, longest in {r}",
      rec: "Heat recovery", recSub: "recovered on average", recBest: "Best week from {d}: {v} %", recNone: "Not measured yet. Only while the heat pump stands.",
      save: "Save as image", pdf: "All cards as PDF", prev: "Back", next: "Next", slide: "Card {n} of {m}", foot: "Proxon Control {y}",
      co2: "about {v} less CO₂ than with gas",
      powerEst: "Power of the unit, worked out from heat and COP", mLabel: "Month in review", mTitle: "Your {y}", mNoStats: "Power and cost come from Home Assistant's statistics. There's nothing there for this month yet.", mCop: "Month COP {c}", prevMonth: "Month before: COP {c}, {k} kWh of heat", bestDay: "best day: {d} with COP {c}",
      mDays: "{n} of {o} days", mSoFar: "so far {n} of {o} days", mNone: "The month in review is ready once a month has a week.",
      hint: "From the integration's daily values; power and cost from Home Assistant's statistics. CO₂: natural gas 0.201 kg, German power mix 0.363 kg per kWh (Umweltbundesamt)." },
    e: { months: "Months", monHead: ["Month", "Outside", "Heat", "COP", "Power", "Cost", "Defrost", "Recovery"],
      monNone: "Fills with every day (from version 1.2.8).", monHint: "Heat, COP, defrosts and heat recovery are counted by the integration per day; power and cost from Home Assistant's statistics.",
      usage: "Consumption", today: "Today", week: "This week", runtime: "Running time today", recovery: "Heat recovery", recSpan: "lowest day {a} %, highest {b} %", recNone: "No values for this period yet.", recHint: "Measured only while the heat pump stands and the bypass is closed. If it drops over weeks, check the filters.", per: { week: "Week", month: "Month", year: "Year" },
      earlier: "Earlier", later: "Later", cmp: "Compare with the period before", vs: "{v} compared with {p}", prevName: { week: "the week before", month: "the month before", year: "the year before" },
      table: "Values as a table", tSum: "Total", tAvgDay: "Ø day", tAvgMonth: "Ø month", tMin: "Min", tMax: "Max", tTotal: "Total", csv: "Download as CSV", csvDate: "Date", csvMonth: "Month", csvTotal: "Total", csvPrev: { week: "Week before", month: "Month before", year: "Year before" }, failed: "Home Assistant's statistics can't be reached right now. Try again in a moment.", cost: "Cost", running: "So far", expected: "Expected", fc: "{p} (forecast)",
      avgMonth: "On average per month", ofWater: "of which hot water {v}",
      noPriceLine: "Cost: enter an electricity price for it (fixed or as a sensor).", setUp: "Set up", noPrice: "For the cost, enter an electricity price under Settings → Devices & services → Proxon Control → Configure (fixed or as a sensor).", none: "There are no values for this period yet. Home Assistant keeps them only since the energy counters exist.", yesterday: "yesterday {v}", forecast: "Forecast {v}",
      comp: "Compressor", vent: "Ventilation & electronics", water: "Hot water (estimated)", pump: "Hot-water heat pump", heater: "Immersion heater",
      start: "1 start", starts: "{n} starts", prev: "Year before", next: "Year after", sofar: "so far",
      empty: "There are no values for {y} yet. Home Assistant keeps them only since the energy counters exist.",
      note: "The unit measures the compressor and the ventilation. Hot water is estimated: running time of heat pump and heater × their power from the datasheet (adjustable under Configure)." },
    days: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], phase: "Phase {n}", from: "from", to: "to", lvl: "level",
    daysShort: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    hint: {
      SchimmelLueften: "One level higher in summer and winter mode. In ECO comfort mode the unit chooses the level itself, so there it is up to 15 min of boost ventilation every hour from 7 to 22 h.",
      Urlaubsmodus: "Starts at once, without dates. Ventilation at level 1, rooms cooler, hot water off. In ECO comfort mode the unit keeps setting the ventilation itself.",
      UrlaubGeplant: "Starts at the departure and ends before the return by itself.",
      GrenzwertCO2: "Above it the unit ventilates more in ECO comfort mode (only with a CO₂ sensor).",
      VergleichspreisWaerme: "What a kWh of heat would cost otherwise, e.g. gas or district heating. The heat pump sheet shows the heat price next to it. 0 = no comparison.",
      LuftmengeStufe1: "The air volumes of all four levels are in the commissioning report. Estimated until entered; heat output and COP count with it.",
      GrenzwertFeuchte: "Below it the unit ventilates less in ECO comfort mode, so the air doesn't get too dry.",
      LegionellenGeplant: "Heats to 60 °C every week on the chosen day at the chosen time, sun or not.",
      LegionellenPruefung: "Tells when the hot water hasn't reached 60 °C for 7 days and no legionella protection is on. Off means: no notice and no warning in the health check. It doesn't change the heating itself.",
      LegionellenSonne: "Heats to 60 °C once a week, preferably with solar surplus.",
      DuschvorratSoll: "On “Home”, − and + then set minutes of showering instead of degrees ({t} °C, {f} l a minute, full tank). The integration picks the lowest water target that holds them.",
      DuschvorratGrenze: "Below this, “Hot water low” is on, e.g. for an automation that switches on the boost or sends a message.",
      DuschTemperatur: "As warm as showers are taken here. Shower supply, litres and “Hot water low” count with it.",
      DuschDurchfluss: "How much water the shower head gives - a saving head about 6 l/min, an ordinary one 8, a rain shower 10–12.",
      PreisSchwelle: "Heats up to the temperature set as “Store up to” under “Hot water with solar surplus”.",
      GlobalKuehlungFreigabe: "The heat pump cools only in ECO comfort and summer; in the other modes the release has no effect.",
      AnfragenWiederholen: "When no answer comes in the home network, the integration asks once more. Off means: when an answer gets lost, that reading fails. If the Proxon server is set up as the fallback, everything then goes over it for 10 minutes. Nothing is counted meanwhile.",
      FensterHeizsperre: "When a room cools down fast (about 1 K in 10 minutes) its window counts as open: the room's heating panel is locked and released again afterwards. No window contact needed - seen at the room's panel.",
      HeizenSperren: "Like the unit's global heating release: while on, no room heats electrically - a release switched on at a room panel is switched off again within a minute. Switching it off restores the releases from before.",
      PVKuehlSchwelle: "Releases the cooling while there is this much solar surplus and it is warmer inside (extract air) than wished; at least 20 minutes, off again after 10 minutes without surplus. A release set by hand is left alone. Needs the surplus sensor under Configure.",
    },
    copyWeekdays: "Monday → Tuesday to Friday", copyAll: "Monday → every day", span: "{a} to {b}", sure: "Sure? Tap again", empty: "no phase",
    failed: "That did not work ({a}).", yes: "On", no: "Off", noPlan: "No plan", planned: "Planned: {a} to {b}", onUntil: "On until {d}", nOn: "{a} of {b} on", sections: "Sections",
    s: {
      auto: "Automations", quick: "Quick actions", data: "Back up data", look: "Look", vent: "Ventilation", schedule: "Weekly ventilation schedule", holiday: "Holiday", water: "Hot water", boost: "Hot-water boost",
      solar: "Hot water with solar surplus", price: "Hot water with cheap power", legsun: "Legionella protection with solar", legplan: "Legionella protection planned", legcheck: "Legionella check", LegionellenPruefung: "Check and tell", cooling: "Summer night cooling",
      season: "Summer/winter automatic", night: "Night setback", conn: "Connection", Antwortzeit_path: "Connection path", AnfragenWiederholen: "Send lost requests again", Antwortzeit: "Response time", LetzteAbfrage: "Last reading", Uhr: "Unit clock", UhrAbweichung: "Clock deviation", BypassMinFrischluft: "Bypass: minimum fresh air", BypassHysterese: "Bypass hysteresis", heating: "Heating", coolrel: "Cooling", pvcool: "Cooling with solar surplus", party: "Party mode", Partymodus: "Party mode on", rplan: "Room schedule", RaumWochenplan: "Room schedule on", heatlock: "No electric heating", HeizenSperren: "No electric heating", window: "Window open: no heating", mold: "Mould watch: more ventilation", cooldew: "Cooling: dew point protection", KuehlTaupunktSchutz: "Pause the cooling when it gets too damp", FensterHeizsperre: "Lock the heating panel while a window is open",
      GlobalKuehlungFreigabe: "Cooling released", PVKuehlung: "Cooling with solar on", PVKuehlSchwelle: "Surplus from", PVKuehlWunsch: "Wish temperature inside", shower: "Shower supply instead of temperature",
      DuschvorratModus: "Set hot water as shower supply", DuschvorratSoll: "Shower supply target", DuschvorratGrenze: "“Hot water low” below", DuschTemperatur: "Shower temperature", DuschDurchfluss: "Shower flow",
      IntensivlueftungsDauer: "Boost duration", VergleichspreisWaerme: "Heat price to compare", LuftmengeStufe1: "Air volume level 1", LuftmengeStufe2: "Air volume level 2", LuftmengeStufe3: "Air volume level 3", LuftmengeStufe4: "Air volume level 4", GrenzwertCO2: "CO₂ limit", GrenzwertFeuchte: "Humidity limit",
      ZeitprogrammAktiv: "Weekly schedule on", Urlaubsmodus: "Holiday mode", UrlaubGeplant: "Holiday mode planned", UrlaubAb: "Departure", UrlaubBis: "Return",
      UrlaubVorlauf: "Warm up before the return", UrlaubsplanLoeschen: "Clear holiday plan", SollWassertemperatur: "Target temperature",
      T300Betriebsart: "T300 running", "E-Heizstab": "Immersion heater enabled", "Soll-E-Heizstab-Temperatur": "Heater up to",
      Legionellenfunktion: "Unit's legionella function", T300DisplayStandby: "Display off after", WarmwasserBoost: "Boost on", BoostGrenze: "Boost below",
      SolarWarmwasser: "Heat with solar surplus", SolarSchwelle: "Surplus from", PreisWarmwasser: "Heat with cheap power",
      PreisSchwelle: "Price below", SpeicherTemperatur: "Store up to", LegionellenSonne: "Legionella protection with solar",
      LegionellenZeit: "Without sun at", LegionellenGeplant: "Plan legionella protection", LegionellenTag: "Day",
      LegionellenPlanZeit: "Time", Nachtkuehlung: "Night cooling on", KuehlWunsch: "Wanted indoor temperature", KuehlStufe: "Cooling level",
      SaisonAutomatik: "Switch automatically", SaisonWinterUnter: "Winter below", SaisonSommerUeber: "Summer above",
      NachtabsenkungAktiv: "Night setback on", NachtabsenkungTemperatur: "Night temperature", NachtabsenkungStart: "Start",
      NachtabsenkungEnde: "End", WaermeelementeAlle: "Heating elements of all rooms",
    }, levelAuto: "In ECO comfort mode and during boost ventilation the unit chooses the level itself.",
    fn: {
      holiday: ["Holiday mode", "ventilation level 1, rooms cooler", "until {d}", "rooms cooler, the unit sets the ventilation itself"],
      solar: ["Solar surplus", "heating the hot water to {t} °C"],
      price: ["Cheap power", "heating the hot water to {t} °C"],
      boostww: ["Hot-water boost", "heater on until {t} °C"],
      legionella: ["Legionella protection", "heating the hot water to 60 °C"],
      cooling: ["Night cooling", "cooling at level {l}"],
      season: ["Summer/winter automatically"],
      window: ["Window open: no heating", "open: {r}. Heating panel locked until it warms up", "all windows closed"],
      mold: ["Mould watch: more ventilation", "risk: {r}. Ventilation one level up until it is drier", "no risk", "risk: {r}. Up to 15 min of boost ventilation every hour from 7 to 22 h until it is drier", "risk: {r}. The watch doesn't ventilate in this mode"],
      cooldew: ["Cooling: dew point protection", "supply air close to the dew point: cooling paused for an hour", "far enough from the dew point"],
      heatlock: ["No electric heating"],
      party: ["Party mode", "boost ventilation, every room 1 °C warmer", "until {d}, then back"],
      coolrel: ["Cooling", "cooling now", "released"],
      pvcool: ["Cooling with solar surplus"],
    }, fnOn: "switched on", autoGroup: { water: "Hot water", climate: "Heating & cooling" }, autoShort: { cooldew: "Dew point", mold: "Mould", boost: "Boost", solar: "Solar hot water", price: "Cheap power", legsun: "Legionella (solar)", legplan: "Legionella (planned)", legcheck: "Legionella check", party: "Party", rplan: "Room schedule", heatlock: "No electric heating", window: "Window", pvcool: "Solar cooling", cooling: "Night cooling", season: "Summer/winter" }, autoNone: "none on", autoMore: "and {n} more", autoOn: { heatlock: "Locked - no room heats electrically" }, coolOnly: "cools only in ECO comfort / summer", fnPlanned: "planned from {d}", fnNext: "{s}, next run {d}",
    chip: { winOpen: "{r} open", winClosed: "all closed", moldRisk: "risk: {r}", moldNone: "no risk", holiday: "Holiday", season: "Summer/winter", heat: "heating to {t}°", boost: "heating up to {t}°", cool: "cooling, level {l}", hot: "heating to 60°", from: "from {d}", until: "until {d}" },
  },
};
const GAP = "\u2002\u2002";  // between figures in one line: "1,2 h  5 Starts" (a comma would meet the decimal comma)
// {n} is a value, {n|Tag|Tage} the word for one or for more
const fill = (s, v) => s.replace(/\{(\w)\|([^|}]*)\|([^}]*)\}/g, (_, k, one, many) => String(v[k]) === "1" ? one : many).replace(/\{(\w)\}/g, (_, k) => (v[k] ?? ""));

// the automatic functions: a hint at the top of "Home" while one is switched on (or holiday mode is planned); it shows what
// the function is doing and is lit while it works; a tap opens its settings. on: its switches, status: its status sensor,
// run(st of the first switch, panel): working now, sec: its section in the settings.
const FUNCS = [
  { k: "holiday", on: ["Urlaubsmodus"], sec: "holiday", run: st => st.state === "on", tint: "--fresh",
    icon: "M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M4 7h16v12H4zM9 7v12M15 7v12" },
  { k: "solar", on: ["SolarWarmwasser"], status: "Energiemanager", sec: "solar", run: st => st.attributes.status === "heating_solar", tint: "--supply", temp: "SpeicherTemperatur",
    icon: "M12 3v2M12 19v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M3 12h2M19 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z" },
  { k: "price", on: ["PreisWarmwasser"], status: "Energiemanager", sec: "price", run: st => st.attributes.status === "heating_price", tint: "--fine", temp: "SpeicherTemperatur",
    icon: "M12 3v18M17 7.5C17 5.6 14.8 4.5 12 4.5S7 5.7 7 7.6c0 4.8 10 2.6 10 7.8 0 2-2.2 3.1-5 3.1s-5-1.2-5-3.1" },
  { k: "boostww", on: ["WarmwasserBoost"], status: "BoostStatus", sec: "boost", run: st => st.attributes.status === "heating", tint: "--warm", temp: "BoostGrenze",
    icon: "M13 2L4 14h7l-1 8 9-12h-7z" },
  { k: "legionella", on: ["LegionellenSonne", "LegionellenGeplant"], status: "LegionellenStatus", sec: "legsun",
    run: (st, p) => String((p.st("LegionellenStatus") || {}).state || "").startsWith("heating"), tint: "--water-hot",
    icon: "M12 3c3 4 6 6.5 6 10a6 6 0 0 1-12 0c0-3.5 3-6 6-10zM10 14a2 2 0 0 0 2 2" },
  { k: "cooling", on: ["Nachtkuehlung"], status: "NachtkuehlungStatus", sec: "cooling", run: st => ["cooling", "heat_protection"].includes(st.attributes.status), tint: "--cold",
    icon: "M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z" },
  { k: "window", on: ["FensterHeizsperre"], sec: "window", run: (st, p) => p._openWindows().length > 0, tint: "--cold",
    icon: "M4 3h16v18H4zM12 3v18M4 12h16" },
  { k: "mold", on: ["SchimmelLueften"], sec: "mold", run: (st, p) => p._moldRooms().length > 0 && p._moldWay() < 4, tint: "--fresh",
    icon: "M12 3c3 4 6 6.5 6 10a6 6 0 0 1-12 0c0-3.5 3-6 6-10zM9 14h6" },
  { k: "cooldew", on: ["KuehlTaupunktSchutz"], sec: "cooldew", run: (st, p) => p.swOn("KuehlTaupunkt"), tint: "--cold",
    icon: "M12 2v20M4 7l16 10M4 17L20 7M12 5l-2-2M12 5l2-2M12 19l-2 2M12 19l2 2" },
  { k: "party", on: ["Partymodus"], sec: "party", run: st => st.state === "on", tint: "--extract", icon: "M4 20l5-14 9 9zM9 6l9 9M14 4l1 2M19 9l2 1M17 3l-1 3M21 6l-3 1" },
  { k: "heatlock", on: ["HeizenSperren"], sec: "heatlock", run: () => true, tint: "--warm",
    icon: "M5 8h14v12H5zM9 8v12M15 8v12M3 3l18 18" },
  { k: "coolrel", on: ["GlobalKuehlungFreigabe"], sec: "coolrel", run: (st, p) => p.num("AktuellerBetrieb") === 2, tint: "--cold",
    icon: "M12 2v20M4.9 7l14.2 10M4.9 17L19.1 7" },
  { k: "pvcool", on: ["PVKuehlung"], status: "PVKuehlStatus", sec: "pvcool", run: st => st.attributes.status === "cooling", tint: "--cold",
    icon: "M7 3v2M2 8h2M10 8a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM16 10v12M11.5 13l9 6M11.5 19l9-6" },
  { k: "season", on: ["SaisonAutomatik"], status: "SaisonStatus", sec: "season", run: () => false, tint: "--exhaust",
    icon: "M12 3v18M4 7l16 10M20 7L4 17" },
];

// the energy tab: what the consumption is made of (each its own colour everywhere), and the running times of today.
// The unit measures compressor and ventilation; the hot-water module is estimated (heat pump + heater).
const ENERGY_PARTS = [
  { k: "comp", keys: ["EnergieKompressor"], power: ["LeistungKompressor"], color: "--e-comp" },
  { k: "vent", keys: ["EnergieLueftung"], power: ["LeistungLueftung"], color: "--e-vent" },
  { k: "water", keys: ["EnergieWarmwasserWP", "EnergieHeizstab"], power: ["LeistungWarmwasserWP", "LeistungHeizstab"], color: "--e-water" },
];
// a relay of the hot-water module: its running hours and starts today
// "COP-Gesamt-Unit" of the FWT 2 datasheet (at 320 m³/h), read off its chart: compressor speed, [outdoor °C, COP]
const DATASHEET_COP = [
  [2400, [[-15, 8.5], [-10, 8.4], [-5, 8.25], [0, 8.0], [5, 7.1], [10, 6.5], [15, 6.0]]],
  [4200, [[-15, 7.0], [-10, 6.8], [-5, 6.35], [0, 5.7], [5, 5.3], [10, 4.85]]],
  [6000, [[-15, 5.15], [-10, 4.85], [-5, 4.8], [0, 4.75]]],
];
const RELAY_RUNTIME = { T300RelaisKompressor: ["WarmwasserKompressorLaufzeitHeute", "WarmwasserKompressorStartsHeute"],
  T300RelaisHeizstab: ["HeizstabLaufzeitHeute", "HeizstabStartsHeute"] };
const OFFLINE_AFTER = 15 * 60 * 1000;  // no full answer for this long: the page says the values are old
const RUNTIMES = [["comp", "KompressorLaufzeitHeute", "KompressorStartsHeute"], ["pump", "WarmwasserKompressorLaufzeitHeute", "WarmwasserKompressorStartsHeute"],
  ["heater", "HeizstabLaufzeitHeute", "HeizstabStartsHeute"]];

// limits shown with the value measured now (CO2 only with a CO2 sensor that delivers values)
const NOW_OF = { GrenzwertFeuchte: "LuftfeuchteRel", GrenzwertCO2: "CurrentCO2" };

// the settings tab, like the iPad's settings: a list of sections on the left, the chosen one on the right (on a phone the
// list, and a section pushed over it). Sections hold rows (shown when their entities exist); the automatic functions are
// one section ("auto"), each a row with its status that opens its limits in place; `main` is the switch in that row.
const PAUSED = ["window", "mold", "rplan"];  // held by the pause, without a status sensor of their own that says so
const LOOKS = ["soft", "desk", "tiles"];  // the page's looks (Settings → Look)
const ICONS = {
  quick: "M13 2 4 14h7l-1 8 9-12h-7z",
  data: "M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3zM4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6",
  look: "M12 3a9 9 0 1 0 0 18c.9 0 1.5-.6 1.5-1.4 0-.4-.2-.7-.4-1-.3-.3-.4-.6-.4-1 0-.8.6-1.4 1.4-1.4H16a5 5 0 0 0 5-5c0-4.5-4-8.2-9-8.2zM7.5 12.5h.01M9.5 8h.01M14.5 8h.01M16.5 12h.01",
  vent: "M12 12c0-4 1-7 4-7s3 4-4 7zm0 0c4 0 7 1 7 4s-4 3-7-4zm0 0c0 4-1 7-4 7s-3-4 4-7zm0 0c-4 0-7-1-7-4s4-3 7 4z",
  schedule: "M4 6h16v14H4zM4 10h16M8 3v4M16 3v4M8 14h3M13 14h3M8 17h3",
  holiday: "M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M4 7h16v12H4zM9 7v12M15 7v12",
  water: "M12 3c3 4 6 6.5 6 10a6 6 0 0 1-12 0c0-3.5 3-6 6-10z",
  auto: "M13 2L4 14h7l-1 8 9-12h-7z",
  boost: "M13 2L4 14h7l-1 8 9-12h-7z",
  solar: "M12 3v2M12 19v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M3 12h2M19 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z",
  price: "M12 3v18M17 7.5C17 5.6 14.8 4.5 12 4.5S7 5.7 7 7.6c0 4.8 10 2.6 10 7.8 0 2-2.2 3.1-5 3.1s-5-1.2-5-3.1",
  legsun: "M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6zM12 9v4M10 11h4",
  legplan: "M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6zM9 11h6M9 14h4", legcheck: "M12 3l7 3v5c0 4.6-2.9 8-7 10-4.1-2-7-5.4-7-10V6zM9 11.5l2.2 2.2L15 10",
  cooling: "M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z",
  season: "M12 3v18M4 7l16 10M20 7L4 17",
  heatlock: "M5 8h14v12H5zM9 8v12M15 8v12M3 3l18 18",
  rplan: "M4 5h16v15H4zM4 10h16M9 3v4M15 3v4M12 13v3l2 1",
  party: "M4 20l5-14 9 9zM9 6l9 9M14 4l1 2M19 9l2 1M17 3l-1 3M21 6l-3 1",
  window: "M4 3h16v18H4zM12 3v18M4 12h16",
  cooldew: "M12 2v20M4 7l16 10M4 17L20 7",
  mold: "M12 3c3 4 6 6.5 6 10a6 6 0 0 1-12 0c0-3.5 3-6 6-10zM9 14h6",
  coolrel: "M12 2v20M4.9 7l14.2 10M4.9 17L19.1 7M9 4l3 2 3-2M9 20l3-2 3 2",
  pvcool: "M7 3v2M2 8h2M3.5 4.5l1.4 1.4M10 8a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM16 10v12M11.5 13l9 6M11.5 19l9-6",
  shower: "M4 20L14 10M9 5a8 8 0 0 1 10 10zM15 17v2M18 15v2M19 19v2",
  night: "M3 17h18M7 13a5 5 0 0 1 10 0M12 4v2",
  conn: "M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0M12 20h.01",
};
const SETTINGS = [
  { id: "vent", color: "#3b8fd9", rows: [["num", "IntensivlueftungsDauer"], ["num", "GrenzwertCO2"], ["num", "GrenzwertFeuchte"], ["num", "BypassMinFrischluft"], ["num", "BypassHysterese"],
    ["num", "LuftmengeStufe1"], ["num", "LuftmengeStufe2"], ["num", "LuftmengeStufe3"], ["num", "LuftmengeStufe4"], ["num", "VergleichspreisWaerme"]] },
  { id: "schedule", color: "#5856d6", rows: [["switch", "ZeitprogrammAktiv"], ["days"]] },
  { id: "holiday", color: "#ff9f0a", rows: [["switch", "Urlaubsmodus"], ["switch", "UrlaubGeplant"], ["datetime", "UrlaubAb"], ["datetime", "UrlaubBis"], ["num", "UrlaubVorlauf"], ["button", "UrlaubsplanLoeschen"]] },
  { id: "water", color: "#f07a3a", rows: [["num", "SollWassertemperatur"], ["switch", "T300Betriebsart"], ["switch", "E-Heizstab"], ["num", "Soll-E-Heizstab-Temperatur"], ["switch", "Legionellenfunktion"], ["num", "T300DisplayStandby"], ["switch", "DuschvorratModus"], ["num", "DuschvorratSoll"], ["num", "DuschvorratGrenze"], ["num", "DuschTemperatur"], ["num", "DuschDurchfluss"]] },
  { id: "boost", auto: true, group: "water", color: "#e9772f", main: "WarmwasserBoost", status: "BoostStatus", rows: [["switch", "WarmwasserBoost"], ["num", "BoostGrenze"]] },
  { id: "solar", auto: true, group: "water", color: "#e5a000", main: "SolarWarmwasser", status: "Energiemanager", rows: [["switch", "SolarWarmwasser"], ["num", "SolarSchwelle"], ["num", "SpeicherTemperatur"]] },
  { id: "price", auto: true, group: "water", color: "#1f9d6c", main: "PreisWarmwasser", status: "Energiemanager", rows: [["switch", "PreisWarmwasser"], ["num", "PreisSchwelle"]] },
  { id: "legsun", auto: true, group: "water", color: "#c26d7e", main: "LegionellenSonne", status: "LegionellenStatus", rows: [["switch", "LegionellenSonne"], ["time", "LegionellenZeit"]] },
  { id: "legplan", auto: true, group: "water", color: "#a8566a", main: "LegionellenGeplant", status: "LegionellenStatus", rows: [["switch", "LegionellenGeplant"], ["select", "LegionellenTag"], ["time", "LegionellenPlanZeit"]] },
  { id: "legcheck", auto: true, group: "water", color: "#94607e", main: "LegionellenPruefung", rows: [["switch", "LegionellenPruefung"]] },
  { id: "window", auto: true, group: "climate", color: "#4aa3b8", main: "FensterHeizsperre", rows: [["switch", "FensterHeizsperre"]] },
  { id: "mold", auto: true, group: "climate", color: "#3b8fd9", main: "SchimmelLueften", rows: [["switch", "SchimmelLueften"]] },
  { id: "cooldew", auto: true, group: "climate", color: "#3b9ad6", main: "KuehlTaupunktSchutz", rows: [["switch", "KuehlTaupunktSchutz"]] },
  { id: "rplan", auto: true, group: "climate", color: "#5b8def", main: "RaumWochenplan", rows: [["switch", "RaumWochenplan"], ["rplan", "RaumWochenplan"]] },
  { id: "party", auto: true, group: "climate", color: "#d4566b", main: "Partymodus", rows: [["switch", "Partymodus"]] },
  { id: "heatlock", auto: true, group: "climate", color: "#c2553a", main: "HeizenSperren", rows: [["switch", "HeizenSperren"]] },
  { id: "pvcool", auto: true, group: "climate", color: "#3b9ad6", main: "PVKuehlung", status: "PVKuehlStatus", rows: [["switch", "PVKuehlung"], ["num", "PVKuehlSchwelle"], ["num", "PVKuehlWunsch"]] },
  { id: "cooling", auto: true, group: "climate", color: "#5aa0e6", main: "Nachtkuehlung", status: "NachtkuehlungStatus", rows: [["switch", "Nachtkuehlung"], ["num", "KuehlWunsch"], ["num", "KuehlStufe"]] },
  { id: "season", auto: true, group: "climate", color: "#8e8e93", main: "SaisonAutomatik", status: "SaisonStatus", rows: [["switch", "SaisonAutomatik"], ["num", "SaisonWinterUnter"], ["num", "SaisonSommerUeber"]] },
  { id: "coolrel", color: "#3b82d6", rows: [["switch", "GlobalKuehlungFreigabe"], ["jump", "PVKuehlung", "pvcool"], ["jump", "Nachtkuehlung", "cooling"]] },
  { id: "night", color: "#6e6ad6", rows: [["switch", "NachtabsenkungAktiv"], ["num", "NachtabsenkungTemperatur"], ["time", "NachtabsenkungStart"], ["time", "NachtabsenkungEnde"]] },
  // read only: how the page reaches the unit, how fast it answers, its last answer and its clock
  { id: "conn", color: "#6f7f8f", rows: [["val", "Antwortzeit_path"], ["val", "Antwortzeit"], ["link", "HeimnetzWiederholt"], ["switch", "AnfragenWiederholen"], ["val", "LetzteAbfrage"], ["val", "Uhr"], ["val", "UhrAbweichung"], ["report", "Antwortzeit_path"]] },
];
const AUTO_COLOR = "#187566";
const icon = (id, color) => `<span class="ico" style="background:${color}" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="${ICONS[id]}"/></svg></span>`;

// ---------------- springs ----------------
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
// text that comes from Home Assistant (entity names, states, options) and goes into markup: never as markup. Anyone who can
// rename an entity could otherwise put HTML into the page of every user
const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ESC[c]);
let tileFontLoaded = false;
function loadTileFont(base) {
  if (tileFontLoaded || !base) return;
  tileFontLoaded = true;
  const style = document.createElement("style");
  style.textContent = `@font-face { font-family: "Antonio"; font-weight: 400 700; font-display: swap; src: url("${base}/fonts/antonio-latin.woff2") format("woff2"); }`;
  document.head.appendChild(style);
}
// a tile's colour from its temperature: cool blue-grey (17 °C and below) to warm amber (24 °C and above), quiet enough for text
// write only what changed: every live update rewrote all texts, and iOS resets the scroll position when the page is laid
// out again while it bounces at its end (the settings jumped back up)
function setText(el, v) { const s = v == null ? "" : String(v); if (el && el.textContent !== s) el.textContent = s; }
// a measured or set value: where a digit changed, the old one rolls out and the new one in (up when it rises). The text is
// right at once, only its picture moves; the first value, hidden places and reduced motion just change
function rollText(el, v) {
  const s = v == null ? "" : String(v), old = el ? el.textContent : s;
  if (old === s) return;
  el.textContent = s;
  if (reduceMotion.matches || document.hidden || !/\d/.test(old) || !/\d/.test(s) || !el.offsetWidth) return;
  const val = x => Number(x.replace("−", "-").replace(/[^\d.,-]/g, "").replace(",", ".")), up = !(val(s) < val(old)), a = [...old], b = [...s], off = b.length - a.length, runs = [];
  const parts = b.map((ch, i) => {
    const o = a[i - off];
    if (!/\d/.test(ch) || !/\d/.test(o || "") || o === ch) return ch;
    const box = document.createElement("span"), one = document.createElement("span");
    box.className = `roll ${up ? "" : "down"}`; one.dataset.o = o; one.textContent = ch; box.append(one); runs.push(one); return box;
  });
  if (!runs.length) return;
  el.replaceChildren(...parts);
  const turn = el._roll = {};
  Promise.all(runs.map(x => x.animate([{ transform: `translateY(${up ? 100 : -100}%)` }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.2, .8, .2, 1)" }).finished))
    .then(() => { if (el._roll === turn) el.textContent = el.textContent; }, () => {});
}
function setAttr(el, k, v) { const s = String(v); if (el && el.getAttribute(k) !== s) el.setAttribute(k, s); }
function setHidden(el, v) { if (el && el.hidden !== !!v) el.hidden = !!v; }
function setDisabled(el, v) { if (el && el.disabled !== !!v) el.disabled = !!v; }
function setVar(el, k, v) { const s = String(v); if (el && el.style.getPropertyValue(k) !== s) el.style.setProperty(k, s); }
// el.pxHtml = "...": writes innerHTML only when the markup changed (the browser's own serialisation differs from what was
// written, e.g. &nbsp;, so the last written markup is kept and compared instead)
Object.defineProperty(Element.prototype, "pxHtml", { configurable: true, set(v) { const s = v == null ? "" : String(v); if (this._pxHtml !== s) { this._pxHtml = s; this.innerHTML = s; } } });
// "now" in a chart: its line and the word above it; late in the evening the highest and lowest value (lim) stand at the same
// place on the right: the word then ends left of them and the line runs between them
const nowMark = (cx, x0, w, text, lim) => { const end = x0 + w - lim.length * (innerWidth <= 600 ? 14.5 : 10) - 6, late = cx + 18 > end, X = cx.toFixed(1);
  return `<line class="nowl" x1="${X}" y1="${late ? 34 : 22}" x2="${X}" y2="${late ? 106 : 128}"/>`
    + (late ? `<text x="${end.toFixed(1)}" y="16" text-anchor="end">${text}</text>` : `<text x="${Math.max(cx, x0 + 14).toFixed(1)}" y="16" text-anchor="middle">${text}</text>`); };
function setVal(el, v) { if (el && el.value !== v) el.value = v; }
function tempTint(temp, dark) {
  if (typeof temp !== "number") return "";
  const k = Math.round(Math.max(0, Math.min(1, (temp - 17) / 7)) * 100);  // a straight blend, no greens on the way
  return dark ? `color-mix(in oklab, #1b2533, #4a3116 ${k}%)` : `color-mix(in oklab, #e1eaf4, #f6dfc2 ${k}%)`;
}
const activeSprings = new Set();
let ticking = false, lastFrame = 0;
function frame(t) {
  const dt = Math.min(0.05, (t - lastFrame) / 1000 || 1 / 60); lastFrame = t;
  const n = Math.max(1, Math.ceil(dt / (1 / 240)));
  for (const s of [...activeSprings]) for (let i = 0; i < n && activeSprings.has(s); i++) s.step(dt / n);
  if (activeSprings.size) requestAnimationFrame(frame); else ticking = false;
}
class Spring {
  constructor(x, onUpdate) { this.x = x; this.v = 0; this.target = x; this.onUpdate = onUpdate; this.onRest = null; }
  to(target, { damping = 1, response = 0.35, velocity, onRest } = {}) {
    this.target = target; this.damping = damping; this.response = response; this.onRest = onRest || null;
    if (velocity !== undefined) this.v = velocity;
    if (reduceMotion.matches) { this.set(target); if (onRest) onRest(); return; }
    activeSprings.add(this);
    if (!ticking) { ticking = true; lastFrame = performance.now(); requestAnimationFrame(frame); }
  }
  set(x) { this.x = x; this.v = 0; this.target = x; activeSprings.delete(this); this.onUpdate(x); }
  step(dt) {
    const k = (2 * Math.PI / this.response) ** 2, c = 4 * Math.PI * this.damping / this.response;
    this.v += (-k * (this.x - this.target) - c * this.v) * dt; this.x += this.v * dt;
    if (Math.abs(this.v) < 0.005 && Math.abs(this.x - this.target) < 0.0005) {
      this.x = this.target; this.v = 0; activeSprings.delete(this); this.onUpdate(this.x); if (this.onRest) this.onRest(); return;
    }
    this.onUpdate(this.x);
  }
}
const project = (v, d = 0.998) => (v / 1000) * d / (1 - d);  // Apple's momentum projection
const rubber = (over, dim, c = 0.55) => (over * dim * c) / (dim + c * Math.abs(over));
const CO2_GAS = 0.201, CO2_POWER = 0.363;  // kg CO₂ per kWh: natural gas, Germany's power mix (Umweltbundesamt)
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

const STYLE = `
:host {
  /* the page's text sizes: nothing else, nothing below 12px (Home Assistant's rem is 14px, not 16) */
  --fs-xs: 12px; --fs-s: 13px; --fs-m: 14px; --fs-l: 16px; --fs-xl: 19px; --fs-2xl: 22px; --fs-3xl: 28px; --fs-4xl: 34px;
  --on-accent: #fff; --ink-max: #000; --veil: rgba(8,14,22,.55); --shade-08: rgba(0,0,0,.08); --shade-12: rgba(0,0,0,.12); --shade-18: rgba(0,0,0,.18); --shade-20: rgba(0,0,0,.2); --shade-30: rgba(0,0,0,.3); --on-dark-90: rgba(255,255,255,.9); --on-dark-88: rgba(255,255,255,.88);
  --bg: #eef1f4; --surface: rgba(255,255,255,.78); --surface-solid: #fff; --line: rgba(20,32,45,.08); --fg: #14202d; --fg-2: #586675;
  --fg-3: #5f6b77; --accent: #187566; --fresh: #3b8fd9; --supply: #e08a3c; --extract: #c26d7e; --exhaust: #8b97a4; --cold: #3b82d6;
  --warm-ink: var(--warm); --cold-ink: var(--cold); --fine: #1f9d6c; --ok-fill: #1a855b; --warm: #d8602f; --flame: #ff6a2b; --water-hot: #f07a3a; --danger: #d64545;
  --tank-deep: #1c64ad; --tank-mid: #3a8fd6; --tank-top: #6cb8ea;
  --scrim: rgba(10,18,28,.32); --shadow: 0 1px 2px rgba(20,32,45,.06), 0 8px 24px rgba(20,32,45,.06); --sheet-shadow: 0 -10px 40px rgba(10,18,28,.18);
  --font: -apple-system, BlinkMacSystemFont, "SF Pro Text", system-ui, "Segoe UI", Roboto, sans-serif;
  --font-display: -apple-system, BlinkMacSystemFont, "SF Pro Display", system-ui, "Segoe UI", Roboto, sans-serif;
  --glass: rgba(255,255,255,.55); --glass-strong: rgba(255,255,255,.78); --edge: rgba(255,255,255,.85);
  display: block; min-height: 100%; background: var(--bg); color: var(--fg); font: 16px/1.45 var(--font); -webkit-tap-highlight-color: transparent;
}
:host([dark]) {
  --bg: #0e1318; --surface: rgba(28,35,43,.78); --surface-solid: #1c232b; --line: rgba(255,255,255,.07); --fg: #eef2f5; --fg-2: #a3afbb;
  --fg-3: #8d99a6; --accent: #3cc3ab; --fresh: #5aa8ec; --supply: #f0a056; --extract: #d98a9a; --exhaust: #7d8a97; --cold: #5c9ceb;
  --fine: #3cc08a; --ok-fill: #1f8f63; --warm: #f07b4a; --flame: #ff7a3d; --water-hot: #f58a4c; --danger: #f06a6a;
  --tank-deep: #123f6e; --tank-mid: #2466a3; --tank-top: #4a95d2;
  --scrim: rgba(0,0,0,.5); --shadow: 0 1px 2px rgba(0,0,0,.3), 0 8px 24px rgba(0,0,0,.25); --sheet-shadow: 0 -10px 40px rgba(0,0,0,.5);
  --glass: rgba(34,42,52,.55); --glass-strong: rgba(40,49,60,.82); --edge: rgba(255,255,255,.16);
  color-scheme: dark;
}
* { box-sizing: border-box; }
button { font: inherit; color: inherit; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 12px; }
.num { font-variant-numeric: tabular-nums; }
/* surfaces: the looks fill in their colours, an edge where light catches them */
.card, .chip, .fchip, .toast { background: var(--glass) !important; border: 0 !important; }
.chip, .fchip { position: relative; }
.card { border-radius: 28px !important; }
.page { position: relative; z-index: 1; max-width: 1400px; margin: 0 auto; display: grid; gap: 20px; container: page / inline-size;
  padding: calc(20px + env(safe-area-inset-top, 0px)) max(16px, env(safe-area-inset-right, 0px)) calc(48px + env(safe-area-inset-bottom, 0px)) max(16px, env(safe-area-inset-left, 0px)); }
.head { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; min-width: 0; }
.head h1 { font: 700 var(--fs-2xl)/1.1 var(--font-display); letter-spacing: -.02em; margin: 0 auto 0 0; display: flex; align-items: center; gap: 6px; min-width: 0; max-width: 100%; }
.head h1 > :not(.h-unit) { flex: none; }
.h-unit { display: inline-flex; align-items: center; gap: 2px; font: 600 var(--fs-m)/1.3 var(--font); letter-spacing: 0; text-transform: none; color: var(--fg-2); margin-left: 2px; padding: 8px 4px; min-width: 0; border: 0; background: none; cursor: pointer; transition: color .16s ease; }
.h-unit[hidden] { display: none; }
.h-unit span { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.h-unit svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
@media (hover: hover) { .h-unit:hover { color: var(--accent); } }
.un-row[aria-current] { cursor: default; } .un-row .led.off { background: var(--fg-3); } .un-row.ok .led { background: var(--ok-fill); box-shadow: none; }
.tabs { display: flex; gap: 2px; padding: 3px; border-radius: 12px; background: var(--line); }
.tabs button { border: 0; background: transparent; padding: 7px 14px; border-radius: 9px; font-size: var(--fs-s); font-weight: 600; color: var(--fg-2); cursor: pointer; }
.tabs button[aria-selected="true"] { background: var(--surface-solid); color: var(--fg); box-shadow: 0 1px 3px var(--shade-12); }
/* hover like the other keys: the other pages' tabs turn to the accent (the open one does nothing on a tap) */
.tabs button { transition: color 160ms ease, background 160ms ease; }
@media (hover: hover) { :host .tabs button:not([aria-selected="true"]):hover { color: var(--accent); } }
/* energy: one colour per part of the consumption */
/* the tabs slide in by 24 px: Chrome keeps that width as page width afterwards (a few px to scroll sideways on a phone) */
:host { caret-color: var(--accent); scrollbar-color: color-mix(in srgb, var(--fg-3) 45%, transparent) transparent; }
::selection { background: color-mix(in srgb, var(--accent) 28%, transparent); }
:host { overflow-x: clip; }
:host { --e-comp: #8e6fd6; --e-vent: #3b8fd9; --e-water: #f07a3a; }
:host([dark]) { --e-comp: #a98cf0; --e-vent: #5aa8ec; --e-water: #f58a4c; }
.e-rec-head { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; }
svg.e-rec { width: 100%; height: 76px; display: block; overflow: visible; }
.e-rec-line { fill: none; stroke: var(--fine); stroke-width: 2.5; stroke-linejoin: round; stroke-linecap: round; vector-effect: non-scaling-stroke; }
.e-rec-dot circle { fill: var(--fine); } .e-rec-avg { stroke: var(--fg-3); stroke-dasharray: 4 4; vector-effect: non-scaling-stroke; }
.e-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); gap: 16px; align-items: start; }
.e-card { display: grid; gap: 10px; align-content: start; }
.yr-teaser { display: grid; gap: 6px; justify-items: start; text-align: left; width: 100%; border: 0; padding: 0; background: none; color: inherit; font: inherit; cursor: pointer; }
.yr-teaser:disabled { cursor: default; }
.tour { position: fixed; inset: 0; z-index: 40; }
.tour-hole { position: fixed; border-radius: 22px; box-shadow: 0 0 0 200vmax var(--veil); pointer-events: none; left: 0; top: 0; transition: transform .3s; }
.tour-box { position: fixed; display: grid; gap: 6px; padding: 18px 20px; border-radius: 22px; background: var(--surface-solid); color: var(--fg); box-shadow: 0 18px 50px var(--shade-30); left: 0; top: 0; transition: transform .3s; }
.tour-box h3 { margin: 0; font: 700 var(--fs-xl)/1.2 var(--font-display); } .tour-box p { margin: 0; color: var(--fg-2); line-height: 1.45; }
.tour-acts { display: flex; align-items: center; gap: 8px; margin-top: 8px; } .tour-acts .link { margin-right: auto; }
:host .tour-acts .chip:not(:disabled):hover, :host .tour-acts .link:hover, :host #tour-start:hover { color: var(--accent); border-color: var(--accent); }
.tour-acts .chip:disabled { opacity: .4; }
.tour-next { border: 0; border-radius: 999px; padding: 9px 18px; background: var(--accent); color: var(--on-accent); font: inherit; font-weight: 650; cursor: pointer; }
.tour-next:hover { filter: brightness(1.1); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 30%, transparent); }
@media (prefers-reduced-motion: reduce) { .tour-hole, .tour-box { transition: none; } }
.sv-big { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; } .sv-u { color: var(--fg-2); font-weight: 600; }
.sv-row { display: flex; align-items: center; gap: 8px 10px; flex-wrap: wrap; } .sv-row[hidden] { display: none; }
.sv-row output { min-width: 58px; text-align: center; font-weight: 650; }
.sv-one .stepper button { width: 34px; height: 34px; } .sv-one .hint { margin: 2px 0 0; font-size: var(--fs-xs); }
.rp-copy { justify-self: start; margin: 6px 0 2px; font-size: var(--fs-xs); } :host .rp-copy:hover { color: var(--accent); }
.rp-pick { display: grid; gap: 8px; padding: 10px 0 6px; } .rp-to { display: flex; flex-wrap: wrap; gap: 6px; }
:host .rp-to .chip.soft[aria-pressed="true"] { background: var(--accent) !important; color: var(--on-accent); border-color: var(--accent); font-weight: 600; }
.rp-acts { display: flex; gap: 14px; align-items: center; } .rp-acts .link { font-size: var(--fs-s); }
@media (hover: hover) { :host .rp-to .chip:not([aria-pressed="true"]):hover, :host .rp-go:not(:disabled):hover, :host .rp-acts .link:hover { color: var(--accent); border-color: var(--accent); } }
.rp { display: grid; gap: 4px; } .rp-room { border-top: 1px solid var(--line); padding-top: 4px; } .rp-room:first-child { border-top: 0; }
.rp-body { display: grid; gap: 2px; padding: 0 0 10px; } .rp-body[hidden] { display: none; }
.rp-times { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; padding: 6px 0; }
.rp-k { min-width: 56px; color: var(--fg-2); font-weight: 600; } .rp-p { display: inline-flex; align-items: center; gap: 4px; }
.rp-p .tin { width: 92px; }
.row[inert] { opacity: .45; }
:host(:not([simple])) .simple-fan, :host(:not([simple])) .simple-exit { display: none !important; }  /* only in the simple view (.card would show it) */
:host([simple]) .simple-fan { display: grid; gap: 10px; } :host([simple]) .simple-exit { display: block; text-align: center; margin: 8px 0 0; order: 999; }
:host([simple]) .tabs, :host([simple]) #edit-btn, :host([simple]) #unit-card, :host([simple]) #favs, :host([simple]) .hero { display: none !important; }
.sf-row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.sf-lv { display: grid; grid-template-columns: repeat(4, 52px); gap: 8px; }
.sf-lv button, .sf-boost { height: 48px; border-radius: 14px; border: 1px solid var(--line); background: var(--glass-strong); color: var(--fg); font: 650 var(--fs-l) var(--font); cursor: pointer; }
.sf-boost { padding: 0 18px; font-size: var(--fs-m); }
.sf-lv button[aria-pressed="true"], .sf-boost[aria-pressed="true"] { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
.sf-lv button:disabled { opacity: .45; cursor: default; }
@media (hover: hover) { :host .sf-lv button:not(:disabled):not([aria-pressed="true"]):hover, :host .sf-boost:not([aria-pressed="true"]):hover, :host #simple-exit:hover, :host #ed-simple:hover { color: var(--accent); border-color: var(--accent); } }
.ms-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 12px 20px; margin-top: 4px; }
.ms-grid[data-all="0"] > .ms-tile:nth-child(n+5) { display: none; }
.flow-svg { width: 100%; display: block; margin-top: 6px; overflow: visible; }
.flow-svg text { font-family: var(--font); font-variant-numeric: tabular-nums; }
.flow-svg .fl-n { font-size: 13px; font-weight: 600; fill: var(--fg); } .flow-svg .fl-v { font-size: 12.5px; fill: var(--fg-2); }
.flow-svg .fl-col { font-size: 12px; fill: var(--fg-2); } .flow-svg .fl-gain { font-size: 12px; font-weight: 650; fill: var(--fg); }
.flow-say { margin: 4px 0 0; }
.flow-foot { display: flex; flex-wrap: wrap; gap: 6px 18px; margin-top: 8px; padding-top: 10px; border-top: 1px solid var(--line); color: var(--fg-2); font-size: var(--fs-xs); }
.flow-foot b { color: var(--fg); font-weight: 600; }
.flow-foot:empty { display: none; }
#e-flow-card .e-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.tr-row { display: flex; align-items: center; justify-content: space-between; gap: 14px; min-height: 44px; padding: 6px 0; border-top: 1px solid var(--line); }
.tr-row > span { color: var(--fg-2); } .tr-row > b { font-weight: 600; text-align: right; } .tr-kinds { margin: 10px 0; width: fit-content; }
#tr-body .sub { margin: 4px 0 10px; } #tr-body .hint { margin: 8px 0 0; } .tr-now { margin: 6px 0; font-weight: 600; } .tr-big { margin: 6px 0 0; font: 700 var(--fs-xl)/1.25 var(--font-display); letter-spacing: -.02em; text-wrap: balance; }
.tr-acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; } .tr-acts .chip { min-height: 44px; padding: 8px 18px; font-weight: 600; color: var(--fg); cursor: pointer; }
.tr-days { display: flex; gap: 4px; margin: 12px 0 8px; } .tr-days i { flex: 1; min-width: 0; max-width: 34px; height: 24px; border-radius: 5px; border: 1.5px solid var(--fg-3); opacity: .35; }
.tr-days i.b { border-color: var(--accent); } .tr-days i.on, .tr-days i.cur { opacity: 1; } .tr-days i.on { background: var(--fg-3); } .tr-days i.b.on { background: var(--accent); }
.tr-key { display: flex; flex-wrap: wrap; gap: 4px 18px; margin: 0; font-size: var(--fs-s); color: var(--fg-2); }
.tr-key i, .tr-tab i { display: inline-block; width: 10px; height: 10px; margin-right: 7px; border-radius: 50%; border: 2px solid var(--fg-3); box-sizing: border-box; } .tr-key i.b, .tr-tab i.b { border-color: var(--accent); background: var(--accent); }
.tr-chart { display: block; width: 100%; height: auto; margin-top: 12px; } .tr-chart text { font-size: 13px; fill: var(--fg-2); } .tr-chart .grid { stroke: var(--line); }
.tr-chart .ln { stroke: var(--fg-3); stroke-width: 2; } .tr-chart .ln.b { stroke: var(--accent); } .tr-chart circle { fill: var(--surface-solid); stroke: var(--fg-3); stroke-width: 2; } .tr-chart circle.b { fill: var(--accent); stroke: var(--accent); }
@media (max-width: 600px) { .tr-chart text { font-size: 22px; } }
.tr-tab { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: var(--fs-s); } .tr-tab th, .tr-tab td { padding: 8px 0 8px 10px; text-align: right; font-weight: 500; } .tr-tab tbody tr { border-top: 1px solid var(--line); }
.tr-tab tbody th { padding-left: 0; text-align: left; color: var(--fg-2); font-weight: 400; } .tr-tab small { display: block; color: var(--fg-3); font-size: var(--fs-xs); } .tr-tab thead th { font-weight: 600; white-space: nowrap; }
@media (hover: hover) { :host #tr-body .tr-acts .chip:hover { color: var(--accent); border-color: var(--accent); } }
.fl-list { list-style: none; margin: 6px 0 0; padding: 0; display: grid; }
.fl-list[data-all="0"] > li:nth-child(n+4) { display: none; }
.qa { margin: 0 0 10px; } .qa-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.qa-btn { display: inline-flex; flex-direction: column; align-items: flex-start; gap: 1px; padding: 8px 14px; min-height: 44px; border-radius: 14px; color: var(--fg); }
.qa-btn small { font-size: var(--fs-xs); color: var(--fg-2); font-weight: 500; }
:host .qa-row .qa-btn.chip.soft[aria-pressed="true"] { background: var(--accent) !important; color: var(--on-accent); border-color: var(--accent); }
:host .qa-row .qa-btn.chip.soft[aria-pressed="true"] b { color: var(--on-accent); } :host .qa-row .qa-btn.chip.soft[aria-pressed="true"] small { color: var(--on-dark-90); }
@media (hover: hover) { :host .qa-btn:not([aria-pressed="true"]):hover, :host .qa-edit-link:hover, :host .qa-ed .link:hover, :host #qa-add:hover, :host .qa-save:not(:disabled):hover { color: var(--accent); border-color: var(--accent); } }
.qa-edit-link { font-size: var(--fs-xs); }
.qa-more15 { min-height: 44px; }
@media (hover: hover) { :host .qa-more15:hover { color: var(--accent); border-color: var(--accent); } }
.qa-ed { display: grid; gap: 8px; padding: 18px 0 8px; border-top: 1px solid var(--line); } .qa-ed:first-child { border-top: 0; }
.qa-ed-top { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; } .qa-ed-top input[type=text] { flex: 1 1 140px; min-width: 0; }
.qa-min { display: inline-flex; align-items: center; gap: 6px; color: var(--fg-2); font-size: var(--fs-xs); } .qa-min input { width: 72px; }
.qa-step { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; } .qa-step select { flex: 1 1 160px; min-width: 0; } .qa-step input { width: 80px; }
.qa-tell { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; color: var(--fg-2); font-size: var(--fs-xs); } .qa-tell select { flex: 1 1 130px; min-width: 0; } .qa-tell select:disabled { opacity: .5; }
.qa-foot { display: flex; justify-content: space-between; gap: 14px; } .qa-drop { margin-left: auto; }
.qa-ed .link { padding: 10px 0; font-size: var(--fs-s); } .qa-step .link { padding: 10px 6px; }
#qa-tell { margin-top: 10px; } #qa-tell + .data-acts { margin-bottom: 14px; }
.snap-list { list-style: none; margin: 8px 0 0; padding: 0; display: grid; }
.snap { border-top: 1px solid var(--line); } .snap:first-child { border-top: 0; }
.snap-row { width: 100%; display: grid; grid-template-columns: auto 1fr auto; gap: 2px 10px; align-items: baseline; text-align: left; padding: 10px 0; border: 0; background: none; color: var(--fg); font: inherit; cursor: pointer; }
.snap-row small { color: var(--fg-2); font-size: var(--fs-xs); } .snap-n { font-size: var(--fs-xs); color: var(--warm-ink); font-weight: 600; } .snap-n.same { color: var(--fg-2); font-weight: 400; }
@media (hover: hover) { :host .snap-row:hover, :host .snap-row:hover .snap-n { color: var(--accent); } }
.snap-ch { margin: 0 0 6px; padding-left: 18px; display: grid; gap: 3px; font-size: var(--fs-s); }
.snap-acts { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 2px 0 10px; }
@media (hover: hover) { :host .snap-acts .chip:hover, :host .snap-acts .link:hover { color: var(--accent); border-color: var(--accent); } }
.ch-list li { grid-template-columns: auto 1fr auto; }
.ch-back { grid-column: 1 / -1; justify-self: start; margin-top: 4px; min-height: 32px; padding: 4px 12px; font-size: var(--fs-xs); }
@media (hover: hover) { :host .ch-back:hover { color: var(--accent); border-color: var(--accent); } }
.ch-fx { grid-column: 1 / -1; font-size: var(--fs-xs); color: var(--fg-2); }
.ch-src { font-size: var(--fs-xs); color: var(--fg-2); white-space: nowrap; } .ch-src.other { color: var(--warm-ink); font-weight: 600; }
.fl-list li { display: grid; grid-template-columns: auto 1fr auto; gap: 4px 14px; align-items: baseline; padding: 9px 0; border-top: 1px solid var(--line); }
.fl-list li:first-child { border-top: 0; }
.fl-when { color: var(--fg-2); font-size: var(--fs-xs); white-space: nowrap; }
.fl-what { min-width: 0; overflow-wrap: anywhere; }
.fl-dur { font-size: var(--fs-xs); color: var(--fg-2); white-space: nowrap; }
.fl-list li.on .fl-dur { color: var(--danger); font-weight: 600; }
@media (max-width: 480px) { .fl-list li { grid-template-columns: 1fr auto; } .fl-what { grid-column: 1 / -1; grid-row: 2; } }
.ms-all { justify-self: start; margin: 8px 0 2px; font-size: var(--fs-xs); } :host .ms-all:hover { color: var(--accent); }
.e-grid { align-items: stretch !important; }
.e-pair:not(:has(> section:not([hidden]):not(.lay-off))) { display: none; }
:host([editing]) .e-pair { display: grid !important; }
.e-pair:has(> section[hidden], > .lay-off) { grid-template-columns: minmax(0,1fr); }
:host([editing]) .e-pair:has(> .lay-off):not(:has(> section[hidden])) { grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); }
.e-foot { display: grid; gap: 6px; margin-top: 4px; } :host .e-foot > p { margin: 0 4px; }
:host #e-now-card .e-mid { font-size: var(--fs-4xl); margin: 4px 0 6px; }
.ms-tile { display: grid; gap: 3px; align-content: start; padding: 4px 0; min-width: 0; }
.ms-tile svg { width: 22px; height: 22px; fill: none; stroke: var(--accent); stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; margin-bottom: 4px; }
.ms-tile b { font-size: var(--fs-s); line-height: 1.25; } .ms-tile span { font-size: var(--fs-xs); color: var(--fg-2); }
.ms-tile[data-kind="cold"] svg { stroke: var(--cold); } .ms-tile[data-kind="heat"] svg { stroke: var(--warm); }
.ms-next { display: grid; grid-template-columns: 1fr auto; gap: 6px 10px; font-size: var(--fs-s); color: var(--fg-2); margin-top: 4px; }
.ms-bar { grid-column: 1 / -1; display: block; height: 6px; border-radius: 3px; background: var(--line); overflow: hidden; }
.ms-bar i { display: block; height: 100%; border-radius: 3px; background: var(--accent); }
.e-dash { margin: 2px 4px 0; } .e-dash .link { padding: 0; font: inherit; font-weight: 600; } :host .e-dash .link:hover { color: var(--accent); }
:host(:not([kiosk])) .kiosk { display: none !important; }
:host([kiosk]) .head, :host([kiosk]) .view, :host([kiosk]) .demo, :host([kiosk]) .alerts { display: none !important; }
:host([kiosk]) .page { max-width: none; min-height: 100dvh; display: flex; flex-direction: column; justify-content: center; }
.kiosk { display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); gap: 16px; padding: 8px; transition: filter .6s; }
:host([dim]) .kiosk { filter: brightness(.4); }
.k-main { display: grid; align-content: center; gap: 6px; padding: 28px 32px; }
.k-time { font-size: clamp(4rem, 13vw, 9rem); font-weight: 650; line-height: 1; letter-spacing: -.03em; }
.k-date { color: var(--fg-2); font-size: var(--fs-l); } .k-line { font-size: clamp(1.25rem, 2.6vw, 1.75rem); font-weight: 600; margin-top: 14px; }
.k-sub { color: var(--fg-2); font-size: var(--fs-m); } .k-foot { display: flex; gap: 18px; margin-top: 18px; font-size: var(--fs-s); }
.k-side { display: grid; gap: 16px; grid-auto-rows: auto; } .k-box { display: grid; align-content: center; gap: 10px; }
.k-tank { position: relative; display: block; width: 74px; height: 156px; border-radius: 40px; background: var(--line); overflow: hidden; }
.k-tank i { position: absolute; inset: 0; background: linear-gradient(0deg, var(--tank-deep), var(--tank-mid) 55%, var(--tank-top)); transition: transform .8s cubic-bezier(.2, .8, .2, 1); } .k-tank[hidden], .k-big[hidden] { display: none; }
:host #k-water:not([hidden]):has(> .k-tank:not([hidden])) { display: grid !important; grid-template-columns: auto minmax(0, 1fr); grid-template-rows: 1fr auto auto 1fr; column-gap: 24px; row-gap: 6px; } #k-water > .label { align-self: end; } #k-water > .k-tank { grid-row: 1 / span 4; align-self: center; margin: 6px 4px; }
.k-big { font-size: var(--fs-4xl); font-weight: 650; line-height: 1.1; } #k-water > :not(.k-tank) { position: relative; z-index: 1; }
@media (max-height: 800px) and (orientation: landscape) { .k-tank { width: 60px; height: 126px; border-radius: 30px; } :host #k-water:not([hidden]):has(> .k-tank:not([hidden])) { row-gap: 2px; } #k-water .k-big { font-size: var(--fs-3xl); } }
@media (prefers-reduced-motion: reduce) { .k-tank i { transition: none; } }
.k-row { display: flex; gap: 10px; align-items: center; } .k-note { color: var(--fg-2); font-size: var(--fs-s); min-height: 1.2em; }
.k-btn { flex: 1; min-height: 56px; border-radius: 16px; border: 1px solid var(--line); background: transparent; color: var(--fg); font: inherit; font-size: var(--fs-l); font-weight: 600; cursor: pointer; }
.k-btn[aria-pressed="true"] { background: color-mix(in srgb, var(--accent) 18%, transparent); border-color: var(--accent); color: var(--accent); }
.k-btn:disabled { opacity: .4; cursor: default; }
.k-qa { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 10px; } .k-qa[hidden] { display: none; }
.k-qa .k-btn { flex: 1 1 120px; min-width: 0; padding: 6px 12px; overflow-wrap: anywhere; } .k-qa small { display: block; font-size: var(--fs-s); font-weight: 500; }
.k-qa .k-more { flex: 0 1 auto; font-size: var(--fs-m); }
.k-rooms[hidden] { display: none; }
.k-rooms { grid-column: 1 / -1; display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 16px; }
:host .k-rooms .k-room { display: grid !important; align-content: start; gap: 2px; text-align: left; cursor: pointer; font: inherit; color: var(--fg); padding: 14px 16px; }
.k-room > span { display: block; }  /* a later .card rule would set the tile's display */
.k-room .k-rn { color: var(--fg-2); font-size: var(--fs-s); font-weight: 600; } .k-room .k-rt { font-size: var(--fs-3xl); font-weight: 650; line-height: 1.1; }
.k-room .k-rs { color: var(--fg-2); font-size: var(--fs-s); } .k-room.heat .k-rs { color: var(--warm); }
@media (hover: hover) { .k-room:hover .k-rn, .k-room:hover .k-rt { color: var(--accent); } } .k-lv { flex: 1.2; text-align: center; font-size: var(--fs-4xl); font-weight: 650; }
@media (hover: hover) { .k-btn:not(:disabled):hover, :host .k-foot .link:hover { color: var(--accent); border-color: var(--accent); } }
.k-link-sub { display: block; color: var(--fg-2); font-size: var(--fs-xs); font-weight: 400; } .k-open { text-decoration: none; white-space: nowrap; }
@media (hover: hover) { :host .k-open:hover { color: var(--accent); border-color: var(--accent); } }
@media (max-width: 720px), (orientation: portrait) { .kiosk { grid-template-columns: 1fr; } .k-side { grid-auto-rows: auto; } .k-main { padding: 24px; } }
#k-dn, #k-up { font-size: var(--fs-3xl); font-weight: 500; line-height: 1; }
@media (max-height: 680px) and (orientation: landscape) {  /* a small wall tablet (1024 x 600): everything on one screen */
  .kiosk { gap: 10px; padding: 0; } .k-side { gap: 10px; } .k-main { padding: 12px 24px; } .k-time { font-size: clamp(3.5rem, 11vw, 7rem); } .k-line { margin-top: 6px; } .k-foot { margin-top: 8px; }
  .kiosk .k-box { padding: 10px 14px; gap: 4px; } .kiosk .k-btn { min-height: 44px; } .k-qa { gap: 8px; margin-top: 0; } .k-qa .k-btn { flex-basis: 90px; padding: 4px 8px; font-size: var(--fs-m); }
  .k-tank { width: 46px; height: 92px; border-radius: 23px; } .k-rooms { gap: 10px; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); } :host .k-rooms .k-room { padding: 8px 12px; } .k-room .k-rt { font-size: var(--fs-2xl); }
}
.data-acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.hs-class { display: grid; gap: 2px; margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--line); }
.hs-class[hidden] { display: none; } .hs-class span { color: var(--fg-2); font-size: var(--fs-s); } .hs-area { margin-top: 10px; } .hs-class b { font-size: var(--fs-l); }
.hs-class .hs-scale { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 4px; max-width: 520px; margin: 8px 0 6px; }
.hs-scale span { display: grid; gap: 5px; font-size: var(--fs-xs); color: var(--fg-2); text-align: center; } .hs-scale i { height: 8px; border-radius: 4px; background: var(--line); }
.hs-scale .on { color: var(--fg); font-weight: 600; } .hs-scale .on i { background: var(--accent); }
@media (max-width: 360px) { .hs-scale .on { font-weight: 500; } }
.hs-area[hidden] { display: none; } .hs-in { display: inline-flex; align-items: center; gap: 6px; color: var(--fg-2); }
.hs-in input { width: 84px; padding: 7px 10px; border-radius: 10px; border: 1px solid var(--line); background: transparent; color: var(--fg); font: inherit; text-align: right; }
.hs-in input:hover, .hs-in input:focus { border-color: var(--accent); }
.lim-in input { width: 64px; }
.rod-days { display: flex; align-items: flex-end; gap: 2px; height: 64px; margin-top: 8px; }
.rod-days i { flex: 1 1 0; min-width: 2px; max-width: 22px; border-radius: 3px; background: var(--accent); opacity: .85; }
.rod-days i.z { opacity: .18; } .rod-days i.b { background: var(--e-water); }
.rod-key { display: flex; align-items: center; gap: 6px; margin-top: 6px; font-size: var(--fs-xs); color: var(--fg-2); }
.rod-key[hidden] { display: none; } .rod-key i { width: 10px; height: 10px; border-radius: 3px; background: var(--accent); } .rod-key i.b { background: var(--e-water); margin-left: 8px; }
.ol-days { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; margin-top: 6px; }
.ol-day { display: grid; justify-items: center; gap: 3px; font-size: var(--fs-xs); color: var(--fg-2); }
.ol-day b { color: var(--fg); font-size: var(--fs-s); }
.ol-wd { font-weight: 600; } .ol-t { color: var(--fg); }
.ol-bar { display: flex; align-items: flex-end; height: 66px; } .ol-bar i { width: 14px; border-radius: 5px; background: var(--accent); opacity: .85; }
.ol-day.frost .ol-t { color: var(--cold-ink); font-weight: 700; }
.ol-thaw { display: inline-flex; align-items: center; gap: 2px; font-size: var(--fs-xs); color: var(--cold-ink); }
.ol-thaw svg { width: 11px; height: 11px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
.ol-cop { font-size: var(--fs-xs); }
.yr-pair { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr)); gap: 18px 32px; }
.yr-one { display: grid; gap: 6px; align-content: start; } .yr-one[hidden] { display: none; }
.yr-t { font: 700 var(--fs-3xl)/1.05 var(--font-display); letter-spacing: -.03em; }
.yr-stats { display: flex; flex-wrap: wrap; gap: 6px 16px; color: var(--fg-2); }
.yr-stats b { color: var(--fg); font-size: var(--fs-l); }
.yr-go { font-weight: 650; color: var(--fg-2); transition: color .15s; }
.yr-teaser:not(:disabled):hover .yr-go, .yr-teaser:not(:disabled):hover .yr-t { color: var(--accent); }
.yr-teaser:disabled .yr-go, .yr-teaser:disabled .yr-stats { display: none; }
.yr-track { display: grid; grid-auto-flow: column; grid-auto-columns: min(82%, 340px, max(190px, calc((86dvh - 330px) * .75))); gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; touch-action: pan-x pan-y;
  overscroll-behavior-x: contain; scrollbar-width: none; margin: 14px -20px 0; padding: 0 20px 4px; scroll-padding: 0 20px; outline: none; }
.yr-track::-webkit-scrollbar { display: none; }
.yr-slide { margin: 0; scroll-snap-align: center; }
.yr-slide svg { display: block; width: 100%; height: auto; border-radius: 22px; box-shadow: 0 10px 30px var(--shade-18); }
.yr-bar { display: grid; grid-template-columns: 36px minmax(0, 1fr) 36px; align-items: center; gap: 8px; margin: 12px 0 4px; }
.yr-dots { display: flex; gap: 2px; min-width: 0; }
.yr-dots button { flex: 0 1 auto; min-width: 0; width: 22px; height: 22px; border: 0; padding: 0; background: none; cursor: pointer; display: grid; place-items: center; }
.yr-dots button::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--fg-3); opacity: .45; transition: opacity .15s, transform .15s, background .15s; }
.yr-dots button[aria-current="true"]::before { opacity: 1; background: var(--fg); transform: scale(1.25); }
.yr-dots button:hover::before { background: var(--accent); opacity: 1; }
.yr-nav { width: 36px; height: 36px; border-radius: 50%; border: 1px solid var(--line); background: none; color: var(--fg); font-size: var(--fs-xl); line-height: 1; cursor: pointer; }
.yr-nav:hover:not(:disabled) { color: var(--accent); border-color: var(--accent); }
.yr-nav:disabled { opacity: .35; cursor: default; }
:host .yr-save, :host .yr-pdf { display: grid; place-items: center; justify-self: end; padding: 0; }
:host .yr-pdf { justify-self: start; }
:host .yr-pdf:hover { color: var(--accent); border-color: var(--accent); }
.yr-pdf svg, .yr-save svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.yr-navs { display: flex; align-items: center; justify-content: center; gap: 12px; min-width: 0; } .yr-navs .yr-nav { flex: none; }
@media (max-width: 400px) { .yr-navs { gap: 4px; } }
.nw-list { list-style: none; margin: 4px 0 0; padding: 0; display: grid; gap: 14px; }
.nw-list li { display: grid; grid-template-columns: 10px 1fr; gap: 2px 12px; }
.nw-list li::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); margin-top: 7px; grid-row: span 2; }
.nw-list b { font-weight: 600; } .nw-list span { color: var(--fg-2); font-size: var(--fs-s); line-height: 1.45; }
.fv { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 16px; }
.fv-pick { display: grid; gap: 4px; align-content: start; padding: 12px; border: 1px solid var(--line); border-radius: 16px; background: none; font: inherit; color: inherit; text-align: left; cursor: pointer; transition: border-color 160ms ease, color 160ms ease; }
.fv-pick svg { width: 100%; margin-bottom: 6px; } .fv-pick b { font-weight: 600; overflow-wrap: anywhere; } .fv-pick span { color: var(--fg-2); font-size: var(--fs-s); line-height: 1.4; }
.fv-pick .a { fill: var(--fg); opacity: .16; } .fv-pick .l { fill: var(--fg); opacity: .3; } .fv-pick .u { fill: var(--accent); opacity: .75; } .fv-pick .w { fill: var(--warm); opacity: .7; }
.fv-pick:active { transform: scale(.985); }
@media (hover: hover) { :host .fv-pick:hover { color: var(--accent); border-color: var(--accent); } }
.report { margin: 6px 0 12px; padding: 12px 14px; border-radius: 12px; background: var(--line); color: var(--fg); font: 500 var(--fs-xs)/1.5 ui-monospace, Menlo, Consolas, monospace; white-space: pre-wrap; overflow-wrap: anywhere; -webkit-user-select: text; user-select: text; }
.link-tips { margin: 6px 0 12px; padding-left: 18px; display: grid; gap: 6px; color: var(--fg-2); font-size: var(--fs-s); line-height: 1.45; }
.nw-acts { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; }
:host .nw-acts .chip:hover, :host .nw-link:hover { color: var(--accent); border-color: var(--accent); }
:host .data-acts .chip:hover { color: var(--accent); border-color: var(--accent); }
.nw-link { color: var(--fg-2); font-size: var(--fs-s); align-self: center; }
:host .yr-save:hover { color: var(--accent); border-color: var(--accent); }
.e-big { font: 700 var(--fs-4xl)/1 var(--font-display); letter-spacing: -.03em; }
.e-big small, .e-mid small { font-size: var(--fs-m); color: var(--fg-2); font-weight: 600; margin-left: 4px; letter-spacing: 0; }
.e-mid { font: 700 var(--fs-xl)/1.15 var(--font-display); letter-spacing: -.02em; }
.e-key { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: var(--fs-xs); color: var(--fg-2); }
.e-key i { display: inline-block; width: 9px; height: 9px; border-radius: 3px; margin-right: 6px; }
.e-key b { color: var(--fg); font-weight: 600; }
.e-run { display: flex; justify-content: space-between; gap: 12px; padding: 9px 0; border-top: 1px solid var(--line); }
.e-run:first-child { border-top: 0; padding-top: 0; }
.e-run b { font-weight: 600; white-space: nowrap; }
.e-note { font-size: var(--fs-xs); color: var(--fg-3); margin: 0 4px; }
.e-cost-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr)); gap: 10px 28px; }
.e-cost-grid > div > .sub { display: block; margin-bottom: 2px; }
.e-run small { display: block; font-size: var(--fs-xs); color: var(--fg-3); }
/* stacked columns: one per day (week, month) or month (year), drawn with boxes so the text stays sharp at any width */
.e-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; }
.e-nav { display: inline-flex; align-items: center; gap: 2px; }
.e-nav button { width: 34px; height: 32px; border: 0; border-radius: 9px; background: var(--line); font-size: var(--fs-l); cursor: pointer; color: var(--fg); }
.e-nav button:disabled { opacity: .3; cursor: default; }
.e-nav button svg { display: block; margin: auto; }
.e-chart { position: relative; height: 190px; margin: 8px 0 0 34px; }
.e-grid-l { position: absolute; left: 0; right: 0; border-top: 1px dashed var(--line); }
.e-grid-l span { position: absolute; right: calc(100% + 6px); top: -.6em; font-size: var(--fs-xs); color: var(--fg-3); white-space: nowrap; }
.e-cols { position: absolute; inset: 0; display: flex; align-items: flex-end; justify-content: space-between; gap: var(--gap, 4px); }
.e-col { flex: 1 1 0; min-width: 0; max-width: 44px; height: 100%; display: flex; flex-direction: column-reverse; border: 0; padding: 0; background: none; cursor: pointer; border-radius: 4px 4px 0 0; }
.e-col span { display: block; width: 100%; }
.e-col span:last-child { border-radius: 4px 4px 0 0; }
.e-col.sel { background: color-mix(in srgb, var(--fg) 7%, transparent); }
.e-col.future { opacity: .35; }
.e-col { position: relative; }
.e-pm { position: absolute; left: -3px; right: -3px; height: 0; border-top: 2px solid var(--fg); opacity: .5; pointer-events: none; }
:host .e-nav button[aria-pressed="true"] { color: var(--accent); box-shadow: inset 0 0 0 2px var(--accent); }
.e-table summary { cursor: pointer; font-size: var(--fs-s); color: var(--fg-2); width: max-content; }
.e-table .e-tw { overflow-x: auto; }
#e-mon { overflow-x: auto; }
/* a wide table (months) scrolls inside its card instead of widening the whole page on a phone */
#v-energy, #v-review { grid-template-columns: minmax(0, 1fr); } :is(#v-energy, #v-review) > * { min-width: 0; }
.e-tbl { width: 100%; border-collapse: collapse; font-size: var(--fs-xs); margin-top: 8px; }
.e-tbl th, .e-tbl td { padding: 7px 6px; text-align: right; border-top: 1px solid var(--line); white-space: nowrap; }
.e-tbl th { font-weight: 600; color: var(--fg-2); border-top: 0; }
.e-tbl th:first-child, .e-tbl td:first-child { text-align: left; padding-left: 0; }
.e-tbl td i { display: inline-block; width: 9px; height: 9px; border-radius: 3px; margin-right: 6px; }
.e-tbl small { display: block; color: var(--fg-3); font-size: var(--fs-xs); }
.e-tbl tr.sum td { font-weight: 650; }
.e-xl { display: flex; justify-content: space-between; gap: var(--gap, 4px); margin-left: 34px; font-size: var(--fs-xs); color: var(--fg-3); }
.e-xl span { flex: 1 1 0; min-width: 0; max-width: 44px; text-align: center; white-space: nowrap; overflow: visible; }
.e-detail { min-height: 1.4em; font-size: var(--fs-s); color: var(--fg-2); }
.e-detail b { color: var(--fg); }
.tabs svg { display: none; width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
/* on a phone the tabs are a bar at the bottom, where the thumb is (the top is under the status bar and out of reach) */
@media (max-width: 600px) {
  .page { padding-bottom: calc(112px + env(safe-area-inset-bottom, 0px)); }
  .tabs { position: fixed; z-index: 15; left: 50%; bottom: calc(14px + env(safe-area-inset-bottom, 0px)); transform: translateX(-50%); gap: 4px; padding: 5px;
    border-radius: 999px; background: var(--glass-strong); box-shadow: var(--sheet-shadow); }
  .tabs button { display: grid; justify-items: center; gap: 2px; min-width: 76px; padding: 7px 10px 6px; border-radius: 999px; font-size: var(--fs-xs); }
  .tabs button[aria-selected="true"] { color: var(--accent); }
  .tabs svg { display: block; }
  .toast { bottom: calc(92px + env(safe-area-inset-bottom, 0px)) !important; }
  /* the unit's picture shrinks with the screen: its small labels go, the four air temperatures stand large below it */
  svg.diagram .t-small, svg.diagram .dg-end, svg.diagram .f-cls, svg.diagram .dg-meas { display: none; }
  .unit-chips #ch-comp { display: none; }
  .unit-chips .hp-comp:not([hidden]) { display: block; }
  svg.diagram { width: 100%; margin: 2px 0 0; overflow: hidden; }
  :host .unit-temps { display: grid; }
}
.unit-temps { display: none; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-top: 10px; }
.row-label.lvl-l { margin-top: 18px; }
.lvl-set { display: grid; grid-template-columns: repeat(4, 1fr); text-align: center; font-size: var(--fs-xs); font-weight: 600; color: var(--fg-2); margin: -4px 0 0; }
.lvl-set-k { margin: 2px 0 8px; text-align: center; }
.lvl-bar { display: flex; height: 12px; border-radius: 6px; overflow: hidden; gap: 2px; margin: 6px 0 4px; }
.lvl-bar i, .lvl-k { background: var(--accent); }
.lvl-bar .l1, .lvl-k.l1 { opacity: .35; } .lvl-bar .l2, .lvl-k.l2 { opacity: .55; } .lvl-bar .l3, .lvl-k.l3 { opacity: .78; }
.lvl-k { display: inline-block; width: 9px; height: 9px; border-radius: 3px; margin-right: 5px; vertical-align: baseline; }
.links { display: flex; flex-wrap: wrap; gap: 4px 18px; }
svg.hpd.tl .tl-n { font-weight: 650; fill: var(--fg-2); letter-spacing: 0; text-transform: none; font-size: 17px; }
.tl-leg { display: flex; flex-wrap: wrap; align-items: center; gap: 2px 10px; width: 100%; }
.tl-h { flex-basis: 100%; font-size: var(--fs-xs); letter-spacing: 0; text-transform: none; color: var(--fg-2); margin-top: 6px; }
.unit-temps div[data-k] { cursor: pointer; }
.unit-temps b { transition: color 160ms ease; }
@media (hover: hover) { .unit-temps div[data-k]:hover b { color: var(--accent); } }
/* a wide screen: the picture cropped to the unit (larger), the four air values large in its corners, at the pipe ends */
.dg-wrap { position: relative; }
@media (min-width: 601px) {
  :host(:not([tiles]):not([desk])) svg.diagram .dg-end { display: none; }
  :host(:not([tiles]):not([desk])) .dg-wrap { container-type: inline-size; margin-top: 12px; }
  :host(:not([tiles]):not([desk])) .unit-temps { display: block; position: absolute; inset: 0; margin: 0; pointer-events: none; }
  :host(:not([tiles]):not([desk])) .unit-temps div { position: absolute; padding: 0; background: none !important; border: 0; box-shadow: none !important; pointer-events: auto; }
  :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(1) { left: 0; top: 0; }
  :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(2) { right: 0; top: 0; text-align: right; }
  :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(3) { left: 0; bottom: 0; }
  :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(4) { right: 0; bottom: 0; text-align: right; }
  :host(:not([tiles]):not([desk])) .unit-temps span { font: 600 clamp(12px, 1.45cqw, 14px) var(--font); letter-spacing: 0; text-transform: none; color: var(--fg-2); }
  :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(1) span::after, :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(4) span::after { content: " →"; }
  :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(2) span::before, :host(:not([tiles]):not([desk])) .unit-temps div:nth-child(3) span::before { content: "← "; }
  :host(:not([tiles]):not([desk])) .unit-temps b { font: 750 clamp(1.2rem, 3.7cqw, 2.4rem)/1.1 var(--font-display); letter-spacing: -.02em; color: var(--fg); margin: 0; }
  :host(:not([tiles]):not([desk])) .unit-temps small { font-size: clamp(12px, 1.35cqw, 13px); color: var(--fg-2); }
  @media (hover: hover) { :host(:not([tiles]):not([desk])) .unit-temps div[data-k]:hover b { color: var(--accent); } }
}
.unit-temps div { padding: 10px 12px; border-radius: 14px; background: var(--line); min-width: 0; }
.unit-temps span { display: block; font-size: var(--fs-xs); font-weight: 600; letter-spacing: 0; text-transform: none; color: var(--fg-2); }
.unit-temps b { display: block; font: 700 var(--fs-2xl)/1.15 var(--font-display); letter-spacing: -.02em; margin-top: 2px; }
.unit-temps small { display: block; font-size: var(--fs-xs); color: var(--fg-3); margin-top: 1px; }
.unit-temps small:empty { display: none; }
/* on a phone the same tile as the values below it (the tile wall keeps its own) */
:host(:not([tiles])) .unit-temps div { padding: 9px 14px; border-radius: 16px; background: var(--glass-strong); border: 1px solid var(--line); }
:host(:not([tiles])) .unit-temps span { font-size: var(--fs-xs); font-weight: 500; letter-spacing: 0; text-transform: none; color: var(--fg-3); }
:host(:not([tiles])) .unit-temps b { font: 600 var(--fs-m)/1.3 var(--font); letter-spacing: 0; color: var(--fg); }
.view { display: grid; gap: 20px; }
.view > * { min-width: 0; }  /* a long line (three open windows in the status row) must not widen the page */
.status { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.group { display: grid; gap: 6px; }
.group h2 { font: 600 var(--fs-xs)/1.2 var(--font); letter-spacing: 0; text-transform: none; color: var(--fg-2); margin: 0 4px; }
.group .card { padding: 0 16px; }
.group .card > :first-child { border-top: 0; }
.group .foot { font-size: var(--fs-xs); color: var(--fg-3); margin: 0 4px; }
.group .card { min-width: 0; }
/* settings: the list of sections and the chosen one */
#v-settings { container-type: inline-size; }
.sa { display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: 20px; align-items: start; }
/* the list keeps its column: a long summary is cut with "…" instead of widening its row over the section beside it */
.sa-list.card { padding: 8px; display: grid; grid-template-columns: minmax(0, 1fr); gap: 2px; position: sticky; top: calc(16px + env(safe-area-inset-top, 0px)); }
.sa-item { min-width: 0; display: flex; align-items: center; gap: 12px; width: 100%; border: 0; background: none; padding: 9px 10px; border-radius: 18px; text-align: left; cursor: pointer; }
.sa-item[aria-current="true"] { background: var(--glass-strong); box-shadow: 0 1px 3px var(--shade-08); }
.sa-item::after { content: "›"; color: var(--fg-3); font-size: var(--fs-l); }
@media (hover: hover) { :host .sa-item:hover .sa-t b, :host .sa-item:hover::after { color: var(--accent); } }
.sa-t { flex: 1; min-width: 0; }
/* the search above the list: its hits take the list's place while something is typed */
.sa-q { width: 100%; box-sizing: border-box; min-height: 44px; margin-bottom: 4px; padding: 10px 14px; border: 1px solid var(--line); border-radius: 16px; background: transparent; color: var(--fg); font: 1rem var(--font); }
.sa-q::placeholder { color: var(--fg-2); opacity: 1; }
.sa-list.finding .sa-item:not(.sa-hit) { display: none; }
.sa-hits { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2px; }
.sa-hits .hint { margin: 6px 10px 10px; }
.sa-hit .sa-t b, .sa-hit .sa-t small { overflow: visible; white-space: normal; overflow-wrap: anywhere; }
.found { --hit: color-mix(in srgb, var(--accent) 18%, var(--surface-solid)); border-radius: 6px; background: var(--hit); box-shadow: 0 0 0 6px var(--hit); }
.sa-t b { display: block; font-weight: 600; }
.sa-t small { display: block; color: var(--fg-2); font-size: var(--fs-xs); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sa-detail { min-width: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 6px; }
.group h2.sa-h { display: flex; align-items: center; gap: 12px; font: 700 var(--fs-2xl)/1.15 var(--font-display); letter-spacing: -.02em; text-transform: none; color: var(--fg); margin: 4px 4px 8px; }
.sa-back { display: none; justify-self: start; border: 0; background: none; color: var(--accent); font-weight: 600; font-size: var(--fs-m); padding: 2px 0 6px; cursor: pointer; }
.ico { flex: none; width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center; color: var(--on-accent); }
.ico svg { width: 19px; height: 19px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.auto { border-top: 1px solid var(--line); }
.auto-group { margin: 26px 0 4px; font-size: var(--fs-s); font-weight: 700; letter-spacing: 0; text-transform: none; color: var(--fg-2); }
.auto-group:first-child { margin-top: 10px; }
.auto-group + .auto { border-top: 0; }
.auto-head { display: flex; align-items: center; gap: 12px; padding: 12px 0; cursor: pointer; }
@media (hover: hover) { :host .auto-head:hover > .auto-l, :host .auto-head:hover > .disc { color: var(--accent); } }
.auto-l { flex: 1; min-width: 0; font-weight: 600; }
.auto-l small { display: block; font-weight: 400; color: var(--fg-2); font-size: var(--fs-xs); }
.tag { flex: none; padding: 3px 10px; border-radius: 999px; font-size: var(--fs-xs); font-weight: 600; background: var(--line); color: var(--fg-2); }
.tag.on { background: color-mix(in srgb, var(--accent) 18%, transparent); color: var(--accent); }
.disc { flex: none; color: var(--fg-3); font-size: var(--fs-l); transition: transform 250ms ease; }
.auto-head[aria-expanded="true"] .disc { transform: rotate(90deg); }
.auto-more { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 320ms cubic-bezier(.2,.9,.25,1); }
.auto-more.open { grid-template-rows: 1fr; }
.auto-more > div { min-height: 0; overflow: hidden; }
@container (min-width: 520px) { .auto-more > div { padding-left: 46px; } }
@container (max-width: 700px) {
  .sa { grid-template-columns: minmax(0, 1fr); }
  .sa:not(.open) .sa-detail, .sa.open .sa-list { display: none; }
  .sa-list.card { position: relative; top: auto; }  /* not static: the card's edge is placed against it */
  .sa-back { display: block; }
  .sa-item[aria-current="true"] { background: none; box-shadow: none; }
}
.version { margin: 28px 0 0; text-align: center; font-size: var(--fs-xs); color: var(--fg-3); }  /* a section never grows wider than its column (long texts wrap inside it) */
/* a weekday: its name, the phases below it (wrapping), the chevron on the right */
.day.sched { display: grid; grid-template-columns: minmax(0, 1fr) auto; column-gap: 12px; row-gap: 2px; align-items: center; }
.day.sched > span:first-child { grid-column: 1; grid-row: 1; }
.day.sched > span:last-child { grid-column: 1; grid-row: 2; margin: 0; text-align: left; white-space: normal; overflow: visible; font-size: var(--fs-xs); color: var(--fg-2); }
.day.sched::after { grid-column: 2; grid-row: 1 / span 2; }
.tin { font: 600 var(--fs-m) var(--font); color: var(--fg); background: var(--line); border: 0; border-radius: 10px; padding: 8px 10px; min-width: 0; }
.day { display: flex; justify-content: space-between; align-items: center; gap: 12px; width: 100%; border: 0; border-top: 1px solid var(--line);
  background: none; padding: 13px 0; text-align: left; cursor: pointer; }
.day > span:first-child { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.day span:last-child { margin-left: auto; color: var(--fg-2); font-size: var(--fs-s); text-align: right; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.day::after { content: "›"; color: var(--fg-3); font-size: var(--fs-l); margin-left: 4px; }
/* the list of all values: a long name wraps, a value is never cut off */
.day.val > span { white-space: normal; overflow: visible; } .day.val > span:first-child { flex: 0 1 auto; } .day.val > span:last-child { flex: 0 0 auto; max-width: 50%; }
.textbtn { width: 100%; text-align: left; border: 0; border-top: 1px solid var(--line); background: none; padding: 14px 0; color: var(--accent); font-weight: 600; cursor: pointer; }
.textbtn.warn { color: var(--danger); }
#report-copy { padding-bottom: 2px; } #report-copy + .hint { margin-top: 0; }
@media (hover: hover) { #report-copy:hover { text-decoration: underline; text-underline-offset: 3px; } }
.phase { padding: 12px 0; border-top: 1px solid var(--line); display: grid; gap: 10px; }
.phase-times { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; color: var(--fg-2); }
.menu { width: 40px; height: 40px; border: 0; border-radius: 12px; background: none; cursor: pointer; display: grid; place-items: center; margin-left: -8px; }
.menu svg { width: 24px; height: 24px; }
.chip { display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 999px; background: var(--surface); border: 1px solid var(--line);
  font-size: var(--fs-s); color: var(--fg-2); }
.chip b { color: var(--fg); font-weight: 600; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--fine); }
.top { display: grid; grid-template-columns: minmax(0,2fr) minmax(0,1fr); gap: 20px; }
/* unit and hot water side by side only where the hot water card gets enough width: by the page's width (the Home Assistant
   sidebar open or closed), below that one under the other, each across the page */
@container page (max-width: 1099px) { .top { grid-template-columns: minmax(0,1fr); } }
@container page (max-width: 1299px) { :host([tiles]) .top { grid-template-columns: minmax(0,1fr); } }
.card { position: relative; background: var(--surface); border: 1px solid var(--line); border-radius: 22px; box-shadow: var(--shadow);
  padding: 18px 18px 16px; text-align: left;
  width: 100%; display: block; }
button.card { cursor: pointer; touch-action: manipulation; transition: transform 120ms ease-out; }
button.card:active { transform: scale(.985); }
.card-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.label { font-size: var(--fs-s); font-weight: 650; letter-spacing: 0; color: var(--fg); text-transform: none; }
.hint { font-size: var(--fs-xs); color: var(--fg-3); }
.unit-tap { display: block; width: 100%; border: 0; background: none; padding: 0; text-align: left; cursor: pointer; border-radius: 14px;
  transition: transform 120ms ease-out; touch-action: manipulation; }
.unit-tap:active { transform: scale(.99); }
.pill-switch { display: inline-flex; align-items: center; gap: 10px; padding: 5px 6px 5px 12px; border-radius: 999px; border: 1px solid var(--line);
  background: var(--surface-solid); cursor: pointer; font-size: var(--fs-s); font-weight: 600; transition: transform 100ms ease-out; }
.pill-switch:active { transform: scale(.96); }
.pill-text { display: flex; flex-direction: column; align-items: flex-start; line-height: 1.15; }
.pill-text small { font-size: var(--fs-xs); font-weight: 500; color: var(--fg-2); font-variant-numeric: tabular-nums; }
.switch { position: relative; width: 52px; height: 32px; border-radius: 16px; border: 0; background: var(--line); cursor: pointer; flex: none; transition: background 200ms ease; }
.switch::after { content: ""; position: absolute; top: 3px; left: 3px; width: 26px; height: 26px; border-radius: 50%; background: var(--on-accent);
  box-shadow: 0 2px 6px var(--shade-20); transition: transform 280ms cubic-bezier(.22,1,.36,1); }
.switch[aria-checked="true"] { background: var(--accent); }
.switch[aria-busy="true"] { opacity: .55; cursor: progress; }
.row-label small.pend { color: var(--accent); font-weight: 600; }
.switch[aria-checked="true"]::after { transform: translateX(20px); }
.head-acts { display: inline-flex; flex-wrap: wrap; gap: 8px; }
.pill-btn { transition: transform 100ms ease-out, color 160ms ease; }
.pill-btn svg { color: var(--accent); flex: none; }
/* ventilation and boost: the same rounded tile as the values under the diagram */
/* larger than the values: they are the unit's main controls */
.head-acts .chip.soft { border-radius: 18px; min-height: 54px; padding: 10px 20px 10px 16px; gap: 10px; color: var(--fg); font-size: var(--fs-m); font-weight: 600;
  transition: transform 100ms ease-out, color 160ms ease, background 160ms ease; }
/* hover: text and a tint in the accent (over the tile's own surface in every look) */
@media (hover: hover) { :host .head-acts .chip.soft:hover { color: var(--accent); background: color-mix(in srgb, var(--accent) 16%, var(--glass-strong)) !important; } }
.head-acts .chip svg { width: 22px; height: 22px; }
.head-acts .chip:has(.switch) { padding-right: 10px; gap: 12px; }
.head-acts .chip .switch { width: 52px; height: 32px; }
.head-acts .chip .switch::after { width: 26px; height: 26px; }
.head-acts .chip .switch[aria-checked="true"]::after { transform: translateX(20px); }
/* what opens a window: symbol and text with an arrow, beside the title; only what switches something is a raised key, always with its switch */
.head-open { display: inline-flex; flex-wrap: wrap; justify-content: flex-end; gap: 4px; margin-left: auto; }
.opens { display: inline-flex; align-items: center; gap: 4px; min-height: 44px; padding: 0 6px 0 10px; border: 0; border-radius: 12px; background: none; color: var(--accent); font-size: var(--fs-m); font-weight: 600;
  cursor: pointer; touch-action: manipulation; transition: transform 100ms ease-out, background 160ms ease; }
.opens:active { transform: scale(.96); } .opens[hidden] { display: none; }
.opens svg.chev-s { width: 16px; height: 16px; flex: none; } .opens svg.oi { width: 20px; height: 20px; flex: none; margin-right: 3px; }
@media (hover: hover) { :host .opens:hover { background: color-mix(in srgb, var(--accent) 14%, transparent); } }
/* on a phone the switch has a line of its own */
@media (max-width: 600px) { .head-acts { width: 100%; } .card-head:has(> .head-open) { gap: 4px 8px; }
  .opens { font-size: var(--fs-s); padding: 0 2px 0 8px; gap: 2px; } .opens svg.oi { width: 17px; height: 17px; }
  .head-acts .chip.soft { width: 100%; min-height: 44px; padding: 4px 8px 4px 12px; border-radius: 14px; }
  .head-acts .chip .switch { margin-left: auto; width: 44px; height: 26px; } .head-acts .chip .switch::after { width: 20px; height: 20px; }
  .head-acts .chip .switch[aria-checked="true"]::after { transform: translateX(18px); } }
@media (hover: hover) { .pill-btn:hover { color: var(--accent); } }
.pill-switch .switch { width: 44px; height: 26px; pointer-events: none; }
.pill-switch .switch::after { width: 20px; height: 20px; }
.pill-switch .switch[aria-checked="true"]::after { transform: translateX(18px); }
svg.diagram { display: block; width: 100%; max-width: 980px; margin: 6px auto 0; height: auto; overflow: visible; --glowc: var(--water-hot); }
.offline { display: flex; align-items: center; gap: 10px; margin: 0 0 14px; padding: 10px 14px; border-radius: 14px; font-size: var(--fs-s); font-weight: 600;
  color: var(--danger); background: color-mix(in srgb, var(--danger) 12%, transparent); }
.offline[hidden] { display: none; }
/* the demo: a calm note above everything, with the way to the real unit */
.demo { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; margin: 0 0 14px; padding: 10px 14px; border-radius: 14px;
  font-size: var(--fs-s); font-weight: 600; color: var(--accent); background: color-mix(in srgb, var(--accent) 12%, transparent); }
.demo[hidden] { display: none; }
.pausebar svg { width: 18px; height: 18px; flex: none; fill: currentColor; } .pausebar .chip { flex: none; }
#ps-card .data-acts { margin: 12px 0 14px; } #ps-card + .card { margin-top: 14px; }
#e-units-card .e-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.cu-name { max-width: 0; width: 34%; overflow: hidden; text-overflow: ellipsis; } .cu-bar { display: block !important; width: 100% !important; height: 4px !important; margin: 5px 0 0 !important; border-radius: 2px; background: var(--e-comp); transform-origin: left; }
#cu-tbl .e-tbl { font-size: var(--fs-s); }
@media (max-width: 600px) {  /* a phone: the unit's name above its figures */
  #cu-tbl tr { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr) minmax(0, .7fr); } #cu-tbl .cost tr { grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr) minmax(0, .7fr) minmax(0, 1.2fr); } #cu-tbl th:first-child { display: none; }
  #cu-tbl td:first-child { grid-column: 1 / -1; grid-row: 1; width: auto; max-width: none; padding-bottom: 2px; font-weight: 600; } #cu-tbl td:not(:first-child) { grid-row: 2; border-top: 0; padding-top: 4px; }
  #cu-tbl th:nth-child(2), #cu-tbl td:nth-child(2) { text-align: left; padding-left: 0; } #cu-tbl th:last-child, #cu-tbl td:last-child { padding-right: 0; }
}
.demo span { flex: 1 1 16rem; }
.demo a { color: inherit; text-decoration: underline; text-underline-offset: 3px; white-space: nowrap; }
.offline svg { width: 18px; height: 18px; flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
.filters rect { fill: var(--surface-solid); stroke: var(--fg-3); stroke-width: 1.2; }
.filters path { stroke: var(--fg-3); stroke-width: 1.2; opacity: .7; fill: none; }
.f-cls { font: 600 11px var(--font); fill: var(--fg-2); }
.filters .due { fill: var(--warm); font-weight: 700; }
.filters.soon rect { fill: var(--warm); stroke: var(--surface-solid); } .filters.soon path { stroke: var(--on-accent); } .filters.soon .f-cls { fill: var(--warm); }
.filters.now rect { fill: var(--danger); stroke: var(--surface-solid); } .filters.now path { stroke: var(--on-accent); }
.filters.now .due, .filters.now .f-cls { fill: var(--danger); }
.bypass { fill: none; stroke: var(--fg-2); stroke-width: 2; stroke-dasharray: 5 5; stroke-linecap: round; }
svg.diagram.by #hx-box { opacity: .35; }
.dg-house { fill: color-mix(in srgb, var(--fg) 4%, var(--surface-solid)); stroke: color-mix(in srgb, var(--fg) 18%, transparent); stroke-width: 1.5; }
.dg-rib { stroke: color-mix(in srgb, var(--fg) 10%, transparent); stroke-width: 2; }
.dg-band { fill: none; stroke-width: 16; stroke-linejoin: round; opacity: .9; }
.dg-hx { fill: url(#g-hatch); stroke: var(--fg-3); stroke-width: 1.5; fill-opacity: .55; }
.dg-hatch-bg { fill: color-mix(in srgb, var(--fg) 5%, var(--surface-solid)); } .dg-hatch { stroke: color-mix(in srgb, var(--fg) 20%, transparent); stroke-width: 1.6; }
.dg-lbl { font-weight: 600; }
.dg-fan-ring { fill: color-mix(in srgb, var(--fg) 7%, var(--surface-solid)); stroke: var(--fg-3); stroke-width: 1.4; } .dg-fan-hub { fill: var(--surface-solid); stroke: var(--fg-3); }
.dg-coil rect { fill: color-mix(in srgb, var(--fg-3) 14%, var(--surface-solid)); stroke: var(--fg-3); stroke-width: 1.5; } .dg-coil path { fill: none; stroke: var(--fg-3); stroke-width: 1.6; }
.dg-coil.warm rect { fill: color-mix(in srgb, var(--water-hot) 18%, var(--surface-solid)); stroke: var(--water-hot); } .dg-coil.warm path { stroke: var(--water-hot); }
.dg-coil.cold rect { fill: color-mix(in srgb, var(--cold) 18%, var(--surface-solid)); stroke: var(--cold); } .dg-coil.cold path { stroke: var(--cold); }
.dg-pipe { fill: none; stroke: var(--fg-3); stroke-width: 1.5; stroke-dasharray: 3 3; opacity: .7; }
.dg-comp rect { fill: var(--surface-solid); stroke: var(--fg-3); stroke-width: 1.5; } .dg-comp circle { fill: var(--fg-3); }
.dg-comp.on rect { stroke: var(--water-hot); } .dg-comp.on circle { fill: var(--water-hot); }
.dg-flap rect { fill: var(--surface-solid); stroke: var(--fg-3); } .dg-flap line { stroke: var(--fg-2); stroke-width: 2; stroke-linecap: round; transition: transform .4s; }
svg.diagram.by .dg-flap line { transform: rotate(-60deg); }
.dg-meas rect { fill: var(--surface-solid); stroke: color-mix(in srgb, var(--fg) 16%, transparent); } .dg-meas text { font: 700 11px var(--font); fill: var(--fg); }
.dg-k { font: 600 11px var(--font); fill: var(--fg-2); letter-spacing: 0; text-transform: none; }
.dg-flow { font: 500 12px var(--font); fill: var(--fg-2); }
.dg-rpm { font-weight: 600; fill: var(--fg-2); }
.cdot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 2px; vertical-align: 1px; }
.dg-v { font: 750 24px var(--font-display); letter-spacing: -.02em; fill: var(--fg); }
svg.diagram [data-k] { cursor: pointer; }
#water [data-k] { cursor: pointer; }
/* hover: the value turns to the accent, like the tiles under the diagram */
#water .fact .huge, #water .sensor b, #w-charge { transition: color 160ms ease; }
/* the tank opens the middle, the bottom sensor its own value: only the one a tap opens lights up */
@media (hover: hover) { #water .fact[data-k]:hover .huge, #water .tankA:hover:not(:has(.sensor[data-k]:hover)) #w-mid, #water .sensor[data-k]:hover b,
  #w-charge-wrap:hover b { color: var(--accent); } }
@media (hover: hover) { svg.diagram .dg-end [data-k]:hover .dg-v { fill: var(--accent); } }
/* a ring around the part of the diagram under the mouse that opens its details (fans, coils, compressor, filters, …) */
svg.diagram .dg-hover { fill: none; stroke: var(--accent); stroke-width: 1.5; opacity: 0; pointer-events: none; transition: opacity .15s; }
svg.diagram .dg-hover.on { opacity: 1; }
@media (prefers-reduced-motion: reduce) { svg.diagram .dg-hover { transition: none; } }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
#ar-sup, #ar-ext { fill: var(--water-hot); } #ar-exh, #ar-fre { fill: var(--cold); }
.flow { fill: none; stroke: var(--on-accent); stroke-width: 3.2; stroke-linecap: round; stroke-dasharray: 2 14; opacity: .85; }
/* the values under the diagram: tiles of one size, at most four in a row, label above the value */
.unit-chips { display: grid; grid-template-columns: repeat(auto-fill, minmax(max(136px, calc(25% - 6px)), 1fr)); gap: 8px; margin-top: 14px; }
.unit-chips .chip { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; min-width: 0; padding: 9px 14px; border-radius: 16px; }
.unit-chips .cl { display: flex; align-items: center; gap: 6px; font-size: var(--fs-xs); color: var(--fg-3); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
.unit-chips .chip b { font-size: var(--fs-m); max-width: 100%; overflow-wrap: anywhere; }  /* a long value (the compressor's) wraps on a phone */
/* the drawn diagram shows the recovery at the heat exchanger already */
:host(:not([tiles])) .unit-chips #rec-wrap { display: none; }
.chip.soft { font-weight: 500; color: var(--fg-2); background: var(--glass-strong) !important; }
.chip.soft b { color: var(--fg); font-weight: 600; }
/* the chips under the diagram open their value's history, the heat pump's chip its sheet */
.unit-chips .chip[data-k], .unit-chips #ch-hp, #air-wrap [data-k] { cursor: pointer; }
#air-wrap [data-k] { transition: color .16s ease; }
@media (hover: hover) { #air-wrap [data-k]:hover { color: var(--accent); } }
.c-chip { cursor: pointer; font-family: inherit; }
.c-chip b { font-size: var(--fs-m); transition: color .16s ease; } .c-chip { gap: 8px; padding: 7px 14px 7px 8px; }
.c-ico { flex: none; display: grid; place-items: center; width: 24px; height: 24px; border-radius: 50%; background: var(--ok-fill); color: var(--on-accent); } .c-ico svg { stroke-width: 3; }
.c-chip.warn .c-ico { background: var(--warm); } .c-chip.bad .c-ico { background: var(--danger); }
.c-chip.warn { background: color-mix(in srgb, var(--warm) 16%, var(--glass)) !important; } .c-chip.bad { background: color-mix(in srgb, var(--danger) 20%, var(--glass)) !important; }
.c-chip #c-op { color: var(--fg-2); font-weight: 500; }
@media (hover: hover) { .c-chip:hover b { color: var(--accent); } .hc-row:hover b, .hc-row:hover .hc-n { color: var(--accent); } }
.hc-list { display: grid; grid-template-columns: minmax(0, 1fr); gap: 6px; margin-top: 10px; }
.hc-row { display: grid; grid-template-columns: auto minmax(min-content, 1fr) minmax(0, auto); align-items: center; gap: 12px; width: 100%; text-align: left; padding: 11px 14px;
  border-radius: 14px; background: var(--glass-strong); border: 1px solid var(--line); color: var(--fg); font: inherit; cursor: pointer; }
.hc-row .led { width: 10px; height: 10px; border-radius: 50%; background: var(--fine); }
.hc-row.warn .led { background: var(--warm); } .hc-row.bad .led { background: var(--danger); } .hc-row.off .led { background: var(--fg-3); opacity: .5; }
.hc-row.off { opacity: .7; }
.hc-n { display: grid; gap: 2px; font-weight: 600; transition: color .16s ease; } .hc-n small { font-weight: 500; color: var(--fg-2); font-size: var(--fs-xs); }
.hc-row b { font-weight: 600; text-align: right; transition: color .16s ease; }
.hp-ice { display: block; width: 100%; margin-top: 5px; } .hp-ice[hidden] { display: none; }
.hp-comp { display: none; font-size: var(--fs-xs); font-weight: 500; color: var(--fg-2); }
.hp-ice-row { display: flex; justify-content: space-between; gap: 8px; font-size: var(--fs-xs); font-weight: 500; color: var(--fg-2); }
.hp-ice-bar { display: block; height: 4px; margin-top: 3px; border-radius: 2px; background: color-mix(in srgb, var(--fg-3) 25%, transparent); overflow: hidden; }
.hp-ice-bar i { display: block; height: 100%; background: var(--cold); transform: scaleX(0); transform-origin: left; transition: transform .6s ease; }
.hp-ice.high .hp-ice-bar i { background: var(--warm); }
.hp-ice.thaw .hp-ice-bar i { animation: ice-thaw 1.6s ease-in-out infinite alternate; }
@keyframes ice-thaw { from { opacity: .35; } to { opacity: 1; } }
.dg-coil rect.dg-ice { fill: color-mix(in srgb, var(--cold) 55%, transparent); stroke: none; transform-box: fill-box; transform-origin: bottom; transition: transform .6s ease; }
.dg-coil rect.dg-ice.thaw { animation: ice-thaw 1.6s ease-in-out infinite alternate; }
svg.diagram .dg-ice-t { fill: var(--cold); font-weight: 600; cursor: pointer; }
@media (hover: hover) { svg.diagram .dg-ice-t:hover { fill: var(--accent); } }
@media (prefers-reduced-motion: reduce) { .hp-ice.thaw .hp-ice-bar i, .dg-coil rect.dg-ice.thaw { animation: none; } .hp-ice-bar i, .dg-coil rect.dg-ice, .hps-ice-bar i { transition: none; } }
.unit-chips #ch-hp { position: relative; padding-right: 32px; }
#ch-hp .chev { position: absolute; right: 10px; top: 50%; width: 18px; height: 18px; margin-top: -9px; color: var(--fg-3); transition: color .2s ease; }
@media (hover: hover) { .unit-chips #ch-hp:hover .chev { color: var(--accent); } }
@media (hover: hover) { .unit-chips .chip[data-k]:hover b, .unit-chips #ch-hp:hover b { color: var(--accent); } }
.t-small { font: 500 12px var(--font); fill: var(--fg-3); }
.box { fill: var(--surface-solid); stroke: var(--line); stroke-width: 1.5; }
.hx { fill: none; stroke: var(--fg-3); stroke-width: 1.2; opacity: .55; }
.zone { font: 600 11px var(--font); letter-spacing: 0; text-transform: none; fill: var(--fg-3); }
#water { container-type: inline-size; }
.a-body { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 24px; align-items: center; margin-top: 12px; }
/* next to the taller ventilation card the hot water fills its height: the tank and its numbers in the middle, the target
   at the bottom (no empty strip below it) */
@container page (min-width: 1100px) { #water:not([hidden]) { display: flex; flex-direction: column; } #water .a-body { flex: 1; } #water .water-set { margin-top: auto; } }
/* and the other way round: next to a taller hot-water card the unit's picture sits in the middle of its card */
@container page (min-width: 1100px) { :host(:not([tiles])) .top > .card:first-child, :host(:not([tiles])) .unit-tap { display: flex; flex-direction: column; } :host(:not([tiles])) .unit-tap { flex: 1; } :host(:not([tiles])) .unit-tap .dg-wrap { margin-block: auto; } }
.tankA { position: relative; width: 132px; height: 290px; }
.tankA svg { width: 100%; height: 100%; overflow: visible; }
.sensor { position: absolute; left: 100%; display: flex; align-items: center; gap: 8px; white-space: nowrap; transform: translateY(-50%);
  font-size: var(--fs-xs); color: var(--fg-2); }
.sensor::before { content: ""; width: 16px; height: 1px; background: var(--fg-3); }
.sensor b { color: var(--fg); font-weight: 600; }
.a-facts { display: grid; gap: 16px; padding-left: 150px; min-width: 0; }
.fact { min-width: 0; }
.fact .huge { display: block; font: 700 var(--fs-4xl)/1.05 var(--font-display); letter-spacing: -.03em; }
.fact > span:not(.huge) { color: var(--fg-2); font-size: var(--fs-s); }
.fact b { color: var(--fg); font-weight: 600; }
/* narrower card: the two sensor values sit on the tank itself */
@container (max-width: 500px) {
  .a-facts { padding-left: 0; }
  .tankA { width: 112px; height: 250px; }
  .sensor { left: 50%; transform: translate(-50%, -50%); flex-direction: column; gap: 0; color: var(--on-dark-88); text-shadow: 0 1px 2px var(--shade-30); font-size: var(--fs-xs); }
  .sensor::before { display: none; }
  .sensor b { color: var(--on-accent); }
  .fact .huge { font-size: var(--fs-3xl); }
}
@container (max-width: 260px) { .a-body { grid-template-columns: 1fr; justify-items: center; } .a-facts { justify-items: center; text-align: center; } }
/* next to the unit (wide screens) the hot water card stays compact, so both end on one line without empty space around the diagram:
   a smaller tank, the middle temperature only in the tank (its charge stays as a line), closer tiles */
@container page (min-width: 1100px) {  /* side by side (not the tile wall: its unit card is taller anyway) */
  :host(:not([tiles])) #water .tankA { width: 104px; height: 228px; }
  :host(:not([tiles])) #water .a-facts { gap: 10px; }
  :host(:not([tiles])) #water .fact .huge { font-size: var(--fs-3xl); }
  :host(:not([tiles])) #water #w-temp, :host(:not([tiles])) #water .w-mid-l, :host(:not([tiles])) #water .w-dot { display: none; }
  :host(:not([tiles])) #water .w-chips { gap: 6px; margin-top: 10px; }
  :host(:not([tiles])) #water .w-chips .chip { padding: 7px 12px; }
  :host(:not([tiles])) #water .w-hp-today { display: none; }  /* today's running time: in the T300 sheet */
}
/* the tile wall: its unit card is tall (the four air tiles), so the tank grows instead */
@media (min-width: 1600px) { :host([tiles]) #water .tankA { width: 128px; height: 350px; } }
.card-head .working { margin-top: 0; }
.working.tap { cursor: pointer; }
.working.heater { background: color-mix(in srgb, var(--danger) 22%, transparent); }
.working { display: inline-flex; align-items: center; gap: 6px; margin-top: 12px; padding: 5px 10px; border-radius: 999px;
  background: color-mix(in srgb, var(--water-hot) 14%, transparent); font-size: var(--fs-xs); font-weight: 600; }
.water-set { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-top: 14px; padding-top: 12px; border-top: 1px solid var(--line); font-size: var(--fs-s); color: var(--fg-2); }
.w-set-l { display: flex; align-items: center; gap: 10px; }
#water .water-set { flex-wrap: wrap; row-gap: 8px; } #water .water-set .stepper { margin-left: auto; }  /* "40 Min." needs more room than "47°" */
.w-set-l .saved { position: static; }
.card.tap { cursor: pointer; transition: transform 120ms ease-out; -webkit-user-select: none; user-select: none; }
.card.tap:active:not(:has(button:active)) { transform: scale(.985); }
.stepper button:disabled { opacity: .35; cursor: default; }
.row:has(> .stepper) .row-label { flex-basis: 80px; }
.row.stepped { display: grid; grid-template-columns: minmax(0, 1fr) auto; row-gap: 2px; }  /* label and − value + on one line, the explanation below across the row */
.row-sub { grid-column: 1 / -1; font-size: var(--fs-xs); color: var(--fg-3); }  /* − value + stays on the label's line, also on a phone */
.row-label small.now-val { color: var(--fg); font-weight: 600; }
/* a switched-on function in the status row: icon, short name, what it does; tinted with a pulsing dot while it works */
.fchip { display: inline-flex; align-items: center; gap: 7px; max-width: 100%; min-width: 0; padding: 4px 12px 4px 4px; border-radius: 999px; font-size: var(--fs-s);
  cursor: pointer; transition: transform 120ms ease-out; touch-action: manipulation; }
.fchip:active { transform: scale(.96); }
.fchip .fi { flex: none; width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center; background: color-mix(in srgb, var(--tint) 16%, transparent); }
.fchip .fi svg { width: 15px; height: 15px; }
.fchip b { font-weight: 600; white-space: nowrap; }
.fchip .ft { color: var(--fg-2); min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.fchip.run { background: color-mix(in srgb, var(--tint) 20%, var(--glass)) !important; }
.fchip.run .ft { color: var(--fg); }
.live { flex: none; width: 7px; height: 7px; border-radius: 50%; background: var(--tint); animation: live 1.8s ease-out infinite; }
@keyframes live { 0% { box-shadow: 0 0 0 0 color-mix(in srgb, var(--tint) 55%, transparent); } 100% { box-shadow: 0 0 0 7px transparent; } }
#floors { display: grid; gap: 20px; }
.floor-acts { display: inline-flex; flex-wrap: wrap; justify-content: flex-end; align-items: center; gap: 8px; margin-top: 6px; }
.allel { display: inline-flex; align-items: center; gap: 6px; }
.floor-acts .chip.soft { min-height: 44px; }
.allel .pill-switch svg.elem path { stroke: currentColor; } .floor-acts .chip.soft:not(:hover) { color: var(--fg); }
.allel .pill-switch svg.elem { width: 18px; height: 18px; color: var(--accent); fill: none; stroke: currentColor; stroke-width: 1.8; }
.allel .pill-text { display: grid; line-height: 1.15; text-align: left; } .allel .pill-text small { font-size: var(--fs-xs); font-weight: 500; color: var(--fg-2); }
.floor-head { flex-wrap: wrap; }
.floor { display: grid; gap: 10px; }
.floor h2 { font: 700 var(--fs-l)/1.2 var(--font-display); letter-spacing: -.01em; margin: 6px 2px 0; }
.rooms { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 168px), 1fr)); gap: 12px; }
@media (max-width: 420px) { .rooms { grid-template-columns: repeat(2, minmax(0,1fr)); } }
.room { padding: 14px 14px 12px; overflow: hidden; }
.room-step { display: flex; align-items: center; justify-content: space-between; gap: 6px; margin-top: 10px; }
.rs-btn { flex: none; width: 38px; height: 38px; border-radius: 50%; border: 0; background: var(--line); font-size: var(--fs-xl); cursor: pointer; transition: transform 100ms ease-out; }
.rs-btn:active { transform: scale(.92); }
.rs-btn:disabled { opacity: .35; cursor: default; }
.rs-v { display: grid; justify-items: center; line-height: 1.15; min-width: 0; }
.rs-v small { font-size: var(--fs-xs); color: var(--fg-2); white-space: nowrap; }
.rs-v b { font-weight: 600; transition: color 200ms ease; }
.rs-v.ok b { color: var(--fine); }
.room .state { position: absolute; inset: 0; border-radius: inherit; pointer-events: none; background: color-mix(in srgb, var(--ring, transparent) 11%, transparent); }
.room-name { font-size: var(--fs-s); font-weight: 600; display: flex; align-items: center; justify-content: space-between; gap: 6px; min-width: 0; }
.room-name span:first-child { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.room-temp { font: 700 var(--fs-4xl)/1.05 var(--font-display); letter-spacing: -.03em; margin-top: 8px; }
.roll { display: inline-block; clip-path: inset(0 -.08em); } .roll > span { display: inline-block; position: relative; }
.roll > span::before { content: attr(data-o); position: absolute; left: 0; top: -100%; } .roll.down > span::before { top: 100%; }
.room-temp small { font-size: 1em; color: var(--fg-2); font-weight: 600; }  /* as large as the figure: smaller it sat at its foot like an o */
/* hover like everywhere else: the room's temperature (a tap opens the room) and the − / + keys turn to the accent */
.room-temp, .rs-btn, .stepper button { transition: transform 100ms ease-out, color 160ms ease, background 160ms ease, box-shadow 120ms ease; }
@media (hover: hover) {
  :host(:not([editing])) .room.tap:hover:not(:has(.rs-btn:hover)) .room-temp, :host(:not([editing])) .room.tap:hover:not(:has(.rs-btn:hover)) .room-temp small { color: var(--accent); }
  :host .rs-btn:not(:disabled):hover, :host .stepper button:not(:disabled):hover { color: var(--accent); background: color-mix(in srgb, var(--accent) 16%, var(--glass-strong)); }
}
.saved { position: absolute; right: 0; top: 0; color: var(--fine); font-weight: 600; opacity: 0; transition: opacity 200ms ease; }
.saved.show { opacity: 1; }
.elem { width: 20px; height: 20px; flex: none; }
.elem.off { opacity: .28; }
.room-name .icons { display: inline-flex; align-items: center; gap: 4px; flex: none; }
.room-name .lock svg { fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; width: 16px; height: 16px; opacity: .28; }
.room-name .lock.on svg { opacity: 1; color: var(--fg); }
.room-name .win svg { fill: none; stroke: var(--cold); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; width: 16px; height: 16px; }
.scrim { position: fixed; inset: 0; background: var(--scrim); opacity: 0; pointer-events: none; z-index: 20; }
@media (prefers-reduced-motion: reduce) { .sheet, .scrim { transition: opacity 200ms ease; } }
.sheet { position: fixed; left: 50%; bottom: -48px; z-index: 21; width: min(560px, 100%); max-height: 86%; overflow: auto; transform: translate(-50%, 110%);
  background: var(--glass-strong); border-radius: 26px 26px 0 0; box-shadow: var(--sheet-shadow); touch-action: none; overscroll-behavior: contain;
  padding: 8px max(20px, env(safe-area-inset-right, 0px)) calc(72px + env(safe-area-inset-bottom, 0px)) max(20px, env(safe-area-inset-left, 0px)); }
/* a sheet longer than the screen scrolls; then only the handle and the title drag it closed */
.sheet.scrolls { touch-action: pan-y; }
.sheet.scrolls .grabber, .sheet.scrolls h3, .sheet.scrolls .sub { touch-action: none; }
.grabber { width: 40px; height: 5px; border-radius: 3px; background: var(--fg-3); opacity: .5; margin: 4px auto 14px; }
.sheet h3 { font: 700 var(--fs-xl)/1.15 var(--font-display); letter-spacing: -.02em; margin: 0 0 4px; }
/* the heat pump sheet: gauges (the unit's range as the scale, the usual range green, the needle on the value now) and today's cycles */
.hpg { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 520px) { .hpg { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.hpg button { border: 0; background: color-mix(in srgb, var(--fg) 5%, transparent); border-radius: 16px; padding: 8px 8px 10px; text-align: center; cursor: pointer; color: inherit; min-width: 0; }
.hpg svg { width: 100%; height: auto; display: block; }
.hpg .tr { fill: none; stroke: var(--line); stroke-width: 8; stroke-linecap: round; }
.hpg .ok { fill: none; stroke: color-mix(in srgb, var(--fine) 38%, transparent); stroke-width: 8; }
.hpg .tk { stroke: var(--fg-3); stroke-width: 1.2; }
.hpg .nd { stroke: var(--fg); stroke-width: 3; stroke-linecap: round; transition: transform 500ms ease; transform-origin: 80px 80px; }
.hpg .hub { fill: var(--fg); }
.hpg .out .nd, .hpg .out .hub { stroke: var(--danger); fill: var(--danger); }
.hpg .idle .nd, .hpg .idle .hub { stroke: var(--fg-3); fill: var(--fg-3); }
.hpg .ends { font-size: 18px; fill: var(--fg-3); } @media (max-width: 520px) { .hpg .ends { font-size: 13px; } }
.hpg .v { display: block; font: 700 var(--fs-xl)/1.1 var(--font-display); font-variant-numeric: tabular-nums; margin-top: 2px; }
.hpg .v small { font-size: var(--fs-xs); font-weight: 500; color: var(--fg-2); }
.hpg .n { display: block; font-size: var(--fs-xs); font-weight: 600; margin-top: 4px; }
.hpg .s { display: block; font-size: var(--fs-xs); color: var(--fg-2); overflow-wrap: break-word; }
.hpd { width: 100%; height: auto; display: block; margin-top: 4px; overflow: visible; }
.hpd .bar { fill: var(--water-hot); opacity: .8; }
.hpd .thaw { fill: var(--cold); }
.hps-sum .thaw-k::before { content: ""; display: inline-block; width: 8px; height: 8px; border-radius: 2px; background: var(--cold); margin-right: 6px; vertical-align: 1px; }
.hpd .rpm { fill: none; stroke: var(--water-hot); stroke-width: 1.6; }
.hpd .ax { stroke: var(--line); } .hpd text { font-size: 17px; fill: var(--fg-3); } .hpd .nowl { stroke: var(--fg); stroke-dasharray: 3 3; }
.hps-sum { display: flex; flex-wrap: wrap; gap: 6px 20px; color: var(--fg-2); font-size: var(--fs-s); margin-top: 6px; }
.hps-sum b { color: var(--fg); font-variant-numeric: tabular-nums; }
.hps-note { flex-basis: 100%; color: var(--fg-3); font-size: var(--fs-xs); margin: 4px 0 0; }
.hps-sum .cmp { color: var(--fg-3); }
.hpd.cop .ds { fill: none; stroke: var(--fg-3); stroke-width: 1.4; stroke-dasharray: 5 4; }
.hpd.cop .ds-l { font-size: 17px; fill: var(--fg-3); }
.hpd.cop .pt { fill: var(--accent); stroke: var(--surface-solid); stroke-width: 1.5; }
.hpd.cop .n { fill: var(--fg-2); font-variant-numeric: tabular-nums; }
.hpd.cop .pt.now { fill: none; stroke: var(--accent); stroke-width: 2.2; }
/* the history sheet: one value over a day, drawn like the heat pump's cycles */
.hs-nav { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 14px 0 2px; }
.hs-nav b { font-size: var(--fs-xs); font-weight: 600; letter-spacing: 0; text-transform: none; color: var(--fg-2); }
.hs-nav > span { display: inline-flex; gap: 2px; }
.hs-nav p { margin: 0; min-width: 0; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; } #hs-lit { color: var(--accent); font-size: var(--fs-s); } #hs-lit:not(:empty) { margin-left: 10px; }
.hs-nav button { width: 34px; height: 32px; border: 0; border-radius: 9px; background: var(--line); font-size: var(--fs-l); cursor: pointer; color: var(--fg); }
.hs-nav button:disabled { opacity: .3; cursor: default; }
@media (hover: hover) { :host .hs-nav button:not(:disabled):hover { color: var(--accent); background: color-mix(in srgb, var(--accent) 16%, var(--glass-strong)); } }
.hpd .tgt { fill: none; stroke: var(--fg-2); stroke-width: 1.3; stroke-dasharray: 5 4; }
.hpd .heat { fill: var(--warm); opacity: .85; }
.hpd .rl { fill: none; stroke-width: 1.8; stroke-linejoin: round; }
.hps-sum .rleg { border: 0; background: none; padding: 2px 0; font: inherit; color: inherit; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }
.hps-sum .rleg i { width: 12px; height: 3px; border-radius: 2px; flex: none; }
@media (hover: hover) { .hps-sum .rleg:hover, .hps-sum .rleg:hover b { color: var(--accent); } }
.floor-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
/* hover like "Ventilation" and "Heat pump": text and a tint in the accent */
/* the hot water card: its own controls in the head, the T300's values as tiles under the target, its fan in the tank */
.w-chips { margin-top: 14px; }
.w-chips #w-ch-hp { position: relative; padding-right: 32px; cursor: pointer; }
.w-hp-today { font-size: var(--fs-xs); color: var(--fg-2); }
/* narrow phones: two tiles side by side leave little room between − and +, so the edges give way, not the value */
@media (max-width: 389px) {
  :host(:not([tiles]):not([rm-small])) .rooms { gap: 8px; } :host(:not([tiles]):not([rm-small])) .room { padding-inline: 10px; }
  :host(:not([tiles]):not([rm-small])) .room-step { gap: 0; } :host(:not([tiles]):not([rm-small])) .rs-v small { letter-spacing: -.02em; }
}
@media (max-width: 374px) {
  .floor-acts { width: 100%; justify-content: flex-start; }
  .tabs { max-width: calc(100% - 16px); } .tabs button { min-width: 0; padding-inline: 8px; }
}
@media (max-width: 330px) { :host(:not([tiles]):not([rm-small])) .rs-btn { width: 36px; height: 36px; } :host(:not([tiles]):not([rm-small])) .rs-v .tv { letter-spacing: -.04em; } }
.room .tv { white-space: nowrap; }  /* "21,5 °C" in one line between − and + */
@container (min-width: 430px) { #water .w-chips { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
/* a phone: the T300 in one line (opens its sheet) instead of four tiles */
.w-t3-line { display: none; }
@media (max-width: 600px) {
  #water #w-chips { display: none !important; }
  #water .w-t3-line:not([hidden]) { display: flex; align-items: center; gap: 8px; width: 100%; margin-top: 12px; padding: 12px 36px 12px 14px; position: relative;
    border: 1px solid var(--line); border-radius: 16px; background: var(--glass-strong); font: inherit; font-size: var(--fs-s); color: var(--fg-2); text-align: left; cursor: pointer; }
  .w-t3-line b { color: var(--fg); font-weight: 600; white-space: nowrap; }
  .w-t3-line .num { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .w-t3-line .chev { position: absolute; right: 10px; top: 50%; width: 18px; height: 18px; margin-top: -9px; color: var(--fg-3); }
}
@media (hover: hover) { .w-t3-line:hover b, .w-t3-line:hover .chev { color: var(--accent); } }
/* buttons that open a sheet: a small arrow (a switch keeps its switch) */
/* the diagnostic values: in the heat pump's sheet (and as favourites), not as tiles; the compressor's speed and load stand in the picture */
#ch-hot, #ch-suc, #ch-pw { display: none !important; }
@media (min-width: 601px) { :host(:not([tiles])) #ch-comp { display: none !important; } }
.w-hp-today:empty { display: none; }
#w-ch-hp .chev { position: absolute; right: 10px; top: 50%; width: 18px; height: 18px; margin-top: -9px; color: var(--fg-3); transition: color .2s ease; }
.w-fan .wf-ring { fill: var(--shade-18); stroke: var(--on-accent); stroke-opacity: .7; stroke-width: 1.5; }
.w-fan .wf-blades path { fill: var(--on-accent); opacity: .85; }
.w-fan .wf-hub { fill: var(--on-accent); }
.w-fan.on .wf-blades { animation: t3spin 1.1s linear infinite; }
@media (prefers-reduced-motion: reduce) { .w-fan.on .wf-blades { animation: none; } }
@media (hover: hover) { .w-chips #w-ch-hp:hover b, .w-chips #w-ch-hp:hover .chev { color: var(--accent); } }
.e-cost-line { margin: 0 4px; } .e-cost-line a { color: var(--accent); font-weight: 600; text-decoration: none; }
@media (hover: hover) { .e-cost-line a:hover { text-decoration: underline; } }
/* notices at the top: one line each, coloured by kind, the whole line opens what to do */
.alerts { display: grid; gap: 8px; }
.alert { display: flex; align-items: center; gap: 12px; padding: 12px 40px 12px 14px; border-radius: 16px; font: inherit; font-size: var(--fs-s); font-weight: 600;
  color: var(--fg); text-align: left; cursor: pointer; position: relative; border-left: 4px solid var(--al, var(--warm)) !important; }
.alert > i { width: 10px; height: 10px; border-radius: 50%; flex: none; background: var(--al, var(--warm)); }
.alert.bad { --al: var(--danger); } .alert.warn { --al: var(--warm); } .alert.cold { --al: var(--cold); } .alert.info { --al: var(--fg-3); }
.alert .chev { position: absolute; right: 12px; top: 50%; width: 18px; height: 18px; margin-top: -9px; color: var(--fg-3); transition: color 160ms ease; }
.alert span { transition: color 160ms ease; }
@media (hover: hover) { .alert:hover span, .alert:hover .chev { color: var(--accent); } }
/* the T300 sheet: an own drawing of the hot water module with its values in place */
.card-head .w-hp { padding: 5px 12px; transition: transform 100ms ease-out, color 160ms ease, background 160ms ease; cursor: pointer; }
.t3d { width: 100%; max-width: 460px; display: block; margin: 8px auto 0; overflow: visible; }
.t3box { fill: color-mix(in srgb, var(--fg) 6%, transparent); stroke: var(--line); stroke-width: 1.5; }
.t3stub { fill: color-mix(in srgb, var(--fg) 12%, transparent); stroke: var(--line); }
.t3air { fill: none; stroke: var(--fresh); stroke-width: 3; stroke-dasharray: 2 8; stroke-linecap: round; opacity: .55; }
.t3ring { fill: none; stroke: var(--fg-3); stroke-width: 2; }
.t3blades path { fill: var(--fg-3); }
.t3hub { fill: var(--fg-2); }
.t3evap { fill: color-mix(in srgb, var(--cold) 14%, transparent); stroke: var(--cold); stroke-width: 1.5; }
.t3suc { fill: none; stroke: var(--cold); stroke-width: 3; stroke-dasharray: 6 4; }
.t3comp { fill: color-mix(in srgb, var(--fg) 10%, transparent); stroke: var(--fg-3); stroke-width: 2; }
.t3compi { fill: none; stroke: var(--fg-3); stroke-width: 2; stroke-linecap: round; }
.t3gas, .t3coil { fill: none; stroke: var(--fg-3); stroke-width: 2.5; stroke-linejoin: round; opacity: .6; }
.t3tank { fill: url(#t3-water); stroke: var(--line); stroke-width: 1.5; }
.t3w-hot { stop-color: var(--water-hot); stop-opacity: .45; } .t3w-mid { stop-color: var(--water-hot); stop-opacity: .25; } .t3w-cool { stop-color: var(--cold); stop-opacity: .2; }
.t3rod { fill: var(--fg-3); }
.t3pipe { fill: none; stroke: var(--cold); stroke-width: 6; stroke-linecap: round; opacity: .7; } .t3pipe.hot { stroke: var(--water-hot); }
.t3k { font-size: 12px; fill: var(--fg-2); }
.t3n { font-size: 16px; font-weight: 600; fill: var(--fg); transition: fill 160ms ease; }
@media (max-width: 600px) { .t3k { font-size: 15px; } .t3n { font-size: 20px; } }
.t3v { cursor: pointer; } .t3v:focus-visible { outline: 2px solid var(--accent); }
.t3d.hp .t3gas, .t3d.hp .t3coil { stroke: var(--water-hot); opacity: 1; }
.t3d.hp .t3comp { stroke: var(--water-hot); }
.t3d.rod .t3rod { fill: var(--flame); }
.t3d.hp .t3air { animation: t3flow 1.4s linear infinite; opacity: .9; }
.t3d.hp .t3blades { animation: t3spin 1.1s linear infinite; }
@keyframes t3flow { to { stroke-dashoffset: -20; } }
@keyframes t3spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .t3d.hp .t3air, .t3d.hp .t3blades { animation: none; } }
.hps-ice { display: grid; gap: 6px; cursor: pointer; }
.hps-ice-top { display: flex; justify-content: space-between; align-items: baseline; font-weight: 600; }
.hps-ice-top b { font-size: var(--fs-l); transition: color 160ms ease; }
.hps-ice-bar { height: 8px; border-radius: 4px; background: var(--line); overflow: hidden; }
.hps-ice-bar i { display: block; height: 100%; background: var(--cold); transform: scaleX(0); transform-origin: left; transition: transform 400ms ease; }
.hps-ice.high .hps-ice-bar i { background: var(--warm); }
.hps-ice .hint { margin: 0; }
@media (hover: hover) { .hps-ice:hover .hps-ice-top b { color: var(--accent); } }
.t3rows { display: grid; }
.t3row { display: flex; justify-content: space-between; gap: 12px; border: 0; border-top: 1px solid var(--line); background: none; padding: 12px 0; font: inherit; color: var(--fg); cursor: pointer; text-align: left; }
.t3row b { font-weight: 600; transition: color 160ms ease; }
.t3-ice { color: var(--cold); }
.val-row { width: 100%; border: 0; background: none; font: inherit; color: inherit; text-align: left; cursor: pointer; }
.val-row .row-val { color: var(--fg-2); transition: color 160ms ease; }
@media (hover: hover) { .t3v:hover .t3n, .t3row:hover b, .val-row:hover .row-val { fill: var(--accent); color: var(--accent); }
  :host .card-head .chip.soft.w-hp:hover { color: var(--accent); background: color-mix(in srgb, var(--accent) 16%, var(--glass-strong)) !important; } }
@media (hover: hover) { :host .floor-head .chip.soft#allel-btn:hover { color: var(--accent); background: color-mix(in srgb, var(--accent) 16%, var(--glass-strong)) !important; } }
:host .dk-head .dk-hist { margin-left: auto; height: 28px; min-height: 0; padding: 0 10px; align-self: center; }
/* the edit mode ("Customise"): each section shows a bar with its name, ↑ ↓ and an eye; a hidden one shrinks to its bar */
:host(:not([editing])) .lay-off, .lay-gone { display: none !important; }
.top.split { display: contents; }
@container page (min-width: 1100px) { .top.swap { grid-template-columns: minmax(0,1fr) minmax(0,2fr); } }
.edit-btn { cursor: pointer; transition: transform 100ms ease-out, color 160ms ease, background 160ms ease; }
:host([editing]) .edit-btn { visibility: hidden; }
.ed-banner, .ed-bar, .ed-eye { display: none; }
:host([editing]) .ed-banner { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px 16px; position: sticky; top: 8px; z-index: 12;
  padding: 8px 8px 8px 16px; border-radius: 16px; background: var(--surface-solid); border: 1px solid color-mix(in srgb, var(--accent) 45%, var(--line));
  box-shadow: var(--shadow); color: var(--fg-2); font-size: var(--fs-s); }
.ed-banner-acts { display: flex; align-items: center; gap: 16px; }
.ed-banner .link, .ed-empty .link { padding: 0; }
.ed-banner .chip { color: var(--fg); font-weight: 600; padding: 8px 18px; cursor: pointer; }
.ed-empty { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px 16px; color: var(--fg-2); }
.ed-empty .link { display: inline-flex; align-items: center; gap: 6px; }
:host([editing]) .ed-bar { display: flex; align-items: center; gap: 8px; width: 100%; box-sizing: border-box; flex: none; min-width: 0; padding: 4px 4px 4px 14px; margin: 0 0 12px;
  border-radius: 12px; background: color-mix(in srgb, var(--accent) 12%, transparent); color: var(--fg); font-size: var(--fs-s); font-weight: 600; }
:host([editing]) .ed-bar.off { background: color-mix(in srgb, var(--fg) 6%, transparent); color: var(--fg-2); }
.ed-tag { display: none; color: var(--fg-3); font-weight: 500; }
.ed-bar.off .ed-tag { display: inline; }
.ed-acts { margin-left: auto; display: flex; gap: 4px; }
.ed-acts > .ed-btn { display: grid; }
.ed-btn { width: 36px; height: 36px; place-items: center; flex: none; padding: 0; border-radius: 10px; border: 1px solid var(--line);
  background: var(--surface-solid); color: var(--fg-2); cursor: pointer; transition: color 160ms ease, border-color 160ms ease; }
.ed-btn:disabled { opacity: .35; cursor: default; }
:host([editing]) [data-edb] { outline: 2px dashed color-mix(in srgb, var(--accent) 45%, transparent); outline-offset: 5px; }
:host([editing]) [data-edb] > :not(.ed-bar) { pointer-events: none; }
:host([editing]) [data-edb].lay-off > :not(.ed-bar) { display: none !important; }
:host([editing]) [data-edb].lay-off > .ed-bar { margin: 0; }
:host([editing]) .card[data-edb].lay-off { padding: 8px; }
:host([editing]) .ed-eye { display: grid; position: absolute; top: 8px; right: 8px; z-index: 2; pointer-events: auto; }
/* a room in the edit mode: ← eye → instead of − and + */
.ed-tools { display: none; }
:host([editing]) .ed-tools { display: flex; justify-content: space-between; gap: 4px; position: absolute; left: 10px; right: 10px; bottom: 10px; z-index: 2; pointer-events: auto; }
:host([editing]) .ed-tools > .ed-btn { display: grid; position: static; }
:host([editing]) .room .icons, :host([editing]) .allel .switch, :host([editing]) .room-step, :host([editing]) .dk-ch-step { visibility: hidden; }
:host([editing]) :is(.room, .dk-ch, .allel).lay-off > :not(.ed-eye):not(.ed-tools) { opacity: .4; }
.e-grid.solo { grid-template-columns: minmax(0,1fr); }
/* favourite values: small tiles under the status row; a tap opens the value's history */
.favs { display: grid; gap: 10px; }
.fav-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }
.fav-list:empty { display: none; }
.card.fav { display: grid; gap: 4px; padding: 12px 14px; border-radius: 16px; cursor: pointer; font: inherit; color: inherit; text-align: left; }
.fav-k { font-size: var(--fs-xs); color: var(--fg-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.fav-v { font: 600 var(--fs-xl)/1.15 var(--font-display); color: var(--fg); transition: color 160ms ease; }
:host([desk]) .fav-v { font-family: var(--mono); font-weight: 500; }
:host(:not([editing])) .fav-none { display: none; }
.fav-none { margin: 0; }
.fav-picks { display: grid; margin-top: 8px; }
.fav-pick { display: grid; grid-template-columns: minmax(0,1fr) auto 28px; align-items: center; gap: 12px; border: 0; border-top: 1px solid var(--line);
  background: none; padding: 12px 0; font: inherit; color: var(--fg); text-align: left; cursor: pointer; }
.fav-pick .fav-v { font: 500 var(--fs-s) var(--font); color: var(--fg-2); }
.fav-mark { width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center; border: 1px solid var(--line); color: var(--fg-2); font-weight: 700;
  transition: background 160ms ease, border-color 160ms ease, color 160ms ease; }
.fav-pick[aria-pressed="true"] .fav-mark { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
.ed-pick { padding: 6px 12px; cursor: pointer; }
.dk-ch { position: relative; }
:host([desk]) #status > .ed-bar { display: none !important; }  /* the desk's own row of lamps has the bar */
:host([desk][editing]) #status { outline: none; }
@media (hover: hover) {
  :host .head .chip.soft.edit-btn:hover, :host .ed-banner .chip.soft:hover {  /* like "History": text and a tint in the accent */
    color: var(--accent); background: color-mix(in srgb, var(--accent) 16%, var(--glass-strong)) !important; }
  .ed-btn:hover:not(:disabled) { color: var(--accent); border-color: var(--accent); }
  .fav:hover .fav-v, .fav-pick:hover .fav-n { color: var(--accent); }
  .fav-pick:hover .fav-mark { border-color: var(--accent); }
  :host .ed-bar .chip.soft.ed-pick:hover { color: var(--accent); background: color-mix(in srgb, var(--accent) 16%, var(--glass-strong)) !important; }
}
.hps-sum .tgt-k::before { content: ""; display: inline-block; width: 14px; border-top: 1.5px dashed var(--fg-2); margin-right: 6px; vertical-align: 3px; }
.hps-sum .heat-k::before { content: ""; display: inline-block; width: 8px; height: 8px; border-radius: 2px; background: var(--warm); margin-right: 6px; vertical-align: 1px; }
.hpd .val { fill: none; stroke: var(--accent); stroke-width: 1.8; stroke-linejoin: round; }
.hpd .area { fill: var(--accent); opacity: .12; }
.hpd .onbar { fill: var(--accent); opacity: .75; }
.hpd .grid { stroke: var(--line); stroke-dasharray: 2 4; }
.hpd .lim { font-size: 17px; fill: var(--fg-2); font-variant-numeric: tabular-nums; }
.hpd .cur { stroke: var(--fg-2); } .hpd .curdot { fill: var(--accent); stroke: var(--surface-solid); stroke-width: 2; }
.hpd .curtx { font-size: 17px; fill: var(--fg); font-weight: 600; font-variant-numeric: tabular-nums; }
.hpd.hs { touch-action: pan-y; cursor: crosshair; }
/* what happened that day: a line (a span: an area) in the chart, a mark below the hours, a list below the chart */
.hpd.mk .lim { paint-order: stroke; stroke: var(--surface-solid); stroke-width: 4px; stroke-linejoin: round; }
.mk-l { stroke: var(--fg-3); stroke-width: 1.2; stroke-dasharray: 2 4; opacity: .7; } .mk-a { fill: var(--water-hot); opacity: .12; }
.mk-c { fill: color-mix(in srgb, var(--fg-2) 14%, var(--surface-solid)); stroke: var(--fg-2); }
.mk-i { fill: none; stroke: var(--fg); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.hpd .mk-n { fill: var(--fg); font-size: 17px; font-weight: 650; text-anchor: middle; }
.bad > .mk-l, .bad > .mk-i { stroke: var(--danger); opacity: 1; } .bad > .mk-c { fill: color-mix(in srgb, var(--danger) 16%, var(--surface-solid)); stroke: var(--danger); }
.on > .mk-l, .on > .mk-i { stroke: var(--accent); opacity: 1; } .on > .mk-a { opacity: .26; } .on > .mk-c { fill: color-mix(in srgb, var(--accent) 18%, var(--surface-solid)); stroke: var(--accent); stroke-width: 2; }
.hs-ev { margin: 14px 0 4px; font-size: var(--fs-s); } .hs-ev[hidden] { display: none; } .hs-ev h4 { margin: 0 0 6px; font-size: var(--fs-s); font-weight: 600; }
.hs-ev ol { list-style: none; margin: 0; padding: 0; }
.hs-ev li { display: grid; grid-template-columns: 18px 46px minmax(0, 1fr) auto; gap: 2px 10px; align-items: center; padding: 8px 0; border-top: 1px solid var(--line); }
.hs-ev li svg { width: 18px; height: 18px; color: var(--fg-2); } .hs-ev li.bad svg { color: var(--danger); } .hs-ev .num, .hs-ev small { color: var(--fg-2); font-size: inherit; }
.hs-ev li.on, .hs-ev li.on svg, .hs-ev li.on .num { color: var(--accent); }
@media (hover: hover) { :host .hs-ev .link:hover { text-decoration: underline; } }
@media (max-width: 600px) {
  .hpd text, .hpd .lim, .hpd.cop .ds-l, .hpd .curtx, .hpd .mk-n, svg.hpd.tl .tl-n { font-size: 26px; } :host([softui]) svg.hpd { padding: 10px 4px; }
  .hpd.mk .lim { stroke-width: 8px; } .mk-l { stroke-width: 2.4; stroke-dasharray: 4 8; } .mk-c { stroke-width: 2; } .on > .mk-c { stroke-width: 3.5; }
  .hs-ev li { grid-template-columns: 18px 46px minmax(0, 1fr); } .hs-ev small { grid-column: 3; }
  .hpd.cop .pt { r: 7px; } .hpd.cop .pt.now { r: 8px; }
}
.hps-h { font-size: var(--fs-xs); font-weight: 600; letter-spacing: 0; text-transform: none; color: var(--fg-2); margin: 20px 0 6px; }
.sub { color: var(--fg-2); font-size: var(--fs-s); margin: 0 0 18px; }
.row { display: flex; align-items: center; justify-content: space-between; gap: 14px; padding: 14px 0; border-top: 1px solid var(--line); flex-wrap: wrap; }
.row-label { font-weight: 600; flex: 1 1 140px; min-width: 0; }
.row > .switch { flex: none; }
.row-label small { display: block; font-weight: 400; color: var(--fg-3); font-size: var(--fs-xs); }
.close { position: absolute; top: 14px; right: max(16px, env(safe-area-inset-right, 0px)); width: 32px; height: 32px; border-radius: 50%; border: 0;
  background: var(--line); cursor: pointer; font-size: var(--fs-m); color: var(--fg-2); }
.stepper { display: inline-flex; align-items: center; gap: 4px; }
.stepper button { -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; touch-action: manipulation; width: 40px; height: 40px; border-radius: 50%; border: 0; background: var(--line); font-size: var(--fs-xl); cursor: pointer; transition: transform 100ms ease-out; }
.stepper button:active { transform: scale(.92); }
.stepper output { min-width: 72px; text-align: center; font: 700 var(--fs-xl) var(--font-display); letter-spacing: -.02em; }
.seg { display: flex; flex-wrap: wrap; gap: 4px; padding: 3px; border-radius: 12px; background: var(--line); }
.seg button { border: 0; background: transparent; padding: 7px 11px; border-radius: 9px; font-size: var(--fs-s); cursor: pointer; color: var(--fg-2); }
@media (hover: hover) { :host .seg button:not([aria-pressed="true"]):not(:disabled):hover { color: var(--accent); } }
.tr-kinds button { flex: 1 1 auto; padding-inline: 4px; }
.seg button[aria-pressed="true"] { background: var(--surface-solid); color: var(--fg); font-weight: 600; box-shadow: 0 1px 3px var(--shade-12); }
.level-seg { display: grid; grid-template-columns: repeat(4, 1fr); margin: 6px 0 10px; }
.level-seg button { padding: 10px 0; font-size: var(--fs-m); font-weight: 600; }
.level-seg button:disabled { opacity: .45; cursor: default; }
/* the running level stands out: filled with the accent colour, in every look and also while the unit chooses it itself */
#level button[aria-pressed="true"] { background: var(--accent); color: var(--surface-solid); box-shadow: none; opacity: 1; }
#level button[aria-pressed="true"]:disabled { opacity: .8; }
:host([softui]) #level button[aria-pressed="true"] { background: none; color: var(--cap-ink); }  /* the bright key, like every chosen value */
.why { margin: 12px 0 16px; }
.why-box { padding: 13px 16px 14px; border-radius: 18px; background: color-mix(in srgb, var(--accent) 12%, transparent); }
.why-box small { display: block; font-size: var(--fs-xs); color: var(--fg-2); } .why-box b { display: block; margin: 2px 0 4px; font-weight: 650; line-height: 1.35; overflow-wrap: anywhere; }
.why-box p { margin: 0; font-size: var(--fs-s); line-height: 1.5; color: var(--fg-2); } .why-box .link { padding: 8px 0 0; font-size: var(--fs-s); }
@media (hover: hover) { :host .why-box .link:hover { color: var(--accent); text-decoration: underline; } }
.why-line { margin: 0; font-size: var(--fs-s); color: var(--fg-3); }
:host([desk]) .why-box { border-radius: 6px; }
.level-note { font-size: var(--fs-xs); color: var(--fg-3); margin: 0 0 6px; }
.link { border: 0; background: none; color: var(--accent); font-weight: 600; cursor: pointer; padding: 14px 0 0; }
.toast { position: fixed; left: 50%; bottom: calc(20px + env(safe-area-inset-bottom, 0px)); z-index: 30; display: flex; align-items: center; gap: 14px;
  padding: 10px 10px 10px 16px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line); box-shadow: var(--sheet-shadow);
  transform: translate(-50%, 160%); max-width: calc(100% - 32px);
  font-size: var(--fs-s); font-weight: 600; }
.toast span { overflow: hidden; text-overflow: ellipsis; }
.toast button { flex: none; border: 0; background: var(--line); padding: 7px 12px; border-radius: 10px; font-weight: 600; color: var(--accent); cursor: pointer; }
[hidden] { display: none !important; }
/* ---------- the look "Relief" (default): everything is formed out of one surface. Cards and keys are domed (light from the
   top left, a fine bright edge), controls sit in wells, the pressed or movable part is a bright key; a heating room glows
   from below ---------- */
:host([softui]) {
  --bg: #e1e6ec; --s-hi: #ffffff; --s-lo: #b4bec9; --face-hi: #edf1f5; --face-lo: #d6dde4; --rim: #ffffffd0; --edge: rgba(20,32,45,.07);
  --fg-2: #4b5866; --fg-3: #505d6a; --accent: #125c4f; --warm: #a5410f; --fine: #0f6b47; --danger: #b02e2e; --cold: #1f5fae;
  --glass: var(--bg); --glass-strong: var(--bg); --surface: var(--bg); --surface-solid: var(--face-hi);
  --face: linear-gradient(145deg, var(--face-hi), var(--face-lo)); --well: linear-gradient(145deg, var(--face-lo), var(--face-hi));
  --sh-d: color-mix(in srgb, var(--s-lo) 85%, transparent); --sh-l: #ffffffcc;
  --shadow: 10px 10px 24px var(--sh-d), -8px -8px 20px var(--sh-l), inset 1px 1px 0 var(--rim);
  --raised: 4px 4px 10px var(--sh-d), -4px -4px 9px var(--sh-l), inset 1px 1px 0 var(--rim);
  --low: 2px 2px 4px var(--sh-d), -2px -2px 4px var(--sh-l), inset 1px 1px 0 var(--rim);
  --pressed: inset 3px 3px 8px var(--s-lo), inset -3px -3px 7px var(--sh-l);
  --cap: linear-gradient(#ffffff, #eef2f5); --cap-ink: var(--accent); --key-ink: #14202d;
  --lift: 1px 1px 1px #14202d1f, 2px 3px 5px #14202d2b, 5px 8px 14px #14202d2e;
  --sunk: inset 2px 2px 5px #14202d4d, inset -1px -1px 3px #ffffffcc;
  --sheen: #ffffffb3; --carve: drop-shadow(-1.5px -1.5px 1px var(--s-lo)) drop-shadow(1.5px 1.5px 1px var(--s-hi));
}
:host([softui][dark]) {
  --bg: #20272f; --s-hi: #39444f; --s-lo: #0c1014; --face-hi: #2b343e; --face-lo: #181e24; --rim: #ffffff17; --edge: rgba(255,255,255,.05);
  --fg-2: #a3afbb; --fg-3: #98a4b0; --accent: #3cc3ab; --warm: #f07b4a; --fine: #3cc08a; --danger: #f47c7c; --cold: #6fa8ef;
  --sh-d: #0b0f13d9; --sh-l: #36414c80; --pressed: inset 3px 3px 8px #0a0d11, inset -2px -2px 6px #3a455080;
  --cap: linear-gradient(#dfe5ea, #c6ced6); --cap-ink: #0d5a43;
  --lift: 1px 1px 1px #0006, 3px 4px 7px #0007, 5px 8px 14px #0006;
  --sunk: inset 2px 2px 5px #0009, inset -1px -1px 3px #ffffff80;
  --sheen: #ffffff1a; --carve: drop-shadow(-1.5px -1.5px 1px #080b0e) drop-shadow(1px 1px 0 #44505c);
}
:host([softui]) .card, :host([softui]) .chip, :host([softui]) .fchip, :host([softui]) .toast, :host([softui]) .pill-switch {
  background: var(--face) !important; border-color: transparent; box-shadow: var(--raised); }
:host([softui]) .card, :host([softui]) .toast { box-shadow: var(--shadow), var(--glow, 0 0 transparent); }
:host([softui]) .sheet { background: linear-gradient(var(--face-hi), var(--bg)); box-shadow: 0 -8px 24px var(--sh-d), inset 0 1px 0 var(--rim); }
:host([softui]) .unit-chips .chip, :host([softui]) .w-chips .chip { box-shadow: var(--low); }
:host([softui]) .unit-temps div { background: var(--face); border-color: transparent; box-shadow: var(--raised); }
:host([softui]) .fchip.run { background: linear-gradient(145deg, color-mix(in srgb, var(--tint) 24%, var(--face-hi)), color-mix(in srgb, var(--tint) 22%, var(--face-lo))) !important; }
/* wells: the tabs, choices, − and +, switches, search and number fields, charts, the open section */
:host([softui]) .tabs, :host([softui]) .seg, :host([softui]) .stepper, :host([softui]) .room-step, :host([softui]) .switch, :host([softui]) .sa-q, :host([softui]) .tin, :host([softui]) .hs-in input,
:host([softui]) .sa-item[aria-current="true"], :host([softui]) .hpg button, :host([softui]) svg.e-rec, :host([softui]) .tr-chart, :host([softui]) svg.hpd {
  background: var(--well); border-color: transparent; box-shadow: var(--pressed); }
:host([softui]) .tabs { padding: 5px; border-radius: 17px; isolation: isolate; }
:host([softui]) .seg { padding: 4px; border-radius: 15px; isolation: isolate; }
:host([softui]) .stepper, :host([softui]) .room-step { padding: 4px; border-radius: 999px; }
:host([softui]) .room-step { margin-inline: -4px; }
:host([softui]) svg.e-rec, :host([softui]) .tr-chart, :host([softui]) svg.hpd { border-radius: 16px; padding: 10px 12px; }
:host([softui]) svg.e-rec { height: 96px; }
:host([softui]) .e-chart { isolation: isolate; margin-top: 20px; }
:host([softui]) .e-chart::before { content: ""; position: absolute; inset: -10px 0 0; z-index: -1; border-radius: 16px; background: var(--well); box-shadow: var(--pressed); }
:host([softui]) .e-cols { left: 12px; right: 12px; } :host([softui]) .e-xl { margin-left: 46px; margin-right: 12px; padding-top: 4px; }
:host([softui]) .stepper output { padding: 0 6px; }
:host([softui]) .w-t3-line { background: var(--face); border-color: transparent; box-shadow: var(--low); }
:host([softui]) .dg-house { fill: var(--face-lo); stroke: transparent; filter: var(--carve); }
:host([softui]) .tankA { border-radius: 80px; box-shadow: var(--pressed), 0 0 0 7px var(--face-lo), 8px 9px 14px 5px var(--sh-l), -4px -4px 9px 6px var(--sh-d); }
/* the bright key: the open tab and the chosen value (drawn below the labels, so it can glide along the well), − and +, the switch */
:host([softui]) .tabs button, :host([softui]) .seg button { position: relative; border-radius: 12px; }
:host([softui]) .tabs button[aria-selected="true"], :host([softui]) .seg button[aria-pressed="true"] { background: none; color: var(--cap-ink); box-shadow: none; }
:host([softui]) .tabs button[aria-selected="true"]::before, :host([softui]) .seg button[aria-pressed="true"]::before {
  content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: var(--cap); box-shadow: var(--lift); }
:host([softui]) .switch::after { background: var(--cap); box-shadow: var(--lift); }
:host([softui]) .switch[aria-checked="true"] { background: var(--sw-on); box-shadow: inset 2px 2px 6px var(--shade-30); }
:host([softui]) .stepper button, :host([softui]) .rs-btn, :host([softui]) .e-nav button, :host([softui]) .hs-nav button, :host([softui]) .close, :host([softui]) .toast button,
:host([softui]) .k-btn, :host([softui]) .sf-lv button, :host([softui]) .sf-boost {
  background: var(--cap); border-color: transparent; color: var(--key-ink); box-shadow: var(--lift); transition: box-shadow 160ms ease, transform 160ms ease, color 160ms ease; }
:host([softui]) .k-btn[aria-pressed="true"], :host([softui]) .sf-lv button[aria-pressed="true"], :host([softui]) .sf-boost[aria-pressed="true"] { background: var(--accent); color: var(--on-key); box-shadow: inset 2px 2px 6px var(--shade-30); }
:host([softui]) .e-nav, :host([softui]) .hs-nav span { gap: 8px; }
:host([softui]) .hs-nav button { border-radius: 12px; }
:host([softui]) .e-nav button[aria-pressed="true"] { color: var(--cap-ink); box-shadow: var(--sunk); }
@media (hover: hover) {
  :host([softui]) .stepper button:not(:disabled):hover, :host([softui]) .rs-btn:not(:disabled):hover, :host([softui]) .e-nav button:not(:disabled):hover, :host([softui]) .hs-nav button:not(:disabled):hover, :host([softui]) .close:hover { background: var(--cap); color: var(--cap-ink); } }
/* a tap presses in at once and comes back softly */
:host([softui]) :is(.stepper button, .rs-btn, .e-nav button, .hs-nav button, .close, .toast button, .k-btn, .sf-lv button, .sf-boost):not(:disabled):active { box-shadow: var(--sunk); transform: scale(.94); transition-duration: 0s; }
:host([softui]) .tabs button:active::before, :host([softui]) .seg button:active::before { box-shadow: var(--sunk); }
:host([softui]) :is(.stepper button, .rs-btn, .e-nav button, .hs-nav button, .k-btn, .sf-lv button, .sf-boost):disabled { box-shadow: none; }
/* a tile or button leaning towards the mouse: its shadow grows on the near side, the light follows the pointer */
:host([softui]) .leaning { transition: color 160ms ease; }
:host([softui]) .card.leaning { box-shadow: calc(10px + var(--lx) * 8px) calc(10px + var(--ly) * 8px) 26px var(--sh-d), calc(-8px + var(--lx) * 5px) calc(-8px + var(--ly) * 5px) 20px var(--sh-l), inset 1px 1px 0 var(--rim), var(--glow, 0 0 transparent); }
:host([softui]) :is(.chip, .fchip).leaning { box-shadow: calc(4px + var(--lx) * 4px) calc(4px + var(--ly) * 4px) 11px var(--sh-d), calc(-4px + var(--lx) * 2px) calc(-4px + var(--ly) * 2px) 9px var(--sh-l), inset 1px 1px 0 var(--rim); }
:host([softui]) .card.leaning::after { content: ""; position: absolute; inset: 0; z-index: -1; border-radius: inherit; pointer-events: none;
  background: radial-gradient(70% 70% at calc(50% + var(--lx) * 50%) calc(50% + var(--ly) * 50%), var(--sheen), transparent); opacity: var(--la); }
:host([softui]) :is(button.chip, .chip[role="button"], button.fchip, button.card, .pill-switch):not(:disabled):active { box-shadow: var(--pressed); }
/* a heating room glows from below (its overlay lies under the text and the keys) */
:host([softui]) .room { isolation: isolate; }
:host([softui]) .room .state { z-index: -1; }
:host([softui]) .room.heat, :host([softui]) .k-room.heat { --glow: 0 12px 40px -2px color-mix(in srgb, var(--flame) 85%, transparent); }
:host([softui]) .room.heat .state { background: var(--ember); }
:host([softui]) .k-room.heat { --ember: radial-gradient(120% 95% at 50% 112%, color-mix(in srgb, var(--flame) 78%, transparent), color-mix(in srgb, var(--flame) 38%, transparent) 38%, transparent 72%); background: var(--ember), var(--face) !important; }
:host([softui]) .k-room.heat :is(.k-rs, .k-rn) { color: var(--fg); }
:host([softui]) { --on-key: #ffffff; --sw-on: var(--accent); --gleam: rgba(255,255,255,.85); --ember: radial-gradient(130% 105% at 50% 110%, var(--flame), color-mix(in srgb, var(--flame) 58%, transparent) 40%, transparent 78%); }
:host([softui][dark]) { --on-key: #0c1a17; --sw-on: color-mix(in srgb, var(--accent) 72%, #000000); --gleam: color-mix(in srgb, var(--fresh) 60%, transparent); }
:host([softui]) .room.heat .elem { filter: drop-shadow(0 0 10px var(--flame)); }
:host([softui][rl-accent="blue"]) { --accent: #0b53ae; } :host([softui][rl-accent="amber"]) { --accent: #8a3a0c; } :host([softui][rl-accent="rose"]) { --accent: #a01548; }
:host([softui][dark][rl-accent="blue"]) { --accent: #6db0ff; --cap-ink: #0a4a9c; } :host([softui][dark][rl-accent="amber"]) { --accent: #f59a62; --cap-ink: #7c340b; } :host([softui][dark][rl-accent="rose"]) { --accent: #ff86a8; --cap-ink: #911341; }
/* the tank glows from below while it is heated; a blue shimmer runs over the boost key while it is on */
:host([softui]) .tankA::before { content: ""; position: absolute; inset: 5px; border-radius: 60px; pointer-events: none; opacity: 0; transition: opacity 900ms ease;
  background: radial-gradient(140% 34% at 50% 104%, var(--flame), color-mix(in srgb, var(--flame) 55%, transparent) 45%, transparent 100%); }
:host([softui]) .tankA { transition: box-shadow 900ms ease; }
:host([softui]) .tankA.heat { box-shadow: var(--pressed), 0 0 0 7px var(--face-lo), 0 14px 44px 14px color-mix(in srgb, var(--flame) 85%, transparent), -4px -4px 9px 6px var(--sh-d); }
:host([softui]) .k-tank { box-shadow: 0 0 0 5px var(--face-lo), 6px 7px 11px 3px var(--sh-l), -3px -3px 7px 4px var(--sh-d); transition: box-shadow 900ms ease; }
:host([softui]) .k-tank::after { content: ""; position: absolute; inset: 0; border-radius: inherit; box-shadow: var(--pressed); }
:host([softui]) .k-tank.heat { box-shadow: 0 0 0 5px var(--face-lo), 0 10px 34px 11px color-mix(in srgb, var(--flame) 85%, transparent), -3px -3px 7px 4px var(--sh-d); }
:host([softui]) .k-tank.heat::after { background: radial-gradient(140% 42% at 50% 104%, var(--flame), color-mix(in srgb, var(--flame) 55%, transparent) 45%, transparent 100%); }
:host([softui]) .tankA.heat::before { opacity: 1; animation: glow 3.6s ease-in-out infinite alternate; }
@keyframes glow { from { opacity: 1; } to { opacity: .55; } }
:host([softui]) #boost[aria-pressed="true"] { overflow: hidden; background: linear-gradient(145deg, color-mix(in srgb, var(--fresh) 38%, var(--face-hi)), color-mix(in srgb, var(--fresh) 48%, var(--face-lo))) !important;
  box-shadow: var(--raised), 0 6px 26px 2px color-mix(in srgb, var(--fresh) 60%, transparent) !important; }
:host([softui]) #boost > * { position: relative; } :host([softui]) #boost[aria-pressed="true"] > :not(.switch) { color: var(--fg) !important; }  /* the gleam runs behind the text */
:host([softui]) #boost[aria-pressed="true"]::before { content: ""; position: absolute; inset: 0; pointer-events: none; transform: translateX(-100%); animation: shimmer 2.8s ease-in-out infinite;
  background: linear-gradient(100deg, transparent 20%, var(--gleam) 50%, transparent 80%); }
@keyframes shimmer { 55%, to { transform: translateX(100%); } }
/* the same in the control desk and the tile wall, flatter: rooms from below, the tank all around */
:host(:not([softui])) { --ember: radial-gradient(130% 90% at 50% 112%, color-mix(in srgb, var(--flame) 72%, transparent), color-mix(in srgb, var(--flame) 30%, transparent) 42%, transparent 76%); --halo: 0 0 26px 2px color-mix(in srgb, var(--flame) 70%, transparent); }
:host([tiles]) .rooms > .room.heat { background: var(--ember), var(--rt, var(--surface)) !important; box-shadow: 0 2px 9px color-mix(in srgb, var(--flame) 55%, transparent); }
:host([tiles]) .room.heat .rs-v small { color: var(--fg); }
:host([desk]) .dk-ch.heat { background: var(--ember), var(--dk-panel); } :host([desk]) .dk-ch.heat .dk-ch-step button { color: var(--dk-ink); }
:host([desk]) .dk-tube { transition: box-shadow 900ms ease; } :host([desk]) .dk-tube.heat { box-shadow: var(--halo); }
:host(:not([softui])) .k-room.heat { background: var(--ember), var(--surface) !important; } :host(:not([softui])) .k-room.heat :is(.k-rs, .k-rn) { color: var(--fg); }
:host(:not([softui])) :is(.k-tank, .tankA) { transition: box-shadow 900ms ease; } :host(:not([softui])) .tankA { border-radius: 56px; }
:host(:not([softui])) :is(.k-tank, .tankA).heat { box-shadow: var(--halo); }
:host(:not([softui])) .k-tank.heat::after, :host(:not([softui])) .tankA.heat::before { content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none;
  background: radial-gradient(140% 36% at 50% 104%, var(--flame), color-mix(in srgb, var(--flame) 50%, transparent) 45%, transparent 100%); }
:host(:not([softui])) .tankA.heat::before { inset: 5px; }
@media (prefers-reduced-motion: reduce) { :host(:not([softui])) :is(.k-tank, .tankA), :host([desk]) .dk-tube { transition: none; } }
@media (prefers-reduced-motion: reduce) { :host([softui]) .tankA.heat::before, :host([softui]) #boost[aria-pressed="true"]::before { animation: none; } }
@media (max-width: 600px) { :host([softui]) .tabs { padding: 5px; border-radius: 999px; background: var(--face); box-shadow: var(--shadow); } :host([softui]) .tabs button { border-radius: 999px; } }
/* ---------- the look "Leitstand" (control desk): not cards but one desk of fields divided by fine rules - the air on the
   left, the unit in the middle, the hot water on the right as a level gauge, the rooms below like the channels of a mixing
   desk; figures in monospaced digits, states as small lamps; on a phone the four fields are pages to swipe ---------- */
.desk { display: none; }
:host([desk]) {
  --dk-bg: #0c0f11; --dk-panel: #12161a; --dk-rule: #262d33; --dk-rule-hi: #39424a; --dk-ink: #e8edf0; --dk-ink-2: #a3afb8; --dk-ink-3: #8a96a0;
  --dk-air: #5cc8e8; --dk-heat: #ffad33; --dk-water: #ff7a3c; --dk-ok: #3ddc84; --dk-off: #3a434b; --dk-cold: #6fa8ff;
  --mono: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
  --bg: var(--dk-bg); --fg: var(--dk-ink); --fg-2: var(--dk-ink-2); --fg-3: var(--dk-ink-3); --line: var(--dk-rule); --accent: var(--dk-air);
  --surface: var(--dk-panel); --surface-solid: var(--dk-panel); --glass: var(--dk-panel); --glass-strong: var(--dk-panel); --shadow: none;
  --edge: var(--dk-rule); color-scheme: dark;
}
:host([desk]:not([dark])) {
  --dk-bg: #dfe3e6; --dk-panel: #f6f7f8; --dk-rule: #c9d0d5; --dk-rule-hi: #aab3ba; --dk-ink: #111619; --dk-ink-2: #4b555d; --dk-ink-3: #5b666e;
  --dk-air: #075873; --dk-heat: #c26a00; --dk-water: #c8501b; --dk-ok: #1d8f52; --dk-off: #b9c1c7; --dk-cold: #1f5fae; color-scheme: light;
  --warm: #a5410f; --danger: #b02e2e; --cold: #1f5fae;
}
:host([desk]) .hero, :host([desk]) .top, :host([desk]) #floors, :host([desk]) #status > .chip { display: none !important; }
:host([desk]) .page { max-width: 1600px; gap: 12px; }
:host([desk]) .head h1 { font: 700 var(--fs-m)/1 var(--mono); }
:host([desk]) .tabs { border: 1px solid var(--dk-rule-hi); border-radius: 4px; background: none; padding: 0; gap: 0; }
:host([desk]) .tabs button { border-radius: 0; font: 600 var(--fs-xs) var(--mono); padding: 9px 14px; }
@media (max-width: 600px) { :host([desk]) .tabs { background: var(--dk-panel); box-shadow: var(--sheet-shadow); overflow: hidden; }
  :host([desk]) .tabs button:focus-visible { outline-offset: -3px; } }  /* the bar lies over the page; it cuts off what stands out, so the focus ring is inside */
@media (max-width: 430px) { :host([desk]) .tabs button { padding-inline: 8px; min-width: 0; } }  /* the wide letters: the last tab stays whole */
@media (max-width: 350px) { :host([desk]) .tabs button { padding-inline: 4px; letter-spacing: -.03em; } }
:host([desk]) .tabs button[aria-selected="true"] { background: var(--dk-ink); color: var(--dk-bg); box-shadow: none; }
:host([desk]) .card, :host([desk]) .chip, :host([desk]) .fchip, :host([desk]) .toast, :host([desk]) .sheet { background: var(--dk-panel) !important;
  box-shadow: none; border: 1px solid var(--dk-rule) !important; border-radius: 6px !important; }
:host([desk]) .fchip { font: 600 var(--fs-xs) var(--mono); }
:host([desk]) .switch[aria-checked="true"] { background: var(--dk-air); }
:host([desk]) .seg, :host([desk]) .stepper button, :host([desk]) .sa-q { border-radius: 4px; }
:host([desk]) .group h2 { font: 600 var(--fs-xs) var(--mono); }
:host([desk]) .group h2.sa-h { font: 700 var(--fs-xl) var(--mono); }
:host([desk]) .desk { display: grid; gap: 1px; background: var(--dk-rule); border: 1px solid var(--dk-rule); border-radius: 6px; overflow: hidden;
  grid-template-columns: minmax(250px, 300px) minmax(0, 1fr) minmax(230px, 280px); grid-template-rows: var(--dk-rw, auto minmax(430px, auto) auto);
  grid-template-areas: var(--dk-aw, "bar bar bar" "air unit water" "rooms rooms rooms"); color: var(--dk-ink); }
:host([desk][kiosk]) .k-btn, :host([desk]) .k-tank { border-radius: 4px; }
:host([desk]) :is(.k-time, .k-lv, .k-big, .k-room .k-rt) { font-family: var(--mono); font-variant-numeric: tabular-nums; letter-spacing: -.04em; }
:host([desk]) :is(.k-line, .k-btn, .kiosk .label, .k-room .k-rn) { font-family: var(--mono); }
:host([desk]) .k-line { font-size: clamp(1.1rem, 2.1vw, 1.5rem); }
:host(:not([softui]):not([dark])) { --warm-ink: #b0451b; --cold-ink: #2563b0; }  /* small text on a light panel */
.dk-pages { display: contents; }
.dk-nav { display: none; }  /* on a phone only */
.desk .dk-f { background: var(--dk-panel); min-width: 0; padding: 16px 18px; display: flex; flex-direction: column; gap: 14px; }
.dk-k { font: 600 12px/1.1 var(--mono); color: var(--dk-ink-3); }
.dk-n { font-family: var(--mono); font-variant-numeric: tabular-nums; }
.dk-head { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; }
.led { display: inline-block; flex: none; width: 8px; height: 8px; border-radius: 50%; background: var(--dk-off); box-shadow: inset 0 0 0 1px var(--shade-30); }
.led.ok { background: var(--dk-ok); } .led.heat { background: var(--dk-heat); } .led.water { background: var(--dk-water); } .led.bad { background: var(--danger); }
.led.air { background: var(--dk-air); }
/* the bar: lamps and figures in a row */
.desk .dk-bar { grid-area: bar; flex-direction: row; flex-wrap: wrap; align-items: center; gap: 8px 24px; padding: 12px 18px; }
:host([desk]) .dk-unit .unit-chips { display: none; }  /* the figures stand in the row below */
.dk-stat { display: inline-flex; align-items: center; gap: 8px; font: 12px var(--mono); color: var(--dk-ink-2);
  border: 0; background: none; padding: 0; cursor: pointer; }
.dk-stat b { color: var(--dk-ink); font-weight: 600; }
/* air: four readouts on a scale */
.dk-air { grid-area: air; }
.dk-read { display: grid; gap: 4px; border: 0; background: none; padding: 0; text-align: left; color: inherit; cursor: pointer; }
.dk-read .v { font: 500 30px/1 var(--mono); letter-spacing: -.02em; font-variant-numeric: tabular-nums; }
.dk-read .v small { font-size: 14px; color: var(--dk-ink-3); }
.dk-scale { height: 7px; position: relative; border-bottom: 1px solid var(--dk-rule-hi);
  background: repeating-linear-gradient(90deg, var(--dk-rule-hi) 0 1px, transparent 1px 10%); }
/* a mark on a scale: the element is as wide as the scale and moves, its left edge is the mark */
.dk-scale i { position: absolute; top: -3px; left: 0; width: 100%; height: 13px; pointer-events: none; transition: transform 600ms ease; }
.dk-scale i::before, .dk-sl i::before, .dk-sl u::before { content: ""; position: absolute; inset: 0 auto 0 0; width: 2px; background: var(--dk-ink); }
.dk-levels { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
.dk-levels button, .dk-btn, .dk-step button, .dk-ch-step button { border: 1px solid var(--dk-rule-hi); border-radius: 4px; background: none; color: var(--dk-ink-2);
  font: 600 14px var(--mono); cursor: pointer; min-height: 40px; }
.dk-levels button[aria-pressed="true"] { border-color: var(--dk-air); color: var(--dk-air); box-shadow: inset 0 0 0 1px var(--dk-air); }
.dk-levels button:disabled { opacity: .45; cursor: default; }
.dk-btn { display: flex; justify-content: space-between; align-items: center; padding: 0 12px; font-size: 12px; }
.dk-btn[aria-pressed="true"] { border-color: var(--dk-air); color: var(--dk-air); }
#dk-vent { border-color: color-mix(in srgb, var(--dk-air) 55%, transparent); color: var(--dk-ink); background: color-mix(in srgb, var(--dk-air) 10%, transparent); }
.dk-btn[aria-haspopup] > span { color: var(--dk-air); } .dk-btn.dk-hist { gap: 8px; }
/* what switches shows its switch, what opens a window an arrow */
.dk-btn > span:has(.dk-sw) { display: inline-flex; align-items: center; gap: 8px; }
.dk-sw { position: relative; width: 30px; height: 16px; box-sizing: border-box; border: 1px solid var(--dk-rule-hi); border-radius: 4px; flex: none; }
.dk-sw::after { content: ""; position: absolute; left: 2px; top: 2px; width: 10px; height: 10px; border-radius: 2px; background: var(--dk-ink-2); transition: transform 160ms ease-out; }
.dk-btn[aria-pressed="true"] .dk-sw { border-color: var(--dk-air); } .dk-btn[aria-pressed="true"] .dk-sw::after { background: var(--dk-air); transform: translateX(14px); }
@media (prefers-reduced-motion: reduce) { .dk-sw::after { transition: none; } }
.dk-bars { display: grid; gap: 9px; }
.dk-hbar { display: grid; grid-template-columns: 72px 1fr 70px; align-items: center; gap: 10px; font: 12px var(--mono); color: var(--dk-ink-2); }
.dk-hbar > span { display: block; height: 6px; background: var(--dk-rule); position: relative; overflow: hidden; }
.dk-hbar i { position: absolute; inset: 0 auto 0 0; width: 100%; background: var(--dk-air); transform: scaleX(0); transform-origin: left; transition: transform 600ms ease; }
.dk-hbar b { color: var(--dk-ink); text-align: right; font-weight: 500; }
/* the unit: the page's own diagram, moved here */
.dk-unit { grid-area: unit; justify-content: space-between; }
.dk-unit .unit-tap { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.dk-unit svg.diagram { max-width: none; }
.dk-over { display: flex; flex-wrap: wrap; gap: 10px 26px; font: 12px var(--mono); color: var(--dk-ink-3); }
.dk-over span { border: 0; background: none; padding: 0; text-align: left; font: inherit; color: inherit; cursor: pointer; }
.dk-over b { display: block; margin-top: 4px; font: 500 20px var(--mono); letter-spacing: 0; color: var(--dk-ink); text-transform: none; }
/* hot water: a level gauge with the target */
.dk-water { grid-area: water; }
.dk-gauge { flex: 1; display: grid; grid-template-columns: 52px 1fr; gap: 14px; min-height: 300px; }
.dk-tube { position: relative; border: 1px solid var(--dk-rule-hi); border-radius: 4px; overflow: hidden; cursor: pointer; padding: 0; background: none; }
.dk-tube .fill { position: absolute; inset: 0; transform: scaleY(0); transform-origin: bottom; background: linear-gradient(0deg, color-mix(in srgb, var(--dk-water) 70%, var(--ink-max)), var(--dk-water)); transition: transform 800ms ease; }
.dk-tube .tick { position: absolute; left: 0; right: 0; height: 1px; background: color-mix(in srgb, var(--dk-ink) 14%, transparent); }
.dk-tube .tgt { position: absolute; inset: 0; pointer-events: none; transition: transform 400ms ease; }
.dk-tube .tgt::before { content: ""; position: absolute; inset: auto 0 0; height: 2px; background: var(--dk-ink); }
.dk-wread { display: flex; flex-direction: column; justify-content: space-between; gap: 14px; min-width: 0; }
.dk-big { font: 500 44px/1 var(--mono); letter-spacing: -.03em; font-variant-numeric: tabular-nums; }
.dk-big small { font-size: 18px; color: var(--dk-ink-3); }
.dk-kv { font: 12px var(--mono); color: var(--dk-ink-2); display: grid; gap: 7px; }
.dk-kv > * { display: flex; justify-content: space-between; gap: 8px; border: 0; border-bottom: 1px dotted var(--dk-rule-hi); background: none; color: inherit;
  font: inherit; padding: 0 0 5px; text-align: left; cursor: pointer; text-transform: none; }
.dk-kv b { color: var(--dk-ink); font-weight: 500; text-transform: none; }
.dk-step { display: grid; grid-template-columns: 44px 1fr 44px; border: 1px solid var(--dk-rule-hi); border-radius: 4px; }
.dk-step button { border: 0; border-radius: 0; }
.dk-step output { display: grid; place-items: center; font: 600 14px var(--mono); border-left: 1px solid var(--dk-rule-hi); border-right: 1px solid var(--dk-rule-hi); }
/* rooms: channels */
.dk-rooms { grid-area: rooms; }
.dk-chan { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1px; background: var(--dk-rule); border: 1px solid var(--dk-rule); }
.dk-ch { background: var(--dk-panel); padding: 10px 12px; display: grid; gap: 8px; }
.dk-ch-nm { display: flex; justify-content: space-between; align-items: center; gap: 8px; border: 0; background: none; padding: 0; color: var(--dk-ink-2);
  font: 600 12px var(--mono); cursor: pointer; text-align: left; min-width: 0; }
.dk-ch-nm span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.dk-ch-t { font: 500 28px/1 var(--mono); font-variant-numeric: tabular-nums; }
.dk-ch-t small { font-size: 13px; color: var(--dk-ink-3); }
.dk-sl { height: 4px; background: var(--dk-rule-hi); position: relative; }
.dk-sl i, .dk-sl u { position: absolute; top: -4px; left: 0; width: 100%; height: 12px; pointer-events: none; text-decoration: none; transition: transform 400ms ease; }
.dk-sl u::before { background: var(--dk-heat); }
@media (prefers-reduced-motion: reduce) { .dk-scale i, .dk-hbar i, .dk-tube .fill, .dk-tube .tgt, .dk-sl i, .dk-sl u { transition: none; } }
.dk-ch-step { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.dk-ch-step button { min-height: 34px; }
.dk-ch-step button:disabled { opacity: .4; cursor: default; }
.desk button:focus-visible { outline: 2px solid var(--dk-air); outline-offset: 2px; }
@media (hover: hover) { .dk-read:hover .v, .dk-over span:hover b, .dk-kv > *:hover b, .dk-stat:hover b { color: var(--dk-air); }
  .dk-levels button:hover:not(:disabled), .dk-btn:hover, .dk-step button:hover, .dk-ch-step button:hover:not(:disabled) { border-color: var(--dk-ink-2); color: var(--dk-ink); } }
@media (hover: hover) { .dk-nav button:hover { color: var(--dk-air); } #dk-vent:hover { border-color: var(--dk-air); color: var(--dk-air); } }
/* medium width: the unit across, air and water side by side under it */
@media (max-width: 1100px) {
  :host([desk]) .desk { grid-template-columns: 1fr 1fr; grid-template-rows: var(--dk-rm, auto auto auto auto); grid-template-areas: var(--dk-am, "bar bar" "unit unit" "air water" "rooms rooms"); }
}
/* phone: the lamps on top, the four fields as pages to swipe */
@media (max-width: 600px) {
  :host([desk]) .desk { display: flex; flex-direction: column; }
  :host([desk]) .dk-pages { position: relative; display: flex; gap: 1px; overflow-x: auto; scroll-snap-type: x mandatory; overscroll-behavior-x: contain; scrollbar-width: none;
    overflow-y: hidden; align-items: flex-start; background: var(--dk-panel); }  /* as tall as the page in view (_dkPages) */
  :host([desk]) .dk-pages::-webkit-scrollbar { display: none; }
  :host([desk]) .dk-pages > .dk-f { flex: 0 0 92%; scroll-snap-align: start; box-shadow: 1px 0 0 var(--dk-rule); }
  .dk-nav { display: flex; background: var(--dk-panel); }
  .dk-nav button { flex: 1 1 auto; min-height: 44px; padding: 0 6px; border: 0; background: none; color: var(--dk-ink-2); font: 600 12px var(--mono); cursor: pointer; }
  .dk-nav button[aria-current="true"] { color: var(--dk-ink); box-shadow: inset 0 -2px 0 var(--dk-air); }
  .dk-nav button:focus-visible { outline-offset: -2px; }
  :host([desk]) .dk-pages > .dk-unit { order: -1; }  /* the unit first */
  .dk-big { font-size: 38px; }
  /* what is on a page stays together at the top */
  .dk-gauge { flex: none; min-height: 380px; }
  .dk-unit { justify-content: flex-start; }
  .dk-unit .unit-tap { flex: none; }
}
@media (prefers-reduced-motion: reduce) { .live { animation: none; } button.card, .card.tap, .rs-btn, .fchip, .switch::after, .stepper button, .unit-tap, .pill-switch, .auto-more, .disc { transition: none; } }
/* third look "Kachelwand" (tile wall): a calm wall of tiles in rows per job, numbers and headings in a condensed face, one
   amber accent; rooms tinted by their own temperature, the tapped room grows and shows its target, the others step back */
.hero { display: none; }
:host([tiles]) {
  --bg: #eceef1; --surface: #ffffff; --surface-solid: #ffffff; --line: rgba(18,22,28,.09); --fg: #12161c; --fg-2: #3f4855; --fg-3: #5a6472;
  --accent: #965508; --glass: #ffffff; --glass-strong: #ffffff; --edge: transparent; --tile-line: rgba(18,22,28,.1);
  --shadow: none; --font-display: "Antonio", "Oswald", "Roboto Condensed", "Arial Narrow", sans-serif;
}
:host([tiles]) { --tile-w: 172px; --tile-h: 168px; --tile-num: 3.2rem; }
:host([tiles][tl-size="small"]) { --tile-w: 140px; --tile-h: 136px; --tile-num: 2.6rem; }
:host([tiles][tl-size="large"]) { --tile-w: 212px; --tile-h: 200px; --tile-num: 3.9rem; }
:host([tiles][tl-accent="blue"]) { --accent: #1f6fb2; }
:host([tiles][tl-accent="green"]) { --accent: #297247; }
:host([tiles][tl-accent="rose"]) { --accent: #b2456a; }
:host([tiles][dark]) {
  --bg: #0c0f14; --surface: #12171e; --surface-solid: #12171e; --line: rgba(255,255,255,.08); --fg: #e9edf2; --fg-2: #c3cad4; --fg-3: #aeb7c4;
  --accent: #e8a33d; --glass: #12171e; --glass-strong: #161c25; --tile-line: #1f2836;
}
:host([tiles]) .card, :host([tiles]) .chip, :host([tiles]) .fchip, :host([tiles]) .toast {
  background: var(--surface) !important; border: 1px solid var(--tile-line) !important; box-shadow: none; }
:host([tiles]) .card { border-radius: 16px !important; }
:host([tiles]) .sheet { background: var(--surface-solid); }
:host([tiles]) .head h1, :host([tiles]) .floor h2 { font-family: var(--font-display); text-transform: uppercase; letter-spacing: .01em; font-weight: 700; }
:host([tiles]) .head h1 { font-size: var(--fs-3xl); }
:host([tiles]) .floor h2 { font-size: var(--fs-2xl); font-weight: 600; }
:host([tiles]) .label { letter-spacing: 0; }
:host([tiles]) .e-big { line-height: 1.25; }
:host([tiles]) .room-temp, :host([tiles]) .fact .huge, :host([tiles]) .e-big, :host([tiles]) .e-mid, :host([tiles]) .unit-temps b, :host([tiles]) .rs-v b,
:host([tiles]) .stepper output { font-family: var(--font-display); letter-spacing: 0; }
:host([tiles]) .fchip.run { background: color-mix(in srgb, var(--accent) 22%, var(--surface)) !important; border-color: color-mix(in srgb, var(--accent) 55%, transparent) !important; }
:host([tiles]) .hero { display: grid; gap: 8px; }
:host([tiles]) .hero h2 { margin: 0; font: 700 clamp(3rem, 7.5vw, 5.5rem)/.92 var(--font-display); text-transform: uppercase; }
:host([tiles]) .hero h2 button { font: inherit; text-transform: inherit; letter-spacing: inherit; text-align: left; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; }
@media (hover: hover) { :host([tiles]) .hero h2 button:hover { color: var(--accent); } }
:host([tiles]) .hero p { margin: 0; font-size: var(--fs-l); color: var(--fg-2); }
:host([tiles]) .status > .chip { display: none; }  /* outside, mode and status are in the headline; the function pills stay */
/* the unit: its four air temperatures as tiles instead of the drawn picture */
:host([tiles]) svg.diagram { margin: 4px 0 12px; overflow: hidden; }
:host([tiles]) svg.diagram .t-small, :host([tiles]) svg.diagram .dg-end, :host([tiles]) svg.diagram .f-cls, :host([tiles]) svg.diagram .dg-meas { display: none; }
:host([tiles]) .unit-temps { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); }
@media (max-width: 600px) { :host([tiles]) .unit-temps { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
:host([tiles]) .unit-temps div { background: var(--rt, var(--line)); border: 1px solid var(--tile-line); padding: 14px; }
:host([tiles]) .unit-temps b { font-size: var(--fs-4xl); font-weight: 700; }
@media (min-width: 601px) {
  :host([tiles]) .top > .card:first-child, :host([tiles]) .unit-tap { display: flex; flex-direction: column; }
  :host([tiles]) .unit-tap { flex: 1; }
  :host([tiles]) .unit-temps { flex: 1; grid-template-columns: repeat(2, minmax(0, 1fr)); grid-auto-rows: minmax(96px, 1fr); }
  :host([tiles]) .unit-temps div { display: flex; flex-direction: column; justify-content: space-between; }
}
/* rooms: a row to swipe through, each tile in its own temperature; the tapped one grows and shows - and + */
:host([tiles]) .rooms { display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x proximity; scroll-padding: 6px; padding: 6px 6px 10px; margin: -4px -4px 0; scrollbar-width: thin; }
:host([tiles]) .rooms > .room { flex: 0 0 var(--tile-w); scroll-snap-align: start; background: var(--rt, var(--surface)) !important; min-height: var(--tile-h);
  display: flex; flex-direction: column; justify-content: space-between; transition: flex-basis 260ms cubic-bezier(.22,1,.36,1), opacity 200ms ease-out; }
:host([tiles]) .rooms > .room.open { flex-basis: 300px; border: 2px solid var(--accent) !important; }
:host([tiles]) .rooms:has(.open) > .room:not(.open) { opacity: .7; }
:host([tiles]) .room .state { display: none; }
:host([tiles]) .room-temp { font-size: var(--tile-num); font-weight: 700; line-height: 1; }
:host([tiles]) .room:not(.open) .rs-btn { display: none; }
:host([tiles]) .room.open .room-name .nm::after { content: " ›"; color: var(--accent); }
:host([tiles]) .room:not(.open) .room-step { justify-content: flex-start; margin-top: 6px; }
:host([tiles]) .room:not(.open) .rs-v { display: flex; gap: 6px; align-items: baseline; }
:host([tiles]) .room:not(.open) .rs-v b { font: 600 var(--fs-s)/1.2 var(--font); }
:host([tiles]) .room .rs-btn { width: 48px; height: 48px; }
/* wide screens: the tabs as a bar on the left */
@media (min-width: 821px) {
  :host([tiles]) .page { max-width: 1320px; grid-template-columns: 176px minmax(0, 1fr); column-gap: 36px; align-items: start; }
  :host([tiles][kiosk]) .page { max-width: none; align-items: stretch; }  /* the wall tablet fills its screen */
  :host([tiles]) .page > .head { grid-row: 1 / span 20; position: sticky; top: 20px; flex-direction: column; align-items: stretch; gap: 26px; }
  :host([tiles]) .page > :not(.head) { grid-column: 2; }
  :host([tiles]) .page > .head { flex-wrap: nowrap; }
  :host([tiles]) .head h1 { margin: 0; flex-wrap: wrap; }
  :host([tiles]) .h-unit { flex: 0 1 auto; max-width: 100%; margin-left: 0; padding-left: 0; }  /* the unit's name below: the column is narrow */
  :host([tiles]) .tabs { flex-direction: column; background: transparent; padding: 0; gap: 6px; }
  :host([tiles]) .tabs button { display: flex; align-items: center; gap: 12px; height: 46px; padding: 0 14px; border-radius: 10px; border: 1px solid transparent;
    font-size: var(--fs-xs); text-align: left; color: var(--fg-2); }
  :host([tiles]) .tabs button[aria-selected="true"] { border-color: var(--accent); color: var(--accent); background: transparent; box-shadow: none; }
  :host([tiles]) .tabs svg { display: block; width: 20px; height: 20px; }
}
@media (prefers-reduced-motion: reduce) { :host([tiles]) .rooms > .room { transition: none; } }
:host([tiles][dark][tl-accent="blue"]) { --accent: #5da2dc; }
:host([tiles][dark][tl-accent="green"]) { --accent: #6cc08b; }
:host([tiles][dark][tl-accent="rose"]) { --accent: #e58ba6; }
/* all rooms in a grid instead of a row to swipe; an opened room takes two columns where there are two */
:host([tiles][tl-layout="grid"]) .rooms { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, var(--tile-w)), 1fr)); overflow: visible; }
/* two in a row on a phone: the opened tile keeps its width, so its − and + are the size of the other looks' */
@media (max-width: 420px) {
  :host([tiles][tl-layout="grid"]:not([rm-small])) .room.open { padding-inline: 8px; } :host([tiles][tl-layout="grid"]:not([rm-small])) .room.open .room-step { gap: 0; }
  :host([tiles][tl-layout="grid"]:not([rm-small])) .room.open .rs-btn { width: 38px; height: 38px; } :host([tiles][tl-layout="grid"]:not([rm-small])) .room.open .rs-v small { letter-spacing: -.02em; }
}
@media (min-width: 601px) { :host([tiles][tl-layout="grid"]) .rooms > .room.open { grid-column: span 2; } }
/* one line for every row of a list: when, what and how much each in a column of their own */
@supports (grid-template-columns: subgrid) {
  @media (min-width: 481px) {
    .fl-list { grid-template-columns: auto minmax(0, 1fr) auto; column-gap: 14px; }
    .fl-list li, .ch-list li { grid-column: 1 / -1; grid-template-columns: subgrid; }
  }
}
/* the same steps in every card: title, line below it, content */
.e-card > .sub { margin-bottom: 0; }
.e-card > .fl-list, .e-card > .ms-grid { margin-top: 0; }
.e-card > .ms-all { margin-top: 0; padding-top: 2px; }
.fl-dur, .ch-src { text-align: right; }
#e-run { margin-top: 6px; }
/* room tiles with a symbol are as tall as those without */
.room-name { min-height: 26px; }
/* the rooms as one line each (Settings, Look): name and temperature left, - and + right; no tile to open first on the tile wall */
:host([rm-small]) #floors { --tile-w: 290px; }
:host([rm-small]) .rooms, :host([tiles][rm-small][tl-layout]) .rooms { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 290px), 1fr)); gap: 8px 12px; overflow: visible; }
:host([rm-small]) .rooms > .room { display: grid; grid-template-columns: minmax(0, 1fr) auto auto; column-gap: 8px; align-items: center; min-height: 0; padding: 8px 10px 8px 16px; }
:host([rm-small]) .room-name { display: contents; } :host([rm-small]) .room-name .nm { grid-area: 1 / 1; align-self: end; } :host([rm-small]) .room-name .icons { grid-area: 1 / 2 / 3 / 3; }
:host([rm-small]) .room-temp { grid-area: 2 / 1; align-self: start; margin: 0; font: 500 var(--fs-s)/1.35 var(--font); letter-spacing: 0; color: var(--fg-2); }
:host([rm-small]) .room-temp small { font-weight: inherit; }
:host([rm-small]) .room .room-step { grid-area: 1 / 3 / 3 / 4; margin: 0; gap: 2px; }
:host([rm-small]) .rs-v { min-width: 48px; } :host([rm-small]) .rs-v small { display: none; }
:host([tiles][rm-small]) .room:not(.open) .rs-btn { display: block; width: 44px; height: 44px; }
:host([tiles][rm-small]) .room:not(.open) .rs-v { display: grid; }
:host([rm-small]) .dk-chan { grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr)); }
:host([rm-small]) .dk-ch { grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 4px 14px; padding: 8px 12px; }
:host([rm-small]) .dk-ch-nm { grid-area: 1 / 1; justify-content: flex-start; } :host([rm-small]) .dk-ch-t { grid-area: 2 / 1; font-size: 17px; white-space: nowrap; } :host([rm-small]) .dk-sl { display: none; }
:host([rm-small]) .dk-ch-step { grid-area: 1 / 2 / 3 / 3; grid-template-columns: 40px 40px; }
:host([rm-small][editing]) :is(.room, .dk-ch) > .ed-tools { left: auto; right: 10px; top: 50%; bottom: auto; width: auto; gap: 4px; transform: translateY(-50%); }  /* where - and + are: the name stays readable */
.tank-cap { fill: var(--fg-2); }
/* a wide hot water card (alone in its row, by its own width): facts, target and the T300's values beside the tank */
.w-lay { display: contents; }
@container (min-width: 660px) {
  #water .w-lay { display: grid; grid-template-columns: auto minmax(0, 1fr); column-gap: 24px; row-gap: 18px; align-content: center; margin-top: 14px; }
  #water .a-body { display: contents; }
  :host(:not([x])) #water .tankA { width: 118px; height: 260px; margin-right: 150px; grid-row: 1 / span 3; align-self: center; }
  :host(:not([x])) #water .a-facts { grid-column: 2; padding-left: 0; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: start; align-self: end; gap: 20px; }
  :host(:not([x])) #water #w-temp { display: block; } :host(:not([x])) #water .w-mid-l, :host(:not([x])) #water .w-dot { display: inline; }
  #water .water-set { grid-column: 2; margin-top: 0; }
  :host(:not([x])) #water .w-chips { grid-column: 2; margin-top: 0; gap: 8px; align-self: start; grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@container (min-width: 1000px) { :host(:not([x])) #water .w-chips { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
@container (min-width: 1200px) {  /* the target in one line with the facts */
  #water .w-lay { grid-template-columns: auto minmax(0, 1fr) auto; row-gap: 26px; }
  :host(:not([x])) #water .tankA { grid-row: 1 / span 2; }
  :host(:not([x])) #water .a-facts .huge { font-size: var(--fs-4xl); }
  #water .water-set { grid-column: 3; grid-row: 1; align-self: center; border-top: 0; padding-top: 0; }
  :host(:not([x])) #water .w-chips { grid-column: 2 / -1; }
}
/* folded by the user ("Show less"): the values that matter and the switch; the picture, the tank and the T300's values go */
.opens.fold { display: flex; width: fit-content; margin: 6px auto -10px; color: var(--fg-2); font-size: var(--fs-s); }
.fold svg.chev-s { transform: rotate(90deg); } .fold[aria-expanded="true"] svg.chev-s { transform: rotate(-90deg); }
@media (hover: hover) { :host .opens.fold:hover { color: var(--accent); } }
:host([editing]) .opens.fold { display: none; }
#unit-card.folded svg.diagram, #water.folded .tankA, #water.folded #w-chips, #water.folded #w-t3-line { display: none; }
#water.folded:has(:is(#w-liters-wrap, #w-shower-wrap):not([hidden])) .fact:nth-child(3) { display: none; }  /* without litres and minutes the temperature stays */
:host(:not([x])) #water.folded #w-temp { display: block; }
#water.folded .a-body { display: block; margin-top: 14px; }
:host(:not([x])) #water.folded .a-facts { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; padding: 0 0 6px; }
@container (min-width: 660px) {  /* alone in its row: the target beside the numbers */
  #water.folded .w-lay { grid-template-columns: minmax(0, 1fr) auto; }
  :host(:not([x])) #water.folded .a-body { display: contents; } :host(:not([x])) #water.folded .a-facts { grid-column: 1; align-self: center; }
  :host(:not([x])) #water.folded .water-set { grid-column: 2; grid-row: 1; align-self: center; border-top: 0; padding-top: 0; }
}
@media (max-width: 600px) { #unit-card.folded .unit-chips, #unit-card.folded .unit-temps div:nth-child(1), #unit-card.folded .unit-temps div:nth-child(4) { display: none; } }
@media (min-width: 601px) {
  :host(:not([tiles]):not([desk])) #unit-card.folded .unit-temps { position: static; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
  :host(:not([tiles]):not([desk])) #unit-card.folded .unit-temps div { position: static; text-align: left; }
  :host([tiles]) #unit-card.folded .unit-temps { flex: none; grid-template-columns: repeat(4, minmax(0, 1fr)); margin-bottom: 12px; }
}
.e-tbl .nar { display: none; }
/* phones: the whole table of months fits (the defrosts' energy only where there is room), and no label is cut off */
@media (max-width: 600px) {
  #e-mon .e-tbl th, #e-mon .e-tbl td { padding-inline: 5px 0; } #e-mon .e-tbl th { vertical-align: top; } #e-mon .e-tbl th:first-child, #e-mon .e-tbl td:first-child { padding-left: 0; } #e-mon .wide { display: none; } #e-mon .nar { display: block; }
  .unit-chips .chip { padding-inline: 12px; } .unit-chips .cl { letter-spacing: -.01em; } :host([tiles]) .unit-chips .cl { letter-spacing: -.035em; }
  .unit-chips #ch-hp { padding-right: 28px; } .unit-chips #ch-hp .chev { right: 6px; } .unit-chips .hp-comp { white-space: nowrap; letter-spacing: -.02em; }
}
@media (max-width: 374px) { #e-mon .e-tbl th, #e-mon .e-tbl td { padding-left: 4px; letter-spacing: -.01em; } .unit-chips .chip { padding-inline: 10px; } .unit-chips .cl { letter-spacing: -.035em; overflow: visible; } .hp-ice-row { gap: 4px; letter-spacing: -.03em; white-space: nowrap; } }
/* the heat pump's sheet: the details in folds, the key figure on the closed line */
.hps-folds { margin-top: 18px; border-bottom: 1px solid var(--line); }
.hps-more { border-top: 1px solid var(--line); } .hps-more[open] { padding-bottom: 16px; }
.hps-more summary { display: flex; align-items: center; gap: 10px; min-height: 48px; cursor: pointer; list-style: none; font-weight: 600; } .hps-more summary::-webkit-details-marker { display: none; }
.hps-more summary b { margin-left: auto; font-size: var(--fs-s); font-weight: 500; color: var(--fg-2); }
.hps-more summary::after { content: "›"; color: var(--fg-3); font-size: var(--fs-l); transition: transform 160ms ease; } .hps-more[open] summary::after { transform: rotate(90deg); }
.hps-more .hps-h:first-of-type { margin-top: 6px; }
@media (hover: hover) { .hps-more summary:hover span { color: var(--accent); } }
@media (prefers-reduced-motion: reduce) { .hps-more summary::after { transition: none; } }
@media (min-width: 521px) { .hpg .v { font-size: var(--fs-l); } .hpg button { align-self: stretch; align-content: start; display: grid; justify-items: center; } }
/* the forecast: on a phone "COP" once above its row, not in each of the seven columns */
.ol-days { grid-template-rows: repeat(7, auto); row-gap: 0; } .ol-day { grid-row: 1 / -1; grid-template-rows: subgrid; } .ol-day > * { margin-top: 3px; }
.ol-day:nth-child(1) { grid-column: 1; } .ol-day:nth-child(2) { grid-column: 2; } .ol-day:nth-child(3) { grid-column: 3; } .ol-day:nth-child(4) { grid-column: 4; } .ol-day:nth-child(5) { grid-column: 5; } .ol-day:nth-child(6) { grid-column: 6; } .ol-day:nth-child(7) { grid-column: 7; }
.ol-cop { grid-row: 6; } .ol-thaw { grid-row: 7; } .ol-cap { display: none; }
@media (max-width: 600px) { .ol-k { display: none; } .ol-cap { display: block; grid-column: 1 / -1; grid-row: 5; margin-top: 6px; padding-top: 4px; border-top: 1px solid var(--line); font-size: var(--fs-xs); color: var(--fg-2); } }
/* wide pages: the floors share a line while they fit */
@container page (min-width: 760px) {
  #floors { display: flex; flex-wrap: wrap; gap: 20px 24px; } #floors > .ed-bar { flex: 1 0 100%; }
  #floors > .floor { min-width: 0; align-content: start; flex: var(--n, 1) 1 calc(var(--n, 1) * (var(--tile-w, 168px) + 12px) - 12px); }
  /* the switch for all panels and the history: under the rooms, not between two floors' headings */
  .floor-head { display: contents; } .floor > .rooms { order: 1; } .floor-acts { order: 2; justify-self: start; justify-content: flex-start; margin-top: 4px; }
}
/* fingers: small buttons and links take a tap 44px high, without looking bigger */
@media (pointer: coarse), (max-width: 600px) {
  .link, .edit-btn, .c-chip, #demo-link, .ch-back, #e-cost-link { position: relative; }
  .link::after, .edit-btn::after, .c-chip::after, #demo-link::after, .ch-back::after, #e-cost-link::after {
    content: ""; position: absolute; left: -4px; right: -4px; top: 50%; height: 44px; transform: translateY(-50%); }
  .hs-nav button, .e-nav button { position: relative; }
  .close::after, .hs-nav button::after, .e-nav button::after, .row > .switch::before { content: ""; position: absolute; left: 50%; top: 50%; width: 44px; height: 44px; transform: translate(-50%, -50%); }
  .hs-nav button::after, .e-nav button::after { width: calc(100% + 2px); }  /* neighbours: only higher */
  .seg button, .rleg, .sv-one .stepper button, button.chip:not(.c-chip) { position: relative; }
  .seg button::after, .rleg::after, .sv-one .stepper button::after, button.chip:not(.c-chip)::after { content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 44px; transform: translateY(-50%); }
  .sv-one .stepper button::after { left: -5px; right: -5px; }
  .yr-dots { gap: 0; } .yr-dots button { width: 26px; height: 44px; }
  input[type="date"], input[type="time"], input[type="datetime-local"] { min-height: 44px; }
  .hs-nav span, .e-nav { gap: 8px; }
  #mode button { min-height: 44px; }
}
`;
const FAN_BLADES = '<path d="M0-12C4-12 5-4 0 0-5-4-4-12 0-12ZM12 0C12 4 4 5 0 0 4-5 12-4 12 0ZM0 12C-4 12-5 4 0 0 5 4 4 12 0 12ZM-12 0C-12-4-4-5 0 0-4 5-12 4-12 0Z" fill="var(--fg-2)"/>';
const FAN = '<circle r="12" fill="var(--surface-solid)" stroke="var(--line)"/><path d="M0-8C3-8 4-3 0 0 -4-3-3-8 0-8ZM8 0C8 3 3 4 0 0 3-4 8-3 8 0ZM0 8C-3 8-4 3 0 0 4 3 3 8 0 8ZM-8 0C-8-3-3-4 0 0-3 4-8 3-8 0Z" fill="var(--fg-2)"/>';
const FLAME = '<path d="M14 0C20 12 28 16 26 28 24 37 4 37 2 28 0 19 8 14 14 0Z" fill="var(--flame)"/><path d="M14 13C16 19 21 22 19 28 18 32 10 32 9 28 8 23 13 20 14 13Z" fill="#ffd166"/>';
const CHEV_S = '<svg class="chev-s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';
const CHART = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M7 15l4-5 3 3 5-7"/></svg>';
// the edit mode: which sections of the start page show, and in which order
const ICON = d => `<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const PENCIL = ICON('<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>');
const EYE = ICON('<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>');
const EYE_OFF = ICON('<path d="M3 3l18 18"/><path d="M10.6 5.1Q11.3 5 12 5c6.5 0 10 7 10 7a17 17 0 0 1-3.2 4.2M6.6 6.6C3.8 8.4 2 12 2 12s3.5 7 10 7a9.7 9.7 0 0 0 5.4-1.6"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>');
const ARROW_UP = ICON('<path d="M12 19V5M6 11l6-6 6 6"/>'), ARROW_DOWN = ICON('<path d="M12 5v14M6 13l6 6 6-6"/>');
const ARROW_LEFT = ICON('<path d="M19 12H5M11 6l-6 6 6 6"/>'), ARROW_RIGHT = ICON('<path d="M5 12h14M13 6l6 6-6 6"/>');
const ROD_ICON = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h3l2-5 3 10 3-10 3 10 2-5h2"/></svg>';
const CHECK = ICON('<path d="M5 12.5l4.5 4.5L19 7.5"/>'), ALERT = ICON('<path d="M12 5v8M12 18.5v.01"/>');
const PIN = ICON('<path d="M12 17v5M9 3h6l-1 7 3 3v2H7v-2l3-3z"/>');
const MS_SHOWN = 4;  // the milestones shown until "show all" (the newest first)
const FL_SHOWN = 3;  // faults shown in the review before "show all"
const E_BLOCKS = ["yr", "out", "ms", "house", "chart", "flow", "cost", "rod", "now", "run", "rec", "mon", "units"];  // the energy tab's sections (shown or hidden)
const BLOCKS = ["unit", "water", "rooms"];  // these can be moved; the status row stays on top
const SEEN_KEY = "proxon_control_seen";  // the last "New in version X" the user saw (frontend/set_user_data)
const WHATS_NEW = ["2.0"];  // versions (major.minor) that tell what's new once
const TOUR_KEY = "proxon_control_tour";
// what's new: shown once as a short tour (each one at its place, or skipped); [id, tab, element, settings section]. The ids a
// user has seen are kept in the frontend data; a new feature gets a line here and its texts under news.items
const NEWS = [["warm", "home", "floors"], ["mold", "settings", "ah-mold", "mold"], ["rooms", "home", "floors"], ["review", "review", "tab-review"], ["energy", "energy", "e-grid"], ["kiosk", "settings", "k-open", "look"], ["t300", "settings", "out-T300DisplayStandby", "water"], ["faults", "review", "e-fl-card"], ["bypass", "settings", "out-BypassMinFrischluft", "vent"], ["flow", "energy", "e-flow-card"], ["changes", "review", "e-ch-card"], ["rpcopy", "settings", "ah-rplan", "rplan"], ["quick", "home", "qa"], ["snap", "settings", "snap-save", "data"], ["fx", "review", "e-ch-card"], ["fwlog", "review", "e-fw-card"], ["cooldew", "settings", "ah-cooldew", "cooldew"], ["outage", "settings", "snap-save", "data"], ["outdoor", "home", "unit-card"], ["dknav", "home", "dk-nav"], ["find", "settings", "sa-q"], ["why", "home", "unit-card"], ["wlog", "review", "e-wl-card"], ["runs", "home", "unit-card"], ["trial", "review", "e-tr-card"], ["trialn", "review", "e-tr-card"], ["relief", "settings", "look-look", "look"], ["accent", "settings", "look-relief_accent", "look"], ["roomcard", "home", "floors"], ["ktank", "settings", "k-open", "look"], ["quickall", "home", "qa"], ["quickcard", "home", "qa"], ["quicktell", "settings", "qa-add", "quick"], ["legcheck", "settings", "ah-legcheck", "legcheck"], ["marks", "home", "floors"], ["units", "home", "h-title"], ["unitsw", "home", "h-unit"], ["activity", "home", "status"], ["pause", "settings", "ps-card", "auto"], ["cmpunits", "energy", "e-units-card"], ["roomrow", "home", "floors"], ["roomsize", "settings", "look-rooms_size", "look"], ["cardmode", "home", "floors"], ["co2own", "home", "unit"], ["simpleset", "settings", "simple-go", "look"], ["fold", "home", "unit-fold"], ["linkq", "settings", "link-row", "conn"], ["report", "settings", "report-copy", "conn"], ["resend", "settings", "set-AnfragenWiederholen", "conn"], ["trip", "settings", "set-UrlaubGeplant", "holiday"]];
const NEWS_KEY = "proxon_control_news";
let LOADED_BUILD = null;  // the build of this script (the first one the page saw): another one later means an update  // the tour was taken (frontend/set_user_data)
// the tour's stops: the tab and the section (left out when the look doesn't show it)
const TOUR = [["home", "status"], ["home", "floors"], ["home", "unit-card"], ["home", "water"], ["home", "dk-nav"], ["energy", "e-grid"], ["review", "e-yr-card"], ["settings", "tab-settings"], ["home", "qa"], ["home", "edit-btn"]];
const LAYOUT_KEY = "proxon_control_layout";  // saved per Home Assistant user (frontend/set_user_data)
// what leans towards the mouse: tiles and buttons, not the two large cards (unit, hot water), lists, text links and switches
const TILT = ".room, .k-room, .chip, .fchip, .e-card, .yr-teaser, .hpg > button, .stepper button, .close, .tour-next, .sf-lv button, .sf-boost, .dk-btn, .dk-read, .dk-levels button, #e-cmp, #e-csv, #e-prev, #e-next, #hs-prev, #hs-next, #sv-dn, #sv-up";
const PHONE = matchMedia("(max-width: 600px)"), NARROW = matchMedia("(max-width: 350px)");
// what happened on a day, as marks in its history: the picture of each kind; the settings and values that belong to the hot water
const EV_ICONS = {
  temp: '<path d="M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z"/>', vent: '<path d="M3 9h11a2.5 2.5 0 1 0-2.5-2.5M3 13h15a2.5 2.5 0 1 1-2.5 2.5M3 17h7"/>',
  water: '<path d="M12 3.5s6 6.2 6 10.5a6 6 0 0 1-12 0c0-4.3 6-10.5 6-10.5z"/>', fault: '<path d="M12 4 2.8 19.5h18.4zM12 10v4.5M12 17v.1"/>',
  set: '<path d="M4 8h9M17 8h3M4 16h3M11 16h9"/><circle cx="15" cy="8" r="2"/><circle cx="9" cy="16" r="2"/>', filter: '<path d="M4 5h16l-6 7.5V19l-4-2v-4.5z"/>',
};
const EV_SHOWN = 5;
const EV_WATER = ["SollWassertemperatur", "T300Betriebsart", "E-Heizstab", "Soll-E-Heizstab-Temperatur", "Legionellenfunktion", "T300DisplayStandby"];
const WATER_KEYS = /^(Warmwasser|T300|E-Heizstab|Soll-E-Heizstab|SollWasser|Legionell|PVSignal|PVFreigabe|Speicher|Solar|Preis|Boost|Energiemanager|FirmwareT300|Heizstab)/;
const ALERT_POINTS = ["panel", "mold", "cooldew", "bypass", "outage"];  // notices that also count in the health check
const tlBand = () => (PHONE.matches ? 170 : 136);  // a band of "all histories": taller on a phone, its labels are larger there
const PHONE_ORDER = ["rooms", "water", "unit"], WIDE_ORDER = ["rooms", "unit", "water"];  // until the user moves a section: the rooms first
const normLayout = v => {
  const o = v && typeof v === "object" ? v : {}, list = x => (Array.isArray(x) ? x : []);
  const order = [...new Set([...list(o.order).filter(b => BLOCKS.includes(b)), ...BLOCKS])];
  return {
    order,
    moved: !!o.moved || (list(o.order).length > 0 && order.join() !== BLOCKS.join()),  // an order saved before the flag counts
    hide: list(o.hide).filter(b => ["status", "allel", ...BLOCKS].includes(b)),
    rooms: list(o.rooms).filter(Number.isInteger),
    roomOrder: [...new Set(list(o.roomOrder).filter(Number.isInteger))],
    favs: [...new Set(list(o.favs).filter(k => typeof k === "string"))],
    energy: list(o.energy).filter(b => E_BLOCKS.includes(b)),
    fold: list(o.fold).filter(b => ["unit", "water"].includes(b)),  // cards shown short
    simple: !!o.simple,  // the simple view: rooms, hot water and the fan level only
  };
};
// the rooms' lines in the room chart: told apart by colour (and named in the legend below it)
const ROOM_COLORS = ["var(--accent)", "#e8833a", "#5b8def", "#c95fb0", "#d9b13b", "#e05a5a", "#9b7ce0", "#8fae4b", "#a47148", "#7a8899"];
const RADIATOR = '<path d="M5 6v12M9.5 6v12M14 6v12M18.5 6v12M3 8h18M3 16h18" stroke="var(--fg-2)" stroke-width="1.8" fill="none" stroke-linecap="round"/>';
const svgNS = "http://www.w3.org/2000/svg";
const TANK_L = 300;  // the hot-water heat pump T300 holds 300 litres

class ProxonPanel extends HTMLElement {
  constructor() {
    super();
    this._tilt(this.attachShadow({ mode: "open" })); this._glide(this.shadowRoot);
    this._built = false; this._rooms = new Map(); this._fnCards = new Map(); this._pending = new Map();
  }
  set panel(p) { this._panelPath = (p && p.url_path) || "proxon"; this._config = (p && p.config) || {}; this._checkBuild(this._config.build); if (this._hass) this._update(); }
  set narrow(n) { this._narrow = n; if (this._built) setHidden(this.$("menu"), !n); }
  set hass(h) {
    this._hass = h;
    const pc = (h && h.panels && h.panels[this._panelPath || "proxon"]) || null; if (pc && pc.config) this._checkBuild(pc.config.build);
    if (!this._built) { this._build(); this._lang = this.t; }
    else if (this.t !== this._lang) { this._lang = this.t; this._langReload(); }
    this._update();
  }
  // another language chosen in Home Assistant: the texts are set when the page is built, so it loads anew (once per change)
  _langReload() {
    const lang = this._hass.language;
    try { if (sessionStorage.getItem("proxon-lang") === lang) return; sessionStorage.setItem("proxon-lang", lang); } catch (_) { return; }
    this._reload();
  }
  // after an update Home Assistant serves the new script, but an open page keeps the old one: reload once, when the page is
  // in front and nothing is open (a sheet, the tour, the customising); hidden: when it comes back to front
  _checkBuild(b) {
    if (!b) return;
    if (LOADED_BUILD === null) { LOADED_BUILD = b; return; }
    if (b === LOADED_BUILD || this._reloadFor === b) return;
    this._reloadFor = b;
    try { if (sessionStorage.getItem("proxon-reload") === b) return; sessionStorage.setItem("proxon-reload", b); } catch (_) { /* no storage */ }
    const busy = () => this._built && (!this.$("sheet").hidden || !this.$("tour").hidden || this.hasAttribute("editing"));
    const go = () => {
      if (document.hidden) { document.addEventListener("visibilitychange", go, { once: true }); return; }
      if (busy()) { setTimeout(go, 5000); return; }
      if (this._built && this._hass) this._toast(this.t.news.updated);
      setTimeout(() => this._reload(), 1200);
    };
    go();
  }
  _reload() { location.reload(); }
  get t() { return TEXT[(this._hass && this._hass.language || "en").startsWith("de") ? "de" : "en"]; }
  connectedCallback() { if (this._built) this._startAir(); if (this._built && this.hasAttribute("kiosk") && !this._kTimer) this._kTimer = setInterval(() => this._updateKiosk(), 15000); }
  disconnectedCallback() { cancelAnimationFrame(this._air); this._air = 0; clearInterval(this._kTimer); this._kTimer = 0; }

  // ---------- helpers ----------
  $(id) { return this.shadowRoot.getElementById(id); }
  id(key) { return ((this._config || {}).entities || {})[key]; }
  // several units in this Home Assistant: each has its own page (/proxon, /proxon-...), its name then stands in the head
  get _unitPages() { return Object.keys((this._hass && this._hass.panels) || {}).filter(p => /^proxon(-|$)/.test(p) && ((this._hass.panels[p] || {}).config || {}).entities); }
  get _several() { return this._unitPages.length > 1; }
  // another unit's values, read as on its own page (its entities; nothing of what is under way on this page)
  _asUnit(path) {
    if (path === this._panelPath) return this;
    const u = Object.create(this);
    u._config = this._hass.panels[path].config; u._swPending = new Map(); u._pending = new Map(); u._iceSince = 0; u._shSince = 0;
    u._alerts = u._alertList();
    return u;
  }
  // the integration's own actions say which unit is meant
  _own(data) { const e = (this._config || {}).entry_id; return e ? { config_entry_id: e, ...(data || {}) } : data || {}; }
  // an entity's name without the unit's in front of it
  _short(name) { const c = this._config || {}, own = [c.unit, c.device_name, c.name].find(u => u && name.startsWith(`${u} `)); return own ? name.slice(own.length + 1) : name.replace(/^Proxon\s+(Demo\s+)?/, ""); }
  st(key) { const e = this.id(key); return e ? this._hass.states[e] : undefined; }
  num(key) { const s = this.st(key); const v = s ? parseFloat(s.state) : NaN; return Number.isFinite(v) ? v : null; }
  // a duration in hours, whatever unit the user (or Home Assistant's suggestion, e.g. days) shows the sensor in
  hours(key) { const v = this.num(key), u = ((this.st(key) || {}).attributes || {}).unit_of_measurement;
    const f = { s: 1 / 3600, min: 1 / 60, h: 1, d: 24, w: 168 }[u]; return v === null ? null : v * (f === undefined ? 1 : f); }
  fmt(v, d = 1) { return v === null || v === undefined ? "–" : Number(v).toLocaleString(this._hass.language || undefined, { minimumFractionDigits: d, maximumFractionDigits: d }).replace("-", "−"); }
  // an entity's value as text: Home Assistant's own, with a minus sign; speeds, ppm, watts and percent without decimals
  _said(st) {
    const unit = (st.attributes || {}).unit_of_measurement || "", v = String(st.state).trim();
    if (["rpm", "ppm", "W", "%"].includes(unit) && v !== "" && Number.isFinite(Number(v))) return `${this.fmt(Number(v), 0)} ${this._unitText(unit)}`;
    return (this._hass.formatEntityState ? this._hass.formatEntityState(st) : `${st.state} ${unit}`.trim()).replace(/^-(?=\d)/, "−");
  }
  _unitText(u) { return u === "rpm" ? this.t.dk.rpm : u; }
  // an action of an entity; a failure (e.g. "solar surplus needs a sensor") is shown in the page's own toast, like its
  // other hints, instead of Home Assistant's; the caller only puts its view back
  call(domain, service, data) {
    return this._hass.callService(domain, service, domain === "proxon_control" ? this._own(data) : data, undefined, false).catch(async err => {
      this._toast(await this._errorText(err, domain, service), null);
      throw err;
    });
  }
  async _errorText(err, domain, service) {
    const e = err || {};
    if (e.translation_domain && e.translation_key && this._hass.loadBackendTranslation) {
      try {
        const text = (await this._hass.loadBackendTranslation("exceptions", e.translation_domain))(
          `component.${e.translation_domain}.exceptions.${e.translation_key}.message`, e.translation_placeholders);
        if (text) return text;
      } catch (_) { /* fall back to the message the server sent */ }
    }
    return e.message || fill(this.t.failed, { a: `${domain}.${service}` });
  }
  moreInfo(entityId) { this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true })); }

  // ---------- build once ----------
  _build() {
    this._built = true;
    const t = this.t;
    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <div class="page">
        <header class="head">
          <h1><button class="menu" id="menu" aria-label="Menu" ${this._narrow ? "" : "hidden"}><svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button><span id="h-title">${t.home}</span><button class="h-unit" id="h-unit" hidden aria-haspopup="dialog"><span id="h-unit-n"></span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10l5 5 5-5"/></svg></button></h1>
          <div class="tabs" role="tablist"><button role="tab" id="tab-home" aria-selected="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/></svg>${t.home}</button><button role="tab" id="tab-energy" aria-selected="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></svg>${t.energy}</button><button role="tab" id="tab-review" aria-selected="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 7v5l3 2"/></svg>${t.review}</button><button role="tab" id="tab-settings" aria-selected="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h10M18 7h2M4 17h2M10 17h10M16 4.5v5M8 14.5v5"/></svg>${t.settings}</button></div>
          <button class="chip soft pill-btn edit-btn" id="edit-btn" aria-pressed="false">${PENCIL}${t.edit}</button>
        </header>
        <div class="demo" id="demo" role="note" hidden><span>${t.demo}</span><a href="/config/integrations/integration/proxon_control" id="demo-link">${t.demoLink}</a></div>
        <div class="demo pausebar" id="pausebar" role="status" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/></svg><span id="pause-t"></span><button class="chip soft" id="pause-go">${t.ps.go}</button></div>
        <div class="offline" id="offline" role="status" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 3l18 18M8.5 16.5a5 5 0 0 1 7 0M5 13a10 10 0 0 1 5-2.7M19 13a10 10 0 0 0-2-1.5M2 8.8a15 15 0 0 1 4.2-2.6M22 8.8A15 15 0 0 0 11 5"/><circle cx="12" cy="20" r="1"/></svg><span id="offline-t"></span></div>
        <div class="kiosk" id="kiosk">
          <section class="card k-main"><div class="k-time num" id="k-time"></div><div class="k-date" id="k-date"></div>
            <div class="k-line" id="k-line"></div><div class="k-sub num" id="k-sub"></div>
            <div class="k-foot"><button class="link" id="k-full">${t.kiosk.full}</button><a class="link" id="k-exit" href="?">${t.kiosk.exit}</a></div></section>
          <div class="k-side">
            <section class="card k-box"><span class="label">${t.kiosk.fan}</span><div class="k-row"><button class="k-btn" id="k-dn" aria-label="${t.kiosk.less}">−</button>
              <output class="k-lv num" id="k-lv">–</output><button class="k-btn" id="k-up" aria-label="${t.kiosk.more}">+</button></div><span class="k-note" id="k-fan-note"></span></section>
            <section class="card k-box" id="k-water"><span class="k-tank" id="k-tank" aria-hidden="true"><i id="k-fill"></i></span><span class="label">${t.kiosk.water}</span><b class="k-big num" id="k-min"></b><div class="k-row" id="k-rod-row"><button class="k-btn k-tog" id="k-rod" aria-pressed="false">${t.kiosk.rod}</button></div>
              <span class="k-note num" id="k-water-note"></span></section>
            <section class="card k-box" id="k-air"><span class="label" id="k-air-h">${t.kiosk.air}</span><div class="k-row"><button class="k-btn k-tog" id="k-boost" aria-pressed="false">${t.kiosk.boost}</button>
              <button class="k-btn k-tog" id="k-party" aria-pressed="false">${t.kiosk.party}</button></div><div class="k-qa" id="k-qa" hidden></div></section>
          </div>
          <div class="k-rooms" id="k-rooms"></div>
        </div>
        <div class="view" id="v-home">
        <div class="ed-banner" id="ed-banner" role="region" aria-label="${t.edit}"><span id="ed-hint">${t.editHint}</span>
          <span class="ed-banner-acts"><button class="link" id="ed-simple">${t.simple.on}</button><button class="link" id="ed-reset">${t.editReset}</button><button class="chip soft pill-btn" id="ed-done">${t.editDone}</button></span></div>
        <div class="alerts" id="alerts" role="region" aria-label="${t.al.label}" hidden></div>
        <div class="card ed-empty" id="ed-empty" hidden><span>${t.editEmpty}</span><button class="link" id="ed-empty-btn">${PENCIL}${t.edit}</button></div>
        <div class="hero" id="hero"><h2><button id="hero-h" aria-haspopup="dialog"></button></h2><p class="num" id="hero-sub"></p></div>
        <div class="status" id="status">
          <span class="chip" id="c-out-wrap">${t.outside} <b class="num" id="c-out">–</b></span>
          <button class="chip c-chip" id="c-chip" aria-haspopup="dialog"><span class="c-ico" id="c-dot" aria-hidden="true"></span><b id="c-ok">${t.ok}</b><span id="c-op">–</span></button>
        </div>
        <section class="card simple-fan" id="simple-fan" aria-label="${t.simple.fan}"><span class="label">${t.simple.fan}</span>
          <div class="sf-row"><div class="sf-lv" role="group" aria-label="${t.simple.fan}">${[1, 2, 3, 4].map(n => `<button data-n="${n}" aria-pressed="false">${n}</button>`).join("")}</div>
          <button class="sf-boost" id="sf-boost" aria-pressed="false">${t.simple.boost}</button></div><p class="hint" id="sf-auto" hidden>${t.simple.auto}</p></section>
        <section class="qa" id="qa" aria-label="${t.qa.title}" hidden><div class="qa-row" id="qa-row"></div></section>
        <section class="favs" id="favs" aria-label="${t.blocks.favs}"><div class="fav-list" id="fav-list"></div><p class="hint fav-none" id="fav-none">${t.favNone}</p></section>
        <div class="desk" id="desk" hidden>
          <div class="dk-f dk-bar" id="dk-bar">
            <button class="dk-stat" data-k="AktuellerBetrieb"><i class="led" id="dk-op-led"></i>${t.dk.op} <b id="dk-op">–</b></button>
            <button class="dk-stat" data-k="Stoerung"><i class="led" id="dk-fault-led"></i>${t.dk.fault} <b id="dk-fault">–</b></button>
            <button class="dk-stat" data-k="FilterRestStunden" id="dk-filter-wrap"><i class="led" id="dk-filter-led"></i>${t.dk.filter} <b class="dk-n" id="dk-filter">–</b></button>
            <button class="dk-stat" id="dk-health"><i class="led" id="dk-health-led"></i>${t.hc.title}</button>
            <button class="dk-stat" data-k="T3Frischluft">${t.dk.outside} <b class="dk-n" id="dk-out">–</b></button>
          </div>
          <nav class="dk-nav" id="dk-nav" aria-label="${t.dk.jump}">${[["unit", t.dk.unit], ["air", t.dk.air], ["water", t.dk.water], ["rooms", t.rooms]].map(([k, n]) =>
            `<button data-go="${k}">${n}</button>`).join("")}</nav>
          <div class="dk-pages" id="dk-pages">
            <section class="dk-f dk-air" id="dk-air" aria-label="${t.dk.air}">
              <div class="dk-head"><span class="dk-k">${t.dk.air}</span><span class="dk-k dk-n" id="dk-air-sub" style="color: var(--dk-air)"></span></div>
              ${[["T7Abluft", "extract"], ["T1Zuluft", "supply"], ["T3Frischluft", "fresh"], ["T4Fortluft", "exhaust"]].map(([k, n]) =>
                `<button class="dk-read" data-k="${k}"><span class="dk-k">${t.dk[n]}</span><span class="v" id="dk-v-${k}">–</span><span class="dk-scale"><i id="dk-s-${k}"></i></span></button>`).join("")}
              <div><div class="dk-k" style="margin-bottom: 8px">${t.dk.level}</div><div class="dk-levels" id="dk-levels">${[1, 2, 3, 4].map(n => `<button data-n="${n}" aria-pressed="false">${n}</button>`).join("")}</div></div>
              <button class="dk-btn" id="dk-boost" aria-pressed="false">${t.dk.boost}<span><small class="dk-n" id="dk-boost-left"></small> <i class="led" id="dk-boost-led"></i><i class="dk-sw"></i></span></button>
              <button class="dk-btn" id="dk-vent" aria-haspopup="dialog">${t.ventilation}<span aria-hidden="true">›</span></button>
              <div class="dk-bars">
                <div class="dk-hbar" id="dk-co2-wrap">CO₂<span><i id="dk-co2-bar"></i></span><b class="dk-n" id="dk-co2">–</b></div>
                <div class="dk-hbar" id="dk-hum-wrap">${t.dk.hum}<span><i id="dk-hum-bar"></i></span><b class="dk-n" id="dk-hum">–</b></div>
                <div class="dk-hbar" id="dk-rec-wrap">${t.dk.rec}<span><i id="dk-rec-bar" style="background: var(--dk-ok)"></i></span><b class="dk-n" id="dk-rec">–</b></div>
              </div>
            </section>
            <section class="dk-f dk-unit" id="dk-unit" aria-label="${t.dk.unit}">
              <div class="dk-over" id="dk-over">
                <span data-k="DrehzahlKompressor">${t.dk.hp}<b id="dk-hp">–</b></span>
                <span data-k="LeistungGesamt" id="dk-pw-wrap">${t.dk.power}<b class="dk-n" id="dk-pw">–</b></span>
                <span data-k="T13Kompressor" id="dk-hot-wrap">${t.dk.hot}<b class="dk-n" id="dk-hot">–</b></span>
                <span data-k="Vereisung" id="dk-ice-wrap">${t.ice}<b class="dk-n" id="dk-ice">–</b></span>
                <span data-k="DruckVerdampfer" id="dk-suc-wrap">${t.dk.suc}<b class="dk-n" id="dk-suc">–</b></span>
                <span data-k="Bypass">${t.dk.bypass}<b id="dk-by">–</b></span>
              </div>
            </section>
            <section class="dk-f dk-water" id="dk-water" aria-label="${t.dk.water}">
              <div class="dk-head"><span class="dk-k">${t.dk.water}</span><span class="dk-k" id="dk-w-state" style="display: inline-flex; gap: 6px; align-items: center"><i class="led" id="dk-w-led"></i><span id="dk-w-st"></span></span><button class="dk-btn dk-hist" id="dk-t3" aria-haspopup="dialog" hidden>${t.t3.open}<span aria-hidden="true">›</span></button></div>
              <div class="dk-gauge">
                <button class="dk-tube" data-k="WarmwasserIstTemperatur" aria-label="${t.dk.mid}">
                  ${[20, 40, 60, 80].map(b => `<span class="tick" style="bottom: ${b}%"></span>`).join("")}<span class="fill" id="dk-w-fill"></span><span class="tgt" id="dk-w-tgt"></span></button>
                <div class="dk-wread">
                  <div><div class="dk-k">${t.dk.mid}</div><div class="dk-big" id="dk-w-mid">–</div></div>
                  <div class="dk-kv">
                    <button data-k="WarmwasserUntenTemperatur">${t.dk.bottom}<b class="dk-n" id="dk-w-bottom">–</b></button>
                    <button data-k="WarmwasserLadezustand" id="dk-w-charge-wrap">${t.dk.charge}<b class="dk-n" id="dk-w-charge">–</b></button>
                    <button data-k="WarmwasserDuschminuten" id="dk-w-shower-wrap">${t.dk.shower}<b class="dk-n" id="dk-w-shower">–</b></button>
                    <button data-k="WarmwasserDuschminuten" id="dk-w-liters-wrap">${t.dk.warm}<b class="dk-n" id="dk-w-liters">–</b></button>
                    <button data-k="T300Kompressor" id="dk-w-comp-wrap" hidden>${t.t3.comp}<b class="dk-n" id="dk-w-comp">–</b></button>
                    <button data-k="T300LuefterDrehzahl" id="dk-w-fan-wrap" hidden>${t.t3.fan}<b class="dk-n" id="dk-w-fan">–</b></button>
                    <button data-k="WarmwasserVollUm" id="dk-w-full-wrap" hidden>${t.dk.full}<b class="dk-n" id="dk-w-full" style="color: var(--dk-water)">–</b></button>
                  </div>
                  <div id="dk-w-set-wrap"><div class="dk-k" style="margin-bottom: 6px" id="dk-w-set-t">${t.dk.target}</div>
                    <div class="dk-step"><button id="dk-w-dn" aria-label="${t.colder}">−</button><output class="dk-n" id="dk-w-out">–</output><button id="dk-w-up" aria-label="${t.warmer}">+</button></div></div>
                  <button class="dk-btn" id="dk-rod" aria-pressed="false" hidden>${t.heater}<span><small class="dk-n" id="dk-rod-left"></small> <i class="led" id="dk-rod-led"></i><i class="dk-sw"></i></span></button>
                </div>
              </div>
            </section>
            <section class="dk-f dk-rooms" id="dk-rooms" aria-label="${t.rooms}">
              <div class="dk-head"><span class="dk-k">${t.dk.rooms}</span><span class="dk-k" id="dk-els"></span><button class="dk-btn dk-hist" id="dk-rooms-hist" aria-haspopup="dialog">${t.roomsHist}<span aria-hidden="true">›</span></button></div>
              <div class="dk-chan" id="dk-chan"></div>
            </section>
          </div>
        </div>
        <section class="top">
          <section class="card" id="unit-card" aria-label="${t.unit}">
            <div class="card-head"><span class="label">${t.unit}</span>
              <span class="head-open"><button class="opens" id="vent-open" aria-haspopup="dialog"><svg class="oi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg>${t.ventilation}<svg class="chev-s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button>
              <button class="opens" id="hp-open" aria-haspopup="dialog" hidden><svg class="oi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="12" r="3.5"/><path d="M9 8.5v1.5M9 14v1.5M5.5 12H7M11 12h1.5M15.5 9h2.5M15.5 12h2.5M15.5 15h2.5"/></svg>${t.heatPump}<svg class="chev-s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button></span>
              <span class="head-acts"><button class="pill-switch pill-btn chip soft" id="boost"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 8h11a3 3 0 1 0-3-3M3 16h15a3 3 0 1 1-3 3M3 12h7"/></svg><span class="pill-text">${t.boost}<small id="boost-left" hidden></small></span><span class="switch" id="boost-sw" aria-hidden="true" aria-checked="false"></span></button></span></div>
            <button class="unit-tap" id="unit"><span class="sr" id="unit-sr"></span>
              <div class="hint" style="margin-top:4px">${t.level} <b class="num" id="u-level">–</b>. ${t.tapValues}</div>
              <div class="dg-wrap">
              <svg class="diagram" viewBox="28 96 704 248" aria-hidden="true">
                <defs>
                  <linearGradient id="g-band-e" x1="0" x2="1"><stop id="be0" offset="0"/><stop id="be1" offset=".55"/><stop id="be2" offset="1"/></linearGradient>
                  <linearGradient id="g-band-f" x1="1" x2="0"><stop id="bf0" offset="0"/><stop id="bf1" offset=".5"/><stop id="bf2" offset="1"/></linearGradient>
                  <pattern id="g-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><rect width="6" height="6" class="dg-hatch-bg"/><line x1="0" y1="0" x2="0" y2="6" class="dg-hatch"/></pattern>
                  <radialGradient id="g-glow"><stop offset="0" stop-color="var(--glowc)" stop-opacity=".5"/><stop offset="1" stop-color="var(--glowc)" stop-opacity="0"/></radialGradient>
                </defs>
                <!-- the unit as it is built: house side left (extract air in at the top, supply air out at the bottom), outside right
                     (fresh air in at the top, exhaust air out at the bottom). Where the air enters: its filter, then its fan; the
                     counterflow heat exchanger in the middle; the heat pump's condenser in the supply air, its evaporator in the
                     exhaust air, the compressor between them; the bypass flap on top. Each value sits where it is measured: the four
                     airs at the pipe ends, the speeds at their parts; the rest in the chips below. -->
                <rect class="dg-house" x="160" y="118" width="440" height="184" rx="18"/>
                <line class="dg-rib" x1="176" y1="205" x2="300" y2="205"/><line class="dg-rib" x1="460" y1="205" x2="584" y2="205"/>
                <circle cx="232" cy="254" r="40" fill="url(#g-glow)" id="hp-glow"/>
                <path class="dg-band" stroke="url(#g-band-e)" d="M40 156 H 300 C 330 156, 340 168, 356 182 L 404 228 C 420 242, 430 254, 460 254 H 720"/>
                <path class="dg-band" stroke="url(#g-band-f)" d="M720 156 H 460 C 430 156, 420 168, 404 182 L 356 228 C 340 242, 330 254, 300 254 H 40"/>
                <path class="flow" d="M40 156 H 300 C 330 156, 340 168, 356 182 L 404 228 C 420 242, 430 254, 460 254 H 720"/>
                <path class="flow" d="M720 156 H 460 C 430 156, 420 168, 404 182 L 356 228 C 340 242, 330 254, 300 254 H 40"/>
                <polygon class="bypass" id="bypass" points="312,205 346,150 414,150 448,205 414,260 346,260" style="display: none"/>
                <polygon id="hx-box" data-k="Waermerueckgewinnung" class="dg-hx" points="320,205 350,158 410,158 440,205 410,252 350,252"/>
                <text class="t-small dg-lbl" x="380" y="270" text-anchor="middle" id="hx-label">${t.hx}</text>
                <text class="t-small dg-lbl" x="380" y="283" text-anchor="middle" id="hx-rec"></text>
                <g id="filters" class="filters" data-k="FilterRestStunden">
                  <g transform="translate(186 156)"><rect x="-6" y="-17" width="12" height="34" rx="3"/><path d="M-6 -8 l12 -5 M-6 1 l12 -5 M-6 10 l12 -5 M-6 17 l12 -4"/></g>
                  <g transform="translate(574 156)"><rect x="-6" y="-17" width="12" height="34" rx="3"/><path d="M-6 -8 l12 -5 M-6 1 l12 -5 M-6 10 l12 -5 M-6 17 l12 -4"/></g>
                  <text class="f-cls" x="186" y="131" text-anchor="middle">G4</text>
                  <text class="f-cls" x="574" y="131" text-anchor="middle">F7</text>
                  <text class="t-small due" x="186" y="212" text-anchor="middle"></text>
                  <text class="t-small due" x="574" y="212" text-anchor="middle"></text>
                </g>
                <g transform="translate(246 156)" data-k="DrehzahlAbluft"><circle r="19" class="dg-fan-ring"/><circle r="13" class="dg-fan-hub"/><g id="fan-e">${FAN_BLADES}</g></g>
                <g transform="translate(514 156)" data-k="DrehzahlZuluft"><circle r="19" class="dg-fan-ring"/><circle r="13" class="dg-fan-hub"/><g id="fan-s">${FAN_BLADES}</g></g>
                <text class="t-small dg-rpm num" id="rpm-e-t" x="246" y="194" text-anchor="middle"></text>
                <text class="t-small dg-rpm num" id="rpm-s-t" x="514" y="194" text-anchor="middle"></text>
                <g transform="translate(232 254)" class="dg-coil" id="hp-supply" data-k="T12VorKondensator T1Zuluft"><rect x="-11" y="-20" width="22" height="40" rx="4"/><path d="M-6 -13 L6 -8 L-6 -3 L6 2 L-6 7 L6 12"/></g>
                <g transform="translate(528 254)" class="dg-coil" id="hp-exhaust" data-k="T11Sauggas DruckVerdampfer"><rect x="-11" y="-20" width="22" height="40" rx="4"/><rect class="dg-ice" id="hp-ice-fill" x="-9.5" y="-18.5" width="19" height="37" rx="3" style="transform: scaleY(0)"/><path d="M-6 -13 L6 -8 L-6 -3 L6 2 L-6 7 L6 12"/></g>
                <text class="t-small dg-lbl" x="232" y="226" text-anchor="middle" id="hp-s-name">${t.condenser}</text>
                <text class="t-small dg-lbl" x="528" y="226" text-anchor="middle" id="hp-e-name">${t.evaporator}</text>
                <text class="t-small dg-ice-t" x="538" y="290" data-k="Vereisung" id="hp-ice-t"></text>
                <path class="dg-pipe" d="M232 274 V 302 H 362 M398 302 H 528 V 274"/>
                <g transform="translate(380 302)" class="dg-comp" id="hp-comp" data-k="DrehzahlKompressor"><rect x="-16" y="-12" width="32" height="24" rx="8"/><circle r="5"/></g>
                <text class="t-small dg-rpm num" id="hp-c-v" x="380" y="332" text-anchor="middle"></text>
                <g transform="translate(380 118)" class="dg-flap" id="by-flap" data-k="Bypass"><rect x="-16" y="-6" width="32" height="12" rx="4"/><line x1="-9" y1="0" x2="9" y2="0"/></g>
                <g class="dg-meas" id="m12" transform="translate(284 254)" data-k="T12VorKondensator"><rect x="-27" y="-11" width="54" height="22" rx="11"/><text id="m12-t" y="4" text-anchor="middle"></text></g>
                <!-- the four airs at the pipe ends, with the way they flow -->
                <g class="dg-end">
                  <g data-k="T7Abluft"><text class="dg-k" x="40" y="114">${t.extract} →</text><text class="dg-v num" id="v-extract" x="40" y="140">–</text></g>
                  <g data-k="T3Frischluft"><text class="dg-k" x="720" y="114" text-anchor="end">← ${t.fresh}</text><text class="dg-v num" id="v-fresh" x="720" y="140" text-anchor="end">–</text></g>
                  <g data-k="T1Zuluft"><text class="dg-k" x="40" y="290">← ${t.supply}</text><text class="dg-v num" id="v-supply" x="40" y="316">–</text><text class="dg-flow num" id="v-airflow" x="40" y="336"></text></g>
                  <g data-k="T4Fortluft"><text class="dg-k" x="720" y="290" text-anchor="end">${t.exhaust} →</text><text class="dg-v num" id="v-exhaust" x="720" y="316" text-anchor="end">–</text></g>
                </g>
                <rect id="dg-hover" class="dg-hover" rx="9" width="0" height="0"/>
              </svg>
              <div class="unit-temps">
                <div data-k="T7Abluft"><span>${t.extract}</span><b class="num" id="m-extract">–</b></div><div data-k="T3Frischluft"><span>${t.fresh}</span><b class="num" id="m-fresh">–</b></div>
                <div data-k="T1Zuluft"><span>${t.supply}</span><b class="num" id="m-supply">–</b><small class="num" id="m-airflow"></small></div><div data-k="T4Fortluft"><span>${t.exhaust}</span><b class="num" id="m-exhaust">–</b></div>
              </div>
              </div>
              <div class="unit-chips">
                <span class="chip soft" id="ch-hp" role="button" tabindex="0" aria-haspopup="dialog"><span class="cl"><i class="cdot" id="hp-dot"></i><span id="hp-label">${t.heatPump}</span></span><b class="num" id="hp-step"></b><small class="num hp-comp" id="hp-crpm" hidden></small><span class="hp-ice" id="hp-ice" hidden><span class="hp-ice-row"><span class="num" id="hp-ice-l">${t.ice}</span><span class="num" id="hp-ice-v"></span></span><span class="hp-ice-bar"><i id="hp-ice-bar"></i></span></span><svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></span>
                <span class="chip soft" id="ch-comp" data-k="DrehzahlKompressor"><span class="cl">${t.compressor}</span><b class="num" id="comp">–</b></span>
                <span class="chip soft" id="ch-hot" data-k="T13Kompressor" hidden><span class="cl">${t.hotGas}</span><b class="num" id="hp-hot"></b></span>
                <span class="chip soft" id="ch-suc" data-k="DruckVerdampfer T11Sauggas" hidden><span class="cl">${t.suction}</span><b class="num" id="hp-suc"></b></span>
                <span class="chip soft" id="ch-pw" data-k="LeistungKompressor" hidden><span class="cl">${t.power}</span><b class="num" id="hp-pw"></b></span>
                <span class="chip soft" id="by-wrap" data-k="Bypass"><span class="cl">${t.bypass}</span><b id="by-v"></b></span>
                <span class="chip soft" id="ch-flt" data-k="FilterRestStunden" hidden><span class="cl"><i class="cdot" id="f-dot"></i>${t.filterChip}</span><b class="num" id="f-left"></b></span>
                <span class="chip soft" id="rec-wrap" data-k="Waermerueckgewinnung"><span class="cl">${t.recovery}</span><b class="num" id="rec">–</b></span>
                <span class="chip soft" id="air-wrap"><span class="cl" id="air-l">${t.airq}</span><b class="num"><span data-k="CurrentCO2" id="co2-part"><span id="co2">–</span></span><span id="air-sep" aria-hidden="true">${GAP}</span><span data-k="LuftfeuchteRel" id="hum-part"><span id="hum">–</span></span></b></span>
              </div>
            </button>
            <button class="opens fold" id="unit-fold" aria-expanded="true"><span></span>${CHEV_S}</button>
          </section>
          <div class="card tap" id="water" role="button" tabindex="0" aria-label="${t.water}">
            <div class="card-head"><span class="label">${t.water}</span>
              <span class="head-open"><button class="opens" id="t3-open" aria-haspopup="dialog" hidden><svg class="oi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="2" width="12" height="6" rx="2"/><rect x="7" y="8" width="10" height="14" rx="3"/><path d="M9 17h6M9 14h6"/></svg>${t.t3.open}<svg class="chev-s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button></span>
              <span class="head-acts"><button class="pill-switch pill-btn chip soft" id="rod" hidden>${ROD_ICON}<span class="pill-text">${t.heater}<small id="rod-left" hidden></small></span><span class="switch" id="rod-sw" aria-hidden="true" aria-checked="false"></span></button></span>
              <span class="working" id="w-working" hidden><svg width="14" height="14" viewBox="0 0 28 37" aria-hidden="true">${FLAME}</svg><span id="w-who"></span></span>
              <span class="hint" id="w-hint">${t.tapUnit}</span></div>
            <div class="w-lay"><div class="a-body">
              <div class="tankA" data-k="WarmwasserIstTemperatur">
                <svg viewBox="0 0 150 330" aria-hidden="true">
                  <defs><clipPath id="tank-clip"><rect x="6" y="6" width="138" height="318" rx="56"/></clipPath>
                    <linearGradient id="wg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="var(--tank-deep)"/><stop offset=".55" stop-color="var(--tank-mid)"/><stop offset="1" stop-color="var(--tank-top)"/></linearGradient>
                    <linearGradient id="wglass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".18" stop-color="#fff" stop-opacity=".05"/>
                      <stop offset=".82" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".22"/></linearGradient></defs>
                  <rect x="6" y="6" width="138" height="318" rx="56" fill="var(--line)"/>
                  <g clip-path="url(#tank-clip)"><path id="w-wave" fill="url(#wg)"/></g>
                  <rect x="6" y="6" width="138" height="318" rx="56" fill="url(#wglass)"/>
                  <rect x="6.5" y="6.5" width="137" height="317" rx="55.5" fill="none" stroke="var(--edge)" stroke-width="1.2"/>
                  <text class="tank-cap" x="75" y="42" text-anchor="middle" font-size="15" font-weight="600">${TANK_L} l</text>
                  <g class="w-fan" id="w-fan-g" transform="translate(75 74)" style="display: none"><circle r="17" class="wf-ring"/><g class="wf-blades">${[0, 120, 240].map(r => `<path d="M0 -2.5 C 5 -9, 14 -8, 15 -2 L 2.5 1.5 Z" transform="rotate(${r})"/>`).join("")}</g><circle r="2.5" class="wf-hub"/></g>
                </svg>
                <span class="sensor" id="w-fan-lbl" style="top: 35%" data-k="T300LuefterDrehzahl" hidden>${t.t3.fan} <b class="num" id="w-fan-rpm">–</b></span>
                <span class="sensor" style="top: 50%">${t.middle} <b class="num" id="w-mid">–</b></span>
                <span class="sensor" style="top: 84%" data-k="WarmwasserUntenTemperatur">${t.bottom} <b class="num" id="w-bottom">–</b></span>
              </div>
              <div class="a-facts">
                <div class="fact" id="w-liters-wrap" data-k="WarmwasserDuschminuten"><span class="huge num" id="w-liters">–</span><span id="w-liters-sub">${t.litersSub}</span></div>
                <div class="fact" id="w-shower-wrap" data-k="WarmwasserDuschminuten"><span class="huge num" id="w-shower">–</span><span id="w-shower-sub">${fill(t.showerSub, this._shower())}</span></div>
                <div class="fact" data-k="WarmwasserIstTemperatur"><span class="huge num" id="w-temp">–</span><span><span class="w-mid-l">${t.middle}</span><span id="w-charge-wrap" data-k="WarmwasserLadezustand"><span class="w-dot">, </span>${t.charge} <b class="num" id="w-charge">–</b></span></span></div>
              </div>
            </div>
            <div class="water-set" id="w-set-wrap"><span class="w-set-l"><span id="w-set-t">${t.target}</span><span class="saved" id="w-saved">${t.sent}</span></span>
              <div class="stepper"><button id="w-dn" aria-label="${t.colder}">−</button><output class="num" id="w-target">–</output><button id="w-up" aria-label="${t.warmer}">+</button></div></div>
            <div class="unit-chips w-chips" id="w-chips" hidden>
              <span class="chip soft" id="w-ch-hp" role="button" tabindex="0" aria-haspopup="dialog"><span class="cl"><i class="cdot" id="w-hp-dot"></i>${t.t3.open}</span><b class="num" id="w-hp-st"></b><small class="num w-hp-today" id="w-hp-today"></small><svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></span>
              <span class="chip soft" id="w-ch-comp" data-k="T300Kompressor"><span class="cl">${t.t3.comp}</span><b class="num" id="w-comp">–</b></span>
              <span class="chip soft" id="w-ch-fan" data-k="T300LuefterDrehzahl"><span class="cl">${t.t3.fan}</span><b class="num" id="w-fan">–</b></span>
              <span class="chip soft" id="w-ch-evap" data-k="T300Verdampfer"><span class="cl">${t.t3.evap}</span><b class="num" id="w-evap">–</b></span>
            </div>
            <button class="w-t3-line" id="w-t3-line" aria-haspopup="dialog" aria-label="${t.t3.head}" hidden><i class="cdot" id="w-line-dot"></i><b>${t.t3.open}</b><span class="num" id="w-line-v"></span><svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button></div>
            <button class="opens fold" id="water-fold" aria-expanded="true"><span></span>${CHEV_S}</button>
          </div>
        </section>
        <div id="floors"></div>
        <p class="simple-exit"><button class="link" id="simple-exit">${t.simple.off}</button></p>
        </div>
        <div class="view" id="v-energy" hidden></div>
        <div class="view" id="v-review" hidden></div>
        <div class="view" id="v-settings" hidden></div>
        <div class="tour" id="tour" hidden><div class="tour-hole" id="tour-hole"></div>
          <div class="tour-box" id="tour-box" role="dialog" aria-modal="true" aria-labelledby="tour-h"><span class="label num" id="tour-n"></span><h3 id="tour-h"></h3><p id="tour-t"></p>
            <div class="tour-acts"><button class="link" id="tour-skip">${t.tour.skip}</button><button class="chip soft" id="tour-back">${t.tour.back}</button><button class="tour-next" id="tour-next">${t.tour.next}</button></div></div></div>
      </div>
      <div class="toast" id="toast" role="status" hidden><span id="toast-text"></span><button id="toast-undo">${t.undo}</button></div>
      <div class="scrim" id="scrim"></div>
      <div class="sheet" id="sheet" role="dialog" aria-modal="true" hidden><div class="grabber"></div>
        <button class="close" id="sheet-close" aria-label="${t.close}">✕</button><div id="sheet-body"></div></div>`;
    this.$("menu").addEventListener("click", () => this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true })));
    this.$("boost").addEventListener("click", () => this._toggle("Intensivlueftung"));
    this.$("pause-go").addEventListener("click", () => this._pauseEnd());
    this.$("h-unit").addEventListener("click", e => this._sheetUnits(e.currentTarget));
    this.$("c-chip").addEventListener("click", e => this._sheetHealth(e.currentTarget));
    this.$("hero-h").addEventListener("click", e => this._sheetHealth(e.currentTarget));
    this.$("dk-health").addEventListener("click", e => this._sheetHealth(e.currentTarget));
    // the demo's note: to the integration's page, where "Reconfigure" connects the real unit (inside Home Assistant, no reload)
    this.$("demo-link").addEventListener("click", e => {
      e.preventDefault();
      history.pushState(null, "", e.currentTarget.getAttribute("href"));
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    });
    this.$("tab-home").addEventListener("click", () => this._tab("home"));
    this.$("tab-energy").addEventListener("click", () => this._tab("energy"));
    this.$("tab-settings").addEventListener("click", () => this._tab("settings"));
    this.$("tab-review").addEventListener("click", () => this._tab("review"));
    // the ventilation sheet (level, mode, week program …) has its own key, besides a tap on the diagram's free area
    this.$("dk-nav").addEventListener("click", ev => { const b = ev.target.closest("button"); if (b) this._dkGo(b.dataset.go); });
    this.$("dk-pages").addEventListener("scroll", () => this._dkPages(), { passive: true });
    this._dkRo = new ResizeObserver(() => this._dkPages());
    for (const x of this.$("dk-pages").children) this._dkRo.observe(x);
    for (const k of ["vent-open", "dk-vent"]) this.$(k).addEventListener("click", () => this._sheetVentilation(this.$(k)));
    // the heat pump's sheet (heat, COP, cycles, defrosts) has its own key too: a tap on its tile or coils isn't obvious
    this.$("hp-open").addEventListener("click", () => this._sheetHeatPump(this.$("hp-open")));
    this.$("alerts").addEventListener("click", e => { const b = e.target.closest(".alert"), a = b && (this._alerts || [])[+b.dataset.i]; if (a) a.go(b); });
    // the hot water module's own heat pump: its sheet with a drawing of the T300 and its values
    this.$("t3-open").addEventListener("click", e => { e.stopPropagation(); this._sheetT300(this.$("t3-open")); });
    for (const b of ["unit", "water"]) {
      this.$(`${b}-fold`).addEventListener("click", e => { e.stopPropagation(); this._toggleFold(b); });
      this.$(`${b}-fold`).addEventListener("keydown", e => e.stopPropagation());  // the hot water card opens its sheet with Enter
    }
    this._foldRo = new ResizeObserver(() => { if (this._layout) this._applyFold(); });
    this._foldRo.observe(this.shadowRoot.querySelector(".top"));
    this.$("rod").addEventListener("click", e => { e.stopPropagation(); this._rodToggle(); });  // the heating rod, like boost ventilation
    this.$("dk-t3").addEventListener("click", e => { e.stopPropagation(); this._sheetT300(this.$("dk-t3")); });
    this.$("dk-rooms-hist").addEventListener("click", () => this._sheetRooms(this.$("dk-rooms-hist")));
    this.$("ch-hp").addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); this._sheetHeatPump(this.$("ch-hp")); } });
    this.$("unit").addEventListener("click", e => {
      // a value in the diagram (a callout, a port, the filters …): Home Assistant's own details with its history
      const hit = e.target.closest && e.target.closest("[data-k]"), id = hit && hit.dataset.k.split(" ").map(k => this.id(k)).find(Boolean);
      // the heat pump (compressor, its two coils, its chip): its own sheet with all its values
      if (e.target.closest && e.target.closest("#hp-comp, #hp-supply, #hp-exhaust, #ch-hp")) { e.stopPropagation(); this._sheetHeatPump(e.currentTarget); return; }
      if (id) { e.stopPropagation(); this._history(id, e.currentTarget); return; }
      this._sheetVentilation(e.currentTarget);
    });
    // with a mouse: a ring around the tappable part under the pointer, so it is clear the fans, coils … open their details
    const dgSvg = this.shadowRoot.querySelector("svg.diagram"), ring = this.$("dg-hover");
    const ringOff = () => ring.classList.remove("on");
    dgSvg.addEventListener("pointermove", e => {
      const hit = e.pointerType === "mouse" && e.target.closest && e.target.closest("[data-k]");
      if (!hit || !dgSvg.contains(hit)) { ringOff(); return; }
      const inv = dgSvg.getScreenCTM().inverse(), at = new DOMPoint(e.clientX, e.clientY).matrixTransform(inv);
      // the two filters share one value: ring only the one under the pointer
      let el = hit;
      if (hit.id === "filters") el = [...hit.querySelectorAll(":scope > g")].sort((a, b) => Math.abs(a.getCTM().e - at.x) - Math.abs(b.getCTM().e - at.x))[0] || hit;
      const b = el.getBBox(), m = inv.multiply(el.getScreenCTM()), pad = 5;
      const pts = [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]].map(([x, y]) => new DOMPoint(x, y).matrixTransform(m));
      const xs = pts.map(p => p.x), ys = pts.map(p => p.y), x = Math.min(...xs) - pad, y = Math.min(...ys) - pad;
      setAttr(ring, "x", x.toFixed(1)); setAttr(ring, "y", y.toFixed(1));
      setAttr(ring, "width", (Math.max(...xs) + pad - x).toFixed(1)); setAttr(ring, "height", (Math.max(...ys) + pad - y).toFixed(1));
      ring.classList.add("on");
    });
    dgSvg.addEventListener("pointerleave", ringOff);
    // the card opens the sheet; the target changes only with − and + (a swipe over the card while scrolling changed it)
    const water = this.$("water");
    water.addEventListener("click", e => {
      if (e.target.closest("#w-ch-hp, #w-t3-line")) { e.stopPropagation(); this._sheetT300(water); return; }  // the T300's heat pump: its sheet
      if (e.target.closest("#w-working") && this._wRelay) {  // the running chip: today's running time instead of the sheet
        this._wDetail = this._wDetail > Date.now() ? 0 : Date.now() + 5000; this._updateFunctions();
        clearTimeout(this._wDetailT); this._wDetailT = setTimeout(() => this._updateFunctions(), 5100);
        return;
      }
      // a value (the tank, its temperatures, litres, minutes, charge): Home Assistant's details with its history
      const hit = e.target.closest("[data-k]"), id = hit && hit.dataset.k.split(" ").map(k => this.id(k)).find(Boolean);
      if (id) { e.stopPropagation(); this._history(id, water); return; }
      if (!e.target.closest(".stepper")) this._sheetWater(water);
    });
    water.addEventListener("keydown", e => { if (e.target === water && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); this._sheetWater(water); } });
    this._wStep = this._stepper(this.$("w-dn"), this.$("w-up"), this.$("w-target"), () => this._showerMode() ? "DuschvorratSoll" : "SollWassertemperatur", {
      fmt: v => this._showerMode() ? `${this.fmt(v, 0)} ${this.t.min}` : `${this.fmt(v, 0)}°`,
      done: () => { const s = this.$("w-saved"); s.classList.add("show"); setTimeout(() => s.classList.remove("show"), 1400); },
    });
    // the control desk (look "Leitstand"): its own controls, the same entities
    this._dkStep = this._stepper(this.$("dk-w-dn"), this.$("dk-w-up"), this.$("dk-w-out"), () => this._showerMode() ? "DuschvorratSoll" : "SollWassertemperatur", {
      fmt: v => this._showerMode() ? `${this.fmt(v, 0)} ${this.t.min}` : `${this.fmt(v, 0)} °C`,
    });
    this.$("desk").addEventListener("click", e => {
      if (e.target.closest("#unit, .dk-step, .dk-ch-step, #dk-levels, #dk-boost, #dk-rod")) return;  // their own actions
      const room = e.target.closest(".dk-ch-nm");
      if (room) { this._sheetRoom(+room.dataset.room, room); return; }
      if (e.target.closest("#dk-over")) { this._sheetHeatPump(e.target.closest("#dk-over")); return; }  // the heat pump's figures
      const hit = e.target.closest("[data-k]"), id = hit && hit.dataset.k.split(" ").map(k => this.id(k)).find(Boolean);
      if (id) this._history(id, hit);
    });
    this.$("dk-boost").addEventListener("click", () => this._toggle("Intensivlueftung"));
    this.$("dk-rod").addEventListener("click", () => this._rodToggle());
    this.$("dk-levels").querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
      const n = +b.dataset.n; if (n === (this._dkLevel || {}).n || (!this._dkLevel && n === this.num("Luefterstufe"))) return;
      this._dkLevel = { n, at: Date.now() }; this._updateDesk();
      this.call("number", "set_value", { entity_id: this.id("Luefterstufe"), value: n }).catch(() => { this._dkLevel = null; this._updateDesk(); });
    }));
    this._fill = new Spring(0, () => {});  // the level of the tank; its surface is drawn with the air (one loop)
    this._buildSheet();
    this._buildToast();
    this._buildAir();
    this._buildLayout(); this._loadLayout();
    // on a phone the picture shows only the drawing (its side labels are hidden there): about a fifth larger
    const diagram = this.shadowRoot.querySelector("svg.diagram"), narrow = matchMedia("(max-width: 600px)");
    // only the unit itself, larger: on a phone and the tile wall the four air values stand below it, on a wide screen in its
    // corners (the control desk keeps the whole picture: its air values stand in their own field)
    const crop = () => {
      const small = narrow.matches || this.hasAttribute("tiles"), wide = !small && !this.hasAttribute("desk");
      // wide: 60 units left and right of the housing (x 160-600) stay free for the values in the corners
      setAttr(diagram, "viewBox", small ? "140 104 480 214" : wide ? "100 96 560 248" : "28 96 704 248");
      diagram.style.overflow = small || wide ? "hidden" : "";  // the air paths end at the picture's edge, not beyond the card
    };
    this._crop = crop;
    if (this._cropOff) this._cropOff();
    crop(); narrow.addEventListener("change", crop); narrow.addEventListener("change", () => this._applyLayout()); this._cropOff = () => narrow.removeEventListener("change", crop);
    this._startAir();
    let tab = "home"; try { tab = sessionStorage.getItem("proxon-tab") || "home"; } catch (_) { /* no storage */ }
    if (["settings", "energy", "review"].includes(tab)) this._tab(tab, true);
  }

  // ---------- tabs: home and settings; the new one slides in from its side ----------
  _tab(name, instant) {
    if (this._current === name) { if (name === "settings") this._closeSection(); return; }  // the tab again: back to the list
    const order = ["home", "energy", "review", "settings"], from = order.indexOf(this._current || "home");
    this._current = name;
    try { sessionStorage.setItem("proxon-tab", name); } catch (_) { /* no storage */ }
    for (const n of order) { setAttr(this.$(`tab-${n}`), "aria-selected", n === name); setHidden(this.$(`v-${n}`), n !== name); }
    setText(this.$("h-title"), this.t[name]);
    setHidden(this.$("edit-btn"), name === "settings");  // the start page and the energy tab can be customised
    if (name !== "home" && this.hasAttribute("editing")) this._edit(false);
    if (name === "settings" && !this._settingsBuilt) this._buildSettings();
    if ((name === "energy" || name === "review") && !this._energyBuilt) this._buildEnergy();
    this._slideIn(this.$(`v-${name}`), order.indexOf(name) < from ? -1 : 1, instant);
    if (name === "settings") this._updateSettings();
    if (name === "energy" || name === "review") this._updateEnergy();
  }
  _eTab() { return this._current === "energy" || this._current === "review"; }  // the tabs built by _buildEnergy

  // a view slides in from its side (a tab, a settings section on a phone); each view has its own spring, so starting
  // one never leaves another stopped half-way (shifted sideways)
  _slideIn(el, dir, instant) {
    const sp = el._in || (el._in = new Spring(1, v => { el.style.opacity = clamp(v, 0, 1).toFixed(3); el.style.translate = `${((1 - v) * el._dir * 24).toFixed(1)}px 0`; }));
    el._dir = dir;
    if (instant) sp.set(1); else { sp.set(0); sp.to(1, { damping: 1, response: 0.35 }); }
  }

  // ---------- the unit not answering: say so, with the time of its last answer, instead of showing old values silently ----------
  _lastAnswer() {
    const last = this.st("LetzteAbfrage"), at = last ? Date.parse(last.state) : NaN;
    // the readings fail (the unit's values are unavailable), or the last one is long ago
    return { at, gone: (this.st("T7Abluft") || {}).state === "unavailable" || (Number.isFinite(at) && Date.now() - at > OFFLINE_AFTER) };
  }
  // all automatic functions held for a while (pause.py): said at the top of every tab, started in Settings under Automations
  _pauseText() {
    const P = this.t.ps, until = ((this.st("AutomatikPause") || {}).attributes || {}).until; if (!until) return P.on;
    const d = new Date(until), day = { weekday: "long" }, lang = this._hass.language || undefined, time = { hour: "2-digit", minute: "2-digit", timeZone: this._tz() };
    const today = this._civil(d).day.getTime() === this._civil(new Date()).day.getTime();
    return fill(P.until, { t: d.toLocaleString(lang, today ? time : { ...(d - Date.now() < 6 * 86400000 ? day : { day: "numeric", month: "long" }), ...time }) });
  }
  _pauseStart(kind) {
    const n = new Date(this._civil(new Date()).day.getTime() + 86400000).toISOString().slice(0, 10);  // tomorrow, at home
    this.call("proxon_control", "pause_automations", kind === "h2" ? { minutes: 120 } : kind === "tomorrow" ? { until: `${n} 06:00:00` } : {}).catch(() => {});
  }
  _pauseEnd() { const e = this.id("AutomatikPause"); if (e) this.call("switch", "turn_off", { entity_id: e }).catch(() => {}); }
  _updateOffline() {
    const unit = (this._several && this._config.unit) || ""; setHidden(this.$("h-unit"), !unit); setText(this.$("h-unit-n"), unit);  // which of several units this is
    if (unit) setAttr(this.$("h-unit"), "aria-label", `${unit}, ${this.t.un.pick}`);
    setHidden(this.$("demo"), !(this._config || {}).demo);  // the simulated unit: said above everything
    const held = this.swOn("AutomatikPause"); setHidden(this.$("pausebar"), !held); if (held) setText(this.$("pause-t"), this._pauseText());
    const t = this.t, { gone, at } = this._lastAnswer();
    const box = this.$("offline"); setHidden(box, !gone); this._offline = !box.hidden;
    if (box.hidden) return;
    const d = new Date(at), today = Number.isFinite(at) && d.toDateString() === new Date().toDateString(), lang = this._hass.language || undefined;
    const when = !Number.isFinite(at) ? "" : today ? d.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" })
      : d.toLocaleString(lang, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    setText(this.$("offline-t"), when ? fill(t.offline, { t: when }) : t.offlineNow);
  }

  // ---------- the start page's layout: each user shows, hides and orders its sections (edit mode) ----------
  _buildLayout() {
    const t = this.t;
    this._layout = normLayout(null);
    this._edBars = [];
    // each section gets a bar in each look: its name, ↑ ↓ (not the status row) and an eye; shown only while editing
    for (const [b, id] of [["status", "status"], ["status", "dk-bar"], ["unit", "unit-card"], ["unit", "dk-unit"], ["water", "water"], ["water", "dk-water"], ["rooms", "floors"], ["rooms", "dk-rooms"]])
      this._edBar(this.$(id), b, t.blocks[b], { moves: BLOCKS.includes(b), off: () => this._layout.hide.includes(b), toggle: () => this._toggleLayout("hide", b) });
    this._edBar(this.$("favs"), "favs", t.blocks.favs, { pick: () => this._sheetFavs(this.$("favs")) });
    this.$("fav-list").addEventListener("click", e => { const b = e.target.closest(".fav"); if (b && this.id(b.dataset.k)) this._history(this.id(b.dataset.k), b); });
    this.$("edit-btn").addEventListener("click", () => this._edit(true));
    this.$("ed-empty-btn").addEventListener("click", () => this._edit(true));
    this.$("ed-done").addEventListener("click", () => this._edit(false));
    this.$("ed-simple").addEventListener("click", () => this._simpleOn());
    this.$("simple-exit").addEventListener("click", () => this._setLayout({ ...this._layout, simple: false }));
    // the wall tablet view (/proxon?kiosk): a clock, the state in two lines and the main buttons; dimmed at night
    this.toggleAttribute("kiosk", this.kiosk === true || new URLSearchParams(location.search).has("kiosk"));  // the property: for tests
    if (this.hasAttribute("kiosk")) {
      const step = d => {
        const now = this._kLevel ? this._kLevel.n : this.num("Luefterstufe"); if (now === null) return;
        const n = clamp(Math.round(now) + d, 1, 4); if (n === now) return;
        this._kLevel = { n, at: Date.now() }; this._updateKiosk();
        this.call("number", "set_value", { entity_id: this.id("Luefterstufe"), value: n }).catch(() => { this._kLevel = null; this._updateKiosk(); });
      };
      this.$("k-dn").addEventListener("click", () => step(-1)); this.$("k-up").addEventListener("click", () => step(1));
      this.$("k-rod").addEventListener("click", () => this._rodToggle());
      for (const [id, key] of [["k-boost", "Intensivlueftung"], ["k-party", "Partymodus"]])
        this.$(id).addEventListener("click", () => this.call("switch", this.swOn(key) ? "turn_off" : "turn_on", { entity_id: this.id(key) }).catch(() => {}));
      this.$("k-qa").addEventListener("click", ev => this._qaClick(ev));
      this.$("k-full").addEventListener("click", async () => {
        try { await (document.fullscreenElement ? document.exitFullscreen() : this.requestFullscreen()); } catch (_) { /* not allowed here */ }
        try { this._wake = this._wake || await navigator.wakeLock.request("screen"); } catch (_) { /* no wake lock */ }
      });
      this.$("k-exit").href = location.pathname;
      // a touch at night: bright for a minute
      this.addEventListener("pointerdown", () => { this._kWake = Date.now() + 60000; this._updateKiosk(); }, true);
      this._kTimer = setInterval(() => this._updateKiosk(), 15000);
    }
    this.$("simple-fan").querySelectorAll(".sf-lv button").forEach(b => b.addEventListener("click", () => {
      const n = +b.dataset.n; if (n === (this._sfLevel || {}).n || (!this._sfLevel && n === this.num("Luefterstufe"))) return;
      this._sfLevel = { n, at: Date.now() }; this._updateSimple();
      this.call("number", "set_value", { entity_id: this.id("Luefterstufe"), value: n }).catch(() => { this._sfLevel = null; this._updateSimple(); });
    }));
    this.$("sf-boost").addEventListener("click", () => this.call("switch", this.swOn("Intensivlueftung") ? "turn_off" : "turn_on", { entity_id: this.id("Intensivlueftung") }).catch(() => {}));
    this.$("ed-reset").addEventListener("click", () => {  // this tab's sections; the favourite values stay
      const before = this._layout, D = normLayout(null);
      this._setLayout(this._eTab() ? { ...before, energy: [] } : { ...D, favs: before.favs, energy: before.energy });
      this._toast(t.editResetDone, () => this._setLayout(before));
    });
    // a room's ← eye → (tile, desk channel) and the eye of "all heating elements": before the tile's own tap
    this.$("v-home").addEventListener("click", e => {
      const btn = this.hasAttribute("editing") && e.target.closest && e.target.closest(".ed-eye, [data-mv]"); if (!btn) return;
      e.stopPropagation(); e.preventDefault();
      if (btn.dataset.mv) this._moveRoom(+btn.dataset.room, +btn.dataset.mv);
      else if (btn.dataset.room) this._toggleLayout("rooms", +btn.dataset.room); else this._toggleLayout("hide", "allel");
    }, true);
    this.addEventListener("keydown", e => { if (e.key === "Escape" && this.hasAttribute("editing") && this.$("sheet").hidden) this._edit(false); });
  }
  _edBar(host, b, name, { moves, off, toggle, pick } = {}) {
    const t = this.t, bar = document.createElement("div");
    bar.className = "ed-bar"; bar.dataset.b = b; bar._off = off || (() => false); bar._name = name;
    bar.innerHTML = `<span class="ed-name">${name}</span><span class="ed-tag">${t.editOff}</span><span class="ed-acts">${moves
      ? `<button class="ed-btn" data-d="-1" aria-label="${name}: ${t.editUp}" title="${t.editUp}">${ARROW_UP}</button><button class="ed-btn" data-d="1" aria-label="${name}: ${t.editDown}" title="${t.editDown}">${ARROW_DOWN}</button>` : ""}${pick
      ? `<button class="chip soft pill-btn ed-pick" aria-haspopup="dialog">${PIN}${t.favPick}</button>` : '<button class="ed-btn ed-vis"></button>'}</span>`;
    bar.addEventListener("click", e => {
      e.stopPropagation();  // not the section's own tap (the hot water card, the diagram …)
      const btn = e.target.closest("button"); if (!btn) return;
      if (btn.dataset.d) this._moveBlock(b, +btn.dataset.d); else if (pick) pick(); else toggle();
    });
    host.dataset.edb = b; host.prepend(bar); this._edBars.push(bar);
    return bar;
  }
  // the rooms in the user's order (new rooms at the end); ← → move a room within its floor
  _roomOrder() {
    const all = ((this._config || {}).rooms || []).map(r => r.n);
    return [...new Set([...((this._layout || {}).roomOrder || []).filter(n => all.includes(n)), ...all])];
  }
  _roomPeers(n, ord = this._roomOrder()) {
    const rooms = (this._config || {}).rooms || [], floor = m => (rooms.find(r => r.n === m) || {}).floor;
    return ord.filter(m => floor(m) === floor(n) && this._rooms.has(m));
  }
  _moveRoom(n, d) {
    const ord = this._roomOrder(), peers = this._roomPeers(n, ord), other = peers[peers.indexOf(n) + d];
    if (other === undefined) return;
    const i = ord.indexOf(n), j = ord.indexOf(other); [ord[i], ord[j]] = [ord[j], ord[i]];
    this._setLayout({ ...this._layout, roomOrder: ord });
  }
  // favourite values: pinned at the top of the start page, chosen in a sheet
  _favKeys() { return Object.keys(this.t.favK).filter(k => this.st(k)); }
  _favText(k) {
    const st = this.st(k); if (!st) return "–";
    return this._said(st);
  }
  _updateFavs() {
    const keys = this._layout.favs.filter(k => Object.hasOwn(this.t.favK, k) && this.st(k)), list = this.$("fav-list"), sig = keys.join(",");
    if (list._sig !== sig) {
      list._sig = sig;
      list.innerHTML = keys.map(k => `<button class="card fav" data-k="${k}"><span class="fav-k">${this.t.favK[k]}</span><span class="fav-v num"></span></button>`).join("");
    }
    list.querySelectorAll(".fav").forEach(b => setText(b.querySelector(".fav-v"), this._favText(b.dataset.k)));
    setHidden(this.$("fav-none"), keys.length > 0);
    const gone = !keys.length && !this.hasAttribute("editing");
    if (this.$("favs").classList.contains("lay-gone") !== gone) this.$("favs").classList.toggle("lay-gone", gone);
    return keys.length;
  }
  _sheetFavs(from) {
    const t = this.t;
    const draw = () => {
      const box = this.$("fav-picks"); if (!box) return;
      box.querySelectorAll(".fav-pick").forEach(b => {
        const on = this._layout.favs.includes(b.dataset.k);
        setAttr(b, "aria-pressed", on); setText(b.querySelector(".fav-v"), this._favText(b.dataset.k)); setText(b.querySelector(".fav-mark"), on ? "✓" : "+");
      });
    };
    this._openSheet(`<h3>${t.blocks.favs}</h3><p class="sub">${t.favSub}</p><div class="fav-picks" id="fav-picks">${this._favKeys().map(k =>
      `<button class="fav-pick" data-k="${k}" aria-pressed="false"><span class="fav-n">${t.favK[k]}</span><span class="fav-v num"></span><span class="fav-mark" aria-hidden="true"></span></button>`).join("")}</div>`, from, () => {
      draw();
      this.$("fav-picks").addEventListener("click", e => { const b = e.target.closest(".fav-pick"); if (b) { this._toggleLayout("favs", b.dataset.k); draw(); } });
    }, draw);
  }
  // each unit's page has its own arrangement; the page /proxon keeps the one saved before there were several
  get _layoutKey() { const c = this._config || {}; return (this._panelPath || "proxon") === "proxon" || !c.entry_id ? LAYOUT_KEY : `${LAYOUT_KEY}_${c.entry_id}`; }
  _layoutCache() { return `proxon-layout-${(this._hass.user && this._hass.user.id) || "default"}${this._layoutKey.slice(LAYOUT_KEY.length)}`; }
  async _loadLayout() {
    try { const c = localStorage.getItem(this._layoutCache()); if (c) this._layout = normLayout(JSON.parse(c)); } catch (_) { /* no storage */ }
    this._applyLayout();
    try {
      const r = await this._hass.callWS({ type: "frontend/get_user_data", key: this._layoutKey });
      if (r && r.value) { this._layout = normLayout(r.value); this._cacheLayout(); this._applyLayout(); }
    } catch (_) { /* no connection: this browser's copy */ }
  }
  _cacheLayout() { try { localStorage.setItem(this._layoutCache(), JSON.stringify(this._layout)); } catch (_) { /* no storage */ } }
  _simpleOn() { this._edit(false); this._setLayout({ ...this._layout, simple: true }); this._tab("home", true); }
  _setLayout(L) {
    this._layout = normLayout(L); this._applyLayout(); this._cacheLayout();
    Promise.resolve(this._hass.callWS({ type: "frontend/set_user_data", key: this._layoutKey, value: this._layout })).catch(() => {});
  }
  _toggleLayout(list, v) {
    const L = normLayout(this._layout);
    L[list] = L[list].includes(v) ? L[list].filter(x => x !== v) : [...L[list], v];
    this._setLayout(L);
  }
  // unit and hot water side by side: they fold together (one short card beside a tall one would leave a gap)
  _foldPair() {
    const top = this.shadowRoot.querySelector(".top"), w = this.$("water");
    return !w.hidden && w.offsetWidth > 0 && this.$("unit-card").offsetWidth > 0 && !top.classList.contains("split") && getComputedStyle(top).gridTemplateColumns.split(" ").length > 1;
  }
  _applyFold() {
    const F = (this._layout || {}).fold || [], pair = this._foldPair(), t = this.t;
    for (const [b, id, name] of [["unit", "unit-card", t.unit], ["water", "water", t.water]]) {
      const on = pair ? F.length === 2 : F.includes(b), el = this.$(id), btn = this.$(`${b}-fold`), say = on ? t.fold.more : t.fold.less;
      if (el.classList.contains("folded") !== on) el.classList.toggle("folded", on);
      setText(btn.firstElementChild, say); setAttr(btn, "aria-expanded", String(!on)); setAttr(btn, "aria-label", `${say}: ${name}`);
    }
  }
  _toggleFold(b) {
    const on = !this.$(b === "unit" ? "unit-card" : "water").classList.contains("folded"), which = this._foldPair() ? ["unit", "water"] : [b];
    this._setLayout({ ...this._layout, fold: [...this._layout.fold.filter(x => !which.includes(x)), ...(on ? which : [])] });
  }
  _order() { const L = this._layout; return L.moved ? L.order : PHONE.matches ? [...PHONE_ORDER] : this.hasAttribute("desk") ? [...BLOCKS] : [...WIDE_ORDER]; }  // the control desk shows everything at once
  _hasBlock(b) { return b === "water" ? !this.$("water").hidden : b === "rooms" ? this._rooms.size > 0 : true; }
  _moveBlock(b, d) {  // past the neighbour that shows here (without a T300 the hot water isn't one)
    const L = normLayout(this._layout); L.order = this._order(); L.moved = true;  // from what the user sees (a phone's own start order)
    const here = L.order.filter(x => this._hasBlock(x)), other = here[here.indexOf(b) + d];
    if (!other) return;
    const i = L.order.indexOf(b), j = L.order.indexOf(other); [L.order[i], L.order[j]] = [L.order[j], L.order[i]];
    this._setLayout(L);
  }
  _edit(on) {
    this.toggleAttribute("editing", on);
    if (on) {  // the banner goes with the tab being edited
      const energy = this._eTab();
      this.$(energy ? `v-${this._current}` : "v-home").prepend(this.$("ed-banner")); setText(this.$("ed-hint"), energy ? this.t.editHintE : this.t.editHint);
    }
    setAttr(this.$("edit-btn"), "aria-pressed", on);
    this._applyLayout();
    if (on) this.$("ed-done").focus({ preventScroll: true }); else this.$("edit-btn").focus({ preventScroll: true });
  }
  // the simple view's fan level: four buttons and boost ventilation (the level as sent until the unit reports it)
  _kNight() { const h = new Date().getHours(); return h >= 22 || h < 6; }
  _setDark() {  // Home Assistant's theme; the wall tablet is dark at night in any theme (dimmed, a light page would be dark on grey)
    const dark = !!(this._hass.themes && this._hass.themes.darkMode) || (this.hasAttribute("kiosk") && this._kNight());
    if (this.hasAttribute("dark") !== dark) this.toggleAttribute("dark", dark);
  }
  _updateKiosk() {
    if (!this.hasAttribute("kiosk") || !this._hass) return;
    const K = this.t.kiosk, t = this.t, now = new Date(), lang = this._hass.language || undefined;
    setText(this.$("k-time"), now.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" }));
    setText(this.$("k-date"), `${now.toLocaleDateString(lang, { weekday: "long", day: "numeric", month: "long" })}${this._several && this._config.unit ? `, ${this._config.unit}` : ""}`);
    const dim = this._kNight() && !(this._kWake > Date.now());  // a tap lifts the dimming for a minute, the page stays dark
    if (this.hasAttribute("dim") !== dim) this.toggleAttribute("dim", dim);
    this._setDark();
    const boost = this.swOn("Intensivlueftung"), fixed = (this.st("Betriebsart") || {}).state === "eco_comfort" || boost;
    if (this._kLevel && (this.num("Luefterstufe") === this._kLevel.n || Date.now() - this._kLevel.at > 8000)) this._kLevel = null;
    const lvl = this._kLevel ? this._kLevel.n : this.num("IstLuefterstufe") ?? this.num("Luefterstufe"), set = this._kLevel ? this._kLevel.n : this.num("Luefterstufe");
    const mins = this.num("WarmwasserDuschminuten");
    setText(this.$("k-line"), [boost ? K.levelBoost : lvl === null ? null : fill(K.level, { n: Math.round(lvl) }),
      mins === null ? null : fill(K.shower, { m: this.fmt(mins, 0) })].filter(Boolean).join(", "));
    setText(this.$("k-sub"), [this.num("T3Frischluft") === null ? null : fill(K.out, { v: `${this.fmt(this.num("T3Frischluft"), 1)}°` }), this._head || t.heroOk].filter(Boolean).join(", "));
    setText(this.$("k-lv"), set === null ? "–" : String(Math.round(set)));
    setDisabled(this.$("k-dn"), fixed || set === null || set <= 1); setDisabled(this.$("k-up"), fixed || set === null || set >= 4);
    setText(this.$("k-fan-note"), fixed ? K.auto : "");
    const tw = this.num("WarmwasserIstTemperatur"), ch = this.num("WarmwasserLadezustand"), tank = tw !== null || ch !== null;
    setHidden(this.$("k-water"), !this.id("E-Heizstab") && !tank); setHidden(this.$("k-tank"), !tank); setHidden(this.$("k-rod-row"), !this.id("E-Heizstab"));
    rollText(this.$("k-min"), mins !== null ? `${this.fmt(mins, 0)} min` : tw !== null ? `${this.fmt(tw, 1)}°` : ""); setHidden(this.$("k-min"), !tank);
    const level = `translateY(${+(100 - Math.max(0, Math.min(100, ch ?? (tw === null ? 0 : (tw - 20) / 35 * 100)))).toFixed(1)}%)`;
    if (this.$("k-fill").style.transform !== level) this.$("k-fill").style.transform = level;
    this.$("k-tank").classList.toggle("heat", ["T300RelaisHeizstab", "T300RelaisKompressor"].some(k => this.swOn(k)));
    setAttr(this.$("k-rod"), "aria-pressed", String(this.swOn("E-Heizstab")));
    const full = this.st("WarmwasserVollUm"), at = full && !isNaN(new Date(full.state)) ? new Date(full.state) : null;
    const rodOn = this.swOn("E-Heizstab"), rodRuns = this.swOn("T300RelaisHeizstab");
    setText(this.$("k-water-note"), [rodRuns ? K.rodRuns : rodOn ? K.rodAllowed : null,
      at && at > now ? fill(K.full_at, { t: at.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" }) }) : null].filter(Boolean).join(", "));
    setHidden(this.$("k-boost"), !this.id("Intensivlueftung")); setAttr(this.$("k-boost"), "aria-pressed", String(boost));
    setHidden(this.$("k-party"), !this.id("Partymodus")); setAttr(this.$("k-party"), "aria-pressed", String(this.swOn("Partymodus")));
    const quick = this._qaState(), Q = t.qa;
    setHidden(this.$("k-air"), !this.id("Intensivlueftung") && !this.id("Partymodus") && !quick.list.length);
    setText(this.$("k-air-h"), quick.list.length ? Q.title : K.air); setHidden(this.$("k-qa"), !quick.list.length);
    this.$("k-qa").pxHtml = quick.list.map((x, i) => `<button class="k-btn" data-i="${i}" aria-pressed="${quick.index === i}">${esc(x.name)}${quick.index === i && quick.left !== null
      ? `<small class="num">${esc(fill(Q.left, { n: quick.left }))}</small>` : ""}</button>${quick.index === i ? this._qaMore(x, quick, "k-btn k-more") : ""}`).join("");
    setText(this.$("k-full"), K.full);
    // the rooms below: in the order of "Customise", the hidden ones left out; a tap opens the room's sheet
    const box = this.$("k-rooms"), hide = (this._layout || {}).rooms || [];
    const ns = this._roomOrder().filter(n => !hide.includes(n) && this._room(n));
    const key = ns.join(",");
    if (box._key !== key) {
      box._key = key;
      box.innerHTML = ns.map(n => `<button class="card k-room" data-n="${n}"><span class="k-rn"></span><span class="k-rt num"></span><span class="k-rs num"></span></button>`).join("");
      box.querySelectorAll(".k-room").forEach(b => b.addEventListener("click", () => this._sheetRoom(+b.dataset.n, b)));
    }
    box.querySelectorAll(".k-room").forEach(b => {
      const r = this._room(+b.dataset.n); if (!r) return;
      const heats = r.element === "heating";
      setText(b.querySelector(".k-rn"), r.name);
      rollText(b.querySelector(".k-rt"), Number.isFinite(r.temp) ? `${this.fmt(r.temp, 1)}°` : "–");
      const wa = this._warmAt(+b.dataset.n);
      setText(b.querySelector(".k-rs"), [Number.isFinite(r.target) ? fill(K.target, { v: `${this.fmt(r.target, 1)}°` }) : null, heats ? K.heats : null, wa ? fill(this.t.warmAt, { t: wa }) : null].filter(Boolean).join(", "));
      if (b.classList.contains("heat") !== heats) b.classList.toggle("heat", heats);
    });
    setHidden(box, !ns.length);
  }
  _updateSimple() {
    const box = this.$("simple-fan"); if (!box || !this.hasAttribute("simple")) return;
    const boost = this.swOn("Intensivlueftung"), fixed = (this.st("Betriebsart") || {}).state === "eco_comfort" || boost;
    if (this._sfLevel && (this.num("Luefterstufe") === this._sfLevel.n || Date.now() - this._sfLevel.at > 8000)) this._sfLevel = null;
    const lvl = this._sfLevel ? this._sfLevel.n : this.num("Luefterstufe");
    box.querySelectorAll(".sf-lv button").forEach(b => { setAttr(b, "aria-pressed", !fixed && +b.dataset.n === lvl); setDisabled(b, fixed); });
    setAttr(this.$("sf-boost"), "aria-pressed", boost); setHidden(this.$("sf-boost"), !this.id("Intensivlueftung"));
    setHidden(this.$("sf-auto"), !fixed);
  }
  _applyLayout() {
    if (!this._layout || !this._edBars) return;
    if (this.hasAttribute("simple") !== !!this._layout.simple) {
      this.toggleAttribute("simple", !!this._layout.simple);
      const go = this.$("simple-go"); if (go) setAttr(go, "aria-checked", String(!!this._layout.simple));
      if (this._layout.simple && (this._current || "home") !== "home") this._tab("home", true);
      if (this._hass) this._update();
    }
    const L = this._layout, t = this.t, $ = id => this.$(id), ed = this.hasAttribute("editing"), off = b => L.hide.includes(b);
    const tog = (el, cls, v) => { if (el && el.classList.contains(cls) !== !!v) el.classList.toggle(cls, !!v); };
    const icon = (btn, html) => { if (btn._html !== html) { btn.innerHTML = html; btn._html = html; } };
    // hidden by the user: gone (while editing, a section shrinks to its bar); its companions in other looks go with it
    for (const [b, ids, gone] of [["status", ["status", "dk-bar"], ["hero"]], ["unit", ["unit-card", "dk-unit"], ["dk-air"]], ["water", ["water", "dk-water"], []], ["rooms", ["floors", "dk-rooms"], []]]) {
      ids.forEach(id => tog($(id), "lay-off", off(b))); gone.forEach(id => tog($(id), "lay-gone", off(b)));
    }
    const ord = this._order().filter(b => this._hasBlock(b)), live = ord.filter(b => !off(b));
    for (const bar of this._edBars) {
      const b = bar.dataset.b, vis = bar.querySelector(".ed-vis"), i = ord.indexOf(b), isOff = bar._off();
      tog(bar, "off", isOff);
      if (vis) {
        icon(vis, isOff ? EYE_OFF : EYE);
        const say = `${bar._name}: ${isOff ? t.editShow : t.editHide}`;
        if (vis.getAttribute("aria-label") !== say) { setAttr(vis, "aria-label", say); setAttr(vis, "title", isOff ? t.editShow : t.editHide); }
      }
      bar.querySelectorAll("[data-d]").forEach(x => { const no = !ord[i + +x.dataset.d]; if (x.disabled !== no) x.disabled = no; });
    }
    // the energy tab (once built): its sections shown or hidden; "now" and "running time" side by side while both show
    for (const [b, id] of [["yr", "e-yr-card"], ["out", "e-out-card"], ["ms", "e-ms-card"], ["house", "e-house-card"], ["chart", "e-main"], ["flow", "e-flow-card"], ["cost", "e-cost"], ["rod", "e-rod-card"], ["now", "e-now-card"], ["run", "e-run-card"], ["rec", "e-rec-card"], ["mon", "e-mon-card"], ["units", "e-units-card"]]) tog($(id), "lay-off", L.energy.includes(b));
    tog($("e-grid"), "solo", !ed && L.energy.includes("now") !== L.energy.includes("run"));
    const favs = this._updateFavs();
    // the order: unit and hot water side by side while they follow each other, else each across the page
    const iu = live.indexOf("unit"), iw = live.indexOf("water"), pair = iu >= 0 && iw >= 0 && Math.abs(iu - iw) === 1;
    const pos = b => String(10 + 10 * ord.indexOf(b)), top = this.shadowRoot.querySelector(".top");
    tog(top, "split", !pair); tog(top, "swap", pair && iw < iu);
    top.style.order = pair ? String(Math.min(+pos("unit"), +pos("water"))) : "";
    $("unit-card").style.order = pos("unit"); $("water").style.order = pos("water"); $("floors").style.order = pos("rooms");
    this._applyFold();
    // the control desk: its grid areas follow the order (wide and medium width); on a phone its pages
    const W = [], M = [], hw = [], hm = [];
    if (ed || !off("status")) { W.push('"bar bar bar"'); M.push('"bar bar"'); hw.push("auto"); hm.push("auto"); }
    let skip = null;
    for (const b of ord) {
      if (b === skip) continue;
      if (off(b)) { if (ed) { W.push(`"${b} ${b} ${b}"`); M.push(`"${b} ${b}"`); hw.push("auto"); hm.push("auto"); } continue; }
      if (pair && b !== "rooms") { skip = b === "unit" ? "water" : "unit"; W.push('"air unit water"'); hw.push("minmax(430px, auto)"); M.push('"unit unit"', '"air water"'); hm.push("auto", "auto"); }
      else if (b === "unit") { W.push('"air unit unit"'); hw.push("minmax(430px, auto)"); M.push('"unit unit"', '"air air"'); hm.push("auto", "auto"); }
      else { W.push(`"${b} ${b} ${b}"`); hw.push("auto"); M.push(`"${b} ${b}"`); hm.push("auto"); }
    }
    const dk = $("desk"), set = (k, v) => { if (dk.style.getPropertyValue(k) !== v) dk.style.setProperty(k, v); };
    set("--dk-aw", W.join(" ")); set("--dk-rw", hw.join(" ")); set("--dk-am", M.join(" ")); set("--dk-rm", hm.join(" "));
    $("dk-unit").style.order = pos("unit"); $("dk-air").style.order = String(+pos("unit") + 1); $("dk-water").style.order = pos("water"); $("dk-rooms").style.order = pos("rooms");
    for (const b of $("dk-nav").children) { const o = $(`dk-${b.dataset.go}`).style.order; if (b.style.order !== o) b.style.order = o; }
    this._dkPages();
    // single rooms and "all heating elements": dimmed while editing, with an eye to bring them back
    const rOrd = this._roomOrder(), setOrder = (el, n) => { const v = String(rOrd.indexOf(n)); if (el.style.order !== v) el.style.order = v; };
    for (const [n, tile] of this._rooms) { tog(tile.el, "lay-off", L.rooms.includes(n)); setOrder(tile.el, n); }
    this.shadowRoot.querySelectorAll(".dk-ch").forEach(ch => { const n = +ch.id.slice(6); tog(ch, "lay-off", L.rooms.includes(n)); setOrder(ch, n); });
    this.shadowRoot.querySelectorAll("[data-mv]").forEach(btn => {
      const n = +btn.dataset.room, peers = this._roomPeers(n, rOrd), j = peers.indexOf(n) + +btn.dataset.mv, no = j < 0 || j >= peers.length;
      if (btn.disabled !== no) btn.disabled = no;
    });
    tog(this.shadowRoot.querySelector(".allel"), "lay-off", off("allel"));
    this.shadowRoot.querySelectorAll("#floors .floor").forEach(f => {
      const n = String(Math.max(1, f.querySelectorAll(ed ? ".room" : ".room:not(.lay-off)").length));
      tog(f, "lay-off", !f.querySelector(".room:not(.lay-off)"));
      if (f.style.getPropertyValue("--n") !== n) f.style.setProperty("--n", n);  // floors share a line as wide as their rooms
    });
    this.shadowRoot.querySelectorAll(".ed-eye").forEach(eye => {
      const n = eye.dataset.room ? +eye.dataset.room : null, hidden = n === null ? off("allel") : L.rooms.includes(n);
      icon(eye, hidden ? EYE_OFF : EYE);
      const say = `${n === null ? t.allEl : (this._room(n) || {}).name || ""}: ${hidden ? t.editShow : t.editHide}`;
      if (eye.getAttribute("aria-label") !== say) { setAttr(eye, "aria-label", say); setAttr(eye, "title", hidden ? t.editShow : t.editHide); }
    });
    setHidden($("ed-empty"), ed || favs > 0 || !(off("status") && ord.every(off)));
    this._costVis();
    const outChip = $("c-out-wrap"), showOut = off("unit"); if (outChip.hidden !== !showOut) setHidden(outChip, !showOut);  // else the picture says it
  }

  // ---------- live values ----------
  _update() {
    if (!this._built || !this._hass) return;
    if (!this._nwChecked) { this._nwChecked = true; Promise.resolve(this._whatsNew()).then(open => { if (!open) this._newsFirst(); }); }
    this._updateOffline();
    const t = this.t;
    this._setDark();
    const look = (this._config || {}).look;  // the look chosen in the settings; relief unless another one is shown
    this.toggleAttribute("tiles", look === "tiles");
    const desk = look === "desk" && !(this._layout || {}).simple;  // the simple view: the control desk's plain sections
    this.toggleAttribute("desk", desk); this.toggleAttribute("softui", !desk && look !== "tiles");
    this._deskPlace(desk);
    this._updateSimple();
    if (this._crop) this._crop();
    if (look === "tiles") loadTileFont((this._config || {}).static);
    this.toggleAttribute("rm-small", (this._config || {}).rooms_size === "compact");  // one line per room
    const tl = (this._config || {}).tiles || {};  // the tile wall's layout, tile size and accent (options)
    setAttr(this, "tl-layout", tl.layout || "row"); setAttr(this, "tl-size", tl.size || "medium"); setAttr(this, "tl-accent", tl.accent || "amber"); setAttr(this, "rl-accent", (this._config || {}).accent || "green");
    const deg = key => { const v = this.num(key); return v === null ? "–" : `${this.fmt(v)}°`; };
    rollText(this.$("c-out"), this.num("T3Frischluft") === null ? "–" : `${this.fmt(this.num("T3Frischluft"))} °C`);  // small values: °C, large numbers: °
    const op = this.st("AktuellerBetrieb");
    setHidden(this.$("c-op"), !op);
    if (op) setText(this.$("c-op"), this._hass.formatEntityState ? this._hass.formatEntityState(op) : op.state);
    const fault = (this.st("Stoerung") || {}).state === "on", filter = (this.st("FilterRestStunden_warning") || {}).state === "on";
    this._updateAlerts();  // first: its warnings are points of the health check too
    const hcWarn = this._health().filter(c => c.lvl !== "ok" && c.lvl !== "off").length;  // the health check's points
    const hcText = hcWarn === 1 ? t.hc.warn1 : fill(t.hc.warn, { n: hcWarn });
    setText(this.$("c-ok"), this._offline ? t.noConn : fault ? t.fault : filter ? t.filter : hcWarn ? hcText : t.ok);
    // the same state as a sentence: the tile wall's headline and the wall tablet
    this._head = this._offline ? `${t.noConn}.` : fault ? t.heroFault : filter ? t.heroFilter : hcWarn ? `${hcText}.` : t.heroOk;
    this._updateKiosk();
    // both filters marked in the diagram: amber while a change is coming up, red once it is due
    const fw = (this.st("FilterRestStunden_warning") || {}).attributes || {};  // the unit's own reminder counts as due
    const fg = this.$("filters"), due = filter && (this.hours("FilterRestStunden") === 0 || fw.unit_reports_due === true);
    fg.classList.toggle("soon", !!filter && !due); fg.classList.toggle("now", !!due);  // always drawn, coloured when a change is coming
    fg.querySelectorAll(".due").forEach(x => { setText(x, !filter ? "" : due ? t.filterDue : t.filterSoon); });
    // the bypass: fresh air past the heat exchanger while open
    const by = (this.st("Bypass") || {}).state === "on";
    this.$("bypass").style.display = by ? "" : "none";
    this.shadowRoot.querySelector("svg.diagram").classList.toggle("by", by);
    const health = fault || this._offline ? "bad" : filter || hcWarn ? "warn" : "ok";  // colour and symbol: the page's first answer
    setAttr(this.$("c-chip"), "class", `chip c-chip ${health}`); this.$("c-dot").pxHtml = health === "ok" ? CHECK : ALERT;
    // unit: the four airs at the pipe ends, the bands coloured from inlet to outlet
    const tc = this._tempColor.bind(this), tF = this.num("T3Frischluft"), tZ = this.num("T1Zuluft"), tA = this.num("T7Abluft"), tO = this.num("T4Fortluft");
    [["fresh", "T3Frischluft"], ["supply", "T1Zuluft"], ["extract", "T7Abluft"], ["exhaust", "T4Fortluft"]].forEach(([el, k]) => {
      setText(this.$(`v-${el}`), deg(k)); setText(this.$(`m-${el}`), deg(k));
      this.$(`m-${el}`).parentElement.style.setProperty("--rt", tempTint(this.num(k), this.hasAttribute("dark")));
    });
    const mid = (a, b) => (a !== null && b !== null ? (a + b) / 2 : a ?? b);
    [["be0", tA], ["be1", mid(tA, tO)], ["be2", tO], ["bf0", tF], ["bf1", mid(tF, tZ)], ["bf2", tZ]].forEach(([id, v]) => setAttr(this.$(id), "stop-color", tc(v)));
    // the air volume of the running level (entered from the commissioning report, else estimated: "≈")
    const flow = this.num("LuftmengeAktuell"), flowEst = !!((this.st("LuftmengeAktuell") || {}).attributes || {}).estimated;
    const flowTx = flow === null ? "" : `${flowEst ? "≈ " : ""}${this.fmt(flow, 0)} m³/h`;
    setText(this.$("v-airflow"), flowTx); setText(this.$("m-airflow"), flowTx);  // diagram, and the phone's air tiles
    const rs = this.num("DrehzahlZuluft"), re = this.num("DrehzahlAbluft");
    const rpm = v => v === null ? "–" : Math.round(v).toLocaleString(this._hass.language || undefined);
    setText(this.$("rpm-s-t"), rs === null ? "–" : `${rpm(rs)} ${t.dk.rpm}`); setText(this.$("rpm-e-t"), re === null ? "–" : `${rpm(re)} ${t.dk.rpm}`);
    this._rpm = rs || 0; this._rpmS = rs || 0; this._rpmE = re || 0;
    setText(this.$("by-v"), by ? t.bypassOn : t.bypassOff);
    // the filters as a chip: days left, coloured once a change is coming up
    const fl = this.hours("FilterRestStunden");
    const fstop = this.num("FilterAbschaltungTage");  // overdue: the days until the unit switches itself off
    setHidden(this.$("ch-flt"), fl === null); setText(this.$("f-left"), fl === null ? "" : fstop !== null ? fill(t.filterStop, { n: this.fmt(fstop, 0) }) : fill(t.filterLeft, { n: this.fmt(Math.max(0, Math.round(fl / 24)), 0) }));
    this.$("f-dot").style.background = this.$("filters").classList.contains("now") ? "var(--danger)" : this.$("filters").classList.contains("soon") ? "var(--warm)" : "var(--fg-3)";
    const rec0 = this.num("Waermerueckgewinnung");
    setText(this.$("hx-rec"), rec0 === null ? "" : fill(t.recBack, { n: this.fmt(rec0, 0) }));
    // the supply air between the exchanger and the condenser (T12), where the unit measures it
    const t12 = this.num("T12VorKondensator");
    this.$("m12").style.display = t12 === null ? "none" : ""; setText(this.$("m12-t"), t12 === null ? "" : `${this.fmt(t12)} °C`);
    // the heat pump: heating (condenser in the supply air warms it) or cooling (the roles swapped), off when the compressor stands
    const comp = this.num("DrehzahlKompressor"), opSt = this.st("AktuellerBetrieb"), mode = opSt ? opSt.state : null;
    const runs = (comp || 0) > 0, cooling = mode === "cooling";
    setAttr(this.$("hp-supply"), "class", `dg-coil ${runs ? (cooling ? "cold" : "warm") : ""}`);
    setAttr(this.$("hp-exhaust"), "class", `dg-coil ${runs ? (cooling ? "warm" : "cold") : ""}`);
    setAttr(this.$("hp-comp"), "class", `dg-comp${runs ? " on" : ""}`);
    this.$("hp-glow").style.display = runs ? "" : "none";
    this.shadowRoot.querySelector("svg.diagram").style.setProperty("--glowc", cooling ? "var(--cold)" : "var(--water-hot)");
    setText(this.$("hp-s-name"), cooling ? t.evaporator : t.condenser); setText(this.$("hp-e-name"), cooling ? t.condenser : t.evaporator);
    // the chips: what the heat pump does (the supply air's step at the condenser), hot gas, suction gas, power
    const sgn = v => `${v > 0 ? "+" : v < 0 ? "−" : "±"}${this.fmt(Math.abs(v))}°`;
    const t13 = this.num("T13Kompressor"), t14 = this.num("T11Sauggas"), p14 = this.num("DruckVerdampfer"), pw = this.num("LeistungKompressor");
    const thaw = runs && this.swOn("Abtauen");  // defrosting the evaporator: the supply air cools down for a few minutes
    const copNow = this.num("COPWaermepumpe");  // a value from its sheet, so the tile says there is more behind it
    setText(this.$("hp-step"), thaw ? t.hpDefrost : runs ? `${cooling ? t.hpCoolsShort : t.hpHeatsShort}${t12 !== null && tZ !== null ? ` ${sgn(tZ - t12)}` : ""}${!cooling && copNow !== null && this.num("Vereisung") === null ? `, COP ${this.fmt(copNow, 1)}` : ""}` : t.hpOff);
    setHidden(this.$("hp-open"), comp === null);
    this.$("hp-dot").style.background = thaw || (runs && cooling) ? "var(--cold)" : runs ? "var(--water-hot)" : "var(--fg-3)";
    // the evaporator's ice while heating: a bar in the heat pump tile and the coil filling up in the diagram
    const ice = this.num("Vereisung"), iceOn = runs && !cooling && (ice !== null || thaw);
    const ib = this.$("hp-ice"); if (ib.hidden !== !iceOn) setHidden(ib, !iceOn);
    // the COP (moved from the line above) on the left, the ice on the right
    setText(this.$("hp-ice-l"), copNow !== null && !thaw ? `COP ${this.fmt(copNow, 1)}` : t.ice);
    setText(this.$("hp-ice-v"), thaw || ice === null ? "" : copNow !== null ? fill(t.iceShort, { n: this.fmt(ice, 0) }).replace(" ", "\u00a0") : `${this.fmt(ice, 0)}\u00a0%`);
    setAttr(this.$("hp-ice-bar"), "style", `transform: scaleX(${(thaw ? 1 : clamp(ice || 0, 0, 100) / 100).toFixed(3)})`);
    ib.classList.toggle("thaw", thaw); ib.classList.toggle("high", !thaw && (ice || 0) >= 80);
    const ih = iceOn ? (thaw ? 1 : clamp(ice || 0, 0, 100) / 100) : 0;
    setAttr(this.$("hp-ice-fill"), "style", `transform: scaleY(${ih.toFixed(3)})`);
    this.$("hp-ice-fill").classList.toggle("thaw", thaw);
    setText(this.$("hp-ice-t"), !iceOn ? "" : thaw ? t.hpDefrost : fill(t.iceShort, { n: this.fmt(ice, 0) }));
    setHidden(this.$("ch-hot"), !runs || t13 === null); setText(this.$("hp-hot"), t13 === null ? "" : `${this.fmt(t13)} °C`);
    setHidden(this.$("ch-suc"), !runs || (t14 === null && p14 === null));
    setText(this.$("hp-suc"), [t14 === null ? null : `${this.fmt(t14)} °C`, p14 === null ? null : `${this.fmt(p14, 1)} bar`].filter(Boolean).join(GAP));
    setHidden(this.$("ch-pw"), !runs || pw === null); setText(this.$("hp-pw"), pw === null ? "" : pw >= 1000 ? `${this.fmt(pw / 1000, 1)} kW` : `${this.fmt(pw, 0)} W`);
    const fDue = (this.$("filters").classList.contains("now") && t.filterDue) || (this.$("filters").classList.contains("soon") && t.filterSoon) || t.filterOk;
    setText(this.$("unit-sr"), fill(t.unitSay, {
      a: deg("T7Abluft"), z: deg("T1Zuluft"), r: deg("T3Frischluft"), o: deg("T4Fortluft"),
      h: runs ? `${thaw ? t.hpDefrosts : cooling ? t.hpCools : t.hpHeats}, ${t.compressor} ${rpm(comp)} ${t.dk.rpm}` : t.hpIdle,
      b: `${t.bypass} ${by ? t.bypassOn : t.bypassOff}`, f: fDue }));
    const ld = this.num("KompressorLeistung");  // its load in %
    setText(this.$("hp-c-v"), runs ? `${rpm(comp)} ${t.dk.rpm}${ld !== null && ld > 0 ? `${GAP}${this.fmt(ld, 0)} %` : ""}` : "");
    setHidden(this.$("ch-comp"), comp === null || !runs);  // off: the heat pump's tile says so
    const load = this.num("KompressorLeistung");  // its load in % of its power
    // on a phone the compressor's speed stands in the heat pump tile (no tile of its own: the row stays even)
    setHidden(this.$("hp-crpm"), !runs || comp === null); setText(this.$("hp-crpm"), runs ? `${rpm(comp)}\u00a0${t.dk.rpm}${load !== null && load > 0 ? `${GAP}${this.fmt(load, 0)}\u00a0%` : ""}` : "");
    setText(this.$("comp"), runs ? `${rpm(comp)}\u00a0${t.dk.rpm}${load !== null && load > 0 ? ` (${this.fmt(load, 0)}\u00a0%)` : ""}` : t.compOff);  // breaks only before the load
    const co2 = this.num("CurrentCO2"), hum = this.num("LuftfeuchteRel");
    // CO₂ and humidity in one tile ("air quality"); with only one of them it is named after that one
    setHidden(this.$("air-wrap"), !co2 && hum === null); setHidden(this.$("co2-part"), !co2); setHidden(this.$("hum-part"), hum === null);
    setHidden(this.$("air-sep"), !co2 || hum === null);
    setText(this.$("air-l"), co2 && hum !== null ? t.airq : co2 ? "CO₂" : t.humidity);
    setText(this.$("co2"), `${this.fmt(co2, 0)}\u00a0ppm`); setText(this.$("hum"), `${this.fmt(hum, 0)}\u00a0%`);
    const boost = (this.st("Intensivlueftung") || {}).state === "on";
    setHidden(this.$("boost"), !this.st("Intensivlueftung"));
    setAttr(this.$("boost"), "aria-pressed", this.swOn("Intensivlueftung")); setAttr(this.$("boost-sw"), "aria-checked", this.swOn("Intensivlueftung"));
    setAttr(this.$("boost-sw"), "aria-busy", this.swBusy("Intensivlueftung"));
    const left = this.num("IntensivlueftungsRestDauer");
    // the time left, small below the name, while boost ventilation runs
    setHidden(this.$("boost-left"), !boost || left === null);
    setText(this.$("boost-left"), left > 0 ? fill(t.left, { m: this.fmt(left, 0) }) : t.leftSoon);
    const lvl = this.num("IstLuefterstufe") ?? this.num("Luefterstufe");
    setText(this.$("u-level"), boost ? t.levelBoost : lvl === null ? "–" : Math.round(lvl));
    // the tile wall's headline: is everything running, and the unit in one line
    setText(this.$("hero-h"), this._head);
    setText(this.$("hero-sub"), [op ? this.$("c-op").textContent : null, boost ? t.levelBoost : lvl === null ? null : fill(t.heroLevel, { n: Math.round(lvl) }),
      this.num("T3Frischluft") === null ? null : fill(t.heroOut, { v: deg("T3Frischluft") })].filter(Boolean).join(", "));
    const rec = this.num("Waermerueckgewinnung");
    setHidden(this.$("rec-wrap"), rec === null); setText(this.$("rec"), `${this.fmt(rec, 0)} %`);
    this._level = boost ? 4.5 : (lvl || 0);
    // hot water
    const hasWater = !!this.st("WarmwasserIstTemperatur");
    setHidden(this.$("water"), !hasWater);
    setHidden(this.$("t3-open"), this.$("dk-t3").hidden = !this.st("T300Verdampfer"));
    this._updateT300Card();
    if (hasWater) {
      const w = this.num("WarmwasserIstTemperatur");
      rollText(this.$("w-temp"), w === null ? "–" : `${this.fmt(w)}°`);
      rollText(this.$("w-mid"), w === null ? "–" : `${this.fmt(w)} °C`);
      const sh = this.num("WarmwasserDuschminuten");
      setHidden(this.$("w-shower-wrap"), sh === null); rollText(this.$("w-shower"), `${this.fmt(sh, 0)} ${t.min}`);
      setText(this.$("w-shower-sub"), fill(t.showerSub, this._shower()));  // the options may have changed
      rollText(this.$("w-bottom"), this.num("WarmwasserUntenTemperatur") === null ? "–" : `${this.fmt(this.num("WarmwasserUntenTemperatur"))} °C`);
      const wn = this.st("SollWassertemperatur");
      setHidden(this.$("w-set-wrap"), !wn);
      const byShower = this._showerMode();
      setText(this.$("w-set-t"), byShower ? t.showerTarget : t.target);
      setAttr(this.$("w-dn"), "aria-label", byShower ? t.less : t.colder); setAttr(this.$("w-up"), "aria-label", byShower ? t.more : t.warmer);
      this._wStep.sync();
      const ch = this.num("WarmwasserLadezustand");
      setHidden(this.$("w-charge-wrap"), ch === null); setText(this.$("w-charge"), `${this.fmt(ch, 0)}\u00a0%`);
      const hl = ((this.st("WarmwasserDuschminuten") || {}).attributes || {}).hot_liters;  // litres warmer than the shower (older versions: none)
      const liters = typeof hl === "number" ? hl : ch === null ? null : Math.round(TANK_L * ch / 100 / 10) * 10;
      setHidden(this.$("w-liters-wrap"), liters === null); rollText(this.$("w-liters"), `≈ ${this.fmt(liters, 0)} l`);
      setText(this.$("w-liters-sub"), typeof hl === "number" ? t.litersHot : t.litersSub);
      const goal = this.num("SollWassertemperatur");  // without the charge: how far the water is on its way to its target
      const level = ch !== null ? ch / 100 : w !== null && goal ? clamp((w - 20) / Math.max(1, goal - 20), 0, 1) : 0;
      if (Math.abs((this._fill.target || 0) - level) > 0.001) this._fill.to(level, { damping: 1, response: 0.8 });
    }
    this._updateFunctions();
    this._updateQuick();
    this._updateRooms();
    if (this.hasAttribute("desk")) this._updateDesk();
    this._applyLayout();
    if (this._sheetRefresh) this._sheetRefresh();
    if (this._settingsBuilt && this._current === "settings") this._updateSettings();
    if (this._energyBuilt && this._eTab()) this._updateEnergy();
  }

  // ---------- the control desk (look "Leitstand") ----------
  // the page's own diagram (with its animation, taps and hover ring) moves into the desk's middle field and back
  _deskPlace(on) {
    const unit = this.$("unit"), desk = this.$("desk"); if (!unit || !desk) return;
    if (desk.hidden === !on && (on ? unit.parentElement.id === "dk-unit" : unit.parentElement.id !== "dk-unit")) return;
    setHidden(desk, !on);
    if (on) { this._unitHome = this._unitHome || { parent: unit.parentElement, next: unit.nextSibling }; const bar = this.$("dk-unit").querySelector(".ed-bar"); if (bar) bar.after(unit); else this.$("dk-unit").prepend(unit); }
    else if (this._unitHome) this._unitHome.parent.insertBefore(unit, this._unitHome.next);
    if (this._crop) this._crop();
  }
  _updateDesk() {
    const t = this.t, d = t.dk, $ = id => this.$(id), lang = this._hass.language || undefined;
    const deg = (k, digits = 1) => { const v = this.num(k); return v === null ? "–" : `${this.fmt(v, digits)}<small> °C</small>`; };
    const html = (el, v) => { if (el && el.innerHTML !== v) el.innerHTML = v; };
    const pos = (v, lo, hi) => `${clamp(((v ?? lo) - lo) / (hi - lo), 0, 1) * 100}%`;
    const led = (el, cls) => setAttr(el, "class", `led ${cls}`.trim());
    const hide = (el, v) => { if (el && el.hidden !== !!v) el.hidden = !!v; };  // only when it changes (iOS)
    // the bar
    const op = this.st("AktuellerBetrieb"), opv = op ? op.state : "";
    setText($("dk-op"), op ? (this._hass.formatEntityState ? this._hass.formatEntityState(op) : op.state) : "–");
    led($("dk-op-led"), opv === "heating" ? "heat" : opv === "cooling" ? "air" : opv === "off" ? "" : "ok");
    const fault = (this.st("Stoerung") || {}).state === "on";
    setText($("dk-fault"), this._offline ? t.noConn : fault ? d.on : d.none); led($("dk-fault-led"), fault || this._offline ? "bad" : "ok");
    const fl = this.hours("FilterRestStunden"), fw = (this.st("FilterRestStunden_warning") || {}).state === "on";
    hide($("dk-filter-wrap"), fl === null); setText($("dk-filter"), fl === null ? "" : fill(d.days, { n: this.fmt(Math.max(0, Math.round(fl / 24)), 0) }));
    led($("dk-filter-led"), fw ? (fl === 0 ? "bad" : "heat") : "ok");
    const out = this.num("T3Frischluft"); setText($("dk-out"), out === null ? "–" : `${this.fmt(out)} °C`);
    // air
    const lvl = this.num("IstLuefterstufe") ?? this.num("Luefterstufe"), boost = this.swOn("Intensivlueftung");
    const rpm = this.num("DrehzahlZuluft");
    setText($("dk-air-sub"), `${d.level} ${lvl === null ? "–" : this.fmt(lvl, 0)}${rpm ? `, ${this.fmt(rpm, 0)} ${d.rpm}` : ""}`);
    for (const k of ["T7Abluft", "T1Zuluft", "T3Frischluft", "T4Fortluft"]) {
      html($(`dk-v-${k}`), deg(k)); setAttr($(`dk-s-${k}`), "style", `transform: translateX(${pos(this.num(k), -10, 50)})`);
    }
    const sup = this.num("T1Zuluft"), ext = this.num("T7Abluft"), exh = this.num("T4Fortluft");
    setAttr($("dk-v-T1Zuluft"), "style", sup !== null && ext !== null && sup > ext + 1 ? "color: var(--dk-heat)" : "");
    setAttr($("dk-v-T4Fortluft"), "style", exh !== null && out !== null && exh < out ? "color: var(--dk-cold)" : "");
    if (this._dkLevel && (this.num("Luefterstufe") === this._dkLevel.n || Date.now() - this._dkLevel.at > 8000)) this._dkLevel = null;
    const shown = this._dkLevel ? this._dkLevel.n : this.num("Luefterstufe");
    const fixed = (this.st("Betriebsart") || {}).state === "eco_comfort" || boost;  // the unit chooses the level itself
    $("dk-levels").querySelectorAll("button").forEach(b => { setAttr(b, "aria-pressed", String(+b.dataset.n === shown)); if (b.disabled !== fixed) b.disabled = fixed; });
    setAttr($("dk-boost"), "aria-pressed", String(boost)); led($("dk-boost-led"), boost ? "air" : "");
    const left = this.num("IntensivlueftungsRestDauer"); setText($("dk-boost-left"), boost && left ? `${this.fmt(left, 0)} ${t.min}` : "");
    for (const [k, id, max, unit] of [["CurrentCO2", "co2", 2000, " ppm"], ["LuftfeuchteRel", "hum", 100, " %"], ["Waermerueckgewinnung", "rec", 100, " %"]]) {
      const v = this.num(k); hide($(`dk-${id}-wrap`), v === null || (k === "CurrentCO2" && v <= 0));
      setText($(`dk-${id}`), v === null ? "–" : `${this.fmt(v, 0)}${unit}`); setAttr($(`dk-${id}-bar`), "style", `transform: scaleX(${parseFloat(pos(v, 0, max)) / 100})${id === "rec" ? "; background: var(--dk-ok)" : ""}`);
    }
    // the unit's figures (the same as the cards say)
    setText($("dk-hp"), $("hp-step").textContent || "–");
    { const hc = this._health(); led($("dk-health-led"), hc.some(c => c.lvl === "bad") ? "bad" : hc.some(c => c.lvl === "warn") ? "heat" : "ok"); }
    // the evaporator's ice, as in the heat pump tile (only while it heats)
    hide($("dk-ice-wrap"), this.$("hp-ice").hidden); setText($("dk-ice"), this.$("hp-ice").classList.contains("thaw") ? t.hpDefrost : this.$("hp-ice-v").textContent);
    const fig = (id, src) => { const wrap = $(`dk-${id}-wrap`), from = $(src); hide(wrap, !from || !from.textContent || from.closest("[hidden]") !== null); setText($(`dk-${id}`), from ? from.textContent : "–"); };
    fig("pw", "hp-pw"); fig("hot", "hp-hot"); fig("suc", "hp-suc");
    setText($("dk-by"), $("by-v").textContent);
    // hot water
    const hasWater = !!this.st("WarmwasserIstTemperatur"); hide($("dk-water"), !hasWater);
    if (hasWater) {
      const mid = this.num("WarmwasserIstTemperatur"), target = this.num("SollWassertemperatur");
      html($("dk-w-mid"), deg("WarmwasserIstTemperatur"));
      setAttr($("dk-w-fill"), "style", `transform: scaleY(${parseFloat(pos(mid, 10, 60)) / 100})`); setAttr($("dk-w-tgt"), "style", `transform: translateY(-${pos(target, 10, 60)})`);
      setText($("dk-w-bottom"), this.num("WarmwasserUntenTemperatur") === null ? "–" : `${this.fmt(this.num("WarmwasserUntenTemperatur"))} °C`);
      const ch = this.num("WarmwasserLadezustand"); hide($("dk-w-charge-wrap"), ch === null); setText($("dk-w-charge"), `${this.fmt(ch, 0)} %`);
      const sh = this.num("WarmwasserDuschminuten"); hide($("dk-w-shower-wrap"), sh === null); setText($("dk-w-shower"), `${this.fmt(sh, 0)} ${t.min}`);
      setText($("dk-w-liters"), $("w-liters").textContent); hide($("dk-w-liters-wrap"), $("w-liters-wrap").hidden);
      const relayHp = this.swOn("T300RelaisKompressor"), relayEl = this.swOn("T300RelaisHeizstab");
      led($("dk-w-led"), relayHp || relayEl ? "water" : ""); $("dk-w-fill").parentNode.classList.toggle("heat", !!(relayHp || relayEl)); setText($("dk-w-st"), relayEl ? d.heater : relayHp ? d.loads : d.idle);
      const full = this.st("WarmwasserVollUm"), at = full ? Date.parse(full.state) : NaN, showFull = (relayHp || relayEl) && Number.isFinite(at) && at > Date.now();
      hide($("dk-w-full-wrap"), !showFull);
      setText($("dk-w-full"), showFull ? new Date(at).toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" }) : "");
      hide($("dk-w-set-wrap"), !this.st("SollWassertemperatur"));
      setText($("dk-w-set-t"), this._showerMode() ? t.showerTarget : d.target);
      this._dkStep.sync();
    }
    // rooms: one channel each
    const rooms = ((this._config || {}).rooms || []).filter(r => this.id(`NBE${r.n}Thermostat`));
    const key = rooms.map(r => r.n).join(",");
    if (key !== this._dkRoomKey) {
      this._dkRoomKey = key;
      $("dk-chan").innerHTML = rooms.map(r => `<div class="dk-ch" id="dk-ch-${r.n}"><span class="ed-tools"><button class="ed-btn" data-room="${r.n}" data-mv="-1" aria-label="${t.editLeft}" title="${t.editLeft}">${ARROW_LEFT}</button><button class="ed-btn ed-eye" data-room="${r.n}"></button><button class="ed-btn" data-room="${r.n}" data-mv="1" aria-label="${t.editRight}" title="${t.editRight}">${ARROW_RIGHT}</button></span>
        <button class="dk-ch-nm" data-room="${r.n}"><span></span><i class="led"></i></button>
        <div class="dk-ch-t"><span class="ist"></span><small class="soll"></small></div>
        <div class="dk-sl"><i></i><u></u></div>
        <div class="dk-ch-step"><button data-d="-1" aria-label="${t.colder}">−</button><button data-d="1" aria-label="${t.warmer}">+</button></div></div>`).join("");
      $("dk-chan").querySelectorAll(".dk-ch").forEach(ch => ch.querySelectorAll(".dk-ch-step button").forEach(b =>
        b.addEventListener("click", () => this._roomStep(+ch.id.slice(6), +b.dataset.d))));
    }
    let heating = 0;
    for (const { n } of rooms) {
      const r = this._room(n), ch = $(`dk-ch-${n}`); if (!r || !ch) continue;
      const digits = r.step < 1 && !Number.isInteger(r.target) ? 1 : 0;
      setText(ch.querySelector(".dk-ch-nm span"), r.name);
      led(ch.querySelector(".dk-ch-nm .led"), r.element === "heating" ? "heat" : ""); ch.classList.toggle("heat", r.element === "heating");
      if (r.element === "heating") heating++;
      setText(ch.querySelector(".ist"), r.temp == null ? "–" : this.fmt(r.temp));
      setText(ch.querySelector(".soll"), ` / ${this.fmt(r.target, Math.max(digits, 1))}`);
      setAttr(ch.querySelector(".dk-sl i"), "style", `transform: translateX(${pos(r.temp, 15, 27)})`); setAttr(ch.querySelector(".dk-sl u"), "style", `transform: translateX(${pos(r.target, 15, 27)})`);
      const [dn, up] = ch.querySelectorAll(".dk-ch-step button"), dOff = !r.available || r.target <= r.min, uOff = !r.available || r.target >= r.max;
      if (dn.disabled !== dOff) dn.disabled = dOff; if (up.disabled !== uOff) up.disabled = uOff;
    }
    hide($("dk-rooms"), !rooms.length);
    setText($("dk-els"), rooms.length ? fill(t.allOn, { a: rooms.filter(({ n }) => (this._room(n) || {}).mode === "heat").length, b: rooms.length }) : "");
  }

  // ---------- the air: flowing along the tubes with the level, the fans turning by their speed ----------
  _buildAir() {
    this._flows = [...this.shadowRoot.querySelectorAll(".flow")];
    this._speed = new Spring(0, () => {}); this._angleS = 0; this._angleE = 0; this._flowOff = 0;
  }
  _tempColor(v) {  // cold blue below 5 °C, a neutral grey around 20 °C, warm orange from 35 °C
    if (v === null || v === undefined) return "#9aa6b2";
    const mix = (a, b, f) => `rgb(${a.map((x, i) => Math.round(x + (b[i] - x) * f)).join(",")})`;
    const cold = [90, 160, 230], mid = [176, 184, 192], warm = [242, 112, 44];
    return v <= 20 ? mix(cold, mid, clamp((v - 5) / 15, 0, 1)) : mix(mid, warm, clamp((v - 20) / 15, 0, 1));
  }
  _startAir() {
    if (this._air || !this._flows) return;
    let last = performance.now();
    const step = t => {
      const dt = Math.min(0.05, (t - last) / 1000); last = t;
      // the air flows faster with a higher level (it stops with the fans); the fans turn by their own speed
      const want = (this._rpmS || this._rpmE) ? (this._level || 1) : 0;
      if (Math.abs(this._speed.target - want) > 0.01) this._speed.to(want, { damping: 1, response: 0.9 });
      const moving = !reduceMotion.matches;
      if (moving) this._flowOff -= dt * 12 * this._speed.x;
      this._flows.forEach(f => setAttr(f, "stroke-dashoffset", this._flowOff.toFixed(1)));
      const fanStep = rpm => (moving ? clamp(rpm, 0, 3000) / 60 * 360 * dt * 0.12 : 0);
      this._angleS = (this._angleS + fanStep(this._rpmS || 0)) % 360; this._angleE = (this._angleE + fanStep(this._rpmE || 0)) % 360;
      setAttr(this.$("fan-s"), "transform", `rotate(${this._angleS.toFixed(1)})`);
      setAttr(this.$("fan-e"), "transform", `rotate(${this._angleE.toFixed(1)})`);
      const lvl = clamp(this._fill.x, 0, 1), top = 324 - 318 * lvl, amp = moving && lvl > 0.02 ? 2 : 0, ts = t / 1000;
      let d = `M0 ${top.toFixed(1)}`;
      for (let x = 0; x <= 150; x += 6) d += ` L${x} ${(top + Math.sin(x / 22 + ts * 1.4) * amp + Math.sin(x / 9 - ts) * amp * 0.4).toFixed(1)}`;
      setAttr(this.$("w-wave"), "d", `${d} L150 330 L0 330 Z`);
      this._air = requestAnimationFrame(step);
    };
    this._air = requestAnimationFrame(step);
  }

  // ---------- running functions: a card each, springing in and out ----------
  _updateFunctions() {
    const t = this.t;
    let who = "";
    for (const f of FUNCS) {
      const sts = f.on.map(k => this.st(k)).filter(Boolean), on = sts.some(st => st.state === "on");
      const planned = f.k === "holiday" && !on && !!(sts[0] && sts[0].attributes.plan_on_at);
      const shown = on || planned, running = on && f.run(sts.find(st => st.state === "on"), this);
      if (running && ["solar", "price", "boostww", "legionella"].includes(f.k) && !who) who = t.fn[f.k][0];
      const card = this._fnCards.get(f.k);
      if (shown && !card) this._showFn(f);
      else if (!shown && card && !card.leaving) this._hideFn(f.k);
      if (shown) this._fnDetail(f, running, planned);
    }
    const relay = ["T300RelaisHeizstab", "T300RelaisKompressor"].find(k => this.swOn(k));  // what really heats the water now
    if (!who && relay) who = relay === "T300RelaisHeizstab" ? t.heaterRuns : t.pumpRuns;
    // tapped: today's running time and starts of what runs, for a few seconds
    const [hours, starts] = RELAY_RUNTIME[relay] || [], runs = !!relay && !!this.st(hours);
    this._wRelay = runs ? relay : null;
    if (runs && Date.now() < (this._wDetail || 0)) {
      const n = this.num(starts), h = this.num(hours) || 0;
      who = fill(t.runToday, { h: h < 1 ? `${this.fmt(Math.round(h * 60), 0)} min` : `${this.fmt(h, 1)} h`, s: n === null ? "" : `${GAP}${n === 1 ? t.e.start : fill(t.e.starts, { n: this.fmt(n, 0) })}` });
    }
    const chip = this.$("w-working");
    chip.classList.toggle("heater", relay === "T300RelaisHeizstab");  // the costly way: red, not orange
    chip.classList.toggle("tap", runs); setAttr(chip, "title", runs ? t.runTap : "");
    const full = this.st("WarmwasserVollUm"), fullAt = full ? Date.parse(full.state) : NaN;
    if (who && relay && !(runs && Date.now() < (this._wDetail || 0)) && Number.isFinite(fullAt) && fullAt > Date.now())
      who = `${who}, ${fill(t.fullAt, { t: new Date(fullAt).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" }) })}`;
    this.shadowRoot.querySelector(".tankA").classList.toggle("heat", !!relay);  // the tank glows
    setHidden(chip, !who); setText(this.$("w-who"), who); setHidden(this.$("w-hint"), !!who);
  }
  _warmAt(n) {  // "18:40": when the room, below its target now, will probably be warm (sensor per room), or null
    const st = this.st(`NBE${n}WarmUm`), at = st ? Date.parse(st.state) : NaN;
    return Number.isFinite(at) && at > Date.now() ? new Date(at).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" }).replace(/^0(?=.*[AP]M)/, "") : null;
  }
  _moldRooms() {  // the names of the rooms at risk of mould (humid at the coldest spot of their walls for hours)
    return ((this._config || {}).rooms || []).filter(r => this.swOn(`NBE${r.n}Schimmelgefahr`)).map(r => (this._room(r.n) || {}).name || String(r.n));
  }
  _moldWay() {  // the text for what the mould watch does in this operating mode: one level up, bursts in ECO comfort, or nothing
    const mode = (this.st("Betriebsart") || {}).state;
    return mode === "eco_comfort" ? 3 : mode === "summer" || mode === "winter" ? 1 : 4;
  }
  _unitSetsLevel() { return (this.st("Betriebsart") || {}).state === "eco_comfort"; }
  _openWindows() {  // the names of the rooms with an open window (seen from their falling temperature)
    return ((this._config || {}).rooms || []).filter(r => this.swOn(`NBE${r.n}FensterOffen`)).map(r => (this._room(r.n) || {}).name || String(r.n));
  }
  _fnDetail(f, running, planned) {
    const card = this._fnCards.get(f.k); if (!card) return;
    const t = this.t, words = t.fn[f.k], c = t.chip, lang = this._hass.language || undefined;
    const when = iso => new Date(iso).toLocaleString(lang, { weekday: "short", day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit" });
    const soon = iso => {  // short: the weekday and time within the next six days, else the date
      const d = new Date(iso);
      return d - Date.now() < 6 * 86400000 ? d.toLocaleString(lang, { weekday: "short", hour: "2-digit", minute: "2-digit" }) : d.toLocaleDateString(lang, { day: "numeric", month: "numeric" });
    };
    const status = f.status && this.st(f.status), said = status ? (this._hass.formatEntityState ? this._hass.formatEntityState(status) : status.state) : t.fnOn;
    let full = said, short = said;
    if (f.k === "holiday") {
      const a = (this.st("Urlaubsmodus") || {}).attributes || {};
      if (planned) { full = fill(t.fnPlanned, { d: when(a.plan_on_at) }); short = fill(c.from, { d: soon(a.plan_on_at) }); }
      else if (a.plan_off_at) { full = fill(words[2], { d: when(a.plan_off_at) }); short = fill(c.until, { d: soon(a.plan_off_at) }); }
      else full = short = words[this._unitSetsLevel() ? 3 : 1];
    } else if (f.k === "party") {  // until when, then everything back
      const until = ((this.st("Partymodus") || {}).attributes || {}).until;
      full = until ? `${words[1]}, ${fill(words[2], { d: when(until) })}` : words[1]; short = until ? fill(c.until, { d: soon(until) }) : t.fnOn;
    } else if (f.k === "window") {  // the rooms whose window is open now, their heating panels locked meanwhile
      const rooms = this._openWindows().join(", ");
      full = rooms ? fill(words[1], { r: rooms }) : words[2]; short = rooms ? fill(c.winOpen, { r: rooms }) : c.winClosed;
    } else if (f.k === "mold") {  // the rooms at risk of mould now, and what is done about it
      const rooms = this._moldRooms().join(", ");
      full = rooms ? fill(words[this._moldWay()], { r: rooms }) : words[2]; short = rooms ? fill(c.moldRisk, { r: rooms }) : c.moldNone;
    } else if (f.k === "coolrel") {
      full = short = running ? words[1] : words[2];
    } else if (running && f.temp) {
      full = fill(words[1], { t: this.fmt(this.num(f.temp), 0) }); short = fill(f.k === "boostww" ? c.boost : c.heat, { t: this.fmt(this.num(f.temp), 0) });
    } else if (running && f.k === "cooling") {
      full = fill(words[1], { l: this.fmt(this.num("KuehlStufe"), 0) }); short = fill(c.cool, { l: this.fmt(this.num("KuehlStufe"), 0) });
    } else if (running && f.k === "legionella") { full = words[1]; short = c.hot; }
    else if (f.k === "legionella" && status && status.attributes.planned_next) {
      full = fill(t.fnNext, { s: said, d: when(status.attributes.planned_next) }); short = soon(status.attributes.planned_next);
    }
    setText(card.querySelector(".ft"), short);
    card.classList.toggle("run", !!running);
    setHidden(card.querySelector(".live"), !running);
    const name = words[0];
    setAttr(card, "title", `${name}: ${full}`); setAttr(card, "aria-label", `${name}: ${full}`);
  }
  _showFn(f) {  // a chip in the status row, a hint and not a switch: a tap opens the function's settings
    const t = this.t, el = document.createElement("button");
    el.className = "fchip"; el.style.setProperty("--tint", `var(${f.tint})`);
    el.innerHTML = `<span class="fi"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${f.icon}" fill="none" stroke="var(${f.tint})" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
      <b>${t.chip[f.k] || t.fn[f.k][0]}</b><span class="ft num"></span><span class="live" hidden></span>`;
    el.addEventListener("click", () => this._openSetting(f.sec));
    el.appear = new Spring(0, v => { el.style.opacity = clamp(v, 0, 1).toFixed(3); el.style.scale = (0.85 + 0.15 * v).toFixed(4); });
    el.appear.set(0);
    const order = FUNCS.map(x => x.k), next = order.slice(order.indexOf(f.k) + 1).map(k => this._fnCards.get(k)).find(x => x && !x.leaving);
    this.$("status").insertBefore(el, next || null);
    this._fnCards.set(f.k, el);
    el.appear.to(1, { damping: 0.75, response: 0.35 });
  }
  _hideFn(k) {
    const el = this._fnCards.get(k); if (!el || el.leaving) return;
    el.leaving = true; this._fnCards.delete(k);
    el.appear.to(0, { damping: 1, response: 0.25, onRest: () => el.remove() });
  }
  // the settings of a function: its section, an automatic function opened in place
  _openSetting(sec) {
    if (this._current !== "settings") this._tab("settings");
    const auto = SETTINGS.some(x => x.id === sec && x.auto);
    this._showSection(auto ? "auto" : sec, true);
    const head = auto && this.$(`ah-${sec}`);
    if (head) {
      if (head.getAttribute("aria-expanded") !== "true") head.click();
      requestAnimationFrame(() => head.scrollIntoView({ block: "center", behavior: reduceMotion.matches ? "auto" : "smooth" }));
    }
  }

  // ---------- rooms ----------
  _updateRooms() {
    const rooms = (this._config || {}).rooms || [];
    const key = rooms.map(r => `${r.n}:${r.floor}`).join(",");
    if (key !== this._roomKey) {  // the rooms or their floors changed: build the tiles anew
      this._roomKey = key; this._rooms.clear();
      const box = this.$("floors"); box.replaceChildren(...box.querySelectorAll(":scope > .ed-bar"));  // the edit mode's bar stays
      const floors = [0, 1, -1].filter(f => rooms.some(r => r.floor === f)), several = floors.length > 1;
      // the heating panels of all rooms at once: a switch in the rooms' heading, next to what it switches
      const allel = this.id("WaermeelementeAlle") ? `<span class="allel"><button class="chip soft pill-switch pill-btn" id="allel-btn" aria-label="${this.t.allEl}">
          <svg class="elem" viewBox="0 0 24 24" aria-hidden="true">${RADIATOR}</svg><span class="pill-text">${this.t.allElShort}<small id="allel-sum"></small></span>
          <span class="switch" id="allel-sw" aria-hidden="true" aria-checked="false"></span></button><button class="ed-btn ed-eye" data-allel="1"></button></span>` : "";
      for (const f of floors) {
        const sec = document.createElement("section"), first = f === floors[0]; sec.className = "floor";
        sec.innerHTML = `<div class="floor-head"><h2>${several ? this.t.floors[String(f)] : this.t.rooms}</h2>${first ? `<span class="floor-acts">${allel}<button class="opens" id="rooms-hist" aria-haspopup="dialog">${CHART.replace("<svg ", '<svg class="oi" ')}${this.t.roomsHist}${CHEV_S}</button></span>` : ""}</div><div class="rooms"></div>`;
        box.appendChild(sec);
        if (first && allel) sec.querySelector("#allel-btn").addEventListener("click", () => this._allElements());
        if (first) sec.querySelector("#rooms-hist").addEventListener("click", e => this._sheetRooms(e.currentTarget));
        for (const r of rooms.filter(x => x.floor === f)) {
          if (!this.id(`NBE${r.n}Thermostat`)) continue;
          const tile = this._roomTile(r.n); sec.querySelector(".rooms").appendChild(tile.el); this._rooms.set(r.n, tile);
        }
      }
    }
    for (const tile of this._rooms.values()) tile.render();
    const sw = this.shadowRoot.getElementById("allel-sw");
    if (sw) {
      const all = this.st("WaermeelementeAlle"), list = [...this._rooms.keys()].map(n => this._room(n)).filter(Boolean);
      const on = list.filter(r => r.mode === "heat").length;
      if (!this._allBusy) {
        const full = (all && all.state === "on") || false;
        setAttr(sw, "aria-checked", full);  // some rooms only: off, the text beside it counts them
      }
      setText(this.shadowRoot.getElementById("allel-sum"), fill(this.t.allOn, { a: on, b: list.length }));
    }
  }
  // switches every room's heating panel at once; undo puts each room back as it was (also when only some were on)
  _allElements() {
    const t = this.t, sw = this.shadowRoot.getElementById("allel-sw"), all = this.st("WaermeelementeAlle");
    const turnOn = !(all && all.state === "on");
    const before = [...this._rooms.keys()].map(n => this._room(n)).filter(Boolean).map(r => ({ entity: r.entity, mode: r.mode }));
    this._allBusy = true; setAttr(sw, "aria-checked", turnOn);
    this.call("switch", turnOn ? "turn_on" : "turn_off", { entity_id: this.id("WaermeelementeAlle") }).then(() => {
      this._allBusy = false;
      this._toast(turnOn ? t.allOnDone : t.allOff, () => Promise.all(before
        .filter(b => (b.mode === "heat" || b.mode === "auto") && b.mode !== (turnOn ? "heat" : "auto"))  // only rooms that changed
        .map(b => this.call("climate", "set_hvac_mode", { entity_id: b.entity, hvac_mode: b.mode }))));
    }, () => { this._allBusy = false; this._update(); });
  }
  _room(n) {
    const c = this.st(`NBE${n}Thermostat`); if (!c) return null;
    const a = c.attributes, el = this.st(`NBE${n}Waermeelement`);
    const pend = this._pending.get(n);
    if (pend && (Math.abs(a.temperature - pend.v) < 0.01 || Date.now() - pend.at > 8000)) this._pending.delete(n);
    return {
      name: this._short(a.friendly_name || `NBE${n}`), temp: a.current_temperature, target: this._pending.has(n) ? this._pending.get(n).v : a.temperature,
      min: a.min_temp, max: a.max_temp, step: a.target_temp_step || 0.5, mode: c.state, available: c.state !== "unavailable",
      element: el ? el.state : c.state === "heat" ? "ready" : "off", entity: c.entity_id,
    };
  }
  _roomTile(n) {  // the tile opens the room's sheet; its target changes only with − and + (a swipe just scrolls)
    const t = this.t, el = document.createElement("div");
    el.className = "card room tap"; setAttr(el, "role", "button"); el.tabIndex = 0;
    el.innerHTML = `<span class="state"></span><span class="ed-tools"><button class="ed-btn" data-room="${n}" data-mv="-1" aria-label="${t.editLeft}" title="${t.editLeft}">${ARROW_LEFT}</button><button class="ed-btn ed-eye" data-room="${n}"></button><button class="ed-btn" data-room="${n}" data-mv="1" aria-label="${t.editRight}" title="${t.editRight}">${ARROW_RIGHT}</button></span><div class="room-name"><span class="nm"></span><span class="icons"><span class="win" hidden><svg class="elem" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M12 3v18M4 12h8M14 7l5-3"/></svg></span><span class="lock" hidden><svg class="elem" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 11V8a5 5 0 0 1 10 0v3"/><rect x="5" y="11" width="14" height="10" rx="2"/></svg></span><span class="icon"></span></span></div>
      <div class="room-temp num"><span class="rt-v"></span><small>°</small></div>
      <div class="room-step"><button class="rs-btn" data-d="-1" aria-label="${t.colder}">−</button>
        <span class="rs-v"><small>${t.target}</small><b class="num tv"></b></span><button class="rs-btn" data-d="1" aria-label="${t.warmer}">+</button></div>`;
    const $ = s => el.querySelector(s), [dn, up] = el.querySelectorAll(".rs-btn");
    let r = null;
    const digits = () => (r && r.step < 1 && !Number.isInteger(r.target) ? 1 : 0);  // 18°, but 18,5°
    const ring = x => (x.element === "heating" ? "var(--warm)" : x.temp - x.target < -1 ? "var(--cold)" : "transparent");
    const render = () => {
      r = this._room(n); if (!r) return;
      setText($(".nm"), r.name);
      el.classList.toggle("heat", r.element === "heating");
      $(".icon").pxHtml = r.element === "heating" ? `<svg class="elem" viewBox="0 0 28 37" aria-hidden="true">${FLAME}</svg>`
        : `<svg class="elem ${r.element === "off" ? "off" : ""}" viewBox="0 0 24 24" aria-hidden="true">${RADIATOR}</svg>`;
      setAttr($(".icon"), "title", t.element[r.element] || "");
      setHidden($(".icon"), r.element === "off");  // a panel not released: no symbol (released: grey, heating: flame)
      const lk = this.st(`NBE${n}Tastensperre`), lock = $(".lock");  // the panel's key lock: lit while locked
      setHidden(lock, !lk || lk.state !== "on"); lock.classList.toggle("on", !!lk && lk.state === "on"); setAttr(lock, "title", lk ? (lk.state === "on" ? t.keyLockOn : t.keyLockOff) : "");
      const win = $(".win"), wOpen = this.swOn(`NBE${n}FensterOffen`);  // an open window, seen from the falling temperature
      if (win.hidden !== !wOpen) setHidden(win, !wOpen); setAttr(win, "title", wOpen ? t.winOpen : "");
      const none = r.temp === undefined || r.temp === null;
      rollText($(".rt-v"), none ? "–" : this.fmt(r.temp)); setHidden($(".room-temp small"), none);
      $(".state").style.setProperty("--ring", r.available && r.temp != null ? ring(r) : "transparent");
      el.style.setProperty("--rt", tempTint(r.temp, this.hasAttribute("dark")));
      rollText($(".tv"), `${this.fmt(r.target, digits())}°`);
      const wa = this._warmAt(n);  // below the target and warming up: when it will be there
      setText($(".rs-v small"), wa ? (wa.length > 5 || NARROW.matches ? wa : fill(t.targetAt, { t: wa })) : t.target);  // "7:27 PM" fills the space alone, on a narrow phone "15:48" too
      setAttr($(".rs-v"), "title", wa ? fill(t.warmAt, { t: wa }) : "");  // a value set with − / +: ° like the large numbers (°C is too wide between the keys)
      const dOff = !r.available || r.target <= r.min, uOff = !r.available || r.target >= r.max;
      if (dn.disabled !== dOff) dn.disabled = dOff; if (up.disabled !== uOff) up.disabled = uOff;
      setAttr(el, "aria-label", `${r.name}: ${this.fmt(r.temp)} °C, ${t.target} ${this.fmt(r.target, digits())} °C, ${t.element[r.element] || ""}`);
    };
    const saved = () => { const v = $(".rs-v"); v.classList.add("ok"); setTimeout(() => v.classList.remove("ok"), 1400); };
    [dn, up].forEach(btn => btn.addEventListener("click", e => { e.stopPropagation(); this._roomStep(n, Number(btn.dataset.d), saved); }));
    el.addEventListener("click", e => {
      if (e.target.closest(".rs-btn") || !r) return;
      // the tile wall: a tap opens the tile (- and +), another tap closes it again; the name of an open tile opens the details
      if (this.hasAttribute("tiles") && !this.hasAttribute("rm-small")) {
        if (!el.classList.contains("open")) {
          el.parentElement.querySelectorAll(".room.open").forEach(o => o.classList.remove("open"));
          el.classList.add("open");
          return;
        }
        if (!e.target.closest(".room-name")) { el.classList.remove("open"); return; }
      }
      this._sheetRoom(n, el);
    });
    el.addEventListener("keydown", e => { if (e.target === el && r && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); this._sheetRoom(n, el); } });
    return { el, render };
  }
  // with a mouse: tiles and buttons lean a little towards the pointer (not while editing, not with reduced motion). One
  // listener for the whole page; the larger a tile, the smaller its angle, so every edge lifts by about the same few pixels
  _tilt(root) {
    const live = new Map(); let on = null, x = 0, y = 0, frame = 0, last = 0;
    const step = now => {
      const k = 1 - Math.exp(-Math.min(50, now - last || 16) / 70); last = now; frame = 0;
      for (const [el, c] of live) {
        let rx = 0, ry = 0, z = 1, lx = 0, ly = 0; const w = el.offsetWidth, h = el.offsetHeight, big = Math.max(w, h);
        if (el === on && el.isConnected && big) {
          const b = el.getBoundingClientRect(), room = el.classList.contains("room"), lift = room ? 14 : 8, cap = big < 140 ? 9 : room ? 8 : 5;  // the rooms move the most
          const deg = size => Math.min(cap, Math.asin(Math.min(1, 2 * lift / size)) * 57.3);
          lx = clamp((x - b.left) / b.width * 2 - 1, -1, 1); ly = clamp((y - b.top) / b.height * 2 - 1, -1, 1); rx = ly * deg(h); ry = -lx * deg(w);
          z = el.matches(":active") && el.matches("button, [role=button]") && !el.querySelector("button:active") ? .98 : 1 + Math.min(.02, (room ? 3.6 : 2.2) / big);
        }
        c.rx += (rx - c.rx) * k; c.ry += (ry - c.ry) * k; c.z += (z - c.z) * k;
        c.lx += (lx - c.lx) * k; c.ly += (ly - c.ly) * k; c.la += ((el === on ? 1 : 0) - c.la) * k;  // light and shadow follow (relief)
        const still = Math.abs(rx - c.rx) + Math.abs(ry - c.ry) < .02 && Math.abs(z - c.z) < .0005;
        if (el !== on && (still || !el.isConnected)) {
          el.style.transform = ""; for (const p of ["--lx", "--ly", "--la"]) el.style.removeProperty(p);
          el.classList.remove("leaning"); live.delete(el); continue;
        }
        el.style.transform = `perspective(${Math.round(clamp(big * 3.9, 300, 1600))}px) rotateX(${c.rx.toFixed(2)}deg) rotateY(${c.ry.toFixed(2)}deg) scale(${c.z.toFixed(4)})`;
        for (const p of ["lx", "ly", "la"]) el.style.setProperty(`--${p}`, c[p].toFixed(3));
        el.classList.add("leaning");
        if (!still) wake();
      }
    };
    const wake = () => { if (!frame) frame = requestAnimationFrame(step); };
    const aim = el => { if (el !== on) { on = el; last = performance.now(); if (el && !live.has(el)) live.set(el, { rx: 0, ry: 0, z: 1, lx: 0, ly: 0, la: 0 }); } if (live.size) wake(); };
    root.addEventListener("pointermove", e => {
      x = e.clientX; y = e.clientY;
      const no = e.pointerType !== "mouse" || reduceMotion.matches || this.hasAttribute("editing");
      aim(no || !e.target.closest ? null : e.target.closest(TILT));
    });
    for (const ev of ["pointerdown", "pointerup"]) root.addEventListener(ev, () => { if (on) wake(); });
    this.addEventListener("pointerleave", () => aim(null));
  }
  // relief: the bright key of the tabs and choices glides from the old place to the new one (it is the chosen button's ::before)
  _glide(root) {
    const chosen = box => box.querySelector('[aria-selected="true"], [aria-pressed="true"]');
    root.addEventListener("click", e => {
      const box = e.target.closest && e.target.closest(".tabs, .seg"), old = box && chosen(box);
      if (!old || !this.hasAttribute("softui") || reduceMotion.matches) return;
      const a = old.getBoundingClientRect(), o = box.getBoundingClientRect();
      requestAnimationFrame(() => {
        const now = box.isConnected ? box : box.id && root.getElementById(box.id), el = now && chosen(now);  // a view may draw its choice anew
        if (!el || el === old) return;
        const b = el.getBoundingClientRect(), n = now.getBoundingClientRect(); if (!b.width) return;
        el.animate([{ transformOrigin: "0 0", transform: `translate(${a.left - o.left - b.left + n.left}px, ${a.top - o.top - b.top + n.top}px) scale(${a.width / b.width}, ${a.height / b.height})` },
          { transformOrigin: "0 0", transform: "none" }], { duration: 340, easing: "cubic-bezier(.3, 1.25, .5, 1)", pseudoElement: "::before" });
      });
    }, true);
  }
  // one step of a room's target: shown at once (tile and sheet); taps in a row are sent once, 0.6 s after the last
  _roomStep(n, d, done) {
    const r = this._room(n); if (!r || !r.available) return;
    const v = clamp(Math.round((r.target + d * r.step) / r.step) * r.step, r.min, r.max);
    this._pending.set(n, { v, at: Date.now() }); this._update();
    const timers = this._roomTimers || (this._roomTimers = new Map());
    clearTimeout(timers.get(n));
    timers.set(n, setTimeout(() => {
      timers.delete(n);
      const c = this.st(`NBE${n}Thermostat`); if (!c) return;
      const sent = this._roomSent || (this._roomSent = new Map()), last = sent.get(n);
      const has = last && Date.now() - last.at < 8000 ? last.v : c.attributes.temperature;
      if (Math.abs(v - has) < 0.01) return;  // back where it was: nothing to send
      const mine = { v, at: Date.now() }; sent.set(n, mine); this._pending.set(n, { ...mine });
      this.call("climate", "set_temperature", { entity_id: c.entity_id, temperature: v }).then(() => done && done(), () => {
        if (sent.get(n) === mine) { sent.delete(n); this._pending.delete(n); } this._update(); });
    }, 600));
  }

  _unit(key, d = 0) {  // "46 °C", "1.500 W", "30 min": the number entity's own unit
    const u = (((this.st(key) || {}).attributes || {}).unit_of_measurement || "").replace("L/min", "l/min");
    return v => `${this.fmt(v, Number.isInteger(v) ? 0 : d)}${u ? (u === "°C" || u === "%" ? (u === "%" ? " %" : "°") : ` ${u}`) : ""}`;  // 40° and 8 l/min, 40,5°
  }

  // ---------- energy: stacked columns per day (week, month) or month (year), from Home Assistant's statistics; today and
  // the running month live from the sensors. Back and forth through weeks, months and years. ----------
  _buildEnergy() {
    this._energyBuilt = true; this._ePer = "week"; this._eOff = 0; this._eSel = null; this._eStats = {}; this._eRec = {};
    this._eCmp = false; try { this._eCmp = localStorage.getItem("proxon-e-cmp") === "1"; } catch (_) { /* no storage */ }
    const t = this.t, e = t.e;
    this.$("v-energy").pxHtml = `<div class="e-grid" id="e-grid"><section class="card e-card" id="e-now-card"><span class="label">${t.now}</span><div class="e-mid num" id="e-now"></div><div class="e-key" id="e-now-key"></div></section>
        <section class="card e-card" id="e-run-card"><span class="label">${e.runtime}</span><div id="e-run"></div></section></div>
      <section class="card e-card" id="e-main">
        <div class="e-head"><div style="display:grid;gap:4px"><span class="label" id="e-title"></span><div class="e-big num" id="e-total"></div><div class="sub num" id="e-sub"></div></div>
          <div style="display:grid;gap:8px;justify-items:end"><div class="seg" id="e-per">${["week", "month", "year"].map(p => `<button data-p="${p}">${e.per[p]}</button>`).join("")}</div>
            <div class="e-nav"><button id="e-cmp" aria-pressed="false" aria-label="${e.cmp}" title="${e.cmp}"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 20v-8M12 20V9M18 20v-5"/><path d="M3 6h18" stroke-dasharray="2 3"/></svg></button><button id="e-csv" aria-label="${e.csv}" title="${e.csv}"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg></button><button id="e-prev" aria-label="${e.earlier}">‹</button><button id="e-next" aria-label="${e.later}">›</button></div></div></div>
        <div class="e-chart" id="e-chart" role="img"><div id="e-gridl"></div><div class="e-cols" id="e-cols"></div></div>
        <div class="e-xl" id="e-xl"></div>
        <div class="e-detail num" id="e-detail"></div>
        <div class="e-key" id="e-key"></div>
        <details class="e-table" id="e-table-wrap"><summary>${e.table}</summary><div class="e-tw" id="e-table"></div></details><p class="hint" id="e-empty" hidden>${e.none}</p><p class="hint" id="e-failed" hidden>${e.failed}</p></section>
      
      <section class="card e-card" id="e-flow-card" hidden>
        <div class="e-head"><span class="label">${t.flow.title}</span><div class="seg" id="flow-per">${["day", "week", "month"].map(p => `<button data-p="${p}">${t.flow.per[p]}</button>`).join("")}</div></div>
        <div class="e-big num" id="flow-big"></div><div class="sub num" id="flow-sub"></div><p class="hint flow-say" id="flow-say"></p>
        <svg class="flow-svg" id="flow-svg" role="img" aria-label="${t.flow.title}"></svg>
        <div class="flow-foot num" id="flow-foot"></div><p class="hint" id="flow-none" hidden>${t.flow.none}</p></section>
      <section class="card e-card" id="e-units-card" hidden><div class="e-head"><span class="label">${t.cu.title}</span><div class="seg" id="cu-per">${["week", "month", "year"].map(p => `<button data-p="${p}">${t.cu.per[p]}</button>`).join("")}</div></div>
        <div id="cu-tbl"></div><p class="hint" id="cu-say" hidden></p><p class="hint" id="cu-hint"></p></section>
      <section class="card e-card" id="e-cost"><span class="label">${e.cost}</span>
        <div class="e-cost-grid"><div><span class="sub">${e.running}</span><div id="e-cost-run"></div></div>
          <div id="e-cost-fc-wrap"><span class="sub">${e.expected}</span><div id="e-cost-fc"></div></div></div>
        <p class="hint" id="e-cost-none" hidden>${e.noPrice}</p></section>
      <div class="e-grid e-pair" id="e-pair"><section class="card e-card" id="e-rod-card" hidden><span class="label" id="rod-title"></span><div class="e-big num" id="rod-kwh"></div>
        <div class="sub num" id="rod-sub"></div><div class="rod-days" id="rod-days" aria-hidden="true"></div>
        <div class="rod-key" id="rod-key" hidden><i></i>${t.rodb.plain}<i class="b"></i>${t.rodb.withBoost}</div><p class="hint" id="rod-hint" hidden></p></section>
        <section class="card e-card" id="e-rec-card" hidden><span class="label">${e.recovery}</span>
        <div class="e-rec-head"><span class="e-mid num" id="e-rec-avg"></span><span class="sub num" id="e-rec-sub"></span></div>
        <svg class="e-rec" id="e-rec" viewBox="0 0 600 120" preserveAspectRatio="none" aria-hidden="true"></svg>
        <p class="hint" id="e-rec-none" hidden>${e.recNone}</p><p class="hint">${e.recHint}</p></section></div>
      <section class="card e-card" id="e-out-card" hidden><span class="label">${t.ol.title}</span><div class="e-big num" id="ol-total"></div><div class="sub num" id="ol-sub"></div>
        <div class="ol-days num" id="ol-days"></div><p class="hint" id="ol-hint"></p></section>
      <section class="card e-card yr-card" id="e-yr-card"><div class="yr-pair"><div class="yr-one"><button class="yr-teaser" id="yr-open" disabled>
        <span class="label">${t.yr.label}</span><span class="yr-t" id="yr-title"></span><span class="sub num" id="yr-since"></span>
        <span class="yr-stats num" id="yr-stats"></span><span class="yr-go">${t.yr.open} ›</span></button><p class="hint" id="yr-none" hidden>${t.yr.none}</p></div>
        <div class="yr-one"><button class="yr-teaser" id="mo-open" disabled>
        <span class="label">${t.yr.mLabel}</span><span class="yr-t" id="mo-title"></span><span class="sub num" id="mo-since"></span>
        <span class="yr-stats num" id="mo-stats"></span><span class="yr-go">${t.yr.open} ›</span></button><p class="hint" id="mo-none" hidden>${t.yr.mNone}</p></div>
        <div class="yr-one sv-one" id="sv-one" hidden><span class="label">${t.sv.title}</span>
          <div class="sv-row" id="sv-row"><span>${t.sv.ask}</span><div class="stepper"><button id="sv-dn" aria-label="${t.sv.less}">−</button><output class="num" id="sv-d"></output><button id="sv-up" aria-label="${t.sv.more}">+</button></div></div>
          <div class="sv-big"><span class="yr-t num" id="sv-big"></span><span class="sv-u" id="sv-u"></span></div><span class="sub num" id="sv-sub"></span>
          <p class="hint" id="sv-hint"></p></div></div></section>
      <section class="card e-card" id="e-house-card" hidden><span class="label">${t.house.title}</span>
        <div class="sv-big"><span class="e-big num" id="hs-big"></span><span class="sv-u" id="hs-u"></span></div><div class="sub num" id="hs-sub"></div>
        <div class="hs-class" id="hs-class" hidden><b id="hs-class-t"></b><div class="hs-scale" id="hs-scale" aria-hidden="true">${t.house.scale.map(x => `<span><i></i>${x}</span>`).join("")}</div><span class="num" id="hs-class-s"></span></div>
        <label class="sv-row hs-area"><span>${t.house.area}</span><span class="hs-in"><input class="num" id="hs-area" type="number" inputmode="numeric" min="0" max="600" step="1" placeholder="${t.house.areaPh}"> m²</span></label>
        <p class="hint" id="hs-hint"></p></section>
      <section class="card e-card" id="e-mon-card"><span class="label">${e.months}</span>
        <div class="e-tw" id="e-mon"></div><p class="hint" id="e-mon-none" hidden>${e.monNone}</p><p class="hint">${e.monHint}</p></section>
      <section class="card e-card" id="e-tr-card" hidden><span class="label">${t.tr.title}</span><div id="tr-body"></div></section>
      <section class="card e-card" id="e-ms-card" hidden><span class="label">${t.ms.title}</span><div class="sub num" id="ms-count"></div>
        <div class="ms-grid" id="ms-grid"></div><button class="link ms-all" id="ms-all" hidden></button><div class="ms-next" id="ms-next"></div></section>
      <section class="card e-card" id="e-fl-card" hidden><span class="label">${t.fl.title}</span><div class="sub" id="fl-sub"></div>
        <ol class="fl-list" id="fl-list" data-all="0"></ol><button class="link ms-all" id="fl-all" hidden></button></section>
      <section class="card e-card" id="e-ch-card" hidden><span class="label">${t.ch.title}</span><div class="sub" id="ch-sub"></div>
        <ol class="fl-list ch-list" id="ch-list" data-all="0"></ol><button class="link ms-all" id="ch-all" hidden></button></section>
      <section class="card e-card" id="e-wl-card" hidden><span class="label">${t.wl.title}</span><div class="sub num" id="wl-sub"></div>
        <ol class="fl-list wl-list" id="wl-list" data-all="0"></ol><button class="link ms-all" id="wl-all" hidden></button><p class="hint" id="wl-hint"></p></section>
      <section class="card e-card" id="e-fw-card" hidden><span class="label">${t.fw.title}</span><div class="sub num" id="fw-sub"></div>
        <ol class="fl-list" id="fw-list" data-all="0"></ol><button class="link ms-all" id="fw-all" hidden></button></section>
      <div class="e-foot"><p class="hint e-cost-line" id="e-cost-line" hidden>${e.noPriceLine} <a href="/config/integrations/integration/proxon_control" id="e-cost-link">${e.setUp}</a></p><p class="hint e-dash" id="e-dash" hidden>${t.edash.text} <button class="link" id="e-dash-go">${t.edash.go}</button></p>
      <p class="e-note">${e.note}</p></div>`;
    this.$("v-review").append(...["e-yr-card", "e-mon-card", "e-tr-card", "e-house-card", "e-ms-card", "e-fl-card", "e-ch-card", "e-wl-card", "e-fw-card"].map(id => this.$(id)));  // the looks back: their own tab
    this.$("v-energy").querySelectorAll("#e-per button").forEach(b => b.addEventListener("click", () => {
      this._ePer = b.dataset.p; this._eOff = 0; this._eSel = null; this._updateEnergy();
    }));
    this.$("e-prev").addEventListener("click", () => { this._eOff -= 1; this._eSel = null; this._updateEnergy(); });
    this.$("e-csv").addEventListener("click", () => this._eCsv());
    this.$("yr-open").addEventListener("click", ev => this._sheetYear(ev.currentTarget));
    this.$("mo-open").addEventListener("click", ev => this._sheetYear(ev.currentTarget, this._monthSel()));
    this.$("e-cost-link").addEventListener("click", ev => {  // to the integration's page, where "Configure" sets the price (inside Home Assistant)
      ev.preventDefault(); history.pushState(null, "", ev.currentTarget.getAttribute("href"));
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    });
    this.$("e-cmp").addEventListener("click", () => {
      this._eCmp = !this._eCmp; try { localStorage.setItem("proxon-e-cmp", this._eCmp ? "1" : "0"); } catch (_) { /* no storage */ }
      this._updateEnergy();
    });
    this.$("e-next").addEventListener("click", () => { this._eOff = Math.min(0, this._eOff + 1); this._eSel = null; this._updateEnergy(); });
    this.$("e-dash-go").addEventListener("click", () => this._addEnergyDash());
    this.$("ms-all").addEventListener("click", () => { this._msAll = !this._msAll; this._updateMilestones(); });
    this.$("fl-all").addEventListener("click", () => { this._flAll = !this._flAll; this._updateFaults(); });
    this.$("ch-all").addEventListener("click", () => { this._chAll = !this._chAll; this._updateChanges(); });
    this.$("wl-all").addEventListener("click", () => { this._wlAll = !this._wlAll; this._updateCharges(); });
    this.$("fw-all").addEventListener("click", () => { this._fwAll = !this._fwAll; this._updateFilters(); });
    this.$("ch-list").addEventListener("click", ev => { const b = ev.target.closest(".ch-back"); if (b && this._chBack[+b.dataset.i]) this._chPutBack(this._chBack[+b.dataset.i]); });
    this.$("v-energy").querySelectorAll("#flow-per button").forEach(b => b.addEventListener("click", () => { this._flowPer = b.dataset.p; this._updateFlow(); }));
    this.$("cu-per").addEventListener("click", ev => { const b = ev.target.closest("button"); if (b) { this._cuPer = b.dataset.p; this._updateUnits(); } });
    this.$("e-cols").addEventListener("click", ev => { const c = ev.target.closest(".e-col"); if (c) { this._eSel = +c.dataset.i; this._updateEnergy(); } });
    // the edit mode: each section an eye
    const names = { yr: t.yr.label, out: t.ol.title, ms: t.ms.title, house: t.house.title, chart: t.blocks.chart, flow: t.flow.title, cost: e.cost, rod: t.rodb.title, now: t.now, run: e.runtime, rec: e.recovery, mon: e.months, units: t.cu.title };
    for (const [b, id] of [["yr", "e-yr-card"], ["out", "e-out-card"], ["ms", "e-ms-card"], ["house", "e-house-card"], ["chart", "e-main"], ["flow", "e-flow-card"], ["cost", "e-cost"], ["rod", "e-rod-card"], ["now", "e-now-card"], ["run", "e-run-card"], ["rec", "e-rec-card"], ["mon", "e-mon-card"], ["units", "e-units-card"]])
      this._edBar(this.$(id), b, names[b], { off: () => this._layout.energy.includes(b), toggle: () => this._toggleLayout("energy", b) });
    this._applyLayout();
  }
  _eParts() { return ENERGY_PARTS.filter(p => this.id(p.keys[0])); }
  _eSum(keys, suffix = "") { const v = keys.map(k => this.num(k + suffix)).filter(x => x !== null); return v.length ? v.reduce((a, b) => a + b, 0) : null; }
  _kwh(v) { return v === null ? "–" : this.fmt(v, v >= 100 ? 0 : v >= 10 ? 1 : 2); }
  _money(v) {
    if (v === null || !Number.isFinite(v)) return "";
    try { return v.toLocaleString(this._hass.language || undefined, { style: "currency", currency: (this._hass.config || {}).currency || "EUR" }); } catch (_) { return this.fmt(v, 2); }
  }
  // what a period cost: the unit's cost sensor, the estimated hot water at the same average price
  // Home Assistant's time zone: days, weeks, months and years follow it, not the browser's (a phone abroad shows the home's days)
  _tz() { return (this._hass.config || {}).time_zone || Intl.DateTimeFormat().resolvedOptions().timeZone; }
  // a moment as a calendar day in that time zone (as a UTC date, for day arithmetic and names), and its wall-clock time
  _civil(t) {
    const tz = this._tz();
    if (!this._tzFmt || this._tzZone !== tz) {
      this._tzZone = tz;
      this._tzFmt = new Intl.DateTimeFormat("en-US", { timeZone: tz, year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric", second: "numeric", hourCycle: "h23" });
    }
    const o = {}; for (const p of this._tzFmt.formatToParts(t)) o[p.type] = Number(p.value);
    return { day: new Date(Date.UTC(o.year, o.month - 1, o.day)), wall: Date.UTC(o.year, o.month - 1, o.day, o.hour % 24, o.minute, o.second) };
  }
  _midnight(day) {  // the moment a calendar day begins in that time zone
    let t = day.getTime();
    for (let i = 0; i < 2; i++) t = day.getTime() - (this._civil(new Date(t)).wall - t);
    return new Date(t);
  }
  // where the running day / week / month / year began (and ends)
  _eBounds(suffix) {
    const d = this._civil(new Date()).day, y = d.getUTCFullYear(), m = d.getUTCMonth(), day = d.getUTCDate(), wd = (d.getUTCDay() + 6) % 7;
    const [a, b] = { Heute: [[y, m, day], [y, m, day + 1]], Woche: [[y, m, day - wd], [y, m, day - wd + 7]], Monat: [[y, m, 1], [y, m + 1, 1]],
      Jahr: [[y, 0, 1], [y + 1, 0, 1]] }[suffix];
    return [this._midnight(new Date(Date.UTC(...a))), this._midnight(new Date(Date.UTC(...b)))];
  }
  // a fixed tariff (€/kWh), or null with a dynamic one
  _ePrice() { const ct = Number((this._config || {}).price); return ct > 0 ? ct / 100 : null; }
  // whether a cost sensor has counted the whole running period (it only counts from when a price was set)
  _eCostComplete(suffix) {
    const since = ((this.st(`Stromkosten${suffix}`) || {}).attributes || {}).counting_since;
    return !!since && new Date(since) - this._eBounds(suffix)[0] <= 60000;
  }
  // what the running period cost: the cost sensor where it counted the whole period (at the price of its time), else the
  // consumption at the fixed price; the estimated hot water at the same average price
  _eCost(suffix, water) {
    const cost = this.num(`Stromkosten${suffix}`), unit = this.num(`EnergieGesamt${suffix}`), fixed = this._ePrice();
    if (fixed !== null && !(cost !== null && this._eCostComplete(suffix))) return unit === null ? null : (unit + (water || 0)) * fixed;
    if (cost === null) return null;
    return cost + (water && unit > 0.01 ? water * cost / unit : 0);
  }
  // the forecast of the running month / year: the unit's own, plus the hot water extended at the same rate (and its cost at
  // the same average price)
  _eForecast(fs) {
    const fc = this.num(`EnergieGesamt${fs}Prognose`); if (fc === null) return null;
    const water = this._eSum(["EnergieWarmwasserWP", "EnergieHeizstab"].filter(k => this.id(k)), fs) || 0, now = new Date(), end = this._eBounds(fs)[1];
    const since = ((this.st(`EnergieWarmwasserWP${fs}`) || {}).attributes || {}).counting_since;
    let wfc = 0;
    if (water && since) { const done = now - new Date(since); if (done > (fs === "Monat" ? 12 : 72) * 3600000) wfc = water * (end - new Date(since)) / done; }
    const fixed = this._ePrice(), fcCost = this.num(`Stromkosten${fs}Prognose`);
    if (fixed !== null && !(fcCost !== null && this._eCostComplete(fs))) return { kwh: fc + wfc, cost: (fc + wfc) * fixed, waterCost: wfc * fixed };
    const unitE = this.num(`EnergieGesamt${fs}`), c = this.num(`Stromkosten${fs}`);
    const price = c !== null && unitE > 0.01 ? c / unitE : null;
    return { kwh: fc + wfc, cost: fcCost === null ? null : fcCost + (price ? wfc * price : 0), waterCost: price ? wfc * price : null };
  }
  // the shown period as a CSV file: one row per day (week, month) or month (year), kWh per part and the total. German files use
  // ";" and a decimal comma, so a spreadsheet opens them as numbers
  _eCsv() {
    const L = this._eLast; if (!L || L.empty) return;
    const e = this.t.e, de = (this._hass.language || "").startsWith("de"), sep = de ? ";" : ",";
    const num = v => (Math.round(v * 1000) / 1000).toFixed(3).replace(".", de ? "," : ".");
    const day = d => d.toISOString().slice(0, L.P.gran === "month" ? 7 : 10);
    const head = [L.P.gran === "month" ? e.csvMonth : e.csvDate, ...L.parts.map(p => `${e[p.k]} (kWh)`), `${e.csvTotal} (kWh)`,
      ...(L.prev ? [`${e.csvPrev[L.P.per]} (kWh)`] : [])];
    const rows = L.cols.map((c, i) => [c, i]).filter(([c]) => !c.future)
      .map(([c, i]) => [day(c.d), ...c.values.map(num), num(c.total), ...(L.prev ? [i < L.prev.length ? num(L.prev[i]) : ""] : [])]);
    const text = [head, ...rows].map(r => r.map(v => (String(v).includes(sep) || /["\n]/.test(v) ? `"${String(v).replace(/"/g, '""')}"` : v)).join(sep)).join("\r\n") + "\r\n";
    const url = URL.createObjectURL(new Blob(["\ufeff" + text], { type: "text/csv;charset=utf-8" }));
    const a = document.createElement("a");
    a.href = url; a.download = `proxon-energie-${day(L.cols[0].d)}.csv`;
    this.shadowRoot.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  // the shown period as numbers: per part and in all the total, the average, the lowest and the highest day (month). Only
  // finished columns count for the last three: a day that has only begun would always be the lowest
  _eTable(P, parts, cols, totals, hide) {
    const e = this.t.e, wrap = this.$("e-table-wrap"); setHidden(wrap, hide); if (hide) return;
    const done = cols.filter(c => !c.future && !c.live);
    const when = d => P.name(d, P.per === "week" ? { weekday: "short" } : P.gran === "month" ? { month: "short" } : { day: "numeric", month: "numeric" });
    const cell = (v, d) => `<td class="num">${v === null ? "–" : this._kwh(v)}${d ? `<small>${when(d)}</small>` : ""}</td>`;
    const row = (name, color, sum, val, cls = "") => {
      if (!done.length) return `<tr class="${cls}"><td>${color ? `<i style="background:var(${color})"></i>` : ""}${name}</td>${cell(sum)}${cell(null)}${cell(null)}${cell(null)}</tr>`;
      const vs = done.map(c => [val(c), c.d]), lo = vs.reduce((a, b) => (b[0] < a[0] ? b : a)), hi = vs.reduce((a, b) => (b[0] > a[0] ? b : a));
      return `<tr class="${cls}"><td>${color ? `<i style="background:var(${color})"></i>` : ""}${name}</td>${cell(sum)}${cell(vs.reduce((a, b) => a + b[0], 0) / vs.length)}${cell(lo[0], lo[1])}${cell(hi[0], hi[1])}</tr>`;
    };
    this.$("e-table").pxHtml = `<table class="e-tbl"><thead><tr><th></th><th>${e.tSum}</th><th>${P.gran === "month" ? e.tAvgMonth : e.tAvgDay}</th><th>${e.tMin}</th><th>${e.tMax}</th></tr></thead><tbody>${
      parts.map((p, j) => row(e[p.k], p.color, totals[j], c => c.values[j])).join("")}${
      row(e.tTotal, null, totals.reduce((a, b) => a + b, 0), c => c.total, "sum")}</tbody></table>`;
  }
  _eKey(parts, values, unit = "kWh", fmt = v => this._kwh(v)) {
    return parts.map((p, i) => `<span><i style="background:var(${p.color})"></i>${this.t.e[p.k]} <b class="num">${fmt(values[i])} ${unit}</b></span>`).join("");
  }
  // the period shown: its start and end (moments), its columns (calendar days or months, as UTC dates) and how they are named
  _ePeriod(off = this._eOff) {
    const today = this._civil(new Date()).day, per = this._ePer, lang = this._hass.language || undefined;
    const Y = today.getUTCFullYear(), M = today.getUTCMonth(), D = today.getUTCDate(), wd = (today.getUTCDay() + 6) % 7;
    const cd = (y, m, d) => new Date(Date.UTC(y, m, d)), name = (d, o) => d.toLocaleDateString(lang, { ...o, timeZone: "UTC" });
    let from, to, cols = [], label, title;
    if (per === "week") {
      from = cd(Y, M, D - wd + 7 * off); to = cd(Y, M, D - wd + 7 * off + 7);
      for (let i = 0; i < 7; i++) cols.push(cd(Y, M, D - wd + 7 * off + i));
      label = d => this.t.daysShort[(d.getUTCDay() + 6) % 7];
      title = off === 0 ? this.t.e.week : `${name(from, { day: "numeric", month: "short" })} – ${name(cols[6], { day: "numeric", month: "short" })}`;
    } else if (per === "month") {
      from = cd(Y, M + off, 1); to = cd(Y, M + off + 1, 1);
      for (let d = from; d < to; d = cd(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() + 1)) cols.push(d);
      label = d => ([1, 5, 10, 15, 20, 25, 30].includes(d.getUTCDate()) ? String(d.getUTCDate()) : "");
      title = name(from, { month: "long", year: "numeric" });
    } else {
      from = cd(Y + off, 0, 1); to = cd(Y + off + 1, 0, 1);
      for (let m = 0; m < 12; m++) cols.push(cd(Y + off, m, 1));
      label = d => name(d, { month: "narrow" });
      title = String(Y + off);
    }
    return { per, start: this._midnight(from), end: this._midnight(to), cols, label, title, name, today, gran: per === "year" ? "month" : "day", current: off === 0 };
  }
  // Home Assistant's long-term statistics: each counter's rise per day / month in a period (only rows that exist count:
  // a period before the counters existed stays empty). Kept per period; the running one is fetched again every hour (the
  // finished days of it change only then), a failed query is tried again after half a minute.
  _eFetch(tag, start, end, gran) {
    const old = this._eStats[tag];
    // a running month or year: again after an hour, for a page that stays open for days; the old values stay until then
    const again = old && old.done && !old.failed && end > new Date() && Date.now() - old.at > 3600000;
    if (old && !again && !(old.failed && Date.now() > old.retryAt)) return old.done ? old : null;
    const entry = again ? old : this._eStats[tag] = { done: false, failed: false, rows: {} };
    entry.at = Date.now();
    const keys = [...this._eParts().flatMap(p => p.keys), "EnergieGesamt", "Stromkosten"].filter(k => this.id(k));
    const finish = (res, failed) => {
      if (again && failed) return;  // keeps what it has until the next hour
      keys.forEach(k => { entry.rows[k] = ((res || {})[this.id(k)] || []).map(r => ({ start: new Date(r.start), change: Number.isFinite(r.change) ? r.change : 0 })); });
      entry.done = true; entry.failed = !!failed; entry.retryAt = Date.now() + 30000;
      if (this._eTab()) this._updateEnergy();
    };
    if (!this._hass.callWS || !keys.length) finish({});
    else this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), end_time: end.toISOString(),
      statistic_ids: keys.map(k => this.id(k)), period: gran, types: ["change"] }).then(r => finish(r), () => finish({}, true));
    return entry.done ? entry : null;
  }
  // heat recovery over the period: Home Assistant's daily (monthly) mean of the efficiency, a line from 0 to 100 %. The
  // efficiency is only measured while the heat pump stands and the bypass is closed - days without such hours stay empty.
  // the last twelve months side by side: the integration's day points (heat, COP, defrosts, heat recovery) and Home Assistant's
  // monthly statistics of power and cost
  _updateMonths() {
    const box = this.$("e-mon"); if (!box) return;
    const e = this.t.e, attrs = (this.st("COPWaermepumpeHeute") || {}).attributes || {};
    const days = [...(Array.isArray(attrs.days) ? attrs.days : []), ...(attrs.today ? [attrs.today] : [])].filter(p => p && typeof p.d === "string");
    const now = this._civil(new Date()).day, first = i => new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() + i, 1));  // in Home Assistant's time zone
    const stats = this._eFetch(`mon|${first(-11).toISOString().slice(0, 7)}`, this._midnight(first(-11)), this._midnight(first(1)), "month");
    const rows = [];
    for (let i = 0; i < 12; i++) {
      const m = first(-i), key = m.toISOString().slice(0, 7);
      const ds = days.filter(p => p.d.startsWith(key)), mean = (k, w) => { const v = ds.filter(p => Number.isFinite(p[k])); return v.length ? v.reduce((a, p) => a + p[k], 0) / v.length : null; };
      const sum = k => ds.reduce((a, p) => a + (Number.isFinite(p[k]) ? p[k] : 0), 0);
      const st = k => { const r = ((stats && stats.rows[k]) || []).find(x => this._civil(x.start).day.toISOString().startsWith(key)); return r ? r.change : null; };
      const kwh = st("EnergieGesamt"), cost = st("Stromkosten");
      if (!ds.length && kwh === null) continue;
      rows.push([m.toLocaleDateString(this._hass.language || undefined, { month: "short", year: "2-digit", timeZone: "UTC" }),
        mean("t") === null ? "–" : `${this.fmt(mean("t"), 1)}°`, ds.length ? `${this._kwh(sum("kwh"))} kWh` : "–",
        mean("cop") === null ? "–" : this.fmt(mean("cop"), 1), kwh === null ? "–" : `${this._kwh(kwh)} kWh`, cost === null ? "–" : this._money(cost),
        ds.length ? `${this.fmt(sum("thaw"), 0)} (${this._kwh(sum("thaw_kwh"))} kWh)` : "–", mean("rec") === null ? "–" : `${this.fmt(mean("rec"), 0)} %`]);
    }
    const used = e.monHead.map((_, i) => i < 2 || rows.some(r => r[i] !== "–"));  // no column without a single value (cost without a price)
    const html = rows.length ? `<table class="e-tbl"><thead><tr>${e.monHead.map((x, i) => (used[i] ? `<th>${x}${i === 2 || i === 4 ? '<small class="nar">kWh</small>' : ""}</th>` : "")).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => (!used[i] ? "" : `<td>${esc(c).replace(/ (\(.*\)|kWh)$/, '<span class="wide">$&</span>')}</td>`)).join("")}</tr>`).join("")}</tbody></table>` : "";
    if (box.innerHTML !== html) box.pxHtml = html;
    const none = this.$("e-mon-none"); if (none.hidden !== !!rows.length) setHidden(none, !!rows.length);
  }
  // ---------- the year in review: the integration's day points of one year (heat, COP, coldest day, defrosts, heat
  // recovery) and Home Assistant's monthly statistics of power and cost. In January the year before, while it has days. ----------
  _yrDays() {
    const attrs = (this.st("COPWaermepumpeHeute") || {}).attributes || {};
    return [...(Array.isArray(attrs.days) ? attrs.days : []), ...(attrs.today ? [attrs.today] : [])].filter(p => p && typeof p.d === "string");
  }
  // the month in review: the last finished month with a week of days, else this month so far
  _monthSel() {
    const all = this._yrDays(), today = this._civil(new Date()).day, y = today.getUTCFullYear(), m = today.getUTCMonth();
    const key = (yy, mm) => `${yy}-${String(mm + 1).padStart(2, "0")}-`, py = m ? y : y - 1, pm = m ? m - 1 : 11;
    return all.filter(p => p.d.startsWith(key(py, pm))).length >= 7 ? { y: py, m: pm, soFar: false } : { y, m, soFar: true };
  }
  // the year in review, or with sel ({y, m}) the month in review: the same figures over a month's days
  _yearData(sel = null) {
    const all = this._yrDays(), sum = (a, k) => a.reduce((s, p) => s + p[k], 0);
    const today = this._civil(new Date()).day, of = y => all.filter(p => p.d.startsWith(`${y}-`));
    const mk = (yy, mm) => `${yy}-${String(mm + 1).padStart(2, "0")}-`;
    let y = today.getUTCFullYear(); if (!sel && today.getUTCMonth() === 0 && of(y - 1).length >= 14) y -= 1;
    if (sel) y = sel.y;
    const ds = sel ? all.filter(p => p.d.startsWith(mk(sel.y, sel.m))) : of(y), fin = k => ds.filter(p => Number.isFinite(p[k]));
    const D = { y, m: sel ? sel.m : null, soFar: !!(sel && sel.soFar), of: sel ? new Date(Date.UTC(sel.y, sel.m + 1, 0)).getUTCDate() : null, n: ds.length, first: ds.length ? ds[0].d : null };
    D.heat = sum(fin("kwh"), "kwh");
    const run = ds.filter(p => Number.isFinite(p.cop) && p.cop > 0 && Number.isFinite(p.kwh) && p.kwh > 0);
    const elec = run.reduce((s, p) => s + p.kwh / p.cop, 0);
    D.cop = elec > 0 ? sum(run, "kwh") / elec : null;
    // CO₂ against heating with gas: the heat of the days with a COP from gas, their power from the grid (rough factors, see the hint)
    D.co2 = elec > 0 ? sum(run, "kwh") * CO2_GAS - elec * CO2_POWER : null;
    D.months = Array.from({ length: 12 }, (_, m) => {
      const key = `${y}-${String(m + 1).padStart(2, "0")}`, md = ds.filter(p => p.d.startsWith(key)), mr = run.filter(p => p.d.startsWith(key));
      const me = mr.reduce((s, p) => s + p.kwh / p.cop, 0);
      return { m, heat: sum(md.filter(p => Number.isFinite(p.kwh)), "kwh"), cop: me > 0 && mr.length >= 5 ? sum(mr, "kwh") / me : null, n: md.length };
    });
    D.best = sel ? null : D.months.filter(m => m.cop !== null).sort((a, b) => b.cop - a.cop)[0] || null;
    if (sel) {  // the month: a bar per day, its best day, and the month before to compare
      D.bars = Array.from({ length: D.of }, (_, i) => { const p = ds.find(q => q.d === `${mk(sel.y, sel.m)}${String(i + 1).padStart(2, "0")}`); return { heat: p && Number.isFinite(p.kwh) ? p.kwh : 0, n: p ? 1 : 0 }; });
      D.bestDay = run.filter(p => p.kwh >= 5).reduce((a, p) => (!a || p.cop > a.cop ? p : a), null);
      const py = sel.m ? sel.y : sel.y - 1, pm = sel.m ? sel.m - 1 : 11, pr = all.filter(p => p.d.startsWith(mk(py, pm)) && Number.isFinite(p.cop) && p.cop > 0 && Number.isFinite(p.kwh) && p.kwh > 0);
      const pe = pr.reduce((s, p) => s + p.kwh / p.cop, 0);
      D.prev = pr.length >= 7 && pe > 0 ? { cop: sum(pr, "kwh") / pe, heat: sum(pr, "kwh") } : null;
    }
    const temps = fin("t");
    D.cold = temps.length ? temps.reduce((a, p) => (p.t < a.t ? p : a)) : null;
    D.warm = temps.length ? temps.reduce((a, p) => (p.t > a.t ? p : a)) : null;
    const th = fin("thaw");
    D.thaw = th.length ? sum(th, "thaw") : null; D.thawKwh = sum(fin("thaw_kwh"), "thaw_kwh");
    D.thawMax = th.length ? th.reduce((a, p) => (p.thaw > a.thaw ? p : a)) : null;
    const recs = fin("rec");
    D.rec = recs.length ? sum(recs, "rec") / recs.length : null; D.recBest = null;
    for (let i = 0; i + 7 <= ds.length; i++) {  // the best seven days in a row (at least four of them measured)
      const w = ds.slice(i, i + 7).filter(p => Number.isFinite(p.rec));
      if (w.length >= 4) { const v = sum(w, "rec") / w.length; if (!D.recBest || v > D.recBest.v) D.recBest = { d: ds[i].d, v }; }
    }
    D.weeks = [];  // the heat recovery week by week (a month: day by day), for its little line
    const step = sel ? 1 : 7;
    for (let i = 0; i < ds.length; i += step) { const w = ds.slice(i, i + step).filter(p => Number.isFinite(p.rec)); D.weeks.push(w.length ? sum(w, "rec") / w.length : null); }
    const from = (yy, mm) => this._midnight(new Date(Date.UTC(yy, mm, 1)));
    const stats = this._energyBuilt && (sel ? this._eFetch(`mo|${sel.y}-${sel.m}`, from(sel.y, sel.m), from(sel.y, sel.m + 1), "day")
      : this._eFetch(`yr|${y}`, from(y, 0), from(y + 1, 0), "month"));
    const total = k => { const r = stats && stats.rows[k]; return r && r.length ? r.reduce((s, x) => s + x.change, 0) : null; };
    D.power = total("EnergieGesamt"); D.cost = total("Stromkosten"); D.statsDone = !!stats;
    const firstRow = ((stats && stats.rows.EnergieGesamt) || []).find(r => r.change > 0);  // the statistics may start later than January
    const firstDay = firstRow ? this._civil(firstRow.start).day : null, named = o => firstDay.toLocaleDateString(this._hass.language || undefined, { ...o, timeZone: "UTC" });
    D.statsFrom = !firstRow ? null : sel ? (firstDay.getUTCDate() > 1 ? named({ day: "numeric", month: "long" }) : null)
      : firstDay.getUTCMonth() > 0 ? named({ month: "long" }) : null;
    // no statistics (yet), or statistics that start more than a week after the first day (the days came from elsewhere): the
    // unit's power worked out from the days' heat and COP, its cost with a fixed tariff
    const late = !!(firstRow && D.first && firstDay - new Date(`${D.first}T00:00:00Z`) > 7 * 864e5);
    D.powerEst = (D.power === null || late) && elec > 0;
    if (D.powerEst) { D.power = elec; D.statsFrom = null; const pr = (this._config || {}).price; D.cost = pr ? elec * pr / 100 : null; }
    const cmp = this.num("VergleichspreisWaerme"); D.cmp = cmp && cmp > 0 ? cmp : null;
    // comfort per room (sensor "comfort yesterday"): the share of the time in the wanted range, average, windows open
    const ca = (this.st("KomfortGestern") || {}).attributes || {}, pre = sel ? mk(sel.y, sel.m) : `${y}-`;
    const cd = [...(Array.isArray(ca.days) ? ca.days : []), ...(ca.today ? [ca.today] : [])].filter(p => p && typeof p.d === "string" && p.d.startsWith(pre) && p.r);
    const per = {};
    cd.forEach(p => Object.entries(p.r).forEach(([n, v]) => { if (!Array.isArray(v) || !(v[4] > 0)) return; const a = per[n] || (per[n] = [0, 0, 0, 0, 0, 0]);
      a[0] += v[0] * v[4]; a[1] += v[1]; a[2] += v[2]; a[3] += v[3]; a[4] += v[4]; }));
    const rooms = Object.entries(per).map(([n, a]) => ({ n: +n, name: (this._room(+n) || {}).name || `#${+n + 1}`, avg: a[0] / a[4], share: 100 * (1 - (a[1] + a[2]) / a[4]), win: a[3] }));
    const tot = Object.values(per).reduce((s, a) => s + a[4], 0), bad = Object.values(per).reduce((s, a) => s + a[1] + a[2], 0);
    D.comfort = rooms.length && tot > 0 ? { share: 100 * (1 - bad / tot), rooms: rooms.sort((a, b) => a.share - b.share), win: rooms.reduce((s, r) => s + r.win, 0),
      winRoom: rooms.reduce((a, r) => (r.win > a.win ? r : a), rooms[0]) } : null;
    return D;
  }
  // the savings calculator: what all rooms some degrees cooler (or warmer) would change over the last year, from the unit's own
  // days - the heat per day falls by the slope of heat over outdoor temperature for each degree, its power by that day's COP
  // until it can (fewer than 14 heating days, or days too alike) it says why, with the days so far; without the sensor it stays away
  _svModel() {
    const st = this.st("COPWaermepumpeHeute"); if (!st) return null;
    const attrs = st.attributes || {};
    const since = new Date(Date.now() - 365 * 864e5).toISOString().slice(0, 10);
    const days = (Array.isArray(attrs.days) ? attrs.days : []).filter(p => p && p.d >= since && Number.isFinite(p.t) && p.t <= 16 && Number.isFinite(p.kwh));
    const n = days.length, wait = { wait: true, n };
    if (n < 14) return wait;
    const mx = days.reduce((a, p) => a + p.t, 0) / n, my = days.reduce((a, p) => a + p.kwh, 0) / n;
    const sxx = days.reduce((a, p) => a + (p.t - mx) ** 2, 0); if (sxx < 1) return wait;
    const k = -days.reduce((a, p) => a + (p.t - mx) * (p.kwh - my), 0) / sxx;  // kWh of heat a day per degree
    return k > 0 ? { days, k, n } : wait;
  }
  _updateSavings() {
    const card = this.$("sv-one"); if (!card) return;  // the third column of the reviews' row
    const S = this.t.sv, m = this._svModel(); setHidden(card, !m); if (!m) return;
    setHidden(this.$("sv-row"), !!m.wait);
    if (m.wait) {  // the days so far as the big number, why below
      setText(this.$("sv-big"), fill(S.wait, { n: Math.min(m.n, 14) })); setText(this.$("sv-u"), S.waitU); setText(this.$("sv-sub"), "");
      setText(this.$("sv-hint"), m.n < 14 ? S.none : S.flat); return;
    }
    if (!this._svWired) {
      this._svWired = true; this._svD = this._svD ?? -1;
      this.$("sv-dn").addEventListener("click", () => { this._svD = Math.max(-3, this._svD - 0.5); this._updateSavings(); });
      this.$("sv-up").addEventListener("click", () => { this._svD = Math.min(2, this._svD + 0.5); this._updateSavings(); });
    }
    const d = this._svD;
    setDisabled(this.$("sv-dn"), d <= -3); setDisabled(this.$("sv-up"), d >= 2);
    setText(this.$("sv-d"), `${d > 0 ? "+" : d < 0 ? "−" : "±"}${this.fmt(Math.abs(d), Number.isInteger(d) ? 0 : 1)} °C`);
    let heat = 0, power = 0, base = 0;
    for (const p of m.days) {
      const dh = Math.max(-p.kwh, m.k * d), cop = Number.isFinite(p.cop) && p.cop > 0 ? p.cop : null;
      heat += dh; if (cop) { power += dh / cop; base += p.kwh / cop; }
    }
    const price = (this._config || {}).price, money = price ? power * price / 100 : null, share = base > 0 ? Math.abs(power) / base * 100 : 0;
    const word = power <= 0 ? S.saveW : S.costW;
    setText(this.$("sv-big"), d === 0 ? "–" : `${power <= 0 ? "−" : "+"}${money !== null ? this._money(Math.abs(money)) : this._kwh(Math.abs(power))}`);
    setText(this.$("sv-u"), d === 0 ? "" : money !== null ? S.year : S.kwh);
    const sg = v => `${v <= 0 ? "−" : "+"}${this._kwh(Math.abs(v))}`;
    setText(this.$("sv-sub"), d === 0 ? "" : fill(money === null ? S.subNo : S.sub, { h: sg(heat), p: sg(power), r: this.fmt(share, 0), w: word }));
    setText(this.$("sv-hint"), fill(S.hint, { n: m.n, k: this.fmt(m.k, 1) }) + (money === null ? `, ${S.noPrice}` : ""));
  }
  // milestones (sensor "milestones"): the latest first as tiles with their day, the next one with its progress
  _msLabel(m) {
    const M = this.t.ms, f = v => this.fmt(v, 0);
    const v = m.kind === "co2" ? (m.v >= 1000 ? `${this.fmt(m.v / 1000, m.v % 1000 ? 1 : 0)} t` : `${f(m.v)} kg`)
      : m.kind === "cop" ? this.fmt(m.v, 1) : m.kind === "comfort" ? new Date(`${m.v}-15T12:00:00`).toLocaleDateString(this._hass.language || undefined, { month: "long", year: "numeric" })
      : f(m.v);
    return fill(M[m.kind] || "{v}", { v });
  }
  // the unit's electricity in Home Assistant's energy dashboard: offered to admins while its total isn't there yet
  async _checkEnergyDash() {
    const el = this.$("e-dash"), total = this.id("EnergieGesamt");
    if (!el || !total || !(this._hass.user && this._hass.user.is_admin) || this._eDashChecked === el) return;
    this._eDashChecked = el;  // once per built energy tab
    let prefs = null;
    try { prefs = await this._hass.callWS({ type: "energy/get_prefs" }); } catch (_) { prefs = { device_consumption: [] }; }  // not set up yet
    setHidden(el, ((prefs && prefs.device_consumption) || []).some(d => d.stat_consumption === total));
  }
  async _addEnergyDash() {
    let res;
    try { res = await this._hass.callService("proxon_control", "add_to_energy_dashboard", this._own(), undefined, false, true); }
    catch (err) { this._toast(await this._errorText(err, "proxon_control", "add_to_energy_dashboard"), null); return; }
    const r = (res && res.response) || {}, E = this.t.edash;
    this._toast(r.added ? fill(E.done, { n: r.added }) : E.there, null);
    setHidden(this.$("e-dash"), true);
  }
  // the house check (sensor "house heat loss"): heat a day at 0 °C, per degree, heating limit, heat a year, with the living area a rough class
  _updateHouse() {
    const card = this.$("e-house-card"); if (!card) return;
    const st = this.st("HausHeizverlust"), a = (st || {}).attributes || {}, H = this.t.house;
    setHidden(card, !st); if (!st) return;
    const inp = this.$("hs-area");
    if (inp && !inp._wired) {
      inp._wired = true;
      inp.addEventListener("change", () => {
        const v = clamp(Math.round(Number(inp.value) || 0), 0, 600);
        if (this.id("Wohnflaeche")) this.call("number", "set_value", { entity_id: this.id("Wohnflaeche"), value: v }).catch(() => {});
      });
    }
    setHidden(inp && inp.closest(".hs-area"), !this.id("Wohnflaeche"));
    const area = this.num("Wohnflaeche");
    if (inp && document.activeElement !== this && this.shadowRoot.activeElement !== inp) { const want = area ? String(Math.round(area)) : ""; if (inp.value !== want) inp.value = want; }
    const ok = st.state !== "unknown" && st.state !== "unavailable";
    if (!ok) {
      const n = Number(a.days) || 0;
      setText(this.$("hs-big"), fill(H.wait, { n: Math.min(n, 14) })); setText(this.$("hs-u"), H.waitU); setText(this.$("hs-sub"), "");
      setHidden(this.$("hs-class"), true); setText(this.$("hs-hint"), n >= 14 ? H.spread : H.none); return;
    }
    setText(this.$("hs-big"), `≈ ${this.fmt(a.day_kwh_0, 0)} kWh`); setText(this.$("hs-u"), H.per);
    const y = a.year_kwh == null ? null : this.fmt(a.year_estimated ? Math.round(a.year_kwh / 100) * 100 : a.year_kwh, 0);
    setText(this.$("hs-sub"), [fill(H.deg, { k: this.fmt(a.per_degree_kwh, 1) }), a.limit != null ? fill(H.limit, { l: this.fmt(a.limit, 0) }) : "",
      y === null ? ((a.days || 0) < 30 ? H.yearSoon : "") : fill(a.year_estimated ? H.yearEst : H.yearOwn, { y })].filter(Boolean).join(" "));
    const keys = Object.keys(H.cls), lo = keys.indexOf(a.class), hi = Math.max(lo, keys.indexOf(a.class_to)), cls = lo >= 0;
    setHidden(this.$("hs-class"), !cls);
    if (cls) {
      setText(this.$("hs-class-t"), lo === hi ? fill(H.kfw, { a: H.clsOne[a.class] || H.cls[a.class] }) : fill(H.between, { a: H.cls[keys[lo]], b: H.cls[keys[hi]] }));
      [...this.$("hs-scale").children].forEach((el, i) => el.classList.toggle("on", i >= lo && i <= hi));
      setText(this.$("hs-class-s"), [fill(H.load, { w: this.fmt(a.load_m2, 0) }), a.year_kwh_m2 != null ? fill(H.loadYear, { h: this.fmt(a.year_kwh_m2, 0) }) : ""].filter(Boolean).join(", "));
    }
    setText(this.$("hs-hint"), [fill(H.hint, { n: a.days ?? "–", w: this.fmt(Number(st.state), 0) }), H.panels[a.panels] || "", cls ? H.kfwHint : H.noArea].filter(Boolean).join(" "));
  }
  // the immersion heater this month (sensor "heater this month"): energy, cost, hours, starts, the boost's part, a bar per day
  _updateRod() {
    const card = this.$("e-rod-card"); if (!card) return;
    const st = this.st("HeizstabMonat"), a = (st || {}).attributes || {}, R = this.t.rodb;
    const off = !st || st.state === "unavailable" || st.state === "unknown";  // no hot-water module, or no day with the heater's values yet
    setHidden(card, off); if (off) return;
    const kwh = Number(st.state), lang = this._hass.language || undefined, pre = this._civil(new Date()).day.toISOString().slice(0, 8);
    setText(this.$("rod-title"), fill(R.month, { m: this._civil(new Date()).day.toLocaleDateString(lang, { month: "long", timeZone: "UTC" }) }));
    setText(this.$("rod-kwh"), `${this._kwh(Number.isFinite(kwh) ? kwh : 0)} kWh`);
    const h = Number(a.hours) || 0;
    setText(this.$("rod-sub"), h <= 0 ? R.none : [a.cost != null ? this._money(a.cost) : null, fill(R.sub, { h: this.fmt(h, 1), n: a.starts ?? 0 }),
      a.boost_share ? fill(R.boost, { p: a.boost_share }) : null].filter(Boolean).join(", "));
    const ca = (this.st("COPWaermepumpeHeute") || {}).attributes || {};
    const pts = [...(Array.isArray(ca.days) ? ca.days : []), ...(ca.today ? [ca.today] : [])].filter(p => p && typeof p.d === "string" && p.d.startsWith(pre) && "rod_h" in p);
    const top = Math.max(0.5, ...pts.map(p => p.rod_kwh || 0));
    this.$("rod-days").pxHtml = h <= 0 ? "" : pts.map(p => { const v = p.rod_kwh || 0;
      return `<i class="${v <= 0 ? "z" : p.rod_boost_h > 0 ? "b" : ""}" style="height:${Math.max(3, Math.round(v / top * 64))}px" title="${esc(`${this._yrDay(p.d, { day: "numeric", month: "short" })}: ${this._kwh(v)} kWh`)}"></i>`; }).join("");
    setHidden(this.$("rod-key"), h <= 0 || !pts.some(p => p.rod_boost_h > 0));
    setHidden(this.$("rod-hint"), !a.often_days); if (a.often_days) setText(this.$("rod-hint"), fill(R.often, { n: a.often_days }));
  }
  // where the energy of today / this week / this month went: electricity per part (and the heat the recovery takes back from
  // the extract air) on the left, the heat for the rooms and the hot water on the right. A band widens where a heat pump
  // multiplies. The rooms' heat is measured (the integration's day points); the hot water's heat isn't - its bands stay as wide
  // as their electricity.
  _updateFlow() {
    const card = this.$("e-flow-card"); if (!card) return;
    const F = this.t.flow, per = this._flowPer || "day", suffix = { day: "Heute", week: "Woche", month: "Monat" }[per];
    this.$("v-energy").querySelectorAll("#flow-per button").forEach(b => setAttr(b, "aria-pressed", b.dataset.p === per));
    const el = k => (this.id(k + suffix) ? this.num(k + suffix) : null);
    const comp = el("EnergieKompressor"), fan = el("EnergieLueftung"), wwp = el("EnergieWarmwasserWP"), rod = el("EnergieHeizstab");
    // heat: the day points of this period (today live), heat pump and heat exchanger apart
    const a = (this.st("COPWaermepumpeHeute") || {}).attributes || {};
    const pts = [...(Array.isArray(a.days) ? a.days : []), ...(a.today ? [a.today] : [])].filter(p => p && typeof p.d === "string");
    const today = this._civil(new Date()).day, iso = d => d.toISOString().slice(0, 10);
    const from = per === "day" ? today : per === "week" ? new Date(today.getTime() - ((today.getUTCDay() + 6) % 7) * 86400000)
      : new Date(Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), 1));
    const inPer = pts.filter(p => p.d >= iso(from) && p.d <= iso(today));
    const hp = inPer.reduce((s, p) => s + (Number.isFinite(p.kwh_hp) ? p.kwh_hp : 0), 0);
    const hx = inPer.reduce((s, p) => s + (Number.isFinite(p.kwh) && Number.isFinite(p.kwh_hp) ? Math.max(0, p.kwh - p.kwh_hp) : 0), 0);
    const ok = comp !== null && inPer.length > 0 && (hp + hx) > 0.05;
    setHidden(card, comp === null); if (comp === null) return;
    setHidden(this.$("flow-none"), ok);
    for (const id of ["flow-big", "flow-sub", "flow-say", "flow-svg", "flow-foot"]) setHidden(this.$(id), !ok);
    if (!ok) return;
    const kwh = v => `${this._kwh(v)} kWh`, eRooms = comp + (fan || 0), rooms = hp + hx + (fan || 0), water = (wwp || 0) + (rod || 0);
    setText(this.$("flow-big"), kwh(rooms));
    setText(this.$("flow-sub"), fill(F.sub[per], { e: this._kwh(eRooms) }));
    const x = eRooms > 0.05 ? rooms / eRooms : null;
    setText(this.$("flow-say"), [x !== null && x >= 1.5 ? fill(F.times, { x: this.fmt(x, x >= 10 ? 0 : 1) }) : "", hx > 0.05 ? fill(F.free, { p: this.fmt(100 * hx / rooms, 0) }) : ""].filter(Boolean).join(" "));
    const cost = this._eCost(suffix, water);
    this.$("flow-foot").pxHtml = [comp > 0.05 && hp > 0 ? `<span>${F.cop} <b>${this.fmt(hp / comp, 1)}</b></span>` : "",
      cost !== null ? `<span>${F.cost[per]} <b>${esc(this._money(cost))}</b></span>` : ""].join("");
    // the picture, drawn at the card's own width (no scaling: the text keeps its size on a phone)
    const svg = this.$("flow-svg"), W = Math.round(svg.getBoundingClientRect().width) || 600, phone = W < 520;
    const left = [{ n: phone ? F.n.wrgS : F.n.wrg, v: hx, c: "var(--fine)", free: true, to: 0, out: hx },
      { n: F.n.comp, v: comp, c: "var(--e-comp)", to: 0, out: hp }, { n: F.n.fan, v: fan || 0, c: "var(--e-vent)", to: 0, out: fan || 0 },
      { n: phone ? F.n.wwpS : F.n.wwp, v: wwp || 0, c: "var(--e-water)", to: 1, out: wwp || 0 }, { n: F.n.rod, v: rod || 0, c: "var(--flame)", to: 1, out: rod || 0 }]
      .filter(l => l.v > 0.005 || l.out > 0.005);
    const right = [{ n: F.n.rooms, v: rooms, c: "var(--accent)" }, { n: F.n.water, v: water, c: "var(--e-water)", note: F.n.waterE }].filter(r => r.v > 0.005);
    const LW = phone ? 116 : 150, RW = phone ? 96 : 130, BAR = 12, X0 = LW, X1 = W - RW - BAR, SLOT = 36, GAP = 8;
    const K = (phone ? 240 : 260) / Math.max(0.1, right.reduce((s, r) => s + r.v, 0));
    let y = 22; for (const l of left) { l.y = y; l.h = Math.max(l.v * K, 3); y += Math.max(l.h, SLOT) + GAP; }
    let ry = 22; for (const r of right) { r.y = ry; r.h = Math.max(r.v * K, 3); ry += Math.max(r.h, SLOT) + GAP * 2; }
    const H = Math.max(y, ry) + 4, used = right.map(() => 0); let h = "";
    h += `<text class="fl-col" x="${X0 + BAR}" y="12" text-anchor="end">${esc(F.colL)}</text><text class="fl-col" x="${X1}" y="12">${esc(F.colR)}</text>`;
    for (const l of left) {
      const ri = right.findIndex(r => r === (l.to === 0 ? right.find(q => q.n === F.n.rooms) : right.find(q => q.n === F.n.water)));
      if (ri < 0) continue;
      const R = right[ri], ry0 = R.y + used[ri], bh = Math.max(l.out * K, 1); used[ri] += l.out * K;
      const x0 = X0 + BAR, x1 = X1, m = (x0 + x1) / 2;
      h += `<path d="M${x0},${l.y} C${m},${l.y} ${m},${ry0} ${x1},${ry0} L${x1},${ry0 + bh} C${m},${ry0 + bh} ${m},${l.y + l.h} ${x0},${l.y + l.h} Z" fill="${l.c}" opacity=".32"/>`;
      if (l.v > 0.05 && l.out / l.v > 1.5) h += `<text class="fl-gain" x="${m}" y="${((l.y + ry0) / 2 + (l.h + bh) / 4 + 4).toFixed(1)}" text-anchor="middle">× ${esc(this.fmt(l.out / l.v, 1))}</text>`;
    }
    for (const l of left) {
      h += `<rect x="${X0}" y="${l.y}" width="${BAR}" height="${l.h.toFixed(1)}" rx="3" fill="${l.c}"/>`;
      const ty = l.y + Math.min(l.h, SLOT) / 2;
      h += `<text class="fl-n" x="${X0 - 8}" y="${(ty - 2).toFixed(1)}" text-anchor="end">${esc(l.n)}</text><text class="fl-v" x="${X0 - 8}" y="${(ty + 13).toFixed(1)}" text-anchor="end">${esc(kwh(l.free ? l.out : l.v))}${l.free ? ` ${esc(F.gratis)}` : ""}</text>`;
    }
    for (const r of right) {
      h += `<rect x="${X1}" y="${r.y}" width="${BAR}" height="${r.h.toFixed(1)}" rx="3" fill="${r.c}"/>`;
      const ty = r.y + Math.max(r.h, SLOT) / 2 - (r.h < SLOT ? SLOT / 2 - 8 : 0);
      h += `<text class="fl-n" x="${X1 + BAR + 8}" y="${(ty - 2).toFixed(1)}">${esc(r.n)}</text><text class="fl-v" x="${X1 + BAR + 8}" y="${(ty + 13).toFixed(1)}">${esc(kwh(r.v))}${r.note ? ` ${esc(r.note)}` : ""}</text>`;
    }
    setAttr(svg, "viewBox", `0 0 ${W} ${Math.round(H)}`); setAttr(svg, "height", String(Math.round(H)));
    svg.pxHtml = h;
  }
  // what a unit used and made in the running week, month or year: power with the hot water, the rooms' heat and its COP from the
  // day points (as in the year in review), cost; and since when it counts, if that is later than the period's start
  _unitSums(suffix) {
    const water = this._eSum(["EnergieWarmwasserWP", "EnergieHeizstab"], suffix) || 0, unit = this.num(`EnergieGesamt${suffix}`), start = this._eBounds(suffix)[0];
    const began = new Date(((this.st(`EnergieGesamt${suffix}`) || {}).attributes || {}).counting_since || NaN), since = began - start > 3600000 ? began : null;
    // the heat over the same days as the power: a unit added later doesn't count its power from the period's start
    const iso = d => d.toISOString().slice(0, 10), from = iso(this._civil(since || start).day), pts = this._yrDays().filter(p => p.d >= from && Number.isFinite(p.kwh));
    const run = pts.filter(p => Number.isFinite(p.cop) && p.cop > 0 && p.kwh > 0), out = run.reduce((s, p) => s + p.kwh, 0), used = run.reduce((s, p) => s + p.kwh / p.cop, 0);
    return { kwh: unit === null ? null : unit + water, heat: pts.length ? pts.reduce((s, p) => s + p.kwh, 0) : null, out, used, days: run.length, cop: used > 0 ? out / used : null,
      cost: this._eCost(suffix, water), since };
  }
  _updateUnits() {
    const card = this.$("e-units-card"); if (!card) return;
    const several = this._several; setHidden(card, !several); if (!several) return;
    const C = this.t.cu, per = this._cuPer || "month", suffix = { week: "Woche", month: "Monat", year: "Jahr" }[per];
    card.querySelectorAll("#cu-per button").forEach(b => setAttr(b, "aria-pressed", b.dataset.p === per));
    const rows = this._unitPages.map(p => { const u = this._asUnit(p); return { name: u._config.unit || (this._hass.panels[p] || {}).title || p, ...u._unitSums(suffix) }; });
    const add = k => (rows.every(r => r[k] !== null) ? rows.reduce((s, r) => s + r[k], 0) : null);  // a unit without a figure: no sum, it would look complete
    const used = add("used"), cost = rows.some(r => r.cost !== null), max = Math.max(...rows.map(r => r.kwh || 0));
    const kwh = v => (v === null ? "–" : `${this._kwh(v)}`), cells = r => `<td>${kwh(r.kwh)}</td><td>${kwh(r.heat)}</td><td>${r.cop === null ? "–" : this.fmt(r.cop, 1)}</td>${cost ? `<td>${esc(this._money(r.cost) || "–")}</td>` : ""}`;
    const total = { kwh: add("kwh"), heat: add("heat"), cop: rows.every(r => r.cop !== null) && used > 0 ? add("out") / used : null, cost: add("cost") };
    this.$("cu-tbl").pxHtml = `<table class="e-tbl num${cost ? " cost" : ""}"><thead><tr>${C.head.filter((_, i) => i < 4 || cost).map((h, i) => `<th>${h}${i === 1 || i === 2 ? "<small>kWh</small>" : ""}</th>`).join("")}</tr></thead><tbody>${rows.map(r =>
      `<tr><td class="cu-name" title="${esc(r.name)}">${esc(r.name)}<i class="cu-bar" style="transform:scaleX(${max > 0 ? ((r.kwh || 0) / max).toFixed(3) : 0})"></i></td>${cells(r)}</tr>`).join("")}<tr class="sum"><td>${C.sum}</td>${cells(total)}</tr></tbody></table>`;
    // which one runs worse: only with a week of heating days each, and a clear difference
    const by = rows.filter(r => r.cop !== null && r.days >= 7).sort((a, b) => a.cop - b.cop), a = by[0], b = by[by.length - 1], worse = by.length > 1 && a.cop < b.cop * 0.9;
    setHidden(this.$("cu-say"), !worse);
    if (worse) setText(this.$("cu-say"), fill(C.worse, { a: a.name, b: b.name, x: this.fmt(a.cop, 1), y: this.fmt(b.cop, 1) }));
    const day = d => d.toLocaleDateString(this._hass.language || undefined, { day: "numeric", month: "long", timeZone: this._tz() });
    setText(this.$("cu-hint"), [C.hint, ...rows.filter(r => r.since).map(r => fill(C.since, { u: r.name, d: day(r.since) }))].join(" "));
  }
  // who changed what at the unit, and when (the sensor "last change"): Home Assistant or somebody else (room panel, control
  // panel, Proxon app); the newest first
  _updateChanges() {
    const card = this.$("e-ch-card"); if (!card) return;
    const a = (this.st("LetzteAenderung") || {}).attributes || {}, list = Array.isArray(a.history) ? a.history : [], C = this.t.ch;
    setHidden(card, !a.history_since && !list.length); if (!a.history_since && !list.length) return;
    const lang = this._hass.language || undefined, since = a.history_since ? new Date(a.history_since).toLocaleDateString(lang, { day: "numeric", month: "long", year: "numeric" }) : "";
    setText(this.$("ch-sub"), list.length ? fill(C.count, { n: list.length, d: since }) : fill(C.none, { d: since }));
    const when = iso => new Date(iso).toLocaleString(lang, { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    const val = (item, v) => this._setVal(item, v), name = item => this._setName(item);
    this._chVal = val;
    // a change from outside can be put back: the newest of its setting only (what holds now), not the weekly schedule
    const newest = new Set(); this._chBack = [];
    this.$("ch-list").pxHtml = list.map((e, i) => {
      const change = e.item === "schedule" ? C.changed : `${val(e.item, e.from)} → ${val(e.item, e.to)}`;
      const first = !newest.has(e.item); newest.add(e.item);
      const back = first && e.src !== "ha" && e.item !== "schedule" && e.from !== null && e.from !== undefined && this._chTarget(e.item);
      const bi = back ? this._chBack.push(e) - 1 : -1;
      const fx = this._chEffect(e, i < FL_SHOWN || this._chAll);
      return `<li><span class="num fl-when">${esc(when(e.t))}</span><span class="fl-what">${esc(name(e.item))}: <b class="num">${esc(change)}</b></span><span class="ch-src ${e.src === "ha" ? "" : "other"}">${esc(e.src === "ha" ? C.ha : C.other)}</span>${fx ? `<span class="ch-fx num">${esc(fx)}</span>` : ""}${back ? `<button class="chip soft ch-back" data-i="${bi}" aria-label="${esc(fill(C.backSay, { s: name(e.item), v: val(e.item, e.from) }))}">${esc(fill(C.back, { v: val(e.item, e.from) }))}</button>` : ""}</li>`;
    }).join("");
    const all = this.$("ch-all"), many = list.length > FL_SHOWN;
    setHidden(all, !many); setAttr(this.$("ch-list"), "data-all", many && this._chAll ? "1" : "0");
    setText(all, this._chAll ? this.t.ms.fewer : fill(this.t.ms.all, { n: list.length }));
  }
  // the savings test (sensor "savings test"): set it up, how far it is, and what came out; admins start, end and decide
  _updateTrial() {
    const card = this.$("e-tr-card"); if (!card) return;
    const st = this.st("Sparversuch"), a = (st || {}).attributes || {}, T = this.t.tr, kinds = a.kinds || {}, names = Object.keys(kinds), admin = this._isAdmin();
    setHidden(card, !st || st.state === "unavailable" || (!a.kind && !a.last && !(admin && names.length))); if (card.hidden) return;
    const lang = this._hass.language || undefined, val = (kind, v) => this._trialVal(kind, v);
    const versus = x => (x.kind === "night" ? T.nightVs[x.b ? 1 : 0] : fill(T.versus, { a: val(x.kind, x.a), b: val(x.kind, x.b) }));
    const cap = s => s.charAt(0).toUpperCase() + s.slice(1), row = (l, v) => `<div class="tr-row"><span>${esc(l)}</span><b class="num">${esc(v)}</b></div>`;
    const when = iso => new Date(iso).toLocaleString(lang, { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: this._tz() });
    const said = (r, kind, x) => (!r ? T.few : !r.clear ? T.unclear : cap(fill(kind === "night" ? (r.diff < 0 ? T.nightLess : T.nightMore) : r.diff < 0 ? T.saves : T.costs, { b: val(kind, x.b), d: this.fmt(Math.abs(r.diff), 1) })));
    const btn = (act, text) => `<button class="chip soft" data-act="${act}">${esc(text)}</button>`;
    let h = "";
    if (!a.kind) {
      h = `<p class="sub">${esc(T.text)}</p>`;
      if (admin && names.length) {
        const kind = names.includes(this._trKind) ? this._trKind : names[0], k = kinds[kind], b = this._trialValue(kind, k);
        const tm = w => { const s = this.st(w); return s && /^\d\d:\d\d/.test(s.state) ? s.state.slice(0, 5) : ""; }, nt = this.num("NachtabsenkungTemperatur"), s0 = tm("NachtabsenkungStart"), e0 = tm("NachtabsenkungEnde");
        const night = nt !== null && s0 && e0 ? fill(T.nightAt, { t: `${this.fmt(nt, Number.isInteger(nt) ? 0 : 1)}°`, s: s0, e: e0 }) : "";
        if (names.length > 1) h += `<div class="seg tr-kinds" role="group" aria-label="${esc(T.title)}">${names.map(n => `<button data-act="kind" data-kind="${n}" aria-pressed="${n === kind}">${esc(T.kinds[n])}</button>`).join("")}</div>`;
        h += `${row(T.now, val(kind, k.now))}${kind === "night" ? row(T.test, val(kind, b)) + (night ? row(T.nights, night) : "") : `<div class="tr-row"><span>${esc(T.test)}</span><div class="stepper"><button data-act="down" aria-label="${esc(T.less)}">−</button><output>${esc(val(kind, b))}</output><button data-act="up" aria-label="${esc(T.more)}">+</button></div></div>`}`
          + row(T.change, k.len === 1 ? T.daily : fill(T.every, { n: k.len })) + row(T.span, fill(T.days, { n: k.len * k.sections })) + row(T.what, kind === "water" ? T.whatW : T.whatV)
          + (k.blocker ? `<p class="hint tr-block">${esc(fill(T.blocked, { r: T.why[k.blocker] || k.blocker }))}</p>` : `<div class="tr-acts">${btn("start", T.start)}</div>`)
          + `<p class="hint">${esc(T.note)}</p>`;
      }
      if (a.last) h += `<p class="hint">${esc(fill(T.last, { v: versus(a.last), r: said(a.last.result, a.last.kind, a.last) }))}</p>`;
    } else {
      const va = val(a.kind, a.a), vb = val(a.kind, a.b), pts = Array.isArray(a.points) ? a.points : [], over = st.state === "done" || st.state === "ended", r = a.result;
      const nt = a.kind === "night", col = (v, s) => (nt ? T.nightCol[v ? 1 : 0] : cap(s)), keep = nt ? T.nightKeep[a.b ? 1 : 0] : fill(T.keep, { v: cap(vb) }), stay = nt ? T.nightKeep[a.a ? 1 : 0] : fill(T.stay, { v: va });
      const key = `<p class="tr-key"><span><i></i>${esc(cap(va))}</span><span><i class="b"></i>${esc(cap(vb))}</span></p>`;
      h = `<div class="sub">${esc(cap(versus(a)))}</div>`;
      if (!over) {
        const w = a.next ? when(a.next) : "", left = Math.max(1, a.sections - pts.length) * a.len;
        h += `<p class="tr-now">${esc(st.state === "paused" ? fill(T.paused, { r: T.why[a.why] || a.why }) : st.state === "running" ? fill(T.running, { v: a.side === "b" ? vb : va, w }) : fill(pts.length || a.repeats ? T.waiting : T.begins, { w }))}</p>
          <div class="tr-days" aria-hidden="true">${Array.from({ length: a.sections }, (_, i) => `<i class="${i % 2 ? "b" : ""}${i < pts.length ? " on" : i === pts.length && a.side ? " cur" : ""}"></i>`).join("")}</div>${key}
          <p class="hint">${esc(fill(T.progress, { n: pts.length, m: a.sections, d: left }))}${a.repeats ? `, ${esc(fill(T.again, { n: a.repeats }))}` : ""}</p><p class="hint">${esc(T.later)}</p>
          ${admin ? `<div class="tr-acts">${btn("stop", T.stop)}</div>` : ""}`;
      } else {
        if (st.state === "ended") h += `<p class="tr-now">${esc(T.ended[a.why] || "")}</p>`;
        h += `<p class="tr-big">${esc(said(r, a.kind, a))}</p>`;
        if (r) {
          const euro = r.clear && a.price_ct ? this._money(Math.abs(r.diff) * 30 * a.price_ct / 100) : "";
          const unit = { kwh: "kWh", co2: "ppm", room: "°", shower: "min", panel_h: "h" }, dec = { kwh: 1, co2: 0, room: 1, shower: 0, panel_h: 1 };
          const cell = (k, v) => `${this.fmt(v, dec[k])}${k === "room" ? "" : " "}${unit[k]}`, rows = [["kwh", [r.a, r.b]], ...["co2", "room", "shower", "panel_h"].filter(k => r[k] && (k !== "panel_h" || Math.max(...r[k]) >= 0.5)).map(k => [k, r[k]])];
          h += `<p class="sub num">${esc(r.clear ? [fill(T.range, { r: this.fmt(r.range, 1) }), euro ? fill(T.month, { e: euro }) : ""].filter(Boolean).join(", ") : fill(T.measured, { d: this.fmt(Math.abs(r.diff), 1), w: r.diff < 0 ? T.less : T.more, r: this.fmt(r.range, 1) }))}</p>
            ${this._trialChart(pts, r, va, vb)}<p class="hint">${esc(Number.isFinite(r.t) ? T.axis : T.axis0)}</p>
            <table class="tr-tab num"><thead><tr><td></td><th scope="col"><i></i>${esc(col(a.a, va))}</th><th scope="col"><i class="b"></i>${esc(col(a.b, vb))}</th></tr></thead><tbody>${rows.map(([k, v]) => `<tr><th scope="row">${esc(T.rows[k])}${k === "kwh" && Number.isFinite(r.t) ? `<small>${esc(T.same)}</small>` : ""}</th><td>${esc(cell(k, v[0]))}</td><td>${esc(cell(k, v[1]))}</td></tr>`).join("")}</tbody></table>`;
        }
        const k = kinds[a.kind];
        if (admin) h += `<div class="tr-acts">${st.state === "ended" ? btn("a", T.close) : (r && r.clear && r.diff > 0 ? [btn("a", stay), btn("b", keep)] : [btn("b", keep), btn("a", stay)]).join("")
          + (!a.extended && !(r && r.clear) && k ? btn("extend", fill(T.extend, { n: k.more * k.len })) : "")}</div>`;
      }
    }
    const box = this.$("tr-body"), at = this.shadowRoot.activeElement, act = at && box.contains(at) ? [at.dataset.act, at.dataset.kind] : null;
    box.pxHtml = h;
    if (act && this.shadowRoot.activeElement !== at) { const n = [...box.querySelectorAll("[data-act]")].find(x => x.dataset.act === act[0] && x.dataset.kind === act[1]); if (n) n.focus({ preventScroll: true }); }
    if (!box.onclick) box.onclick = ev => { const b = ev.target.closest("[data-act]"); if (b) this._trialAct(b.dataset.act, b.dataset.kind); };
  }
  _trialVal(kind, v) {
    const T = this.t.tr;
    return kind === "night" ? T.night[v ? 1 : 0] : kind === "ventilation" ? fill(T.level, { n: this.fmt(v, 0) }) : `${this.fmt(v, Number.isInteger(v) ? 0 : 1)}°`;
  }
  // the value to try: as chosen, else one level lower (3° for the hot water); never the one set now
  _trialValue(kind, k) {
    const own = (this._trVal || {})[kind], ok = v => Number.isInteger(v) && v >= k.min && v <= k.max && v !== k.now;
    if (ok(own)) return own;
    const low = Math.round(k.now) - (kind === "water" ? 3 : 1);
    return ok(low) ? low : clamp(Math.round(k.now) + 1, k.min, k.max);
  }
  _trialAct(act, picked) {
    const a = (this.st("Sparversuch") || {}).attributes || {}, T = this.t.tr, kinds = a.kinds || {}, names = Object.keys(kinds), kind = names.includes(this._trKind) ? this._trKind : names[0], k = kinds[kind];
    if (act === "kind") { this._trKind = picked; this._updateTrial(); return; }
    if (act === "up" || act === "down") {
      if (!k) return;
      const step = act === "up" ? 1 : -1; let v = this._trialValue(kind, k) + step; if (v === k.now) v += step;
      if (v >= k.min && v <= k.max) { this._trVal = { ...this._trVal, [kind]: v }; this._updateTrial(); }
      return;
    }
    if (this._trBusy) return;
    this._trBusy = true;
    const v = x => { const s = a.kind === "night" ? T.nightKeep[x ? 1 : 0] : this._trialVal(a.kind, x); return s.charAt(0).toUpperCase() + s.slice(1); };
    const [service, data, text] = act === "start" ? ["start_savings_test", { kind, value: this._trialValue(kind, k) }, T.started] : act === "stop" ? ["stop_savings_test", {}, T.stopped]
      : ["finish_savings_test", { choice: act }, act === "extend" ? T.extended : a.why ? null : fill(T.done, { v: v(act === "b" ? a.b : a.a) })];
    this.call("proxon_control", service, data).then(() => { if (text) this._toast(text, null); }, () => {}).finally(() => { this._trBusy = false; this._updateTrial(); });
  }
  // each section as a dot (the tried setting filled) over its outdoor temperature, with a line for each side
  _trialChart(pts, r, va, vb) {
    const T = this.t.tr, use = Number.isFinite(r.t), W = 680, X0 = 44, X1 = 664, Y0 = 14, Y1 = 190, ts = use ? pts.map(p => p.t) : pts.map((_, i) => i);
    const lo = Math.floor(Math.min(...ts)) - (use ? 1 : 0.5), hi = Math.ceil(Math.max(...ts)) + (use ? 1 : 0.5), top = Math.max(0.5, ...pts.map(p => p.kwh)) * 1.1, step = top > 12 ? 4 : top > 5 ? 2 : top > 2 ? 1 : 0.5;
    const x = t => X0 + (t - lo) / (hi - lo) * (X1 - X0), y = v => Y1 - v / top * (Y1 - Y0), f = v => v.toFixed(1), every = Math.max(1, Math.ceil((hi - lo) / 8));
    let g = "";
    for (let v = 0; v <= top; v += step) g += `<line class="grid" x1="${X0}" y1="${f(y(v))}" x2="${X1}" y2="${f(y(v))}"/><text x="${X0 - 8}" y="${f(y(v))}" text-anchor="end" dominant-baseline="central">${this.fmt(v, step < 1 ? 1 : 0)}</text>`;
    if (use) for (let t = Math.ceil(lo / every) * every; t <= hi; t += every) g += `<text x="${f(x(t))}" y="${Y1 + 8}" text-anchor="middle" dominant-baseline="hanging">${this.fmt(t, 0)}°</text>`;
    const at = (base, t) => Math.max(0, base + (use ? r.slope * (t - r.t) : 0));
    for (const [c, base] of [["a", r.a], ["b", r.b]]) g += `<line class="ln ${c}" x1="${f(x(lo))}" y1="${f(y(at(base, lo)))}" x2="${f(x(hi))}" y2="${f(y(at(base, hi)))}"/>`;
    g += pts.map((p, i) => `<circle class="${p.side}" cx="${f(x(use ? p.t : i))}" cy="${f(y(p.kwh))}" r="5"><title>${esc(fill(T.tip, { v: p.side === "b" ? vb : va, k: this.fmt(p.kwh, 1), t: p.t === null ? "–" : this.fmt(p.t, 1) }))}</title></circle>`).join("");
    return `<svg class="tr-chart" viewBox="0 0 ${W} 224" role="img" aria-label="${esc(use ? T.axis : T.axis0)}">${g}</svg>`;
  }
  // every heating of the hot-water tank (the sensor "last hot water charge"): how long, from and to which temperature, how much
  _updateCharges() {
    const card = this.$("e-wl-card"); if (!card) return;
    const st = this.st("LetzteWarmwasserLadung"), a = (st || {}).attributes || {}, W = this.t.wl, past = Array.isArray(a.history) ? a.history : [];
    setHidden(card, !st || !a.history_since); if (card.hidden) return;
    const lang = this._hass.language || undefined, list = [...(a.running ? [{ ...a.running, on: true }] : []), ...past];
    const span = s => { const m = Math.max(1, Math.round(s / 60)); return m < 60 ? fill(W.m, { m }) : m % 60 ? fill(W.hm, { h: Math.floor(m / 60), m: m % 60 }) : `${m / 60} h`; };
    const long = e => (new Date(e.end) - new Date(e.start)) / 1000, kwh = e => (e.wh_pump + e.wh_rod) / 1000;
    const month = past.filter(e => !e.cut && Date.now() - new Date(e.end) < 30 * 864e5), avg = f => month.reduce((x, e) => x + f(e), 0) / month.length;
    const rods = month.filter(e => e.rod > 0).length;
    setText(this.$("wl-sub"), month.length ? [fill(W.avg, { n: month.length, h: span(avg(long)), k: this.fmt(avg(kwh), 1), c: month.every(e => e.ct > 0) ? fill(W.cost, { v: this._money(avg(e => e.ct) / 100) }) : "" }),
      rods ? fill(W.rod, { n: rods }) : ""].filter(Boolean).join(", ") : list.length ? "" : fill(W.none, { d: new Date(a.history_since).toLocaleDateString(lang, { day: "numeric", month: "long", year: "numeric" }) }));
    const when = iso => new Date(iso).toLocaleString(lang, { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    const what = e => [fill(W.temps, { a: `${this.fmt(e.from, 0)}°`, b: `${this.fmt(e.to, 0)}°`, h: span(long(e)) }), e.rod > 0 ? fill(W.with, { h: span(e.rod) }) : "", e.on ? W.on : e.cut ? W.cut : ""].filter(Boolean).join(", ");
    this.$("wl-list").pxHtml = list.map(e => `<li><span class="num fl-when">${esc(when(e.start))}</span><span class="fl-what num">${esc(what(e))}</span><span class="num fl-dur">${esc(this.fmt(kwh(e), 1))} kWh</span></li>`).join("");
    const all = this.$("wl-all"), many = list.length > FL_SHOWN, v = a.speed;
    setHidden(all, !many); setAttr(this.$("wl-list"), "data-all", many && this._wlAll ? "1" : "0");
    setText(all, this._wlAll ? this.t.ms.fewer : fill(this.t.ms.all, { n: list.length }));
    setText(this.$("wl-hint"), [v ? fill(v.slower ? W.slower : W.speed, { v: this.fmt(v.now, 1), b: this.fmt(v.before, 1) }) : "", W.hint].filter(Boolean).join(" "));
  }
  // every filter change (the sensor "filters changed"): when, after how many days of that filter, and how the last one compares
  _updateFilters() {
    const card = this.$("e-fw-card"); if (!card) return;
    const a = (this.st("FilterGewechselt") || {}).attributes || {}, list = Array.isArray(a.history) ? a.history : [], W = this.t.fw;
    setHidden(card, !list.length); if (!list.length) return;
    const lang = this._hass.language || undefined, days = e => Math.round(e.hours / 24);
    const avg = list.reduce((x, e) => x + days(e), 0) / list.length, last = days(list[0]);
    const cmp = list.length >= 2 ? (last < avg * 0.85 ? W.sooner : last > avg * 1.15 ? W.later : W.usual) : "";
    setText(this.$("fw-sub"), [fill(W.avg, { n: this.fmt(avg, 0) }), cmp].filter(Boolean).join(", "));
    this.$("fw-list").pxHtml = list.map(e => `<li><span class="num fl-when">${esc(new Date(e.t).toLocaleDateString(lang, { day: "numeric", month: "short", year: "numeric" }))}</span>
      <span class="fl-what">${esc(fill(W.after, { n: days(e) }))}</span><span class="num fl-dur">${esc(fill(W.hours, { n: this.fmt(e.hours, 0) }))}</span></li>`).join("");
    const all = this.$("fw-all"), many = list.length > FL_SHOWN;
    setHidden(all, !many); setAttr(this.$("fw-list"), "data-all", many && this._fwAll ? "1" : "0");
    setText(all, this._fwAll ? this.t.ms.fewer : fill(this.t.ms.all, { n: list.length }));
  }
  // a setting of the unit as the change log and the settings backup say it: its name and a value of it
  _setName(item) {
    const C = this.t.ch, m = /^room(\d+)$/.exec(item);
    if (m) return fill(C.room, { r: (this._room(+m[1]) || {}).name || m[1] });
    if (item === "schedule") return C.schedule;
    const d = /^schedule(\d)$/.exec(item); if (d) return fill(C.scheduleDay, { d: this.t.days[+d[1]] });
    const st = this.st(item); return C.names[item] || this.t.s[item] || (st ? this._short(st.attributes.friendly_name || item) : item);
  }
  _setVal(item, v) {
    const C = this.t.ch;
    if (v === null || v === undefined) return "";
    if (item === "Betriebsart") {
      const st = this.st("Betriebsart"), key = typeof v === "number" ? ({ 0: "off", 1: "summer", 2: "winter", 3: "eco_comfort", 4: "stove", 5: "holiday" }[v] || String(v)) : String(v);
      return st && this._hass.formatEntityState ? this._hass.formatEntityState(st, key) : key;
    }
    if (["Intensivlueftung", "T300Betriebsart", "E-Heizstab", "GlobalKuehlungFreigabe", "Legionellenfunktion", "NachtabsenkungAktiv", "ZeitprogrammAktiv"].includes(item)) return v ? C.on : C.off;
    if (item === "Luefterstufe") return fill(C.level, { n: this.fmt(v, 0) });
    if (item === "GrenzwertCO2") return `${this.fmt(v, 0)} ppm`;
    if (item === "GrenzwertFeuchte") return `${this.fmt(v, 0)} %`;
    if (item === "T300DisplayStandby") return `${this.fmt(v, 0)} min`;
    return `${this.fmt(v, Number.isInteger(v) ? 0 : 1)}°`;
  }
  // the unit's settings saved (sensor "settings saved"): each snapshot, what putting it back would change, and putting it back
  _updateSnapshots() {
    const box = this.$("snap-list"); if (!box) return;
    const B = this.t.snap, a = (this.st("EinstellungenGesichert") || {}).attributes || {}, list = Array.isArray(a.snapshots) ? a.snapshots : [];
    const lang = this._hass.language || undefined, open = this._snapOpen || null, sure = this._snapSure || null;
    const og = this.st("EinstellungenNachAusfall"), outageSnap = og && og.state === "on" ? (og.attributes || {}).snapshot : null;
    setHidden(this.$("snap-none"), list.length > 0);
    box.pxHtml = list.map((s, i) => {
      const n = (s.changes || []).length, isOpen = open === s.time;
      const when = new Date(s.time).toLocaleString(lang, { weekday: "short", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
      const changes = isOpen && n ? `<ul class="snap-ch">${s.changes.map(c => `<li>${esc(this._setName(c.item))}${c.then === null ? ` <span class="sub">${esc(B.differs)}</span>` : `: <span class="num">${esc(this._setVal(c.item, c.now))} → <b>${esc(this._setVal(c.item, c.then))}</b></span>`}</li>`).join("")}</ul>` : "";
      const acts = isOpen && n && this._isAdmin() ? `<div class="snap-acts">${sure === s.time
        ? `<span class="hint">${esc(fill(B.sure, { n }))}</span><button class="chip soft snap-go" data-go="${i}">${B.go}</button><button class="link" data-no>${B.no}</button>`
        : `<button class="chip soft" data-back="${i}">${B.back}</button>${s.time === outageSnap ? `<button class="link" data-keep>${B.keep}</button>` : ""}`}</div>` : "";
      return `<li class="snap"><button class="snap-row" data-i="${i}" aria-expanded="${isOpen}"><span class="num">${esc(when)}</span><small>${esc(s.kind === "auto" ? B.auto : s.kind === "outage" ? B.outage : B.manual)}</small>
        <span class="snap-n ${n ? "" : "same"}">${esc(n ? fill(B.n, { n }) : B.same)}</span></button>${changes}${acts}</li>`;
    }).join("");
    this._snapList = list;
  }
  // the quick actions on the start page: a tap starts one (a running one ends first), a tap on the running one ends it
  _updateQuick() {
    const sec = this.$("qa"); if (!sec) return;
    const s = this._qaState(), { list, left } = s, Q = this.t.qa;
    setHidden(sec, !list.length); if (!list.length) return;
    this.$("qa-row").pxHtml = list.map((x, i) => { const on = s.index === i;
      return `<button class="chip soft qa-btn" data-i="${i}" aria-pressed="${on}"><b>${esc(x.name)}</b>${on ? `<small class="num">${esc(left !== null ? fill(Q.left, { n: left }) : Q.on)}${GAP}${esc(Q.end)}</small>` : x.minutes ? `<small class="num">${esc(fill(Q.min, { n: x.minutes }))}</small>` : ""}</button>${on ? this._qaMore(x, s, "chip soft qa-more15") : ""}`; }).join("")
      + (this._isAdmin() ? `<button class="link qa-edit-link" id="qa-edit-link">${Q.edit}</button>` : "");
    if (!this._qaWired) {
      this._qaWired = true;
      this.$("qa-row").addEventListener("click", ev => {
        if (ev.target.closest("#qa-edit-link")) { this._openSetting("quick"); return; }
        this._qaClick(ev);
      });
    }
  }
  // the quick actions as reported: all of them, the running one's place and its minutes left (null: until ended)
  _qaState() {
    const a = (this.st("Schnellaktion") || {}).attributes || {};
    return { list: Array.isArray(a.actions) ? a.actions : [], index: a.index ?? null, left: a.until ? Math.max(1, Math.round((new Date(a.until) - Date.now()) / 60000)) : null };
  }
  _qaMore(x, s, cls) { return s.left === null ? "" : `<button class="${cls}" data-more aria-label="${esc(fill(this.t.qa.moreLabel, { a: x.name }))}">${this.t.qa.more}</button>`; }
  // a tap on a quick action's button (start page, wall tablet): starts it, ends the running one, or extends it
  _qaClick(ev) {
    const b = ev.target.closest("[data-more], [data-i]"); if (!b) return;
    const s = this._qaState(), Q = this.t.qa, more = b.hasAttribute("data-more"), i = more ? s.index : +b.dataset.i, x = s.list[i]; if (!x) return;
    const [action, data, said] = more ? ["extend_quick_action", { minutes: 15 }, Q.longer] : s.index === i ? ["stop_quick_action", {}, Q.ended]
      : ["run_quick_action", { action: i + 1 }, x.minutes ? Q.started : Q.startedOpen];
    this.call("proxon_control", action, data).then(() => this._toast(fill(said, { a: x.name, n: x.minutes }), null), () => {});
  }
  _qaDefault(item) { return item === "Luefterstufe" ? 4 : item === "Intensivlueftung" || item === "E-Heizstab" ? 1 : item === "SollWassertemperatur" ? 50 : 21; }
  // the quick actions' editor (settings, admins): name, minutes, up to six steps each
  _drawQuickEdit() {
    const box = this.$("qa-edit"); if (!box) return;
    const Q = this.t.qa, C = this.t.ch, list = this._qaEdit || ((this.st("Schnellaktion") || {}).attributes || {}).actions || [];
    const rooms = ((this._config || {}).rooms || []).map(r => r.n);
    const items = [["Luefterstufe", C.names.Luefterstufe], ["Intensivlueftung", C.names.Intensivlueftung], ["SollWassertemperatur", C.names.SollWassertemperatur],
      ["E-Heizstab", C.names["E-Heizstab"]], ...rooms.map(n => [`room${n}`, this._setName(`room${n}`)])];
    const value = (i, j, st) => {
      if (st.item === "Intensivlueftung" || st.item === "E-Heizstab") return `<select class="tin" data-a="${i}" data-s="${j}" data-f="value" aria-label="${Q.value}"><option value="1"${st.value ? " selected" : ""}>${C.on}</option><option value="0"${st.value ? "" : " selected"}>${C.off}</option></select>`;
      const [lo, hi, step] = st.item === "Luefterstufe" ? [1, 4, 1] : st.item === "SollWassertemperatur" ? [20, 55, 1] : [10, 28, st.item === "room0" ? 0.5 : 1];
      return `<input class="tin num" type="number" min="${lo}" max="${hi}" step="${step}" value="${esc(String(st.value))}" data-a="${i}" data-s="${j}" data-f="value" aria-label="${Q.value}">`;
    };
    // the phones with the companion app; one chosen earlier stays in the list
    const phones = Object.keys(((this._hass || {}).services || {}).notify || {}).filter(k => k.startsWith("mobile_app_")).sort();
    const tell = (a, i) => { const all = a.notify && !phones.includes(a.notify) ? [...phones, a.notify] : phones;
      return all.length ? `<label class="qa-tell"><span>${Q.tell}</span><select class="tin" data-a="${i}" data-f="notify"${a.minutes ? "" : " disabled"}><option value="">${Q.tellOff}</option>${all.map(k =>
        `<option value="${esc(k)}"${k === a.notify ? " selected" : ""}>${esc(k.replace(/^mobile_app_/, "").replace(/_/g, " "))}</option>`).join("")}</select></label>` : ""; };
    setText(this.$("qa-tell"), phones.length ? Q.tellHint : Q.tellNone);
    const html = list.map((a, i) => `<div class="qa-ed"><div class="qa-ed-top"><input class="tin" type="text" maxlength="30" value="${esc(a.name)}" data-a="${i}" data-f="name" aria-label="${Q.name}">
        <label class="qa-min"><input class="tin num" type="number" min="0" max="1440" step="5" value="${a.minutes}" data-a="${i}" data-f="minutes" aria-label="${Q.minutes}"> ${Q.minShort}</label></div>
      ${tell(a, i)}
      ${a.steps.map((st, j) => `<div class="qa-step"><select class="tin" data-a="${i}" data-s="${j}" data-f="item" aria-label="${Q.item}">${items.map(([k, n]) => `<option value="${k}"${k === st.item ? " selected" : ""}>${esc(n)}</option>`).join("")}</select>
        ${value(i, j, st)}${a.steps.length > 1 ? `<button class="link" data-a="${i}" data-s="${j}" data-do="unstep" aria-label="${Q.unstep}">×</button>` : ""}</div>`).join("")}
      <div class="qa-foot">${a.steps.length < 6 ? `<button class="link" data-a="${i}" data-do="step">${Q.step}</button>` : ""}<button class="link qa-drop" data-a="${i}" data-do="drop" aria-label="${Q.drop}: ${esc(a.name)}">${Q.drop}</button></div></div>`).join("") || `<p class="hint">${Q.none}</p>`;
    if (box._html !== html && !box.contains(this.shadowRoot.activeElement)) { box._html = html; box.innerHTML = html; }
    else if (box._html !== html && this._qaEdit) { box._html = html; box.innerHTML = html; }
  }
  _isAdmin() { return !!(this._hass && this._hass.user && this._hass.user.is_admin); }
  // what a change did: the electricity of the 7 days after it against the 7 days before (Home Assistant's daily statistics),
  // for the hot water its part, else the unit's (compressor and ventilation); with the outdoor temperature of both weeks (the
  // integration's day points), as a change of the weather changes the use too. Only a week after the change; fetched on show.
  _chEffect(e, fetch) {
    if (!e || e.item === "schedule" || !e.t) return "";
    const C = this.t.ch, at = new Date(e.t), day = this._civil(at).day, dayMs = 86400000;
    if (Date.now() - at.getTime() < 8 * dayMs) return "";
    const from = new Date(day.getTime() - 7 * dayMs), to = new Date(day.getTime() + 8 * dayMs);
    const tag = `fx|${from.getTime()}`, have = this._eStats[tag];
    const stats = have && have.done ? have : fetch ? this._eFetch(tag, this._midnight(from), this._midnight(to), "day") : null;
    if (!stats) return "";
    const water = ["SollWassertemperatur", "E-Heizstab", "T300Betriebsart", "Legionellenfunktion", "Soll-E-Heizstab-Temperatur", "T300DisplayStandby"].includes(e.item);
    const keys = water ? ["EnergieWarmwasserWP", "EnergieHeizstab"] : ["EnergieKompressor", "EnergieLueftung"];
    const per = {};
    for (const k of keys) for (const r of stats.rows[k] || []) { const d = this._civil(r.start).day.getTime(); per[d] = (per[d] || 0) + r.change; }
    const side = sign => { const v = []; for (let i = 1; i <= 7; i++) { const d = day.getTime() + sign * i * dayMs; if (d in per) v.push(per[d]); } return v; };
    const before = side(-1), after = side(1);
    if (before.length < 5 || after.length < 5) return "";
    const avg = v => v.reduce((a, b) => a + b, 0) / v.length, a0 = avg(before), a1 = avg(after);
    if (a0 < 0.05) return "";
    const pct = Math.round((a1 / a0 - 1) * 100);
    const pts = (((this.st("COPWaermepumpeHeute") || {}).attributes || {}).days || []).filter(p => p && Number.isFinite(p.t));
    const outdoor = sign => { const v = pts.filter(p => { const d = new Date(`${p.d}T00:00:00Z`).getTime(); return sign < 0 ? d < day.getTime() && d >= day.getTime() - 7 * dayMs : d > day.getTime() && d <= day.getTime() + 7 * dayMs; }).map(p => p.t); return v.length ? avg(v) : null; };
    const t0 = outdoor(-1), t1 = outdoor(1), weather = t0 !== null && t1 !== null && Math.abs(t1 - t0) >= 1;
    return [fill(water ? C.fxWater : C.fx, { a: this.fmt(a0, 1), b: this.fmt(a1, 1), p: `${pct > 0 ? "+" : pct < 0 ? "−" : "±"}${Math.abs(pct)}` }),
      weather ? fill(Math.abs(t1 - t0) >= 3 ? C.fxWeatherBig : C.fxWeather, { a: this.fmt(t0, 1), b: this.fmt(t1, 1) }) : ""].filter(Boolean).join(", ");
  }
  // the entity a change of the change log is put back with (null: none here)
  _chTarget(item) {
    const m = /^room(\d+)$/.exec(item); if (m) { const r = this._room(+m[1]); return r && r.entity ? r.entity : null; }
    return this.id(item) || null;
  }
  // puts a change from outside back: the old value, written like a change on the page (it shows as Home Assistant's then)
  _chPutBack(e) {
    const id = this._chTarget(e.item); if (!id) return;
    const domain = id.split(".")[0], v = e.from;
    const done = () => this._toast(fill(this.t.ch.backDone, { v: this._chVal ? this._chVal(e.item, v) : String(v) }), null);
    let p;
    if (domain === "climate") p = this.call("climate", "set_temperature", { entity_id: id, temperature: v });
    else if (domain === "number") p = this.call("number", "set_value", { entity_id: id, value: v });
    else if (domain === "switch") p = this.call("switch", v ? "turn_on" : "turn_off", { entity_id: id });
    else if (domain === "select") p = this.call("select", "select_option", { entity_id: id, option: String(v) });
    if (p) p.then(done, () => {});
  }
  // what a fault of the fault sensor's history was
  _faultName(e) {
    const F = this.t.fl, names = ((this._config || {}).t300_faults || {})[this.t === TEXT.de ? "de" : "en"] || {};
    return [...(e.t300_keys || e.t300 || []).map((k, i) => `${F.t300}: ${names[k] || (e.t300 || [])[i] || k}`), ...((e.unit || []).length ? [fill(F.unit, { c: e.unit.join(", ") })] : [])].join(", ") || F.unit0;
  }
  // how long it stood, or that it still does
  _faultDur(e) {
    const F = this.t.fl; if (!e.end) return F.open;
    const m = Math.max(1, Math.round((new Date(e.end) - new Date(e.start)) / 60000));
    return m < 90 ? fill(F.min, { n: m }) : m < 2880 ? fill(F.h, { n: this.fmt(m / 60, m < 600 ? 1 : 0) }) : fill(F.d, { n: Math.round(m / 1440) });
  }
  // the unit's faults over time (the fault sensor's history): when, how long, what; the newest first
  _updateFaults() {
    const card = this.$("e-fl-card"); if (!card) return;
    const a = (this.st("Stoerung") || {}).attributes || {}, list = Array.isArray(a.history) ? a.history : [], F = this.t.fl;
    setHidden(card, !a.history_since && !list.length); if (!a.history_since && !list.length) return;
    const lang = this._hass.language || undefined, since = a.history_since ? new Date(a.history_since).toLocaleDateString(lang, { day: "numeric", month: "long", year: "numeric" }) : "";
    setText(this.$("fl-sub"), list.length ? fill(F.count, { n: list.length, d: since }) : fill(F.none, { d: since }));
    const when = iso => new Date(iso).toLocaleString(lang, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    this.$("fl-list").pxHtml = list.map(e => `<li class="${e.end ? "" : "on"}"><span class="num fl-when">${esc(when(e.start))}</span><span class="fl-what">${esc(this._faultName(e))}</span><span class="num fl-dur">${esc(this._faultDur(e))}</span></li>`).join("");
    const all = this.$("fl-all"), many = list.length > FL_SHOWN;
    setHidden(all, !many); setAttr(this.$("fl-list"), "data-all", many && this._flAll ? "1" : "0");
    setText(all, this._flAll ? this.t.ms.fewer : fill(this.t.ms.all, { n: list.length }));
  }
  _updateMilestones() {
    const card = this.$("e-ms-card"); if (!card) return;
    const a = (this.st("Meilensteine") || {}).attributes || {}, list = Array.isArray(a.reached) ? a.reached : [], M = this.t.ms;
    setHidden(card, !list.length && !a.next); if (!list.length && !a.next) return;
    setText(this.$("ms-count"), fill(M.count, { n: list.length }));
    const icon = { heat: '<path d="M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-3 2-4 2-6 1 1 2 2 2 3 1-2 1-4 1-7z"/>', co2: '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15M5 19l7-7"/>',
      days: '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>', cold: '<path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7"/>',
      cop: '<path d="M13 2 5 14h6l-1 8 8-12h-6z"/>', comfort: '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
      calm: '<path d="M12 3 5 6v6c0 4 3 7 7 9 4-2 7-5 7-9V6z"/><path d="m9 12 2 2 4-4"/>' };
    const svg = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${icon[k] || icon.days}</svg>`;
    this.$("ms-grid").pxHtml = [...list].reverse().map(m => `<div class="ms-tile" data-kind="${esc(m.kind)}">${svg(m.kind)}<b>${esc(this._msLabel(m))}</b>
      <span>${esc(this._yrDay(m.d, { day: "numeric", month: "short", year: "numeric" }))}</span></div>`).join("");
    const all = this.$("ms-all"), many = list.length > MS_SHOWN;
    setHidden(all, !many); setAttr(this.$("ms-grid"), "data-all", many && this._msAll ? "1" : "0");
    setText(all, this._msAll ? M.fewer : fill(M.all, { n: list.length }));
    const n = a.next;
    this.$("ms-next").pxHtml = n ? `<span>${esc(fill(M.next, { l: this._msLabel(n) }))}</span><span class="num">${this.fmt(100 * n.p, 0)} %</span>
      <i class="ms-bar"><i style="width:${(100 * n.p).toFixed(1)}%"></i></i>` : "";
  }
  // the week ahead (sensor "power next 7 days" from the weather forecast and the unit's own days): a column per day
  _updateOutlook() {
    const card = this.$("e-out-card"); if (!card) return;
    const st = this.st("AusblickStrom"), a = (st || {}).attributes || {}, days = Array.isArray(a.days) ? a.days : [], O = this.t.ol;
    setHidden(card, !days.length); if (!days.length) return;
    const total = days.reduce((s, d) => s + (d.power || 0), 0), top = Math.max(0.1, ...days.map(d => d.power || 0)), lang = this._hass.language || undefined;
    setText(this.$("ol-total"), fill(O.total, { v: this._kwh(total) }));
    setText(this.$("ol-sub"), [fill(O.heat, { v: this._kwh(a.heat ?? 0) }), a.cost != null ? fill(O.cost, { v: this._money(a.cost) }) : null].filter(Boolean).join(", "));
    const name = a.weather_entity ? ((this._hass.states[a.weather_entity] || {}).attributes || {}).friendly_name || a.weather_entity : O.demo;
    setText(this.$("ol-hint"), fill(O.hint, { w: name, n: a.learned_days ?? "–" }));
    const flake = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7M9 4l3 2 3-2M9 20l3-2 3 2"/></svg>';
    this.$("ol-days").pxHtml = days.map(d => { const day = new Date(`${d.d}T12:00:00`), h = Math.round(((d.power || 0) / top) * 64), t = Math.round(d.t) || 0;
      return `<div class="ol-day${t <= 0 ? " frost" : ""}"><span class="ol-wd">${esc(day.toLocaleDateString(lang, { weekday: "short" }))}</span>
        <span class="ol-t">${this.fmt(t, 0)}°</span><span class="ol-bar"><i style="height:${Math.max(3, h)}px"></i></span>
        <b>${this.fmt(d.power || 0, 1)}</b>${d.cop ? `<span class="ol-cop"><span class="ol-k">COP </span>${this.fmt(d.cop, 1)}</span>` : ""}
        ${d.thaw >= 1 ? `<span class="ol-thaw" title="${esc(fill(O.thaw, { n: d.thaw }))}">${flake}${this.fmt(d.thaw, 0)}</span>` : ""}</div>`; }).join("") + (days.some(d => d.cop) ? '<span class="ol-cap" aria-hidden="true">COP</span>' : "");
  }
  _updateYear() {
    const btn = this.$("yr-open"); if (!btn) return;
    const Y = this.t.yr, D = this._yearData(), ok = D.n >= 7;
    setDisabled(btn, !ok); setHidden(this.$("yr-none"), ok);
    setText(this.$("yr-title"), fill(Y.title, { y: D.y }));
    setText(this.$("yr-since"), D.first ? fill(Y.since, { d: this._yrDay(D.first), n: D.n }) : "");
    // each figure with its name: without one nobody knew what the degrees meant
    const figures = d => `<span>${Y.sHeat} <b>${this._kwh(d.heat)}</b> kWh</span>${d.cop ? `<span>COP <b>${this.fmt(d.cop, 1)}</b></span>` : ""}${d.cold ? `<span>${Y.sCold} <b>${this.fmt(d.cold.t, 1)}°</b></span>` : ""}`;
    this.$("yr-stats").pxHtml = ok ? figures(D) : "";
    const M = this._yearData(this._monthSel()), mok = M.n >= 7;
    setDisabled(this.$("mo-open"), !mok); setHidden(this.$("mo-none"), mok);
    setText(this.$("mo-title"), this._yrPeriod(M));
    setText(this.$("mo-since"), M.n ? fill(M.soFar ? Y.mSoFar : Y.mDays, { n: M.n, o: M.of }) : "");
    this.$("mo-stats").pxHtml = mok ? figures(M) : "";
    if (this._yrOpen) this._yrDraw();
  }
  _yrDay(d, opt = { day: "numeric", month: "long" }) { return new Date(`${d}T12:00:00`).toLocaleDateString(this._hass.language || undefined, opt); }
  // the cards as SVG (360 × 480): the same picture on the page and in the saved image, so colours are fixed, not the look's
  _yrSlides(D) {
    const Y = this.t.yr, lang = this._hass.language || undefined, f = (v, d = 0) => this.fmt(v, d), x = esc;
    const wrap = (s, max) => { const out = []; let line = ""; for (const w of String(s).split(" ")) { if (line && (line + " " + w).length > max) { out.push(line); line = w; } else line = line ? `${line} ${w}` : w; } if (line) out.push(line); return out; };
    const lines = (s, y, size, op = 0.86, max = 34, weight = 500) => wrap(s, max).map((l, i) => `<text x="28" y="${y + i * size * 1.3}" font-size="${size}" font-weight="${weight}" fill-opacity="${op}">${x(l)}</text>`).join("");
    const card = (i, c1, c2, label, body) => `<svg viewBox="0 0 360 480" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${x(label)}" font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', system-ui, 'Segoe UI', Roboto, sans-serif" fill="#fff">
      <defs><linearGradient id="yrg${i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs>
      <rect width="360" height="480" rx="28" fill="url(#yrg${i})"/><circle cx="330" cy="40" r="120" fill="#fff" fill-opacity=".07"/><circle cx="20" cy="470" r="90" fill="#000" fill-opacity=".08"/>
      <text x="28" y="50" font-size="15" font-weight="650" fill-opacity=".8">${x(label)}</text>${body}
      <text x="28" y="452" font-size="12" font-weight="600" fill-opacity=".6">${x(fill(Y.foot, { y: this._yrPeriod(D) }))}</text></svg>`;
    // large numbers: smaller when they would not fit the card's width (about 0.6 em a character)
    const big = (s, y, size = 64) => { const z = Math.min(size, 304 / (String(s).length * 0.6)); return `<text x="26" y="${y}" font-size="${z.toFixed(1)}" font-weight="800" letter-spacing="${z > 50 ? -2 : -1}">${x(s)}</text>`; };
    const mon = m => new Date(D.y, m, 15).toLocaleDateString(lang, { month: "narrow" });
    const isM = D.m !== null, top = Math.max(1, ...(isM ? D.bars : D.months).map(m => m.heat));
    const bars = isM ? D.bars.map((b, i) => { const h = Math.max(b.n ? 3 : 0, (b.heat / top) * 92), w = 304 / D.of, bx = 28 + i * w;
        return `<rect x="${bx.toFixed(1)}" y="${(398 - h).toFixed(1)}" width="${(w * 0.68).toFixed(1)}" height="${h.toFixed(1)}" rx="2.5" fill="#fff" fill-opacity="${b.n ? 0.9 : 0.18}"/>${i === 0 || (i + 1) % 5 === 0 ? `<text x="${(bx + w * 0.34).toFixed(1)}" y="418" font-size="11" text-anchor="middle" fill-opacity=".7">${i + 1}</text>` : ""}`; }).join("")
      : D.months.map(m => { const h = Math.max(m.n ? 3 : 0, (m.heat / top) * 92), bx = 28 + m.m * 26.4;
      return `<rect x="${bx.toFixed(1)}" y="${(398 - h).toFixed(1)}" width="18" height="${h.toFixed(1)}" rx="5" fill="#fff" fill-opacity="${m.n ? 0.9 : 0.18}"/><text x="${(bx + 9).toFixed(1)}" y="418" font-size="11" text-anchor="middle" fill-opacity=".7">${x(mon(m.m))}</text>`; }).join("");
    const out = [];
    const monthName = isM ? new Date(D.y, D.m, 15).toLocaleDateString(lang, { month: "long" }) : "";
    out.push(card(0, "#0f6e62", "#1d2b4a", isM ? Y.mLabel : Y.label, isM
      ? `${lines(String(D.y), 118, 22, 0.75, 34, 650)}${big(monthName, 190, 84)}${lines(Y.cover, 232, 22, 0.9)}${lines(fill(D.soFar ? Y.mSoFar : Y.mDays, { n: D.n, o: D.of }), 262, 15, 0.7)}${bars}`
      : `${big(String(D.y), 190, 112)}${lines(Y.cover, 232, 22, 0.9)}${lines(fill(Y.since, { d: this._yrDay(D.first), n: D.n }), 262, 15, 0.7)}${bars}`));
    out.push(card(1, "#e0662a", "#8a1f3d", Y.heat, `${big(`${this._kwh(D.heat)} kWh`, 130)}${lines(fill(Y.gasEq, { g: f(D.heat / 10.4) }), 166, 16)}
      ${D.cop ? `${big(fill(isM ? Y.mCop : Y.cop, { c: f(D.cop, 1) }), 268, 36)}${lines(fill(Y.copSub, { c: f(D.cop, 1) }), 298, 16)}` : ""}
      ${D.best ? lines(fill(Y.bestMonth, { m: new Date(D.y, D.best.m, 15).toLocaleDateString(lang, { month: "long" }), c: f(D.best.cop, 1) }), 362, 16, 0.86) : ""}
      ${isM && D.prev ? lines(fill(Y.prevMonth, { c: f(D.prev.cop, 1), k: this._kwh(D.prev.heat) }), 362, 16, 0.86) : isM && D.bestDay ? lines(fill(Y.bestDay, { d: this._yrDay(D.bestDay.d), c: f(D.bestDay.cop, 1) }), 362, 16, 0.86) : ""}
      ${D.co2 > 0 ? lines(fill(Y.co2, { v: D.co2 >= 1000 ? `${f(D.co2 / 1000, 1)} t` : `${f(D.co2)} kg` }), 400, 15, 0.95, 38, 650) : ""}`));
    const gasCost = D.cmp ? D.heat * D.cmp / 100 : null;
    const money = D.power === null ? lines(isM ? Y.mNoStats : Y.noStats, 120, 17, 0.9)
      : `${big(`${this._kwh(D.power)} kWh`, 130)}${lines(D.powerEst ? Y.powerEst : D.statsFrom ? `${Y.power} ${fill(Y.from, { m: D.statsFrom })}` : Y.power, 160, 16)}${D.cost !== null ? big(fill(Y.cost, { v: this._money(D.cost) }), 226, 30) : ""}
        ${gasCost !== null ? `${lines(fill(Y.gas, { p: f(D.cmp, 1), v: this._money(gasCost) }), 300, 16, 0.9, 36)}${D.cost !== null && gasCost > D.cost ? big(fill(Y.less, { v: this._money(gasCost - D.cost) }), 410, 34) : ""}`
        : lines(Y.noCmp, 300, 15, 0.75, 38)}`;
    out.push(card(2, "#1f8a4c", "#0d3b4f", Y.money, money));
    if (D.cold) out.push(card(3, "#2f6fd6", "#14244d", Y.cold, `${big(`${f(D.cold.t, 1)}°`, 170, 104)}${lines(fill(Y.coldSub, { d: this._yrDay(D.cold.d, { weekday: "long", day: "numeric", month: "long" }) }), 206, 17, 0.9)}
      ${Number.isFinite(D.cold.cop) ? lines(fill(Y.coldCop, { c: f(D.cold.cop, 1), k: this._kwh(D.cold.kwh) }), 262, 16) : ""}
      ${D.warm && D.warm !== D.cold ? lines(fill(Y.warm, { d: this._yrDay(D.warm.d), t: `${f(D.warm.t, 1)}°` }), 372, 15, 0.75) : ""}`));
    if (D.thaw !== null) out.push(card(4, "#3aa6c9", "#1e3a6e", Y.thaw, D.thaw > 0 ? `${big(fill(Y.thawN, { n: f(D.thaw) }), 170, 96)}${lines(fill(Y.thawSub, { k: this._kwh(D.thawKwh) }), 206, 17, 0.9)}
      ${D.thawMax && D.thawMax.thaw > 0 ? lines(fill(Y.thawMax, { d: this._yrDay(D.thawMax.d), n: f(D.thawMax.thaw) }), 262, 16) : ""}` : lines(Y.thawNone, 150, 22, 0.95, 26, 700)));
    // week by week, from 10 % under the lowest week; broken where weeks were not measured (summer)
    const wv = D.weeks.filter(v => v !== null), lo = Math.min(...wv, 100) - 10, span = Math.max(20, Math.max(...wv, 0) - lo), nW = D.weeks.length;
    let path = "", pen = false;
    D.weeks.forEach((v, i) => { if (v === null) { pen = false; return; } path += `${pen ? "L" : "M"}${(28 + (nW <= 1 ? 152 : i * 304 / (nW - 1))).toFixed(1)} ${(404 - ((v - lo) / span) * 80).toFixed(1)} `; pen = true; });
    const line = wv.length > 1 ? `<path d="${path}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-opacity=".9"/>` : "";
    out.push(card(5, "#7b4bd1", "#2a1d5c", Y.rec, D.rec !== null ? `${big(`${f(D.rec)} %`, 170, 96)}${lines(Y.recSub, 206, 17, 0.9)}
      ${D.recBest ? lines(fill(Y.recBest, { d: this._yrDay(D.recBest.d), v: f(D.recBest.v) }), 262, 16) : ""}${line}` : lines(Y.recNone, 150, 20, 0.95, 28, 700)));
    if (D.comfort) {  // per room: name, average and share in the wanted range, with a thin bar; the least comfortable first
      const C = D.comfort, list = C.rooms.slice(0, 5).map((r, i) => { const yy = 250 + i * 30;
        return `<text x="28" y="${yy}" font-size="15" font-weight="600">${x(r.name.length > 18 ? `${r.name.slice(0, 17)}…` : r.name)}</text>
          <text x="332" y="${yy}" font-size="15" text-anchor="end" fill-opacity=".9">${x(`${f(r.avg, 1)}°${GAP}${f(r.share)} %`)}</text>
          <rect x="28" y="${yy + 7}" width="304" height="3" rx="1.5" fill="#fff" fill-opacity=".18"/><rect x="28" y="${yy + 7}" width="${(304 * clamp(r.share, 0, 100) / 100).toFixed(1)}" height="3" rx="1.5" fill="#fff" fill-opacity=".85"/>`; }).join("");
      out.push(card(6, "#d4566b", "#4b1b4a", Y.comf, `${big(`${f(C.share)} %`, 150, 88)}${lines(Y.comfSub, 186, 15, 0.9, 40)}${list}
        ${C.win >= 1 ? lines(fill(Y.comfWin, { h: f(C.win), r: C.winRoom.name }), 412, 14, 0.8, 42) : ""}`));
    }
    return out;
  }
  // the tour: a dimmed page with a hole around one section at a time and a card that says what it is; switches tabs itself
  async _tourFirst() {
    try { const r = await this._hass.callWS({ type: "frontend/get_user_data", key: TOUR_KEY }); if (r && r.value) return; } catch (_) { return; }
    if (!this.hasAttribute("kiosk")) this._firstView();
  }
  // a new user's first visit: only what matters most, or everything (then the tour). Asked once: closed without a choice it
  // stays as it is. Who has arranged the page already isn't asked
  async _firstView() {
    let own; try { own = await this._hass.callWS({ type: "frontend/get_user_data", key: this._layoutKey }); } catch (_) { return; }
    if (!this._built || !this.$("sheet").hidden || !this.$("tour").hidden) return;
    const once = () => { if (!(this._config || {}).demo) this._newsSeen(NEWS.map(n => n[0]));  // a new user starts with all of them seen
      Promise.resolve(this._hass.callWS({ type: "frontend/set_user_data", key: TOUR_KEY, value: true })).catch(() => {}); };
    if (own && own.value) { once(); return; }
    const F = this.t.first, bar = (x, y, w, h, c = "a") => `<rect class="${c}" x="${x}" y="${y}" width="${w}" height="${h}" rx="3"/>`;
    const pic = { simple: [0, 1, 2].map(i => bar(12, 10 + i * 17, 96, 13)).join("") + bar(12, 61, 46, 17, "w") + bar(62, 61, 46, 17, "u"),
      all: [0, 1, 2, 3].map(i => bar(12 + i * 25, 6, 21, 5, i ? "l" : "u")).join("") + bar(12, 16, 46, 26, "u") + bar(62, 16, 46, 26, "w") + [0, 1, 2, 3, 4, 5, 6, 7].map(i => bar(12 + (i % 4) * 25, 47 + (i > 3 ? 17 : 0), 21, 13)).join("") };
    this._openSheet(`<h3>${F.title}</h3><p class="sub">${F.sub}</p><div class="fv" id="fv">${["simple", "all"].map(k =>
      `<button class="fv-pick" data-v="${k}"><svg viewBox="0 0 120 86" aria-hidden="true">${pic[k]}</svg><b>${F[k][0]}</b><span>${F[k][1]}</span></button>`).join("")}</div>`, null, () => {
      once();
      this.$("fv").addEventListener("click", e => { const b = e.target.closest(".fv-pick"); if (!b) return; this._closeSheet();
        if (b.dataset.v === "simple") this._simpleOn(); else setTimeout(() => this._tourStart(), 400); });
    });
  }
  // the page's tour, or (news) the new things a user hasn't seen
  _tourStart(news) {
    const T = this.t.tour, N = this.t.news;
    this._tourNews = news || null;
    this._steps = news ? news.map(([k, tab, id, sec]) => ({ tab, id, sec, h: N.items[k][0], x: N.items[k][1] }))
      : TOUR.map(([tab, id], i) => ({ tab, id, h: T.steps[i][0], x: T.steps[i][1] })).filter(s => s.id !== "dk-nav" || this._dkPhone());
    this._tour(0);
  }
  // the control desk on a phone: which of its pages is in view (the one nearest to the middle), marked in the bar above; the
  // strip is only as tall as that page. Elsewhere the fields are a grid and nothing is set
  _dkPages() {
    const box = this.$("dk-pages"), nav = this.$("dk-nav"); if (!box || !nav) return;
    const height = v => { if (box.style.height !== v) box.style.height = v; };
    if (!nav.offsetWidth) { height(""); return; }
    const r = box.getBoundingClientRect(), mid = r.left + r.width / 2; let at = null, dist = Infinity;
    for (const x of box.children) { const q = x.getBoundingClientRect(), d = Math.abs(q.left + q.width / 2 - mid); if (q.width && d < dist) { dist = d; at = x; } }
    for (const b of nav.children) {
      const x = this.$(`dk-${b.dataset.go}`), on = x === at;
      setHidden(b, !x.offsetWidth); setAttr(b, "aria-current", on);
    }
    if (at) height(`${at.offsetHeight}px`);
  }
  _dkPhone() { return PHONE.matches && this.hasAttribute("desk"); }
  _dkGo(k) {
    const box = this.$("dk-pages"), x = this.$(`dk-${k}`);
    box.scrollTo({ left: box.scrollLeft + x.getBoundingClientRect().left - box.getBoundingClientRect().left, behavior: reduceMotion.matches ? "auto" : "smooth" });
  }
  _tourTarget(i) {
    const { tab, id, sec } = this._steps[i]; if ((this._current || "home") !== tab) this._tab(tab, true);
    if (sec && this._section !== sec) this._openSetting(sec);
    if (id === "sa-q") this._closeSection();  // on a phone it stands above the list
    const el = this.$(id); if (!el) return null;
    const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).display !== "none" ? el : null;
  }
  _tour(i, dir = 1) {
    const T = this.t.tour, box = this.$("tour"); if (!box) return;
    const S = this._steps || []; if (!S.length) return;
    while (i >= 0 && i < S.length && !this._tourTarget(i)) i += dir;  // a section this look doesn't show: on to the next
    if (i < 0 || i >= S.length) { this._tourEnd(); return; }
    this._tourAt = i; this._tourEl = this.$(S[i].id);
    if (box.hidden) {
      if (box.parentNode !== this.shadowRoot) this.shadowRoot.appendChild(box);  // fixed to the window, not to the page (a container)
      setHidden(box, false);
      this.$("tour-next").onclick = () => this._tour(this._tourAt + 1); this.$("tour-back").onclick = () => this._tour(this._tourAt - 1, -1);
      this.$("tour-skip").onclick = () => this._tourEnd();
      this._tourKey = ev => { if (ev.key === "Escape") this._tourEnd(); else if (ev.key === "ArrowRight") this._tour(this._tourAt + 1); else if (ev.key === "ArrowLeft") this._tour(this._tourAt - 1, -1); };
      window.addEventListener("keydown", this._tourKey);
      const follow = () => { if (this.$("tour").hidden) return; this._tourPlace(); this._tourRaf = requestAnimationFrame(follow); };
      this._tourRaf = requestAnimationFrame(follow);
    }
    const N = this.t.news, news = !!this._tourNews;
    setText(this.$("tour-n"), fill(news ? N.step : T.step, { n: i + 1, m: S.length })); setText(this.$("tour-h"), S[i].h); setText(this.$("tour-t"), S[i].x);
    setDisabled(this.$("tour-back"), i === 0); setText(this.$("tour-next"), i === S.length - 1 ? T.done : T.next);
    setText(this.$("tour-skip"), news ? N.skip : T.skip);
    this._tourEl.scrollIntoView({ block: "center", behavior: reduceMotion.matches ? "auto" : "smooth" });
    this.$("tour-next").focus({ preventScroll: true });
  }
  _tourPlace() {
    const el = this._tourEl; if (!el) return;
    const r = el.getBoundingClientRect(), pad = 8, hole = this.$("tour-hole"), card = this.$("tour-box"), vw = innerWidth, vh = innerHeight;
    const st = `transform:translate(${Math.round(r.left - pad)}px,${Math.round(r.top - pad)}px);width:${Math.round(r.width + 2 * pad)}px;height:${Math.round(r.height + 2 * pad)}px`;
    if (hole.getAttribute("style") !== st) hole.setAttribute("style", st);
    const cw = Math.min(360, vw - 24), ch = card.offsetHeight || 180;
    const below = r.bottom + pad + 12 + ch <= vh, above = r.top - pad - 12 - ch >= 0;
    const top = below ? r.bottom + pad + 12 : above ? r.top - pad - 12 - ch : vh - ch - 16;  // a big section: at the bottom, over it
    const left = clamp(r.left + r.width / 2 - cw / 2, 12, vw - cw - 12);
    const cs = `transform:translate(${Math.round(left)}px,${Math.round(top)}px);width:${Math.round(cw)}px`;
    if (card.getAttribute("style") !== cs) card.setAttribute("style", cs);
  }
  _tourEnd() {
    if (!this.$("tour") || this.$("tour").hidden) return;
    setHidden(this.$("tour"), true); cancelAnimationFrame(this._tourRaf); window.removeEventListener("keydown", this._tourKey);
    this._tourEl = null; this._tab("home", true);
    const news = this._tourNews; this._tourNews = null;
    if (news) this._newsSeen(news.map(n => n[0]));
    else Promise.resolve(this._hass.callWS({ type: "frontend/set_user_data", key: TOUR_KEY, value: true })).catch(() => {});
  }
  _newsSeen(ids) {
    this._newsIds = [...new Set([...(this._newsIds || []), ...ids])];
    return Promise.resolve(this._hass.callWS({ type: "frontend/set_user_data", key: NEWS_KEY, value: this._newsIds })).catch(() => {});
  }
  // the new things once, as a short tour: for a user who knew the page before (took the tour or saw "new in"); a new user
  // chooses the view instead (_firstView). Not in the demo, and never over a sheet
  async _newsFirst() {
    if ((this._config || {}).demo) return;
    const get = key => this._hass.callWS({ type: "frontend/get_user_data", key });
    let seen;
    try { const r = await get(NEWS_KEY); seen = r && Array.isArray(r.value) ? r.value : null; } catch (_) { return; }
    if (seen === null) {
      let known = false;
      try { const [a, b] = await Promise.all([get(TOUR_KEY), get(SEEN_KEY)]); known = !!((a && a.value) || (b && b.value)); } catch (_) { return; }
      if (!known) { if (!this.hasAttribute("kiosk")) this._firstView(); return; }
      seen = [];
    }
    this._newsIds = seen;
    const fresh = NEWS.filter(n => !seen.includes(n[0]) && this.t.news.items[n[0]] && (n[0] !== "dknav" || this._dkPhone()) && (!["unitsw", "cmpunits"].includes(n[0]) || this._several)
      && (n[0] !== "co2own" || !(this.num("CurrentCO2") > 0))  // only where the unit has no CO₂ sensor
      && (n[0] !== "linkq" || this.id("HeimnetzWiederholt"))  // only in the home network
      && (n[0] !== "resend" || this.id("AnfragenWiederholen"))
      && (n[0] !== "trip" || this.id("UrlaubGeplant"))
      && (n[0] !== "report" || this.id("Antwortzeit_path"))
      && (n[0] !== "fold" || !this.hasAttribute("desk")));  // the control desk has no cards to fold
    if (!fresh.length || !this._built || !this.$("sheet").hidden || !this.$("tour").hidden) return;
    this._tourStart(fresh);
  }
  // "New in version X": once per Home Assistant user after an update that brings something worth telling (not in the demo,
  // which is new anyway); remembered with the user's frontend data, like the page's layout
  async _whatsNew(force) {
    const v = String((this._config || {}).version || ""), minor = (v.match(/^(\d+\.\d+)/) || [])[1];
    if (!force && (this._config || {}).demo) { this._tourFirst(); return; }  // the demo: the tour once instead
    if (!minor || !WHATS_NEW.includes(minor)) return;
    if (!force) {
      try {
        const r = await this._hass.callWS({ type: "frontend/get_user_data", key: SEEN_KEY });
        if (r && r.value === minor) return;
      } catch (_) { return; }  // no user data: better not at all than every time
    }
    if (!this._built || !this.$("sheet").hidden) return;  // never over a sheet the user opened
    const N = this.t.nw, yearOk = this._yearData().n >= 7;
    const seen = () => Promise.resolve(this._hass.callWS({ type: "frontend/set_user_data", key: SEEN_KEY, value: minor })).catch(() => {});
    this._openSheet(`<h3>${fill(N.title, { v: minor })}</h3><p class="sub">${N.sub}</p>
      <ul class="nw-list">${N.items.map(([h, x]) => `<li><b>${esc(h)}</b><span>${esc(x)}</span></li>`).join("")}</ul>
      <div class="nw-acts">${yearOk ? `<button class="chip soft" id="nw-year">${N.year}</button>` : ""}<button class="chip soft" id="nw-tour">${this.t.tour.start}</button><button class="chip soft" id="nw-ok">${N.ok}</button>
      <a class="nw-link" href="https://github.com/Olf1337/ha-proxon-control/blob/main/CHANGELOG.md" target="_blank" rel="noopener">${N.notes}</a></div>`, null, () => {
      seen();
      this.$("nw-ok").addEventListener("click", () => this._closeSheet());
      this.$("nw-tour").addEventListener("click", () => { this._closeSheet(); setTimeout(() => this._tourStart(), 400); });
      const y = this.$("nw-year"); if (y) y.addEventListener("click", () => this._sheetYear(null));
    });
    return true;
  }
  // "2026", or "November 2026" for a month
  _yrPeriod(D) { return D.m === null ? String(D.y) : new Date(D.y, D.m, 15).toLocaleDateString(this._hass.language || undefined, { month: "long", year: "numeric" }); }
  _sheetYear(from, sel = null) {
    const Y = this.t.yr; this._yrSel = sel;
    this._openSheet(`<h3 id="yr-h"></h3><p class="sub num" id="yr-sub"></p><div class="yr-track" id="yr-track" tabindex="0"></div>
      <div class="yr-bar"><button class="yr-nav yr-pdf" id="yr-pdf" aria-label="${Y.pdf}" title="${Y.pdf}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/></svg></button><div class="yr-navs"><button class="yr-nav" id="yr-prev" aria-label="${Y.prev}">‹</button><div class="yr-dots" id="yr-dots"></div><button class="yr-nav" id="yr-next" aria-label="${Y.next}">›</button></div>
      <button class="yr-nav yr-save" id="yr-save" aria-label="${Y.save}" title="${Y.save}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4m0 0L8 8m4-4 4 4M5 13v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5"/></svg></button></div><p class="hint">${Y.hint}</p>`, from, () => {
      this._yrOpen = true; this._yrHtml = null;
      const track = this.$("yr-track");
      const go = d => { const s = track.children[clamp(this._yrIdx() + d, 0, track.children.length - 1)]; if (s) track.scrollTo({ left: s.offsetLeft - track.offsetLeft - (track.clientWidth - s.offsetWidth) / 2, behavior: reduceMotion.matches ? "auto" : "smooth" }); };
      this.$("yr-prev").addEventListener("click", () => go(-1)); this.$("yr-next").addEventListener("click", () => go(1));
      this.$("yr-dots").addEventListener("click", ev => { const b = ev.target.closest("button"); if (b) go(+b.dataset.i - this._yrIdx()); });
      track.addEventListener("keydown", ev => { if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") { ev.preventDefault(); go(ev.key === "ArrowLeft" ? -1 : 1); } });
      track.addEventListener("scroll", () => this._yrDots(), { passive: true });
      this.$("yr-save").addEventListener("click", () => this._yrSave());
      this.$("yr-pdf").addEventListener("click", () => this._yrPdf());
    }, () => { if (this.$("yr-track")) this._yrDraw(); else this._yrOpen = false; });
  }
  _yrIdx() {
    const track = this.$("yr-track"); if (!track || !track.children.length) return 0;
    const mid = track.scrollLeft + track.clientWidth / 2; let best = 0, dist = Infinity;
    [...track.children].forEach((s, i) => { const d = Math.abs(s.offsetLeft - track.offsetLeft + s.offsetWidth / 2 - mid); if (d < dist) { dist = d; best = i; } });
    return best;
  }
  _yrDots() {
    const box = this.$("yr-dots"); if (!box) return;
    const i = this._yrIdx(); box.querySelectorAll("button").forEach((b, j) => { if (b.getAttribute("aria-current") !== String(i === j)) setAttr(b, "aria-current", i === j); });
    setDisabled(this.$("yr-prev"), i === 0); setDisabled(this.$("yr-next"), i === box.children.length - 1);
  }
  _yrDraw() {
    const Y = this.t.yr, D = this._yearData(this._yrSel), track = this.$("yr-track"); if (!track) return;
    setText(this.$("yr-h"), fill(D.m !== null ? Y.mTitle : Y.title, { y: this._yrPeriod(D) }));
    setText(this.$("yr-sub"), D.m !== null ? fill(D.soFar ? Y.mSoFar : Y.mDays, { n: D.n, o: D.of }) : D.first ? fill(Y.since, { d: this._yrDay(D.first), n: D.n }) : "");
    const slides = D.n ? this._yrSlides(D) : [];
    const html = slides.map((svg, i) => `<figure class="yr-slide" aria-label="${esc(fill(Y.slide, { n: i + 1, m: slides.length }))}">${svg}</figure>`).join("");
    if (this._yrHtml === html) return;
    const keep = track.scrollLeft; this._yrHtml = html; track.innerHTML = html; track.scrollLeft = keep;
    const dots = slides.map((_, i) => `<button data-i="${i}" aria-label="${esc(fill(Y.slide, { n: i + 1, m: slides.length }))}"></button>`).join("");
    if (this.$("yr-dots").innerHTML !== dots) this.$("yr-dots").innerHTML = dots;
    this._yrDots();
  }
  // the card in the middle as a PNG (1080 × 1440): shared where the device can share files, else downloaded
  // all cards of the review as a PDF, a page per card (written here: JPEG pictures in a minimal PDF, no library)
  async _yrPdfBytes() {
    const track = this.$("yr-track"), svgs = track ? [...track.querySelectorAll("svg")] : []; if (!svgs.length) return null;
    const enc = new TextEncoder(), pics = [];
    for (const svg of svgs) {
      const img = new Image(); img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(new XMLSerializer().serializeToString(svg))}`;
      try { await img.decode(); } catch (_) { return null; }
      const c = document.createElement("canvas"); c.width = 1080; c.height = 1440; const g = c.getContext("2d");
      g.fillStyle = "#fff"; g.fillRect(0, 0, 1080, 1440); g.drawImage(img, 0, 0, 1080, 1440);  // JPEG has no transparency: white corners
      const b64 = c.toDataURL("image/jpeg", 0.9).split(",")[1], bin = atob(b64), bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      pics.push(bytes);
    }
    const D = this._yearData(this._yrSel), title = fill(D.m !== null ? this.t.yr.mTitle : this.t.yr.title, { y: this._yrPeriod(D) });
    const parts = [], offs = [], W = 540, H = 720; let len = 0;
    const put = x => { const b = typeof x === "string" ? enc.encode(x) : x; parts.push(b); len += b.length; };
    const obj = (n, body) => { offs[n] = len; put(`${n} 0 obj\n`); body(); put("\nendobj\n"); };
    const n = pics.length, kids = pics.map((_, i) => `${4 + i * 3} 0 R`).join(" ");
    // PDF strings: only ASCII here (umlauts as octal escapes of Latin-1), brackets and backslashes escaped
    const pdfStr = v => String(v).replace(/[\\()]/g, m => `\\${m}`).replace(/[^\x20-\x7e]/g, ch => { const c = ch.charCodeAt(0); return c < 256 ? `\\${c.toString(8).padStart(3, "0")}` : "?"; });
    put("%PDF-1.4\n%\xe2\xe3\xcf\xd3\n");
    obj(1, () => put("<< /Type /Catalog /Pages 2 0 R >>"));
    obj(2, () => put(`<< /Type /Pages /Kids [${kids}] /Count ${n} >>`));
    obj(3, () => put(`<< /Title (${pdfStr(title)}) /Producer (Proxon Control) >>`));
    pics.forEach((pic, i) => {
      const p = 4 + i * 3, content = `q ${W} 0 0 ${H} 0 0 cm /Im0 Do Q`;
      obj(p, () => put(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /XObject << /Im0 ${p + 2} 0 R >> >> /Contents ${p + 1} 0 R >>`));
      obj(p + 1, () => { put(`<< /Length ${content.length} >>\nstream\n${content}\nendstream`); });
      obj(p + 2, () => { put(`<< /Type /XObject /Subtype /Image /Width 1080 /Height 1440 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${pic.length} >>\nstream\n`); put(pic); put("\nendstream"); });
    });
    const xref = len, count = 4 + n * 3;
    put(`xref\n0 ${count}\n0000000000 65535 f \n${Array.from({ length: count - 1 }, (_, i) => `${String(offs[i + 1]).padStart(10, "0")} 00000 n \n`).join("")}`);
    put(`trailer\n<< /Size ${count} /Root 1 0 R /Info 3 0 R >>\nstartxref\n${xref}\n%%EOF\n`);
    const out = new Uint8Array(len); let at = 0; parts.forEach(b => { out.set(b, at); at += b.length; });
    return out;
  }
  // a file to the share sheet (phones, the companion app), else as a download
  async _shareOrSave(blob, name) {
    const file = new File([blob], name, { type: blob.type });
    if (navigator.canShare && navigator.canShare({ files: [file] })) { try { await navigator.share({ files: [file] }); return; } catch (err) { if (err && err.name === "AbortError") return; } }
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  // backing up the days (action export_data) and playing a backup back (import_data); admins only
  async _dataExport() {
    let res;
    try { res = await this._hass.callService("proxon_control", "export_data", this._own(), undefined, false, true); } catch (err) { this._toast(await this._errorText(err, "proxon_control", "export_data"), null); return; }
    const data = res && res.response; if (!data) return;
    await this._shareOrSave(new Blob([JSON.stringify(data)], { type: "application/json" }), `proxon-daten-${new Date().toISOString().slice(0, 10)}.json`);
  }
  async _dataImport(file) {
    const D = this.t.data; let data;
    try { data = JSON.parse(await file.text()); } catch (_) { this._toast(D.bad, null); return; }
    let res;
    try { res = await this._hass.callService("proxon_control", "import_data", this._own({ data }), undefined, false, true); } catch (err) { this._toast(await this._errorText(err, "proxon_control", "import_data"), null); return; }
    const r = (res && res.response) || {};
    this._toast(fill(D.done, { n: r.heat_days ?? 0, c: r.comfort_days ?? 0 }), null);
  }
  async _yrPdf() {
    const bytes = await this._yrPdfBytes(); if (!bytes) return;
    const D = this._yearData(this._yrSel), name = `proxon-${D.y}${D.m === null ? "" : `-${String(D.m + 1).padStart(2, "0")}`}.pdf`;
    await this._shareOrSave(new Blob([bytes], { type: "application/pdf" }), name);
  }
  async _yrSave() {
    const track = this.$("yr-track"), i = this._yrIdx(), svg = track && track.children[i] && track.children[i].querySelector("svg"); if (!svg) return;
    const src = new XMLSerializer().serializeToString(svg), img = new Image();
    img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(src)}`;
    try { await img.decode(); } catch (_) { return; }
    const c = document.createElement("canvas"); c.width = 1080; c.height = 1440; c.getContext("2d").drawImage(img, 0, 0, 1080, 1440);
    const blob = await new Promise(r => c.toBlob(r, "image/png")); if (!blob) return;
    const D = this._yearData(this._yrSel), name = `proxon-${D.y}${D.m === null ? "" : `-${String(D.m + 1).padStart(2, "0")}`}-${i + 1}.png`;
    await this._shareOrSave(blob, name);
  }
  _updateRecovery(P) {
    const card = this.$("e-rec-card"), id = this.id("Waermerueckgewinnung"), e = this.t.e;
    setHidden(card, !id); if (!id) return;
    const tag = `${P.per}${P.start.getTime()}${P.current ? `@${Math.floor(Date.now() / 3600000)}` : ""}`;
    let entry = this._eRec[tag];
    if (!entry || (entry.failed && Date.now() > entry.retryAt)) {
      entry = this._eRec[tag] = { done: false, failed: false, rows: [] };
      const finish = (res, failed) => {
        entry.rows = ((res || {})[id] || []).filter(r => Number.isFinite(r.mean)).map(r => ({ day: this._civil(new Date(r.start)).day, mean: r.mean }));
        entry.done = true; entry.failed = !!failed; entry.retryAt = Date.now() + 30000;
        if (this._eTab()) this._updateRecovery(this._ePeriod());
      };
      if (!this._hass.callWS) finish({});
      else this._hass.callWS({ type: "recorder/statistics_during_period", start_time: P.start.toISOString(), end_time: P.end.toISOString(),
        statistic_ids: [id], period: P.gran, types: ["mean"] }).then(r => finish(r), () => finish({}, true));
    }
    const same = (a, b) => a.getUTCFullYear() === b.getUTCFullYear() && a.getUTCMonth() === b.getUTCMonth() && (P.gran === "month" || a.getUTCDate() === b.getUTCDate());
    const vals = P.cols.map(d => { const r = entry.rows.find(x => same(x.day, d)); return r ? r.mean : null; });
    const got = vals.filter(v => v !== null);
    setHidden(this.$("e-rec-none"), !entry.done || got.length > 0);
    if (!got.length) { setText(this.$("e-rec-avg"), "–"); setText(this.$("e-rec-sub"), ""); this.$("e-rec").pxHtml = ""; return; }
    const avg = got.reduce((a, b) => a + b, 0) / got.length, lo = Math.min(...got), hi = Math.max(...got);
    setText(this.$("e-rec-avg"), `Ø ${this.fmt(avg, 0)} %`);
    setText(this.$("e-rec-sub"), fill(e.recSpan, { a: this.fmt(lo, 0), b: this.fmt(hi, 0) }));
    // the line: one point per day (month), gaps where there is no value
    const n = vals.length, x = i => (n <= 1 ? 300 : 10 + i * 580 / (n - 1)), y = v => 112 - clamp(v, 0, 100) * 1.04;
    let path = "", pen = false;
    vals.forEach((v, i) => { if (v === null) { pen = false; return; } path += `${pen ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)} `; pen = true; });
    const dots = vals.map((v, i) => (v === null ? "" : `<circle cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="3"/>`)).join("");
    const svg = `<line class="e-rec-avg" x1="0" x2="600" y1="${y(avg).toFixed(1)}" y2="${y(avg).toFixed(1)}"/><path class="e-rec-line" d="${path}"/><g class="e-rec-dot">${dots}</g>`;
    if (this._recSvg !== svg) { this._recSvg = svg; this.$("e-rec").pxHtml = svg; }
  }
  // costs: what today, this week, month and year cost so far, and what the month and the year will probably cost
  // no price: the card goes and one line with a link to the options takes its place (not while the user hid the costs;
  // while editing the card stays, with its eye)
  _costVis() {
    const card = this.$("e-cost"), line = this.$("e-cost-line"); if (!card || this._costHas === undefined) return;
    const has = this._costHas, ed = this.hasAttribute("editing"), hidden = (this._layout || { energy: [] }).energy.includes("cost");
    if (card.hidden !== (!has && !ed)) setHidden(card, !has && !ed);
    if (line.hidden !== (has || hidden || ed)) setHidden(line, has || hidden || ed);
  }
  _updateCosts(parts) {
    const e = this.t.e, lang = this._hass.language || undefined, today = this._civil(new Date()).day, has = !!this.id("Stromkosten") || this._ePrice() !== null;
    setHidden(this.$("e-cost-none"), has);
    setHidden(this.$("v-energy").querySelector(".e-cost-grid"), !has);
    this._costHas = has; this._costVis();
    if (!has) return;
    const waterKeys = ["EnergieWarmwasserWP", "EnergieHeizstab"].filter(k => this.id(k)), all = parts.flatMap(p => p.keys);
    const row = (label, cost, kwh) => `<div class="e-run"><span>${label}${kwh === null ? "" : `<small class="num">${this._kwh(kwh)} kWh</small>`}</span><b class="num">${this._money(cost) || "–"}</b></div>`;
    const month = today.toLocaleDateString(lang, { month: "long", timeZone: "UTC" }), year = String(today.getUTCFullYear());
    this.$("e-cost-run").pxHtml = [["Heute", e.today], ["Woche", e.week], ["Monat", month], ["Jahr", year]].map(([sfx, label]) =>
      row(label, this._eCost(sfx, this._eSum(waterKeys, sfx) || 0), this._eSum(all, sfx))).join("");
    const fm = this._eForecast("Monat"), fy = this._eForecast("Jahr");
    setHidden(this.$("e-cost-fc-wrap"), !fm && !fy);
    this.$("e-cost-fc").pxHtml = [
      fm ? row(fill(e.fc, { p: month }), fm.cost, fm.kwh) : "",
      fy ? row(fill(e.fc, { p: year }), fy.cost, fy.kwh) : "",
      fy && fy.cost !== null ? row(e.avgMonth, fy.cost / 12, null) : "",
      fy && fy.waterCost ? `<p class="hint">${fill(e.ofWater, { v: this._money(fy.waterCost) })}</p>` : "",
    ].join("");
  }
  _updateEnergy() {
    if (!this._energyBuilt) return;
    const t = this.t, e = t.e, parts = this._eParts(), P = this._ePeriod();
    this.$("v-energy").querySelectorAll("#e-per button").forEach(b => setAttr(b, "aria-pressed", b.dataset.p === P.per));
    setDisabled(this.$("e-next"), P.current);
    const stats = this._eFetch(`${P.per}${P.start.getTime()}${P.current ? `@${Math.floor(Date.now() / 3600000)}` : ""}`, P.start, P.end, P.gran);
    // a row belongs to the column of its day / month in Home Assistant's time zone
    const sameBucket = (a, b) => a.getUTCFullYear() === b.getUTCFullYear() && a.getUTCMonth() === b.getUTCMonth() && (P.gran === "month" || a.getUTCDate() === b.getUTCDate());
    const dayOf = r => r.day || (r.day = this._civil(r.start).day);
    const liveSuffix = P.gran === "month" ? "Monat" : "Heute";
    // the columns: each part's rise per day / month; the running day / month comes live from the sensors
    const inCol = (k, d) => (stats ? (stats.rows[k] || []).filter(r => sameBucket(dayOf(r), d)) : []);
    const cols = P.cols.map(d => {
      const live = P.current && sameBucket(d, P.today), future = d > P.today && !live;
      const values = parts.map(p => (future ? 0 : live ? this._eSum(p.keys, liveSuffix) || 0 : p.keys.reduce((a, k) => a + inCol(k, d).reduce((x, r) => x + r.change, 0), 0)));
      return { d, values, total: values.reduce((a, b) => a + b, 0), future, live };
    });
    const hasRows = !!stats && parts.some(p => p.keys.some(k => (stats.rows[k] || []).length));
    const failed = !!stats && stats.failed, empty = !!stats && !failed && !P.current && !hasRows;
    setDisabled(this.$("e-prev"), empty || this._eOff <= -60);
    setHidden(this.$("e-empty"), !empty); setHidden(this.$("e-failed"), !failed);
    // the period's totals: live sensors for the running period, the statistics for earlier ones
    const suffix = { week: "Woche", month: "Monat", year: "Jahr" }[P.per];
    const totals = P.current ? parts.map(p => this._eSum(p.keys, suffix) || 0) : parts.map((p, i) => cols.reduce((a, c) => a + c.values[i], 0));
    const sum = totals.reduce((a, b) => a + b, 0), wi = parts.findIndex(p => p.k === "water"), water = wi >= 0 ? totals[wi] : 0;
    // an earlier period's cost, column by column: what the cost sensor counted then (at the price of its time, the hot water at
    // the same average price), else - before there was a cost sensor - the consumption at the fixed price
    let cost = null;
    if (P.current) cost = this._eCost(suffix, water);
    else if (hasRows) {
      const fixed = this._ePrice();
      cost = cols.reduce((a, c) => {
        const cr = inCol("Stromkosten", c.d), w = wi >= 0 ? c.values[wi] : 0;
        if (cr.length) {
          const cc = cr.reduce((x, r) => x + r.change, 0), u = inCol("EnergieGesamt", c.d).reduce((x, r) => x + r.change, 0);
          return (a ?? 0) + cc + (w && u > 0.01 ? w * cc / u : 0);
        }
        return fixed !== null ? (a ?? 0) + c.total * fixed : a;
      }, null);
    }
    setText(this.$("e-title"), P.title);
    this.$("e-total").pxHtml = empty || failed ? "" : `${this._kwh(sum)}<small>kWh</small>`;
    let fcText = "";
    if (P.current && P.per !== "week") {
      const f = this._eForecast(P.per === "month" ? "Monat" : "Jahr");
      if (f) fcText = fill(e.forecast, { v: `${this._kwh(f.kwh)} kWh` }) + (f.cost !== null ? ` (${this._money(f.cost)})` : "");
    }
    // the period before, column by column (same weekday / day of the month / month), to compare with: only finished
    // columns count for the difference, so a day that has only begun doesn't make this period look cheaper
    setAttr(this.$("e-cmp"), "aria-pressed", this._eCmp);
    let prev = null, vs = "";
    if (this._eCmp && !empty && !failed) {
      const Q = this._ePeriod(this._eOff - 1), ps = this._eFetch(`${Q.per}${Q.start.getTime()}`, Q.start, Q.end, Q.gran);
      if (ps && !ps.failed && parts.some(p => p.keys.some(k => (ps.rows[k] || []).length))) {
        const sumOf = (st, k, d) => (st.rows[k] || []).filter(r => sameBucket(dayOf(r), d)).reduce((y, r) => y + r.change, 0);
        const partOf = (st, p, d) => p.keys.reduce((x, k) => x + sumOf(st, k, d), 0);
        prev = Q.cols.map(d => parts.reduce((a, p) => a + partOf(ps, p, d), 0));
        // what a column cost: the cost sensor's rise (the estimated hot water at its average price), else the fixed price
        const fixed = this._ePrice(), costOf = (st, d, total, w) => {
          if ((st.rows.Stromkosten || []).some(r => sameBucket(dayOf(r), d))) {
            const cc = sumOf(st, "Stromkosten", d), u = sumOf(st, "EnergieGesamt", d);
            return cc + (w && u > 0.01 ? w * cc / u : 0);
          }
          return fixed !== null ? total * fixed : null;
        };
        const done = cols.map((c, i) => (!c.future && !c.live && i < prev.length ? i : -1)).filter(i => i >= 0);
        const a = done.reduce((x, i) => x + cols[i].total, 0), b = done.reduce((x, i) => x + prev[i], 0);
        if (done.length && b > 0.05) {
          const pct = Math.round((a - b) / b * 100), sign = v => (v > 0 ? "+" : v < 0 ? "−" : "±");
          const water = parts.find(p => p.k === "water"), wi = parts.indexOf(water);
          const ca = stats ? done.map(i => costOf(stats, cols[i].d, cols[i].total, wi >= 0 ? cols[i].values[wi] : 0)) : [null];
          const cb = done.map(i => costOf(ps, Q.cols[i], prev[i], water ? partOf(ps, water, Q.cols[i]) : 0));
          const money = [...ca, ...cb].every(v => v !== null) ? ca.reduce((x, v) => x + v, 0) - cb.reduce((x, v) => x + v, 0) : null;
          const m = money !== null && Math.abs(money) >= 0.005 ? ` (${sign(money)}${this._money(Math.abs(money))})` : "";
          vs = fill(e.vs, { v: `${sign(pct)}${this.fmt(Math.abs(pct), 0)} %${m}`, p: e.prevName[P.per] });
        }
      }
    }
    setText(this.$("e-sub"), empty ? "" : [this._money(cost), fcText, vs].filter(Boolean).join(", "));
    // the chart: a scale that ends on a round number, three lines
    const top = Math.max(...cols.map(c => c.total), ...(prev || []), 0);
    const step = top > 0 ? (() => { const raw = top / 2, mag = 10 ** Math.floor(Math.log10(raw)); return [1, 2, 2.5, 5, 10].map(m => m * mag).find(v => v >= raw); })() : 1;
    const max = step * 2;
    this.$("e-gridl").pxHtml = empty ? "" : [0, 1, 2].map(i => `<div class="e-grid-l" style="bottom:${(i / 2 * 100).toFixed(1)}%"><span>${this.fmt(step * i, Number.isInteger(step) ? 0 : 1)}</span></div>`).join("");
    const sel = this._eSel ?? cols.findIndex(c => c.live);
    setVar(this.$("e-chart"), "--gap", cols.length > 12 ? "2px" : "6px");
    setVar(this.$("e-xl"), "--gap", cols.length > 12 ? "2px" : "6px");
    const pv = i => (prev && i < prev.length && prev[i] > 0 ? prev[i] : null);
    this.$("e-cols").pxHtml = empty ? "" : cols.map((c, i) => `<button class="e-col${i === sel ? " sel" : ""}${c.future ? " future" : ""}" data-i="${i}" aria-label="${P.name(c.d, P.gran === "month" ? { month: "long", year: "numeric" } : { day: "numeric", month: "numeric", year: "numeric" })}: ${this._kwh(c.total)} kWh${
      pv(i) !== null ? ` (${e.prevName[P.per]} ${this._kwh(pv(i))} kWh)` : ""}">${pv(i) !== null ? `<i class="e-pm" style="bottom:${(pv(i) / max * 100).toFixed(2)}%"></i>` : ""}${
      parts.map((p, j) => (c.values[j] > 0 ? `<span style="height:${(c.values[j] / max * 100).toFixed(2)}%;background:var(${p.color})"></span>` : "")).join("")}</button>`).join("");
    this.$("e-xl").pxHtml = empty ? "" : cols.map(c => `<span>${P.label(c.d)}</span>`).join("");
    setAttr(this.$("e-chart"), "aria-label", `${P.title}: ${this._kwh(sum)} kWh`);
    const s = cols[sel];
    this.$("e-detail").pxHtml = !empty && s ? `${s.live ? (P.gran === "month" ? P.name(s.d, { month: "long" }) : e.today)
      : P.name(s.d, P.gran === "month" ? { month: "long" } : { weekday: "short", day: "numeric", month: "numeric" })}: <b>${this._kwh(s.total)} kWh</b>${
      s.total > 0 ? GAP + parts.map((p, j) => `${e[p.k].replace(/ \(.*\)$/, "")} ${this._kwh(s.values[j])}`).join(GAP) : ""}${
      pv(sel) !== null ? `${GAP}${e.prevName[P.per]} ${this._kwh(pv(sel))}` : ""}` : "";
    this.$("e-key").pxHtml = empty ? "" : this._eKey(parts, totals);
    this._eTable(P, parts, cols, totals, empty || failed);
    this._eLast = { P, parts, cols, empty, prev }; setDisabled(this.$("e-csv"), empty || failed);
    this._updateCosts(parts);
    this._updateRecovery(P);
    this._updateMonths();
    this._updateFlow(); this._updateUnits(); this._updateYear(); this._updateOutlook(); this._updateSavings(); this._updateMilestones(); this._updateFaults(); this._updateChanges(); this._updateTrial(); this._updateCharges(); this._updateFilters(); this._updateRod(); this._updateHouse(); this._checkEnergyDash();
    // now
    const power = parts.map(p => this._eSum(p.power));
    this.$("e-now").pxHtml = `${this.fmt(power.reduce((a, b) => a + (b || 0), 0), 0)}<small>W</small>`;
    this.$("e-now-key").pxHtml = this._eKey(parts, power, "W", v => (v === null ? "–" : this.fmt(v, 0)));
    // running time today
    const rows = RUNTIMES.filter(([, h]) => this.st(h));
    setHidden(this.$("e-run-card"), !rows.length);
    this.$("e-run").pxHtml = rows.map(([k, h, n]) => {
      const starts = this.num(n);
      return `<div class="e-run"><span>${e[k]}</span><b class="num">${this.fmt(this.num(h) || 0, 1)} h${starts === null ? "" : `${GAP}${starts === 1 ? e.start : fill(e.starts, { n: this.fmt(starts, 0) })}`}</b></div>`;
    }).join("");
  }

  // ---------- settings: grouped like iOS settings, every row an entity of this unit ----------
  _label(key) { const s = this.st(key); return esc(this.t.s[key] || (s ? this._short(s.attributes.friendly_name || key) : key)); }
  _buildSettings() {
    this._settingsBuilt = true; this._settingCtl = [];
    const t = this.t, has = k => !!this.id(k);
    const body = rows => rows.map(([kind, key, arg]) => {
      const hint = (t.hint || {})[key] && fill(t.hint[key], this._shower());
      if (kind === "switch") return this._sw(`set-${key}`, this._label(key), key === "UrlaubGeplant" ? `<span id="hol-plan">${hint}</span>` : hint);
      if (kind === "select") {
        const st = this.st(key), opts = st ? st.attributes.options || [] : [];
        const label = (o, i) => key === "LegionellenTag" ? t.daysShort[i] : (this._hass.formatEntityState ? this._hass.formatEntityState(st, o) : o);
        return `<div class="row"><span class="row-label">${this._label(key)}</span><div class="seg" id="sel-${key}">${opts.map((o, i) => `<button data-o="${esc(o)}">${esc(label(o, i))}</button>`).join("")}</div></div>`;
      }
      if (kind === "num") return `<div class="row stepped"><span class="row-label">${this._label(key)}${NOW_OF[key] ? `<small class="now-val num" id="nowv-${key}" hidden></small>` : ""}</span>
        <div class="stepper"><button id="dn-${key}" aria-label="−">−</button><output class="num" id="out-${key}"></output><button id="up-${key}" aria-label="+">+</button></div><small class="row-sub">${hint ? `<span id="hint-${key}">${hint}</span><br>` : ""}<span class="num" id="rng-${key}"></span></small></div>`;
      if (kind === "time") return `<div class="row"><span class="row-label">${this._label(key)}</span><input class="tin num" type="time" step="60" id="time-${key}" aria-label="${this._label(key)}"></div>`;
      if (kind === "datetime") return `<div class="row"><span class="row-label">${this._label(key)}</span><input class="tin num" type="datetime-local" id="dt-${key}" aria-label="${this._label(key)}"></div>`;
      if (kind === "button") return `<button class="textbtn warn" id="btn-${key}">${this._label(key)}</button>`;
      if (kind === "val") return `<button class="row val-row" data-k="${key}"><span class="row-label">${this._label(key)}</span><span class="num row-val" id="val-${key}"></span></button>`;
      if (kind === "link") return `<button class="row val-row" id="link-row" data-link data-k="${key}"><span class="row-label">${t.link.label}<small>${t.link.day}</small></span><span class="num row-val" id="link-val"></span></button><div id="link-more" hidden></div>`;
      if (kind === "report") return `<button class="textbtn" id="report-copy">${t.report.go}</button><p class="hint">${t.report.hint}</p><pre class="report" id="report-text" tabindex="0" aria-label="${t.report.label}" hidden></pre>`;
      if (kind === "rplan") return `<div class="rp" id="rplan"></div><p class="hint">${t.rp.hint}</p>`;
      if (kind === "jump") return `<button class="day jump" data-open="${arg}"><span>${t.s[arg]}</span><span class="num" id="jump-${arg}"></span></button>`;
      return t.days.map((name, d) => `<button class="day sched" id="day-${d}"><span>${name}</span><span class="num" id="day-sum-${d}"></span></button>`).join("");
    }).join("");
    // the pages: one per section, the automatic functions together on one
    const pages = [], autos = [];
    this._autoSecs = [];
    for (const sec of SETTINGS) {
      const rows = sec.rows.filter(r => r[0] === "days" ? has("Zeitprogramm0") : has(r[1]));
      if (!rows.length) continue;
      if (!sec.auto) {
        const status = sec.status && has(sec.status) ? `<p class="foot" id="foot-${sec.id}"></p>` : "";
        pages.push({ id: sec.id, color: sec.color, html: `<div class="card">${body(rows)}</div>${status}` });
        continue;
      }
      if (!autos.length) pages.push({ id: "auto", color: AUTO_COLOR });
      const main = sec.main && has(sec.main) ? sec.main : null;
      this._autoSecs.push({ sec, main, rows });
      if (sec.group && sec.group !== (this._autoSecs[this._autoSecs.length - 2] || {}).sec?.group) autos.push(`<h3 class="auto-group">${t.autoGroup[sec.group]}</h3>`);
      autos.push(`<div class="auto"><div class="auto-head" role="button" tabindex="0" aria-expanded="false" id="ah-${sec.id}">${icon(sec.id, sec.color)}
          <span class="auto-l">${t.s[sec.id]}<small id="foot-${sec.id}"></small></span>
          ${main ? `<button class="switch" role="switch" id="set-${main}" aria-label="${this._label(main)}" aria-checked="false"></button>` : `<span class="tag" id="tag-${sec.id}"></span>`}
          <span class="disc" aria-hidden="true">›</span></div>
        <div class="auto-more" id="am-${sec.id}" inert><div>${rows.some(r => r[0] === "rplan" || r[1] !== main) ? body(rows.filter(r => r[0] === "rplan" || r[1] !== main))
          : (t.hint || {})[main] ? `<p class="hint">${fill(t.hint[main], this._shower())}</p>` : ""}</div></div></div>`);
    }
    const auto = pages.find(p => p.id === "auto");
    if (auto) auto.html = `${has("AutomatikPause") ? `<div class="card" id="ps-card"><h3 class="auto-group">${t.ps.title}</h3><p class="hint">${t.ps.text}</p>
      <div class="data-acts" id="ps-acts">${["h2", "tomorrow", "open"].map(k => `<button class="chip soft" data-ps="${k}">${t.ps[k]}</button>`).join("")}<button class="chip soft" data-ps="end" id="ps-end">${t.ps.go}</button></div><p class="hint" id="ps-leg" hidden>${t.ps.leg}</p></div>` : ""}<div class="card">${autos.join("")}</div>`;
    const simple = `<div class="card">${this._sw("simple-go", t.simple.on, t.simple.text)}</div>`;
    // the page's look (it applies to everyone, so admins choose it - like the integration's options before)
    if (this._hass.user && this._hass.user.is_admin) {
      const seg = (key, opts) => `<div class="row"><span class="row-label">${t.lookL[key]}</span><div class="seg" id="look-${key}">${opts.map(o =>
        `<button data-o="${o}" aria-pressed="false">${(key === "relief_accent" && t.reliefO[o]) || t.lookO[o]}</button>`).join("")}</div></div>`;
      pages.push({ id: "look", color: "#8a6fd1", html: `${simple}<div class="card">${seg("look", LOOKS)}${seg("relief_accent", ["green", "blue", "amber", "rose"])}${seg("rooms_size", ["normal", "compact"])}</div>
        <div class="card" id="look-tiles"><h3 class="auto-group">${t.lookTiles}</h3>${seg("tiles_layout", ["row", "grid"])}${seg("tiles_size", ["small", "medium", "large"])}${seg("tiles_accent", ["amber", "blue", "green", "rose"])}</div>
        <div class="card"><div class="row"><span class="row-label">${t.kiosk.link}<small class="k-link-sub">${t.kiosk.linkSub}</small></span>
          <a class="chip soft k-open" id="k-open" href="${location.pathname}?kiosk" target="_blank" rel="noopener">${t.kiosk.open} ↗</a></div></div>
        <p class="foot">${t.lookHint}</p>` });
      pages.push({ id: "quick", color: "#d9822b", html: `<div class="card"><p class="hint">${t.qa.text}</p><div id="qa-edit"></div><p class="hint" id="qa-tell"></p>
        <div class="data-acts"><button class="chip soft" id="qa-add">${t.qa.add}</button><button class="chip soft qa-save" id="qa-save" disabled>${t.qa.save}</button></div></div>` });
      pages.push({ id: "data", color: "#4f7fa8", html: `<div class="card"><h3 class="auto-group">${t.snap.title}</h3><p class="hint">${t.snap.text}</p>
        <div class="data-acts"><button class="chip soft" id="snap-save">${t.snap.save}</button></div><p class="hint" id="snap-none" hidden>${t.snap.none}</p><ol class="snap-list" id="snap-list"></ol></div>
        <div class="card"><h3 class="auto-group">${t.snap.dataTitle}</h3><p class="hint">${t.data.text}</p><div class="data-acts">
        <button class="chip soft" id="data-save">${t.data.save}</button><button class="chip soft" id="data-load">${t.data.load}</button>
        <input type="file" id="data-file" accept="application/json,.json" hidden></div></div><p class="foot">${t.data.auto}</p>` });
    } else pages.push({ id: "look", color: "#8a6fd1", html: simple });  // the simple view is each user's own
    const ver = (this._config || {}).version;
    this.$("v-settings").innerHTML = `<div class="sa" id="sa">
        <nav class="card sa-list" id="sa-list" aria-label="${t.sections}"><input class="sa-q" id="sa-q" type="search" placeholder="${t.find.ph}" aria-label="${t.find.ph}" autocomplete="off" spellcheck="false" enterkeyhint="search">
          <span class="sr" id="sa-n" role="status"></span><div class="sa-hits" id="sa-hits" hidden></div>${pages.map(p => `<button class="sa-item" data-p="${p.id}" aria-current="false">${icon(p.id, p.color)}
          <span class="sa-t"><b>${t.s[p.id]}</b><small id="navsum-${p.id}"></small></span></button>`).join("")}</nav>
        <div class="sa-detail"><button class="sa-back" id="sa-back">‹ ${t.settings}</button>
          ${pages.map(p => `<section class="group sa-page" id="page-${p.id}" hidden><h2 class="sa-h">${icon(p.id, p.color)}${t.s[p.id]}</h2>${p.html}</section>`).join("")}</div>
      </div><p class="version num">${ver ? `Proxon Control ${ver}${GAP}` : ""}<button class="link" id="tour-start">${t.tour.start}</button></p>`;
    this.$("tour-start").addEventListener("click", () => this._tourStart());
    if (this.$("ps-acts")) this.$("ps-acts").addEventListener("click", ev => { const b = ev.target.closest("button"); if (b) b.dataset.ps === "end" ? this._pauseEnd() : this._pauseStart(b.dataset.ps); });
    if (this.$("qa-edit")) {
      const box = this.$("qa-edit"), Q = this.t.qa;
      const model = () => this._qaEdit || (this._qaEdit = JSON.parse(JSON.stringify(((this.st("Schnellaktion") || {}).attributes || {}).actions || [])));
      const dirty = () => { this._qaDirty = true; setDisabled(this.$("qa-save"), false); };
      box.addEventListener("input", ev => {
        const el = ev.target, a = model()[+el.dataset.a]; if (!a) return;
        if (el.dataset.f === "name") a.name = el.value;
        else if (el.dataset.f === "minutes") { a.minutes = clamp(Math.round(+el.value || 0), 0, 1440); setDisabled(box.querySelector(`[data-a="${el.dataset.a}"][data-f="notify"]`), !a.minutes); }
        else if (el.dataset.f === "notify") { if (el.value) a.notify = el.value; else delete a.notify; }
        else if (el.dataset.f === "value") a.steps[+el.dataset.s].value = +el.value;
        dirty();
      });
      box.addEventListener("change", ev => {
        const el = ev.target, a = model()[+el.dataset.a]; if (!a || el.dataset.f !== "item") return;
        const st = a.steps[+el.dataset.s]; st.item = el.value; st.value = this._qaDefault(el.value); dirty(); this._drawQuickEdit();
      });
      box.addEventListener("click", ev => {
        const b = ev.target.closest("button"); if (!b) return; const m = model(), a = m[+b.dataset.a];
        if (b.dataset.do === "step" && a && a.steps.length < 6) a.steps.push({ item: "Luefterstufe", value: 4 });
        else if (b.dataset.do === "unstep" && a && a.steps.length > 1) a.steps.splice(+b.dataset.s, 1);
        else if (b.dataset.do === "drop" && a) m.splice(+b.dataset.a, 1);
        else return;
        dirty(); this._drawQuickEdit();
      });
      this.$("qa-add").addEventListener("click", () => { const m = model(); if (m.length >= 8) return; m.push({ name: Q.newName, minutes: 30, steps: [{ item: "Luefterstufe", value: 4 }] }); dirty(); this._drawQuickEdit(); });
      this.$("qa-save").addEventListener("click", () => this.call("proxon_control", "set_quick_actions", { actions: model() })
        .then(() => { this._qaDirty = false; this._qaEdit = null; setDisabled(this.$("qa-save"), true); this._toast(Q.saved, null); }, () => {}));
    }
    if (this.$("snap-save")) {
      this.$("snap-save").addEventListener("click", () => this.call("proxon_control", "save_settings", {}).then(() => this._toast(this.t.snap.saved, null), () => {}));
      this.$("snap-list").addEventListener("click", ev => {
        const L = this._snapList || [], row = ev.target.closest(".snap-row"), back = ev.target.closest("[data-back]"), go = ev.target.closest("[data-go]");
        if (row) { const t0 = (L[+row.dataset.i] || {}).time; this._snapOpen = this._snapOpen === t0 ? null : t0; this._snapSure = null; }
        else if (back) this._snapSure = (L[+back.dataset.back] || {}).time;
        else if (ev.target.closest("[data-no]")) this._snapSure = null;
        else if (ev.target.closest("[data-keep]")) { this._snapOpen = null;
          this.call("proxon_control", "keep_settings", {}).then(() => this._toast(this.t.snap.kept, null), () => {}); }
        else if (go) { const t0 = (L[+go.dataset.go] || {}).time; this._snapSure = null;
          this.call("proxon_control", "restore_settings", { time: t0 }).then(() => this._toast(this.t.snap.done, null), () => {}); }
        this._updateSnapshots();
      });
    }
    if (this.$("data-save")) {
      this.$("data-save").addEventListener("click", () => this._dataExport());
      this.$("data-load").addEventListener("click", () => this.$("data-file").click());
      this.$("data-file").addEventListener("change", ev => { const f = ev.target.files && ev.target.files[0]; ev.target.value = ""; if (f) this._dataImport(f); });
    }
    const v = this.$("v-settings");
    for (const sec of SETTINGS) for (const [kind, key] of sec.rows) {
      if (kind === "switch" && v.querySelector(`#set-${CSS.escape(key)}`)) v.querySelector(`#set-${CSS.escape(key)}`).addEventListener("click", () => this._toggle(key));
      if (kind === "num" && v.querySelector(`#out-${CSS.escape(key)}`)) {
        const q = id => v.querySelector(`#${id}-${CSS.escape(key)}`), a = this.st(key).attributes, fmt = this._unit(key, Number(a.step) < 1 ? 1 : 0);
        q("rng").textContent = fill(t.span, { a: fmt(Number(a.min)), b: fmt(Number(a.max)) });
        this._settingCtl.push(this._stepper(q("dn"), q("up"), q("out"), key, { factor: this._isLong(key) ? 5 : 1, fmt }));
      }
      const time = v.querySelector(`#time-${CSS.escape(key)}`);
      if (kind === "time" && time) time.addEventListener("change", () => { if (time.value) this.call("time", "set_value", { entity_id: this.id(key), time: `${time.value}:00` }).catch(() => this._updateSettings()); });
      const dt = v.querySelector(`#dt-${CSS.escape(key)}`);
      if (kind === "datetime" && dt) dt.addEventListener("change", () => { if (dt.value) this.call("datetime", "set_value", { entity_id: this.id(key), datetime: new Date(dt.value).toISOString() }).catch(() => this._updateSettings()); });
      if (kind === "select") v.querySelectorAll(`#sel-${CSS.escape(key)} button`).forEach(b => b.addEventListener("click", () =>
        this.call("select", "select_option", { entity_id: this.id(key), option: b.dataset.o }).catch(() => {})));
      const btn = v.querySelector(`#btn-${CSS.escape(key)}`);
      if (kind === "button" && btn) this._confirmButton(btn, () => this.call("button", "press", { entity_id: this.id(key) }).catch(() => {}));
    }
    for (let d = 0; d < 7; d++) { const b = v.querySelector(`#day-${d}`); if (b) b.addEventListener("click", () => this._sheetDay(d, b)); }
    v.querySelectorAll(".val-row").forEach(b => b.addEventListener("click", () => { const id = this.id(b.dataset.k); if (id) this._history(id, b); }));
    if (this.$("report-copy")) this.$("report-copy").addEventListener("click", () => this._reportCopy());
    v.querySelectorAll(".jump").forEach(b => b.addEventListener("click", () => {  // the cooling section: open that automation
      this._showSection("auto", true);
      const head = this.$(`ah-${b.dataset.open}`);
      if (head && head.getAttribute("aria-expanded") !== "true") head.click();
      if (head) setTimeout(() => head.scrollIntoView({ block: "center", behavior: reduceMotion.matches ? "auto" : "smooth" }), 50);
    }));
    // an automatic function opens its limits in place (its switch only switches)
    for (const { sec } of this._autoSecs) {
      const head = this.$(`ah-${sec.id}`), more = this.$(`am-${sec.id}`);
      const flip = () => { const open = head.getAttribute("aria-expanded") !== "true"; setAttr(head, "aria-expanded", open); more.classList.toggle("open", open); more.inert = !open; };
      head.addEventListener("click", e => { if (!e.target.closest(".switch")) flip(); });
      head.addEventListener("keydown", e => { if (e.target === head && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); flip(); } });
    }
    v.querySelectorAll(".sa-item").forEach(b => b.addEventListener("click", () => this._showSection(b.dataset.p, true)));
    this.$("simple-go").addEventListener("click", () => this._simpleOn());
    this.$("sa-q").addEventListener("input", () => this._find());
    this.$("sa-q").addEventListener("keydown", e => {
      if (e.key === "Enter") { const b = this.$("sa-hits").querySelector("button"); if (b) b.click(); }
      else if (e.key === "Escape" && this.$("sa-q").value) { e.preventDefault(); this.$("sa-q").value = ""; this._find(); }
    });
    this.$("sa-hits").addEventListener("click", e => { const b = e.target.closest("button"); if (b) this._findGo(this._hits[+b.dataset.i]); });
    v.querySelectorAll(".seg[id^=look-] button").forEach(b => b.addEventListener("click", () => this._setLook(b.closest(".seg").id.slice(5), b.dataset.o)));
    this.$("sa-back").addEventListener("click", () => this._closeSection());
    let sec = null; try { sec = sessionStorage.getItem("proxon-sec"); } catch (_) { /* no storage */ }
    this._showSection(sec, false);
  }
  // ---------- the search in the settings: over what the tab shows, plus where to find what is set elsewhere ----------
  _findIndex() {
    const t = this.t, W = t.find.words, out = [], txt = el => (el ? el.textContent.replace(/\s+/g, " ").trim() : "");
    const add = (label, path, more, go) => { if (label) out.push({ label, path, more, ...go }); };
    this.shadowRoot.querySelectorAll("#sa .sa-page").forEach(p => {
      const id = p.id.slice(5), name = t.s[id];
      add(name, "", W[id] || "", { sec: id });
      p.querySelectorAll(".auto-head").forEach(h => { const a = h.id.slice(3); add(t.s[a], name, `${W[a] || ""} ${txt(this.$(`am-${a}`).querySelector(".hint"))}`, { sec: a, el: h }); });
      p.querySelectorAll(".row, .textbtn, .data-acts button").forEach(el => {
        for (let x = el; x !== p; x = x.parentElement) if (x.hidden || x.id === "qa-edit") return;
        const l = el.querySelector(".row-label"), more = el.closest(".auto-more"), a = more && more.id.slice(3);
        const label = l ? txt(l.firstChild) : txt(el), key = (el.querySelector("[id]") || el).id.replace(/^[a-z]+-/, "");
        add(label, a ? t.s[a] : name, `${W[key] || ""} ${txt(l && l.querySelector("small"))} ${txt(el.querySelector(".row-sub"))}`, { sec: a || id, el });
      });
    });
    for (const [label, more] of t.find.rooms) add(label, t.find.room, more, { rooms: true });
    if (this._hass.user && this._hass.user.is_admin) for (const [label, more] of t.find.options) add(label, t.find.opts, more, { opts: true });
    return out;
  }
  _find() {
    const norm = x => x.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ß/g, "ss").replace(/₂/g, "2");
    const words = norm(this.$("sa-q").value).split(/\s+/).filter(Boolean), box = this.$("sa-hits");
    this.$("sa-list").classList.toggle("finding", words.length > 0); setHidden(box, !words.length);
    if (!words.length) { this._hits = []; box.pxHtml = ""; setText(this.$("sa-n"), ""); return; }
    const rank = h => {  // every word must occur: best at the start of the name, then in the name, then in its section or description
      const label = norm(h.label), all = norm(`${h.label} ${h.path} ${h.more}`);
      return !words.every(w => all.includes(w)) ? -1 : label.startsWith(words[0]) ? 0 : words.every(w => label.includes(w)) ? 1 : 2;
    };
    this._hits = this._findIndex().map(h => [rank(h), h]).filter(([n]) => n >= 0).sort((a, b) => a[0] - b[0]).slice(0, 12).map(([, h]) => h);
    box.pxHtml = this._hits.map((h, i) => `<button class="sa-item sa-hit" data-i="${i}"><span class="sa-t"><b>${esc(h.label)}</b>${h.path ? `<small>${esc(h.path)}</small>` : ""}</span></button>`).join("")
      || `<p class="hint">${this.t.find.none}</p>`;
    setText(this.$("sa-n"), this._hits.length ? fill(this.t.find.count, { n: this._hits.length }) : this.t.find.none);
  }
  _findGo(h) {
    if (!h) return;
    if (h.opts) { history.pushState(null, "", "/config/integrations/integration/proxon_control"); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); return; }
    const mark = (el, wait) => setTimeout(() => {
      el.scrollIntoView({ block: "center", behavior: reduceMotion.matches ? "auto" : "smooth" });
      el.classList.add("found"); setTimeout(() => el.classList.remove("found"), 2000);
    }, wait);
    if (h.rooms) { this._tab("home"); mark(this.$(this.hasAttribute("desk") ? "dk-rooms" : "floors"), 400); return; }
    this.$("sa-q").blur();
    if (SETTINGS.some(x => x.id === h.sec && x.auto)) this._openSetting(h.sec); else this._showSection(h.sec, true);
    if (h.el) mark(h.el, 400);  // once the section has slid in and the function has opened
  }
  _narrowSettings() { const b = this.$("sa-back"); return !!b && getComputedStyle(b).display !== "none"; }
  // ---------- the page's look (Settings → Look): saved in the integration, shown at once ----------
  _lookNow() {
    const c = this._config || {}, tl = c.tiles || {};
    return { look: LOOKS.includes(c.look) ? c.look : "soft", tiles_layout: tl.layout || "row", tiles_size: tl.size || "medium", tiles_accent: tl.accent || "amber", relief_accent: c.accent || "green", rooms_size: c.rooms_size || "normal" };
  }
  _drawLook() {
    const now = this._lookNow();
    for (const [key, value] of Object.entries(now)) {
      const seg = this.$(`look-${key}`); if (!seg) continue;
      seg.querySelectorAll("button").forEach(b => setAttr(b, "aria-pressed", String(b.dataset.o === value)));
    }
    const row = this.$("look-relief_accent"); if (row) setHidden(row.closest(".row"), now.look !== "soft");
    for (const k of ["layout", "size"]) { const b = this.$(`look-tiles_${k}`); if (b) setHidden(b.closest(".row"), now.rooms_size === "compact"); }  // of the tiles only
    const tiles = this.$("look-tiles"), hide = now.look !== "tiles"; if (tiles && tiles.hidden !== hide) setHidden(tiles, hide);  // only when it changes (iOS)
  }
  _setLook(key, value) {
    if (this._lookNow()[key] === value || !this._hass.callWS) return;
    const before = this._config;
    const tiles = { ...(before.tiles || {}) };
    const next = { ...before, tiles };
    if (key === "look") next.look = value; else if (key === "relief_accent") next.accent = value; else if (key === "rooms_size") next.rooms_size = value; else tiles[key.slice(6)] = value;
    this._config = next; this._update(); this._drawLook();  // shown at once; the integration keeps it for everyone
    this._hass.callWS({ type: "proxon_control/look", ...((this._config || {}).entry_id ? { entry_id: this._config.entry_id } : {}), [key]: value })
      .then(saved => { this._config = { ...this._config, ...saved }; this._update(); this._drawLook(); })
      .catch(err => { this._config = before; this._update(); this._drawLook(); this._toast(fill(this.t.failed, { a: (err && err.message) || "?" }), null); });
  }
  _showSection(id, open) {  // the chosen section on the right; on a phone it is pushed over the list
    const sa = this.$("sa"); if (!sa) return;
    if (!id || !this.$(`page-${id}`)) id = sa.querySelector(".sa-item").dataset.p;
    this._section = id;
    try { sessionStorage.setItem("proxon-sec", id); } catch (_) { /* no storage */ }
    sa.querySelectorAll(".sa-item").forEach(b => setAttr(b, "aria-current", b.dataset.p === id));
    sa.querySelectorAll(".sa-page").forEach(p => { setHidden(p, p.id !== `page-${id}`); });
    if (!open) return;
    const push = this._narrowSettings() && !sa.classList.contains("open");
    sa.classList.add("open");
    if (push) {
      this.shadowRoot.querySelector(".page").scrollIntoView({ block: "start" });
      this._slideIn(sa.querySelector(".sa-detail"), 1);
      requestAnimationFrame(() => this.$("sa-back").focus());
    }
  }
  _closeSection() {
    const sa = this.$("sa"); if (!sa || !sa.classList.contains("open")) return;
    const narrow = this._narrowSettings();
    sa.classList.remove("open");
    if (!narrow) return;
    this._slideIn(sa.querySelector(".sa-list"), -1);
    const item = sa.querySelector(`.sa-item[data-p="${this._section}"]`); if (item) item.focus();
  }
  // requests in the home network that had to be sent again: how many of how many, and what to check when it is too much
  _linkDraw() {
    const row = this.$("link-row"); if (!row) return;
    const L = this.t.link, st = this.st("HeimnetzWiederholt"), a = (st && st.attributes) || {}, more = this.$("link-more"), off = this._resendOff(), lost = a.failed === 1 ? `${L.failed[0]}.` : a.failed ? `${fill(L.failed[1], { n: this.fmt(a.failed, 0) })}.` : "";
    const why = off || !L.why[a.level] ? "" : `${L.why[a.level]}${lost ? ` ${lost}` : ""}`;
    setText(this.$("link-val"), off ? L.off : a.level ? fill(L.val, { r: this.fmt(a.sent_again, 0), n: this.fmt(a.requests, 0), l: L[a.level] }) : L.wait);
    more.pxHtml = why ? `<p class="hint">${why}</p>${a.level === "many" ? `<ul class="link-tips">${L.tips.map(x => `<li>${x}</li>`).join("")}</ul>` : ""}` : "";
    setHidden(more, !why);
  }
  _resendOff() { return (this.st("AnfragenWiederholen") || {}).state === "off"; }
  // the state of the unit as a short text for an issue or the forum. Without the Device ID, the unit's name and the rooms' names:
  // rooms by their number, and only what is listed here
  _report() {
    const t = this.t, R = t.report, A = t.al, f = v => this.fmt(v, 0), c = this._config || {};
    const way = this.st("Antwortzeit_path"), wa = (way && way.attributes) || {}, ms = this.num("Antwortzeit");
    const off = !way || ["unavailable", "unknown"].includes(way.state);
    const lk = this.st("HeimnetzWiederholt"), la = (lk && lk.attributes) || {}, mode = this.st("Betriebsart");
    const out = [`Proxon Control ${c.version || "?"}, Home Assistant ${(this._hass.config || {}).version || "?"}`,
      `${R.way}: ${off ? t.unavailable : R.ways[wa.via] || R.ways.bridge}${!off && ms !== null ? `, ${f(ms)} ms` : ""}`];
    if (this._resendOff()) out.push(`${t.link.label}: ${t.link.off}`);
    else if (la.requests) out.push(`${t.link.label} (24 h): ${fill(t.link.val, { r: f(la.sent_again), n: f(la.requests), l: t.link[la.level] || t.link.wait })}${la.failed ? `, ${fill(t.link.failedShort, { n: f(la.failed) })}` : ""}`);
    if (mode) out.push(`${R.mode}: ${this._hass.formatEntityState ? this._hass.formatEntityState(mode) : mode.state}`);
    // faults: the hot water module's by name, the unit's by their words
    const fs = this.st("Stoerung"), fa = (fs && fs.attributes) || {}, words = o => Object.entries(o || {}).filter(([, v]) => /^0x/.test(v) && parseInt(v, 16)).map(([k, v]) => `${k} ${v}`);
    const faults = fs && fs.state === "on" ? [...(Array.isArray(fa.hot_water_module) ? fa.hot_water_module : []), ...words(fa)] : [];
    out.push(`${R.faults}: ${fs ? faults.join(", ") || (fs.state === "on" ? R.yes : R.none) : t.unavailable}`);
    const last = Array.isArray(fa.history) ? fa.history[0] : null;  // the newest of the review's faults; the attribute last_fault is gone after 15 minutes
    if (last) out.push(`${R.last}: ${new Date(last.start).toLocaleString(this._hass.language || undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" })}, ${this._faultDur(last)}, ${this._faultName(last)}`);
    const rooms = k => (c.rooms || []).filter(r => this.swOn(`NBE${r.n}${k}`)).map(r => `${R.room} ${r.n}`).join(", ");
    const named = { panel: () => fill(A.panel, { r: rooms("HeiztNicht") }), mold: () => fill(A.mold, { r: rooms("Schimmelgefahr") }) };
    const list = (title, rows) => out.push(...(rows.length ? [`${title}:`, ...rows.map(x => `- ${x}`)] : [`${title}: ${R.none}`]));
    list(R.notes, this._alertList().filter(a => !["t300", "unit"].includes(a.k)).map(a => (named[a.k] ? named[a.k]() : a.k === "outage" ? a.text.replace(/\.\s[^.]+$/, "") : a.text)));
    list(t.hc.title, this._health().filter(h => h.k && h.k !== "Stoerung" && (h.lvl === "warn" || h.lvl === "bad")).map(h => `${h.name}: ${h.value}${h.note ? `, ${h.note}` : ""}`));
    return out.join("\n");
  }
  async _reportCopy() {
    const R = this.t.report, text = this._report(), box = this.$("report-text"), btn = this.$("report-copy");
    setText(box, text); setHidden(box, false);
    let done = false;
    try { await navigator.clipboard.writeText(text); done = true; } catch (_) { /* not there without https, as in most home networks */ }
    if (!done) {
      const ta = document.createElement("textarea");
      ta.value = text; ta.readOnly = true; ta.style.cssText = "position:fixed;top:0;left:0;opacity:0;font-size:16px";
      this.shadowRoot.appendChild(ta); ta.focus({ preventScroll: true }); ta.select(); ta.setSelectionRange(0, text.length);
      try { done = document.execCommand("copy"); } catch (_) { /* shown to copy by hand */ }
      ta.remove(); btn.focus({ preventScroll: true });
    }
    this._toast(done ? R.done : R.byHand, null);
  }
  // the line under a section in the list: what matters at a glance
  _secSummary(id) {
    const t = this.t, on = k => this.swOn(k), yn = k => (on(k) ? t.yes : t.no), deg = k => { const v = this.num(k); return v === null ? "–" : `${this.fmt(v, 0)}°`; };
    const lang = this._hass.language || undefined;
    if (id === "look") return t.lookO[this._lookNow().look] || "";
    if (id === "conn") { const f = k => { const st = this.st(k); return st && this._hass.formatEntityState ? this._hass.formatEntityState(st) : null; };
      const link = this.st("HeimnetzWiederholt");
      return [f("Antwortzeit_path"), link && link.attributes.level === "many" && !this._resendOff() ? t.link.short : f("Antwortzeit")].filter(Boolean).join(GAP); }
    if (id === "vent") {
      const co2 = this._config.co2_sensor ? null : this.num("CurrentCO2"), hum = this.num("LuftfeuchteRel"), parts = [];  // only what the unit itself measures
      if (co2 !== null && co2 > 0) parts.push(`CO₂ ${this.fmt(co2, 0)} ppm`);
      if (hum !== null) parts.push(`${t.humidity} ${this.fmt(hum, 0)} %`);
      return parts.length ? `${t.nowLabel}: ${parts.join(", ")}` : "";
    }
    if (id === "schedule") {
      const mon = this._daySummary(0), day = mon === t.empty ? "" : `${t.daysShort[0]} ${mon}`;
      return [this.id("ZeitprogrammAktiv") ? yn("ZeitprogrammAktiv") : "", day].filter(Boolean).join(", ");
    }
    if (id === "holiday") {
      const at = k => { const st = this.st(k); const d = st ? new Date(st.state) : null; return d && !isNaN(d) ? d : null; };
      const day = d => d.toLocaleDateString(lang, { day: "numeric", month: "short" }), from = at("UrlaubAb"), to = at("UrlaubBis");
      const plan = !this.id("UrlaubGeplant") || on("UrlaubGeplant");
      if (on("Urlaubsmodus")) return plan && to ? fill(t.onUntil, { d: day(to) }) : t.yes;
      return plan && from && to && to > new Date() ? fill(t.planned, { a: day(from), b: day(to) }) : t.noPlan;
    }
    if (id === "water") return [`${t.target} ${deg("SollWassertemperatur")}`, this.id("T300Betriebsart") ? `T300 ${yn("T300Betriebsart").toLowerCase()}` : ""].filter(Boolean).join(", ");
    if (id === "auto") {
      const on = (this._autoSecs || []).filter(a => this._autoOn(a)).map(a => t.autoShort[a.sec.id] || t.s[a.sec.id]);
      if (!on.length) return t.autoNone;
      return on.length > 3 ? `${on.slice(0, 2).join(", ")} ${fill(t.autoMore, { n: on.length - 2 })}` : on.join(", ");
    }
    if (id === "coolrel") {
      const mode = this.num("Betriebsart");
      return [yn("GlobalKuehlungFreigabe"), mode !== null && ![1, 3].includes(mode) ? t.coolOnly : ""].filter(Boolean).join(", ");
    }
    if (id === "night") {
      if (!on("NachtabsenkungAktiv")) return t.no;
      const tm = k => { const st = this.st(k); return st && /^\d\d:\d\d/.test(st.state) ? st.state.slice(0, 5) : ""; };
      return [t.yes, deg("NachtabsenkungTemperatur"), tm("NachtabsenkungStart") && `${tm("NachtabsenkungStart")}–${tm("NachtabsenkungEnde")}`].filter(Boolean).join(", ");
    }
    return "";
  }
  // how a shower is counted here (options): for the texts next to the shower supply
  _shower() {  // how this household showers: the live number entities, else the page's configuration (older versions)
    const s = (this._config || {}).shower || {}, f = v => this.fmt(v, Number.isInteger(v) ? 0 : 1);
    return { t: f(this.num("DuschTemperatur") ?? s.temp ?? 40), f: f(this.num("DuschDurchfluss") ?? s.flow ?? 8) };
  }
  _showerMode() { return this.swOn("DuschvorratModus") && !!this.st("DuschvorratSoll"); }
  _autoOn({ main, rows }) { return main ? this.swOn(main) : rows.some(([kind, key]) => kind === "switch" && this.swOn(key)); }
  _isLong(key) { const a = (this.st(key) || {}).attributes || {}; return (a.max - a.min) / (Number(a.step) || 1) > 200; }
  // − and +: a tap moves the value on screen at once; taps in a row are sent once, 0.6 s after the last. Until the unit
  // reports the new value (at most 8 s) the sent one stays on screen. factor: steps per tap (5 for long ranges).
  _stepper(dn, up, out, which, { factor = 1, fmt, done } = {}) {
    let want = null, sent = null, timer = 0, was = null;
    const key = () => typeof which === "function" ? which() : which;  // the hot-water card switches between two entities
    const attrs = () => (this.st(key()) || {}).attributes || {};
    const value = () => {
      if (was !== key()) { was = key(); want = null; sent = null; }
      if (sent && (this.num(key()) === sent.v || Date.now() - sent.at > 8000)) sent = null;
      return want ?? (sent ? sent.v : this.num(key()));
    };
    const show = () => {
      const v = value(), a = attrs();
      rollText(out, v === null ? "–" : fmt(v));
      const dOff = v === null || v <= Number(a.min), uOff = v === null || v >= Number(a.max);
      if (dn.disabled !== dOff) dn.disabled = dOff; if (up.disabled !== uOff) up.disabled = uOff;
    };
    const go = d => {
      const a = attrs(), step = (Number(a.step) || 1) * factor, base = value();
      if (base === null) return;
      want = clamp(Math.round((base + d * step) / step) * step, Number(a.min), Number(a.max)); show();
      clearTimeout(timer);
      timer = setTimeout(() => {
        const v = want; want = null;
        if (v === value()) { show(); return; }  // against what was sent last, not only what the unit reports: a quick change back counts
        const mine = sent = { v, at: Date.now() }; show();
        this.call("number", "set_value", { entity_id: this.id(key()), value: v }).then(() => done && done(), () => { if (sent === mine) sent = null; show(); });
      }, 600);
    };
    let hold = 0, held = false;
    const stop = () => { clearTimeout(hold); hold = 0; };
    [[dn, -1], [up, 1]].forEach(([btn, d]) => {
      btn.addEventListener("click", e => { e.stopPropagation(); if (held) { held = false; return; } go(d); });
      btn.addEventListener("pointerdown", e => {
        if (e.button > 0) return;
        held = false; stop();
        let n = 0;
        const tick = () => { held = true; n += 1; go(n > 12 ? d * 5 : d); if (!btn.disabled) hold = setTimeout(tick, n > 12 ? 90 : 140); };
        hold = setTimeout(tick, 450);  // held, not tapped: repeat
      });
      ["pointerup", "pointerleave", "pointercancel"].forEach(ev => btn.addEventListener(ev, stop));
    });
    show();
    return { sync: () => { if (want === null) show(); } };
  }
  _confirmButton(btn, act) {  // asks once, inline: a second tap within 4 s does it
    const label = btn.textContent; let armed = 0;
    btn.addEventListener("click", () => {
      if (Date.now() - armed < 4000) { armed = 0; setText(btn, label); act(); return; }
      armed = Date.now(); setText(btn, this.t.sure);
      setTimeout(() => { if (armed && Date.now() - armed >= 4000) { armed = 0; setText(btn, label); } }, 4100);
    });
  }
  // the room schedule's editor: per room on/off, comfort and setback, up to two periods for weekdays and the weekend; a change is
  // sent (debounced) with the action proxon_control.set_room_plan; built once per set of rooms, values written only when changed
  _drawRoomPlan() {
    const box = this.$("rplan"); if (!box) return;
    const T = this.t.rp, st = this.st("RaumWochenplan"), a = (st || {}).attributes || {}, plans = a.rooms || {};
    const rooms = ((this._config || {}).rooms || []).map(r => r.n), sig = rooms.join(",");
    const DEF = { on: false, comfort: 21, eco: 18, wd: [["06:00", "08:00"], ["17:00", "22:00"]], we: [["08:00", "22:00"]] };
    const plan = n => this._rpEdit && this._rpEdit[n] ? this._rpEdit[n] : { ...DEF, ...(plans[String(n)] || {}) };
    if (box.dataset.sig !== sig) {
      box.dataset.sig = sig; this._rpEdit = {};
      const times = (n, k) => `<div class="rp-times" data-n="${n}" data-k="${k}"><span class="rp-k">${T[k]}</span>${[0, 1].map(i => `<span class="rp-p"><input class="tin num" type="time" step="900" data-i="${i}" data-e="0" aria-label="${T[k]} ${i + 1}"><span>–</span><input class="tin num" type="time" step="900" data-i="${i}" data-e="1" aria-label="${T[k]} ${i + 1}"></span>`).join("")}</div>`;
      const step = (n, k) => `<div class="row stepped"><span class="row-label">${T[k]}</span><div class="stepper"><button data-n="${n}" data-k="${k}" data-d="-1" aria-label="−">−</button><output class="num" id="rp-${k}-${n}"></output><button data-n="${n}" data-k="${k}" data-d="1" aria-label="+">+</button></div></div>`;
      box.innerHTML = rooms.map(n => `<div class="rp-room" data-n="${n}">${this._sw(`rp-on-${n}`, esc((this._room(n) || {}).name || `#${n + 1}`))}
        <div class="rp-body" id="rp-body-${n}">${step(n, "comfort")}${step(n, "eco")}${times(n, "wd")}${times(n, "we")}
          ${rooms.length > 1 ? `<button class="link rp-copy" id="rp-copy-${n}" aria-expanded="false">${T.copy}</button>
          <div class="rp-pick" id="rp-pick-${n}" hidden><span class="hint">${T.copyTo}</span><div class="rp-to">${rooms.filter(m => m !== n).map(m => `<button class="chip soft" data-to="${m}" aria-pressed="false">${esc((this._room(m) || {}).name || `#${m + 1}`)}</button>`).join("")}</div>
            <div class="rp-acts"><button class="link" data-all>${T.copyAll}</button><button class="chip soft rp-go" data-go disabled>${T.copyGo}</button></div></div>` : ""}</div></div>`).join("");
      const send = n => { clearTimeout(this._rpTimer); this._rpTimer = setTimeout(() => {
        const p = this._rpEdit[n]; if (!p) return;
        const per = list => list.filter(x => x[0] && x[1] && x[0] < x[1]).map(x => `${x[0]}-${x[1]}`);
        this.call("proxon_control", "set_room_plan", { room: n, on: p.on, comfort: p.comfort, eco: p.eco, weekdays: per(p.wd), weekend: per(p.we) })
          .then(() => { delete this._rpEdit[n]; }).catch(() => { delete this._rpEdit[n]; this._drawRoomPlan(); });
      }, 700); };
      const edit = n => (this._rpEdit[n] = this._rpEdit[n] || JSON.parse(JSON.stringify(plan(n))));
      rooms.forEach(n => this.$(`rp-on-${n}`).addEventListener("click", () => { const p = edit(n); p.on = !p.on; this._drawRoomPlan(); send(n); }));
      box.querySelectorAll(".stepper button").forEach(b => b.addEventListener("click", () => {
        const n = +b.dataset.n, p = edit(n), st = n === 0 ? 0.5 : 1;
        p[b.dataset.k] = clamp(Math.round((p[b.dataset.k] + st * +b.dataset.d) / st) * st, 10, 28); this._drawRoomPlan(); send(n); }));
      // a room's plan for other rooms: pick them, then everything of the plan is set there (whole degrees outside the living room)
      rooms.forEach(n => {
        const open = this.$(`rp-copy-${n}`), pick = this.$(`rp-pick-${n}`); if (!open || !pick) return;
        const chosen = () => [...pick.querySelectorAll("[data-to][aria-pressed='true']")].map(b => +b.dataset.to);
        const sync = () => setDisabled(pick.querySelector("[data-go]"), !chosen().length);
        open.addEventListener("click", () => { const show = pick.hidden; setHidden(pick, !show); setAttr(open, "aria-expanded", show); });
        pick.querySelectorAll("[data-to]").forEach(b => b.addEventListener("click", () => { setAttr(b, "aria-pressed", b.getAttribute("aria-pressed") !== "true"); sync(); }));
        pick.querySelector("[data-all]").addEventListener("click", () => { pick.querySelectorAll("[data-to]").forEach(b => setAttr(b, "aria-pressed", true)); sync(); });
        pick.querySelector("[data-go]").addEventListener("click", () => {
          const to = chosen(), src = plan(n); if (!to.length) return;
          const per = list => list.filter(x => x[0] && x[1] && x[0] < x[1]).map(x => `${x[0]}-${x[1]}`);
          const deg = (m, v) => (m === 0 ? Math.round(v * 2) / 2 : Math.round(v));
          Promise.all(to.map(m => this.call("proxon_control", "set_room_plan", { room: m, on: !!src.on, comfort: deg(m, src.comfort), eco: deg(m, src.eco), weekdays: per(src.wd), weekend: per(src.we) })))
            .then(() => { this._toast(fill(T.copied, { n: to.length }), null); setHidden(pick, true); setAttr(open, "aria-expanded", false);
              pick.querySelectorAll("[data-to]").forEach(b => setAttr(b, "aria-pressed", false)); sync(); }, () => {});
        });
      });
      box.querySelectorAll(".rp-times input").forEach(inp => inp.addEventListener("change", () => {
        const w = inp.closest(".rp-times"), n = +w.dataset.n, p = edit(n), list = p[w.dataset.k];
        while (list.length <= +inp.dataset.i) list.push(["", ""]);
        list[+inp.dataset.i][+inp.dataset.e] = inp.value; send(n); }));
    }
    const focused = this.shadowRoot.activeElement;
    rooms.forEach(n => {
      const p = plan(n);
      setAttr(this.$(`rp-on-${n}`), "aria-checked", !!p.on);
      setHidden(this.$(`rp-body-${n}`), !p.on);
      for (const k of ["comfort", "eco"]) setText(this.$(`rp-${k}-${n}`), `${this.fmt(p[k], n === 0 ? 1 : 0)} °C`);
      box.querySelectorAll(`.rp-times[data-n="${n}"]`).forEach(w => w.querySelectorAll("input").forEach(inp => {
        const v = ((p[w.dataset.k] || [])[+inp.dataset.i] || [])[+inp.dataset.e] || "";
        if (inp !== focused && inp.value !== v) inp.value = v; }));
    });
  }
  _updateSettings() {
    const v = this.$("v-settings"); if (!v) return;
    this._drawRoomPlan();
    this._updateSnapshots();
    if (!this._qaDirty) { this._qaEdit = null; this._drawQuickEdit(); }
    this._drawLook();
    const held = this.swOn("AutomatikPause");
    if (this.$("ps-card")) {
      setHidden(this.$("ps-end"), !held); setHidden(this.$("ps-leg"), !this.swOn("LegionellenSonne") && !this.swOn("LegionellenGeplant"));
    }
    this._linkDraw();
    v.querySelectorAll(".val-row:not([data-link])").forEach(b => { const st = this.st(b.dataset.k); setText(b.querySelector(".row-val"), st ? this._said(st) : "–"); });
    const focused = this.shadowRoot.activeElement;
    for (const sec of SETTINGS) {
      for (const [kind, key] of sec.rows) {
        const st = this.st(key);
        if (kind === "switch" && st) this._swDraw(`set-${key}`, key);
        if (kind === "num" && st) {  // range and hint follow the entity (the shower supply's range moves with the shower)
          const rng = v.querySelector(`#rng-${CSS.escape(key)}`), hint = v.querySelector(`#hint-${CSS.escape(key)}`), a = st.attributes;
          const fmt = this._unit(key, Number(a.step) < 1 ? 1 : 0);
          if (rng) setText(rng, fill(this.t.span, { a: fmt(Number(a.min)), b: fmt(Number(a.max)) }));
          if (hint) setText(hint, fill(this.t.hint[key], this._shower()));
        }
        if (kind === "select") v.querySelectorAll(`#sel-${CSS.escape(key)} button`).forEach(b => setAttr(b, "aria-pressed", !!st && b.dataset.o === st.state));
        if (kind === "time") {
          const i = v.querySelector(`#time-${CSS.escape(key)}`);
          if (i && st && i !== focused) setVal(i, /^\d\d:\d\d/.test(st.state) ? st.state.slice(0, 5) : "");
        }
        if (key === "UrlaubGeplant") { const on = this.swOn(key); setText(this.$("hol-plan"), on && !this.swBusy(key) ? this._holidayPlan() : this.t.hint[key]); }
        if (["UrlaubAb", "UrlaubBis", "UrlaubVorlauf"].includes(key)) {  // dates and warm-up only count, and can only be changed, while the plan is on
          const c = v.querySelector(`#${kind === "num" ? "out" : "dt"}-${key}`), row = c && c.closest(".row"), off = !!this.id("UrlaubGeplant") && !this.swOn("UrlaubGeplant");
          if (row && row.inert !== off) row.inert = off;
        }
        if (kind === "datetime") {
          const i = v.querySelector(`#dt-${CSS.escape(key)}`);
          if (i && st && i !== focused) {
            const d = new Date(st.state);
            setVal(i, isNaN(d) ? "" : new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16));
          }
        }
      }
      const foot = v.querySelector(`#foot-${sec.id}`), st = sec.status && this.st(sec.status);
      const said = st ? (this._hass.formatEntityState ? this._hass.formatEntityState(st) : st.state) : "";
      if (foot && st) setText(foot, sec.auto && sec.main && !this.swOn(sec.main) ? this.t.no : sec.auto ? said : `${this.t.status}: ${said}`);
      if (foot && !st && sec.main && this.st(sec.main)) setText(foot, this.swOn(sec.main) ? (held && PAUSED.includes(sec.id) ? this.t.ps.held : this.t.autoOn[sec.id] || this.t.yes) : this.t.no);
      const jump = v.querySelector(`#jump-${sec.id}`);
      if (jump) setText(jump, st ? said : this.swOn(sec.main) ? this.t.yes : this.t.no);
    }
    // the value measured now, at the limits it is compared with
    for (const [limit, sensor] of Object.entries(NOW_OF)) {
      const val = v.querySelector(`#nowv-${limit}`);
      if (!val) continue;
      const cur = this.num(sensor), st = this.st(limit), a = st ? st.attributes : {};
      const has = cur !== null && !(sensor === "CurrentCO2" && cur <= 0);  // a CO2 reading of 0: no sensor delivering values
      setHidden(val, !has);
      if (!has) continue;
      const unit = sensor === "CurrentCO2" ? " ppm" : " %";
      setText(val, `${this.t.nowLabel} ${this.fmt(cur, 0)}${unit}`);
    }
    for (let d = 0; d < 7; d++) {
      const el = v.querySelector(`#day-sum-${d}`);
      if (el) setText(el, this._daySummary(d));
    }
    for (const a of this._autoSecs || []) {
      const tag = this.$(`tag-${a.sec.id}`);  // a function without its own switch in the row: "on" while one of its switches is
      if (tag) { const on = this._autoOn(a); setText(tag, (on ? this.t.yes : this.t.no).toLowerCase()); tag.classList.toggle("on", on); }
    }
    v.querySelectorAll(".sa-item").forEach(b => { const el = this.$(`navsum-${b.dataset.p}`); if (el) setText(el, this._secSummary(b.dataset.p)); });
    (this._settingCtl || []).forEach(c => c.sync());
  }
  _daySummary(d) {
    const st = this.st(`Zeitprogramm${d}`); if (!st) return this.t.empty;
    const a = st.attributes || {}, parts = [1, 2, 3].map(i => a[`phase_${i}`]).filter(p => p && p.active && p.level > 0)
      .map(p => `${p.start}–${p.end} ${this.t.lvl} ${p.level}`);
    return parts.length ? parts.join(", ") : this.t.empty;
  }
  _sheetDay(d, from) {
    const t = this.t;
    const phase = p => {
      const sel = this.st(`ZP${d}_${p}_stufe`), opts = sel ? sel.attributes.options || [] : [];
      return `<div class="phase"><span class="row-label">${fill(t.phase, { n: p + 1 })}</span>
        <div class="phase-times"><input class="tin num" type="time" step="60" id="ph-${p}-start" aria-label="${fill(t.phase, { n: p + 1 })} ${t.from}">
          <span>–</span><input class="tin num" type="time" step="60" id="ph-${p}-end" aria-label="${fill(t.phase, { n: p + 1 })} ${t.to}"></div>
        ${sel ? `<div class="seg" id="ph-${p}-lvl">${opts.map(o => `<button data-o="${esc(o)}">${esc(this._hass.formatEntityState ? this._hass.formatEntityState(sel, o) : o)}</button>`).join("")}</div>` : ""}</div>`;
    };
    const copy = d === 0 ? ["ZeitprogrammMoDiFr", "ZeitprogrammMoAlle"].filter(k => this.id(k)) : [];
    this._openSheet(`<h3>${t.days[d]}</h3><p class="sub" id="day-sub"></p>${[0, 1, 2].map(phase).join("")}
      ${copy.map(k => `<button class="textbtn" id="cp-${k}">${k.endsWith("MoDiFr") ? t.copyWeekdays : t.copyAll}</button>`).join("")}`, from, () => {
      for (let p = 0; p < 3; p++) {
        for (const w of ["start", "end"]) {
          const i = this.$(`ph-${p}-${w}`);
          i.addEventListener("change", () => { if (i.value) this.call("time", "set_value", { entity_id: this.id(`ZP${d}_${p}_${w}`), time: `${i.value}:00` }).catch(() => this._sheetRefresh && this._sheetRefresh()); });
        }
        this.shadowRoot.querySelectorAll(`#ph-${p}-lvl button`).forEach(b => b.addEventListener("click", () =>
          this.call("select", "select_option", { entity_id: this.id(`ZP${d}_${p}_stufe`), option: b.dataset.o }).catch(() => {})));
      }
      copy.forEach(k => this._confirmButton(this.$(`cp-${k}`), () => this.call("button", "press", { entity_id: this.id(k) }).catch(() => {})));
    }, () => {
      setText(this.$("day-sub"), this._daySummary(d));
      const focused = this.shadowRoot.activeElement;
      for (let p = 0; p < 3; p++) {
        for (const w of ["start", "end"]) {
          const i = this.$(`ph-${p}-${w}`), st = this.st(`ZP${d}_${p}_${w}`);
          if (i && i !== focused) i.value = st && /^\d\d:\d\d/.test(st.state) ? st.state.slice(0, 5) : "";
        }
        const sel = this.st(`ZP${d}_${p}_stufe`);
        this.shadowRoot.querySelectorAll(`#ph-${p}-lvl button`).forEach(b => setAttr(b, "aria-pressed", !!sel && b.dataset.o === sel.state));
      }
    });
  }

  // ---------- sheet ----------
  _buildSheet() {
    const sheet = this.$("sheet"), scrim = this.$("scrim");
    this._sheetY = new Spring(1, v => { sheet.style.transform = `translate(-50%, ${(v * 110).toFixed(2)}%)`; scrim.style.opacity = clamp(1 - v, 0, 1).toFixed(3); });
    this.$("sheet-close").addEventListener("click", () => this._closeSheet());
    scrim.addEventListener("click", () => this._closeSheet());
    this.shadowRoot.addEventListener("keydown", e => { if (e.key === "Escape" && !sheet.hidden) this._closeSheet(); });
    const DRAG_START = 8;  // px before a press becomes a drag (a tap on a value never twitches the sheet)
    // grabbed while it closes: it is open again (taps on the dim background close it, its values update), then follows the finger
    const grab = () => {
      if (!this._sheetClosing) return;
      this._sheetClosing = false; this.$("scrim").style.pointerEvents = "auto"; this._sheetRefresh = this._closingRefresh || null;
    };
    let sd = null;
    sheet.addEventListener("pointerdown", e => {
      if (e.pointerType === "touch") return;  // touch: the touch handlers below (they know about scrolling)
      if (e.target.closest("button, input") || sheet.scrollTop > 0) return;
      if (sheet.classList.contains("scrolls") && !e.target.closest(".grabber, h3, .sub")) return;
      sd = { y: e.clientY, active: false, id: e.pointerId };
    });
    sheet.addEventListener("pointermove", e => {
      if (!sd) return;
      if (!sd.active) {
        if (Math.abs(e.clientY - sd.y) < DRAG_START) return;
        grab(); sd.active = true; sd.y = e.clientY; sd.v = this._sheetY.x; sd.h = sheet.offsetHeight; sd.hist = []; sheet.setPointerCapture(sd.id);
      }
      sd.hist.push({ y: e.clientY, t: e.timeStamp }); if (sd.hist.length > 12) sd.hist.shift();
      let v = sd.v + (e.clientY - sd.y) / (sd.h * 1.1); if (v < 0) v = -rubber(-v, 0.3);
      this._sheetY.set(v);
    });
    const release = (d, at) => {  // let go: closes when pulled far or flung down, else springs back
      // the speed of the last 100 ms before letting go only: a pause before letting go is no fling
      const recent = d.hist.filter(p => at - p.t <= 100), last = recent[recent.length - 1];
      const a = recent[0], vel = a && last && last.t > a.t ? (last.y - a.y) / (last.t - a.t) * 1000 : 0, rel = vel / (d.h * 1.1);
      if (this._sheetY.x + project(vel) / (d.h * 1.1) > 0.45) this._closeSheet(rel);
      else this._sheetY.to(0, { damping: Math.abs(vel) > 200 ? 0.8 : 1, response: 0.3, velocity: rel });  // a bounce only after a fling
    };
    const up = e => { if (sd && sd.active) release(sd, e.timeStamp); sd = null; };
    sheet.addEventListener("pointerup", up); sheet.addEventListener("pointercancel", up);
    // a long sheet (it scrolls): at its top, pulling down anywhere moves the sheet (as on iOS), pulling up scrolls it;
    // before, only its head could be pulled, and a sheet full of buttons (the heat pump's gauges) could only be closed with ✕
    let td = null;
    sheet.addEventListener("touchstart", e => {
      td = e.touches.length === 1 && !e.target.closest("input") && sheet.scrollTop <= 0
        && (sheet.classList.contains("scrolls") || !e.target.closest("button, input"))
        ? { y: e.touches[0].clientY, x: e.touches[0].clientX, active: false } : null;
    }, { passive: true });
    sheet.addEventListener("touchmove", e => {
      if (!td) return;
      const y = e.touches[0].clientY;
      if (!td.active) {
        if (y < td.y - DRAG_START || sheet.scrollTop > 0) { td = null; return; }  // up: the sheet scrolls
        const dx = Math.abs(e.touches[0].clientX - td.x); if (dx > DRAG_START && dx > Math.abs(y - td.y)) { td = null; return; }  // sideways: the cards swipe
        if (y - td.y < DRAG_START) return;
        grab(); td.active = true; td.y0 = y; td.v = this._sheetY.x; td.h = sheet.offsetHeight; td.hist = [];
      }
      if (e.cancelable) e.preventDefault();
      td.hist.push({ y, t: e.timeStamp }); if (td.hist.length > 12) td.hist.shift();
      let v = td.v + (y - td.y0) / (td.h * 1.1); if (v < 0) v = -rubber(-v, 0.3);
      this._sheetY.set(v);
    }, { passive: false });
    const tend = e => { if (td && td.active) release(td, e.timeStamp); td = null; };
    sheet.addEventListener("touchend", tend); sheet.addEventListener("touchcancel", tend);
  }
  _openSheet(html, from, wire, refresh) {
    this._opener = from; this._sheetCtl = []; this.$("sheet-body").innerHTML = html; setHidden(this.$("sheet"), false); this.$("scrim").style.pointerEvents = "auto";
    wire(); this._sheetRefresh = refresh || null; if (refresh) refresh();
    this._sheetClosing = false;
    const sheet = this.$("sheet");
    if (reduceMotion.matches) { sheet.style.opacity = "0"; this._sheetY.set(0); requestAnimationFrame(() => { sheet.style.opacity = "1"; }); }
    else { sheet.style.opacity = ""; this._sheetY.to(0, { damping: 1, response: 0.35 }); }
    requestAnimationFrame(() => { sheet.classList.toggle("scrolls", sheet.scrollHeight > sheet.clientHeight + 1); this.$("sheet-close").focus({ preventScroll: true }); });
  }
  _closeSheet(velocity) {
    const sheet = this.$("sheet");
    this.$("scrim").style.pointerEvents = "none"; this._closingRefresh = this._sheetRefresh; this._sheetRefresh = null; this._sheetClosing = true;
    const done = () => { if (this._sheetClosing) { this._sheetClosing = false; setHidden(sheet, true); } };
    if (reduceMotion.matches) {  // a short fade out, then away
      sheet.style.opacity = "0"; this.$("scrim").style.opacity = "0"; setTimeout(() => { if (this._sheetClosing) { done(); this._sheetY.set(1); } }, 200);
    } else this._sheetY.to(1, { damping: 1, response: 0.3, velocity, onRest: done });
    // back to what opened it, without scrolling the page there (a tile under a half visible card made the page jump)
    if (this._opener) this._opener.focus({ preventScroll: true });
  }
  _sw(id, label, sub) {
    return `<div class="row"><span class="row-label">${label}${sub ? `<small>${sub}</small>` : ""}<small class="pend" id="pend-${id}" hidden></small></span><button class="switch" role="switch" id="${id}" aria-label="${label}" aria-checked="false"></button></div>`;
  }
  _swDraw(id, key) {  // a switch row: its state, and "switching on …" while that is on its way
    const b = this.$(id), pend = this.$(`pend-${id}`); if (!b) return;
    const busy = this.swBusy(key), on = this.swOn(key);
    setAttr(b, "aria-checked", on); setAttr(b, "aria-busy", busy);
    if (pend) { if (pend.hidden !== !busy) setHidden(pend, !busy); setText(pend, on ? this.t.switchingOn : this.t.switchingOff); }
  }
  // a switch flips at once and shows "switching on …" until the unit reports it (holiday mode writes many values and takes
  // a while); a tap meanwhile is ignored, and the action sent is the state shown (never "toggle")
  swOn(key) {
    const st = this.st(key), on = !!st && st.state === "on", p = (this._swPending || new Map()).get(key);
    if (p && (on === p.want || Date.now() - p.at > 90000)) { this._swPending.delete(key); return on; }
    return p ? p.want : on;
  }
  swBusy(key) { this.swOn(key); return !!this._swPending && this._swPending.has(key); }
  _toggle(key) {
    const e = this.id(key); if (!e || this.swBusy(key)) return;
    const want = !this.swOn(key);
    (this._swPending || (this._swPending = new Map())).set(key, { want, at: Date.now() });
    this._update();
    const failed = () => { this._swPending.delete(key); this._update(); };
    const sent = this.call("switch", want ? "turn_on" : "turn_off", { entity_id: e }).catch(failed);
    if (want && key === "Urlaubsmodus") this._toast(this.t.holidayNow, async () => {
      await sent;  // it writes many values: off only after that
      this._swPending.set(key, { want: false, at: Date.now() }); this._update();
      await this.call("switch", "turn_off", { entity_id: e }).catch(failed);
    });
  }
  // the holiday plan in a sentence, under its switch: what is missing, or when it starts and ends by itself
  _holidayPlan() {
    const t = this.t, at = k => { const d = new Date((this.st(k) || {}).state); return isNaN(d) ? null : d; };
    const start = at("UrlaubAb"), end = at("UrlaubBis");
    if (!start || !end) return t.holidayDates;
    if (end <= start) return t.holidayOrder;
    const back = new Date(end - (this.num("UrlaubVorlauf") || 0) * 3600000);
    if (back <= start) return t.holidayShort;
    const say = d => d.toLocaleString(this._hass.language || undefined, { weekday: "short", day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit" });
    return fill(this.swOn("Urlaubsmodus") && start <= new Date() ? t.holidayRuns : t.holidayWaits, { a: say(start), b: say(back) });
  }

  _sheetVentilation(from) {
    const t = this.t, sel = this.st("Betriebsart"), opts = sel ? sel.attributes.options || [] : [];
    const label = o => (this._hass.formatEntityState ? this._hass.formatEntityState(sel, o) : o);
    const hasLevel = !!this.id("Luefterstufe");
    const lvlIds = [1, 2, 3, 4].map(n => this.id(`StundenStufe${n}`)), hasHours = lvlIds.every(Boolean);
    this._openSheet(`<h3>${t.ventilation}</h3><p class="sub" id="v-sub"></p><div class="why" id="why" hidden></div><p class="sub" id="v-filter" hidden></p><p class="sub" id="v-pre" hidden></p>
      ${hasLevel ? `<div class="row-label">${t.level}</div><div class="seg level-seg num" id="level" role="group" aria-label="${t.level}">
        ${[1, 2, 3, 4].map(n => `<button data-n="${n}" aria-label="${t.level} ${n}">${n}</button>`).join("")}</div>
        ${this.id("ZuluftStufe1") ? `<div class="lvl-set" aria-label="${t.fanSet}">${[1, 2, 3, 4].map(n => `<span id="lvs-${n}"></span>`).join("")}</div><p class="hint lvl-set-k">${t.fanSet}</p>` : ""}
        <p class="level-note" id="level-note" hidden>${t.levelAuto}</p>` : ""}
      ${sel ? `<div class="row"><span class="row-label">${t.mode}</span><div class="seg" id="mode">${opts.map(o => `<button data-o="${esc(o)}">${esc(label(o))}</button>`).join("")}</div></div>` : ""}
      ${this.id("Intensivlueftung") ? this._sw("s-boost", t.boost, this.num("IntensivlueftungsDauer") ? fill(t.boostSub, { m: this.fmt(this.num("IntensivlueftungsDauer"), 0) }) : "") : ""}
      ${hasHours ? `<div class="row-label lvl-l">${t.levelHours}</div><div class="lvl-bar" id="v-lvl" aria-hidden="true"></div><div class="hps-sum" id="v-lvl-sum"></div>` : ""}
      <div class="links"><button class="link" id="v-more">${t.more}</button><button class="link" id="v-tl">${t.tl.open}</button></div>`, from, () => {
      this.$("v-more").addEventListener("click", () => this._sheetAll("unit", from));
      this.$("v-tl").addEventListener("click", () => this._sheetTimeline(from));
      const sb = this.$("s-boost"); if (sb) sb.addEventListener("click", () => this._toggle("Intensivlueftung"));
      this.shadowRoot.querySelectorAll("#mode button").forEach(b => b.addEventListener("click", () => {
        this.call("select", "select_option", { entity_id: this.id("Betriebsart"), option: b.dataset.o }).catch(() => {});
      }));
      if (hasLevel) this._wireLevel();
    }, () => {
      this._whyDraw("fan");
      setText(this.$("v-sub"), `${t.supply} ${this.$("v-supply").textContent}${GAP}${t.extract} ${this.$("v-extract").textContent}${GAP}${this.$("rpm-s-t").textContent}`);
      // the filters: when they were changed (estimated until a change has been seen) and how long they still last
      const fc = this.st("FilterGewechselt"), at = fc ? Date.parse(fc.state) : NaN, left = this.hours("FilterRestStunden"), vf = this.$("v-filter");
      const parts = [Number.isFinite(at) ? fill(fc.attributes.estimated ? t.filterSinceEst : t.filterSince,
        { d: new Date(at).toLocaleDateString(this._hass.language || undefined, { day: "numeric", month: "short", year: "numeric" }) }) : null,
        left === null ? null : this.num("FilterAbschaltungTage") !== null ? fill(t.filterStop, { n: this.fmt(this.num("FilterAbschaltungTage"), 0) })
          : fill(t.filterLeft, { n: this.fmt(Math.max(0, Math.round(left / 24)), 0) })].filter(Boolean);
      setHidden(vf, !parts.length); setText(vf, parts.join(", "));
      // the preheater (where the unit has one): on or off, and the fresh air after it
      const pre = this.st("VorwaermeAktiv"), t8 = this.num("T8NachVorwaerme"), vp = this.$("v-pre"), has = !!pre && ((this.num("StundenVorwaerme") || 0) > 0 || pre.state === "on");
      setHidden(vp, !has); if (has) setText(vp, [pre.state === "on" ? t.preOn : t.preOff, t8 === null ? null : fill(t.preT8, { v: `${this.fmt(t8)} °C` })].filter(Boolean).join(", "));
      [1, 2, 3, 4].forEach(i => { const z = this.num(`ZuluftStufe${i}`), a = this.num(`AbluftStufe${i}`), el = this.$(`lvs-${i}`);
        if (el) setText(el, z === null ? "" : `${this.fmt(z, 0)} / ${this.fmt(a, 0)} %`); });
      if (hasHours) {  // how long the fans ran at each level over the unit's life
        const hrs = [1, 2, 3, 4].map(n => this.num(`StundenStufe${n}`) || 0), sum = hrs.reduce((a, b) => a + b, 0);
        const bar = sum ? hrs.map((v, i) => `<i class="l${i + 1}" style="flex: ${v}"></i>`).join("") : "";
        const leg = sum ? hrs.map((v, i) => `<span><i class="lvl-k l${i + 1}"></i>${fill(t.levelShare, { l: i + 1 })} <b>${this.fmt(v / sum * 100, 0)} %</b></span>`).join("") : "";
        const lb = this.$("v-lvl"), ls = this.$("v-lvl-sum"); if (lb.innerHTML !== bar) lb.innerHTML = bar; if (ls.innerHTML !== leg) ls.innerHTML = leg;
      }
      const m = this.st("Betriebsart"); this.shadowRoot.querySelectorAll("#mode button").forEach(b => setAttr(b, "aria-pressed", !!m && b.dataset.o === m.state));
      this._swDraw("s-boost", "Intensivlueftung");
      const auto = (m && m.state === "eco_comfort") || (this.st("Intensivlueftung") || {}).state === "on";
      const lv = this.$("level"); if (lv) { lv.querySelectorAll("button").forEach(b => { b.disabled = auto; }); setHidden(this.$("level-note"), !auto); }
      if (this._levelSync) this._levelSync();
    });
  }
  // why the ventilation, the hot water or the cooling is as it is now (sensors "reason ..."): an automation at work as a box
  // with a way to its settings; the weekly schedule or who set it last as a quiet line; else nothing
  _whyDraw(kind) {
    const box = this.$("why"); if (!box) return;
    const W = this.t.why, st = this.st({ fan: "WarumLueftung", water: "WarumWarmwasser", cool: "WarumKuehlung" }[kind]), a = (st || {}).attributes || {}, r = st ? st.state : "";
    const lang = this._hass.language || undefined;
    const when = v => { if (!v || /^\d\d:\d\d$/.test(v)) return v || null;
      const d = new Date(v); if (isNaN(d)) return null;
      const hm = d.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" });
      return { hm, today: d.toDateString() === new Date().toDateString(), d: d.toLocaleDateString(lang, { day: "numeric", month: "short" }) }; };
    const clock = v => { const w = when(v); return !w || typeof w === "string" ? w : w.today ? w.hm : `${w.d}, ${w.hm}`; };
    const txt = W[kind][r], n = (v, d) => (typeof v === "number" ? this.fmt(v, d) : null);
    let html = "";
    if (kind === "fan" && r === "auto") {  // ECO comfort: what the unit measures against the limits set for it
      const lvl = this.num("IstLuefterstufe"), line = (key, limit, off, on, is) => {
        const v = this.num(key), g = this.num(limit);
        return v === null || v <= 0 || g === null ? "" : `<p>${esc(fill(is(v, g) ? on : off, { v: this.fmt(v, 0), g: this.fmt(g, 0) }))}</p>`;
      };
      if (lvl !== null) html = `<div class="why-box"><small>${W.title}</small><b>${esc(fill(txt.t, { l: this.fmt(lvl, 0) }))}</b>${line("CurrentCO2", "GrenzwertCO2", txt.co2, txt.co2Hi, (v, g) => v > g)}${
        line("LuftfeuchteRel", "GrenzwertFeuchte", txt.hum, txt.humLo, (v, g) => v < g)}<button class="link" data-sec="vent">${esc(fill(W.open, { s: this.t.s.vent }))}</button></div>`;
    } else if (txt) {
      const room = a.room === undefined ? null : (this._room(a.room) || {}).name || String(a.room + 1);
      const v = { r: room, h: n(a.humidity, 0), b: n(a.back, Number.isInteger(a.back) ? 0 : 1), i: n(a.inside, 1), o: n(a.outside, 1), u: clock(a.until), n: a.name,
        v: n(a.value, r === "price" ? 1 : 0), s: clock(a.since), l: n(a.limit, 0), m: n(a.margin, 1) };
      const facts = txt[1].split("|").filter(l => [...l.matchAll(/\{(\w)\}/g)].every(m => v[m[1]] !== null && v[m[1]] !== undefined));
      const sec = { mold: "mold", mold_air: "mold", night_cooling: "cooling", heat_protection: "cooling", party: "party", holiday: "holiday", quick: "quick", solar: kind === "cool" ? "pvcool" : "solar", price: "price",
        boost: "boost", legionella: a.kind === "plan" ? "legplan" : "legsun", dew_point: "cooldew" }[r];
      const there = sec === "quick" ? this._isAdmin() : SETTINGS.some(x => x.id === sec && x.rows.some(w => this.id(w[1])));  // the settings tab may not be built yet
      html = `<div class="why-box"><small>${W.title}</small><b>${esc(fill(txt[0], v))}</b>${facts.map(l => `<p>${esc(fill(l, v))}</p>`).join("")}${there
        ? `<button class="link" data-sec="${sec}">${esc(fill(W.open, { s: sec === "quick" ? this.t.qa.title : this.t.s[sec] }))}</button>` : ""}</div>`;
    } else if (r === "schedule" && a.until) html = `<p class="why-line">${esc(fill(W.schedule, { u: a.until }))}</p>`;
    else if (r === "set" && kind !== "cool") {
      const w = when(a.at);
      if (w) html = `<p class="why-line">${esc(fill(a.source === "ha" ? W.ha : W.other, { w: w.today ? fill(W.at, { t: w.hm }) : fill(W.day, { d: w.d, t: w.hm }) }))}</p>`;
    }
    box.pxHtml = html; setHidden(box, !html);
    if (!box.onclick) box.onclick = e => { const b = e.target.closest("[data-sec]"); if (b) { this._closeSheet(); this._openSetting(b.dataset.sec); } };
  }
  _wireLevel() {  // four buttons, one per level: a tap chooses it (nothing to drag by accident)
    const lv = this.$("level"), buttons = [...lv.querySelectorAll("button")];
    const shownLevel = () => this.num("IstLuefterstufe") ?? this.num("Luefterstufe");
    let chosen = null;
    const mark = n => buttons.forEach(b => setAttr(b, "aria-pressed", +b.dataset.n === n));
    buttons.forEach(b => b.addEventListener("click", () => {
      const n = +b.dataset.n, back = chosen !== null && chosen !== n; chosen = n; mark(n);
      if (back || n !== this.num("Luefterstufe")) this.call("number", "set_value", { entity_id: this.id("Luefterstufe"), value: n }).catch(() => {
        chosen = null; mark(shownLevel());  // back to what the unit has
      });
    }));
    this._levelSync = () => {  // follows the unit, except while a choice is on its way
      const cur = shownLevel(); if (cur === null) return;
      if (chosen !== null && cur !== chosen) return;
      chosen = null; mark(cur);
    };
    this._levelSync();
  }
  // ---------- the heat pump: its values as gauges, and how it ran today ----------
  // key, label, unit, scale from/to, usual range from/to, decimals; the usual ranges include what real units show while heating
  // (up to 5.800 rpm, 750 W, hot gas 89 °C, 1.9 bar at the evaporator)
  _hpGauges() {
    const h = this.t.hps, t12 = this.num("T12VorKondensator"), t1 = this.num("T1Zuluft"), cooling = (this.st("AktuellerBetrieb") || {}).state === "cooling";
    const step = t12 !== null && t1 !== null ? t1 - t12 : null, load = this.num("KompressorLeistung"), out = this.num("T4Fortluft");
    return [
      { k: "DrehzahlKompressor", n: h.comp, u: this.t.dk.rpm, lo: 0, hi: 6500, a: 2000, b: 6000, d: 0, v: this.num("DrehzahlKompressor"), s: load === null ? "" : fill(h.load, { n: this.fmt(load, 0) }) },
      { k: "LeistungKompressor", n: h.power, u: "W", lo: 0, hi: 1200, a: 250, b: 900, d: 0, v: this.num("LeistungKompressor"), s: h.powerSub },
      { k: "T1Zuluft", n: cooling ? h.cooler : h.warmer, u: "K", lo: 0, hi: 35, a: 8, b: 30, d: 1, v: step === null ? null : Math.abs(step),
        s: step === null ? "" : `${this.fmt(t12)} → ${this.fmt(t1)} °C` },
      { k: "T13Kompressor", n: h.hot, u: "°C", lo: 20, hi: 110, a: 50, b: 95, d: 1, v: this.num("T13Kompressor"), s: h.hotSub },
      { k: "T11Sauggas", n: h.suc, u: "°C", lo: -15, hi: 25, a: -10, b: 15, d: 1, v: this.num("T11Sauggas"),
        s: this.num("UeberhitzungIst") === null ? h.sucSub : fill(h.sucSh, { v: this.fmt(this.num("UeberhitzungIst"), 1) }) },
      { k: "DruckVerdampfer", n: h.p, u: "bar", lo: 0, hi: 8, a: 1.5, b: 5, d: 1, v: this.num("DruckVerdampfer"), s: out === null ? "" : fill(h.pSub, { v: `${this.fmt(out)} °C` }) },
    ].filter(g => g.v !== null && this.id(g.k));
  }
  _sheetHeatPump(from) {
    const t = this.t, h = t.hps, A0 = -210, A1 = 30;
    const pt = (a, r) => [80 + r * Math.cos(a * Math.PI / 180), 80 + r * Math.sin(a * Math.PI / 180)];
    const arc = (f, to, r) => { const [x0, y0] = pt(f, r), [x1, y1] = pt(to, r); return `M${x0.toFixed(1)} ${y0.toFixed(1)} A${r} ${r} 0 ${to - f > 180 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`; };
    const ang = (g, x) => A0 + (clamp(x, g.lo, g.hi) - g.lo) / (g.hi - g.lo) * (A1 - A0);
    const ticks = Array.from({ length: 9 }, (_, i) => { const a = A0 + i * 30, [x0, y0] = pt(a, 60), [x1, y1] = pt(a, i % 2 ? 55 : 52);
      return `<line class="tk" x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${y1.toFixed(1)}"/>`; }).join("");
    const gauges = this._hpGauges(), first = g => !["T11Sauggas", "DruckVerdampfer"].includes(g.k);  // the refrigerant's low side: folded away
    const dials = list => `<div class="hpg">${list.map(g => `<button data-k="${g.k}" id="hpg-${g.k}" aria-label="${esc(g.n)}"><svg viewBox="0 0 160 126" aria-hidden="true">
        <path class="tr" d="${arc(A0, A1, 66)}"/><path class="ok" d="${arc(ang(g, g.a), ang(g, g.b), 66)}"/>${ticks}
        <line class="nd" x1="80" y1="80" x2="80" y2="30"/><circle class="hub" cx="80" cy="80" r="6"/>
        <text class="ends" x="18" y="123">${this.fmt(g.lo, 0)}</text><text class="ends" x="142" y="123" text-anchor="end">${this.fmt(g.hi, 0)}</text></svg>
        <span class="v num"></span><span class="n">${esc(g.n)}</span><span class="s"></span></button>`).join("")}</div>`;
    const fold = (id, title, body) => `<details class="hps-more" id="${id}"><summary><span>${title}</span><b class="num"></b></summary>${body}</details>`;
    this._openSheet(`<h3>${t.heatPump}</h3><p class="sub" id="hps-sub"></p><div class="why" id="why" hidden></div>
      ${dials(gauges.filter(first))}
      <div class="hps-h">${h.today}</div>
      <svg class="hpd" viewBox="0 0 680 158" id="hpd" aria-hidden="true"></svg>
      <div class="hps-sum" id="hps-sum"></div>
      <div class="hps-folds">${fold("hps-eff", h.eff, `<div class="hps-sum" id="hps-heat"></div><div class="hps-h">${h.curve}</div>
        <svg class="hpd cop" viewBox="0 0 680 236" id="hp-cop" role="img" aria-label="${h.curve}"></svg><p class="hps-note" id="hp-cop-note"></p>`)}
      ${this.st("Vereisung") ? fold("hps-thaw", h.defrost, `<div class="hps-ice" id="hps-ice" data-k="Vereisung" role="button" tabindex="0">
        <div class="hps-ice-top"><span>${h.ice}</span><b class="num" id="hps-ice-v">–</b></div><div class="hps-ice-bar"><i id="hps-ice-bar"></i></div>
        <p class="hint" id="hps-ice-sub"></p></div><p class="hint" id="hps-ice-set"></p>
        <div class="hps-h">${h.thaw.t}</div><svg class="hpd cop thaw" viewBox="0 0 680 236" id="hp-thaw" role="img" aria-label="${h.thaw.t}"></svg>
        <p class="hps-note" id="hp-thaw-note"></p>`) : ""}
      ${this.st("KompressorLaufJeStart") || this.id("StundenKompressorHeizen") ? fold("hps-run", h.running, `${this.st("KompressorLaufJeStart") ? `<div class="hps-h">${h.rp.t}</div><svg class="hpd cop runs" viewBox="0 0 680 236" id="hp-runs" role="img" aria-label="${h.rp.t}"></svg>
        <p class="hps-note" id="hp-runs-note"></p>` : ""}${this.id("StundenKompressorHeizen") ? `<div class="hps-h">${h.hrs.t}</div><div class="hps-sum" id="hps-hrs"></div>` : ""}`) : ""}
      ${gauges.some(g => !first(g)) ? fold("hps-circ", t.tl.groups.circ, dials(gauges.filter(g => !first(g)))) : ""}</div>
      <p class="hint" style="margin-top: 14px">${h.note}</p><div class="links"><button class="link" id="hps-tl">${t.tl.open}</button></div>`, from, () => {
      this.$("hps-tl").addEventListener("click", () => this._sheetTimeline(from));
      this.$("sheet-body").querySelectorAll(".hpg button").forEach(b => b.addEventListener("click", () => { const id = this.id(b.dataset.k); if (id) this._history(id, from); }));
      const ice = this.$("hps-ice"), iceOpen = () => { const id = this.id("Vereisung"); if (id) this._history(id, from); };  // the icing over the day
      if (ice) { ice.addEventListener("click", iceOpen); ice.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); iceOpen(); } }); }
      this._hpDay = null; this._hpFetch(); this._hpCircOpen = false;
    }, () => {
      this._whyDraw("cool");
      const runs = (this.num("DrehzahlKompressor") || 0) > 0, list = this._hpGauges();
      let off = null;
      for (const g of list) {
        const b = this.$(`hpg-${g.k}`); if (!b) continue;
        const out = runs && (g.v < g.a || g.v > g.b); if (out && !off) off = { g, high: g.v > g.b };
        setAttr(b, "class", runs ? (out ? "out" : "") : "idle");
        const nd = b.querySelector(".nd"); setAttr(nd, "style", `transform: rotate(${(ang(g, g.v) + 90).toFixed(1)}deg)`);
        const v = b.querySelector(".v"); const html = `${this.fmt(g.v, g.d)} <small>${g.u}</small>`; if (v.innerHTML !== html) v.innerHTML = html;
        setText(b.querySelector(".s"), g.s);
      }
      const cooling = (this.st("AktuellerBetrieb") || {}).state === "cooling";
      setText(this.$("hps-sub"), !runs ? h.idle : `${cooling ? t.hpCools : t.hpHeats}, ${off ? fill(off.high ? h.high : h.low, { n: off.g.n }) : h.ok}`);
      if (off && !first(off.g) && !this._hpCircOpen) { this._hpCircOpen = true; this.$("hps-circ").open = true; }  // out of range: not hidden behind a fold
      const side = (id, txt) => { const el = this.$(id); if (el) setText(el.querySelector("summary b"), txt); };
      const cop = this.num("COPWaermepumpeHeute"), ice = this.num("Vereisung");
      side("hps-eff", cop === null ? "" : `COP ${this.fmt(cop, 1)}`); side("hps-thaw", ice === null ? "" : `${h.ice} ${this.fmt(ice, 0)} %`);
      this._hpHeat();
      this._hpIce();
      this._hpThaw();
      this._hpRuns();
      this._hpHours();
      this._hpDraw();
    });
  }
  // ---------- health check: every reading with a guide range as a traffic light ----------
  _health() {
    const H = this.t.hc, n = k => this.num(k), f = (v, d = 0) => this.fmt(v, d), out = [];
    const add = (k, def, lvl, value, note = "") => out.push({ k, name: def[0], lvl, value, note });
    const runs = (n("DrehzahlKompressor") || 0) > 0, heating = runs && (this.st("AktuellerBetrieb") || {}).state !== "cooling";
    const fault = this.st("Stoerung");
    if (fault) add("Stoerung", H.fault, fault.state === "on" ? "bad" : "ok", fault.state === "on" ? H.fault[2] : H.fault[1]);
    const fl = this.hours("FilterRestStunden"), stop = n("FilterAbschaltungTage");
    if (fl !== null) add("FilterRestStunden", H.filter, stop !== null ? (stop <= 7 ? "bad" : "warn") : fl <= 30 * 24 ? "warn" : "ok",
      stop !== null ? fill(H.filter[3], { n: f(stop) }) : fill(H.filter[1], { n: f(Math.round(fl / 24)) }), stop === null && fl <= 30 * 24 ? H.filter[2] : "");
    const sh = n("UeberhitzungIst"), shs = n("UeberhitzungSoll");
    if (sh !== null && shs !== null) { const far = this._shFar(), long = far && this._shSince && Date.now() - this._shSince > 30 * 60000;
      add("UeberhitzungIst", H.sh, far === null ? "off" : long ? "warn" : "ok", far === null ? H.off : fill(H.sh[1], { v: f(sh, 1), s: f(shs, 1) }),
        far === null ? H.sh[3] : long ? H.sh[2] : far ? H.sh[4] : ""); }
    const th = n("AbtauenStartsHeute"), run = n("KompressorLaufzeitHeute");
    if (th !== null && run !== null) { const often = run >= 3 && th / run > 1.5;  // more than every 40 minutes of running
      add("AbtauenStartsHeute", H.thaw, often ? "warn" : "ok", fill(H.thaw[1], { n: f(th), h: f(run, 1) }), often ? H.thaw[2] : ""); }
    const ice = n("Vereisung");
    if (ice !== null) add("Vereisung", H.ice, !heating ? "off" : ice >= 110 && !this.swOn("Abtauen") ? "warn" : "ok", heating ? fill(H.ice[1], { n: f(ice) }) : H.off,
      heating && ice >= 110 && !this.swOn("Abtauen") ? H.ice[2] : "");
    const rec = n("Waermerueckgewinnung"), rw = n("WaermerueckgewinnungWoche"), rb = n("WaermerueckgewinnungBest");
    if (rec !== null || rw !== null) { const drop = rw !== null && rb !== null && rb - rw >= 5;
      add("Waermerueckgewinnung", H.rec, drop ? "warn" : "ok", fill(H.rec[1], { n: f(rec ?? rw) }), drop ? fill(H.rec[2], { a: f(rw), b: f(rb) }) : ""); }
    const fa = n("DrehzahlZuluft"), fb = n("DrehzahlAbluft");
    if (fa && fb) { const apart = Math.abs(fa - fb) / Math.max(fa, fb) * 100;
      add("DrehzahlZuluft", H.fans, apart >= 15 ? "warn" : "ok", fill(H.fans[1], { a: f(fa), b: f(fb) }), apart >= 15 ? fill(H.fans[2], { n: f(apart) }) : ""); }
    const st = n("KompressorStartsHeute");
    if (st !== null) add("KompressorStartsHeute", H.starts, st >= 30 ? "bad" : st >= 20 ? "warn" : "ok", fill(H.starts[1], { n: f(st) }), st >= 30 ? H.starts[2] : st >= 20 ? H.starts[3] : "");
    const hum = n("LuftfeuchteRel");
    const dry = hum && hum < Math.min(n("GrenzwertFeuchte") ?? 40, 40) - 3;  // as the notice
    if (hum) add("LuftfeuchteRel", H.hum, dry || hum > 65 ? "warn" : "ok", fill(H.hum[1], { n: f(hum) }), dry ? H.hum[2] : hum > 65 ? H.hum[3] : "");
    const leg = this.hours("T300LegionellenZaehler");
    const legOff = (this.st("LegionellenPruefung") || {}).state === "off";
    if (leg !== null) add("T300LegionellenZaehler", H.leg, legOff ? "off" : leg > 7 * 24 ? "warn" : "ok", fill(H.leg[1], { n: f(leg / 24) }), legOff ? H.leg[3] : leg > 7 * 24 ? H.leg[2] : "");
    // the filters by the fans: at the same level they turn faster as the filters fill (against this unit's best week)
    if (this.id("LuefterAnstieg")) { const rise = n("LuefterAnstieg");
      add("LuefterAnstieg", H.fanRise, rise === null ? "off" : rise >= 8 ? "warn" : "ok", rise === null ? H.off : fill(H.fanRise[1], { n: f(Math.max(0, rise), 1) }),
        rise === null ? H.fanRise[3] : rise >= 8 ? H.fanRise[2] : ""); }
    const drift = n("UhrAbweichung");
    if (drift !== null) add("UhrAbweichung", H.clock, Math.abs(drift) >= 10 ? "warn" : "ok", Math.abs(drift) >= 10 ? fill(H.clock[2], { n: f(Math.abs(drift)) }) : H.clock[1]);
    const ev = n("T300Verdampfer");
    if (ev !== null) add("T300Verdampfer", H.t300, (this._iceSince && Date.now() - this._iceSince > 30 * 60000) ? "warn" : "ok", fill(H.t300[1], { n: f(ev, 1) }),
      this._iceSince && Date.now() - this._iceSince > 30 * 60000 ? H.t300[2] : "");
    // warnings of the notices bar without a reading of their own here (mould, a panel without effect, the bypass ...)
    for (const w of this._alerts || []) if (ALERT_POINTS.includes(w.k)) out.push({ k: "", al: w.k, name: w.text, lvl: "warn", value: "", note: "" });
    return out;
  }
  // the superheat more than 3 K from its target; null while it says nothing: standing, cooling, defrosting, or the unit's
  // placeholder for "no target" (300 K)
  _shFar() {
    const v = this.num("UeberhitzungIst"), s = this.num("UeberhitzungSoll");
    if (v === null || s === null || s > 50 || !(this.num("DrehzahlKompressor") > 0) || (this.st("AktuellerBetrieb") || {}).state === "cooling" || this.swOn("Abtauen")) return null;
    return Math.abs(v - s) > 3;
  }
  // several units: each with whether something should be checked there (as its own health check counts), a tap opens its page
  _unitState(path) {
    const u = this._asUnit(path), H = this.t.hc, N = this.t.un;
    if (u._lastAnswer().gone) return { lvl: "off", text: N.gone };
    const list = u._health(), n = list.filter(c => c.lvl === "warn" || c.lvl === "bad").length;
    if (!list.length) return { lvl: "off", text: N.gone };
    if ((u.st("Stoerung") || {}).state === "on") return { lvl: "bad", text: this.t.fault };
    return n ? { lvl: list.some(c => c.lvl === "bad") ? "bad" : "warn", text: n === 1 ? H.warn1 : fill(H.warn, { n }) } : { lvl: "ok", text: this.t.ok };
  }
  _sheetUnits(from) {
    const N = this.t.un;
    this._openSheet(`<h3>${N.title}</h3><p class="sub">${N.sub}</p><div class="hc-list" id="un-list"></div>`, from, () => {
      this.$("un-list").addEventListener("click", ev => {
        const b = ev.target.closest(".un-row"); if (!b) return;
        this._closeSheet();
        if (b.dataset.p === this._panelPath) return;
        history.pushState(null, "", `/${b.dataset.p}`);
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
      });
    }, () => {
      this.$("un-list").pxHtml = this._unitPages.map(p => {
        const c = this._hass.panels[p].config, s = this._unitState(p), here = p === this._panelPath;
        return `<button class="hc-row un-row ${s.lvl}" data-p="${esc(p)}"${here ? ' aria-current="page"' : ""}><i class="led ${s.lvl}" aria-hidden="true"></i>
          <span class="hc-n">${esc(c.unit || "Proxon")}${here ? `<small>${N.here}</small>` : ""}</span><b>${esc(s.text)}</b></button>`; }).join("");
    });
  }
  _sheetHealth(from) {
    const H = this.t.hc;
    this._openSheet(`<h3>${H.title}</h3><p class="sub" id="hc-sub"></p><div class="hc-list" id="hc-list"></div><p class="hint">${H.hint}</p>`, from, () => {
      this.$("hc-list").addEventListener("click", ev => { const b = ev.target.closest(".hc-row"); if (!b) return;
        const al = b.dataset.al && (this._alerts || []).find(a => a.k === b.dataset.al), id = this.id(b.dataset.k);
        if (al) { if (al.k !== "panel") this._closeSheet(); al.go(from); } else if (id) this._history(id, from); });
    }, () => {
      const list = this._health(), warn = list.filter(c => c.lvl === "warn" || c.lvl === "bad").length;
      setText(this.$("hc-sub"), warn ? (warn === 1 ? H.warn1 : fill(H.warn, { n: warn })) : H.ok);
      const order = { bad: 0, warn: 1, ok: 2, off: 3 };
      const html = [...list].sort((a, b) => order[a.lvl] - order[b.lvl]).map(c => `<button class="hc-row ${c.lvl}" data-k="${c.k}"${c.al ? ` data-al="${c.al}"` : ""}><i class="led" aria-hidden="true"></i>
        <span class="hc-n">${esc(c.name)}${c.note ? `<small>${esc(c.note)}</small>` : ""}</span><b class="num">${esc(c.value)}</b></button>`).join("");
      const box = this.$("hc-list"); if (box.innerHTML !== html) box.innerHTML = html;
    });
  }
  // defrosts per day over the day's outdoor average (the days the integration counted), and what they cost
  _hpThaw() {
    const svg = this.$("hp-thaw"), note = this.$("hp-thaw-note"); if (!svg) return;
    const h = this.t.hps, T = h.thaw, attrs = (this.st("COPWaermepumpeHeute") || {}).attributes || {};
    const days = (Array.isArray(attrs.days) ? attrs.days : []).filter(p => Number.isFinite(p.t) && Number.isFinite(p.thaw)), today = attrs.today || null;
    const top = Math.max(12, ...days.map(p => p.thaw), today && Number.isFinite(today.thaw) ? today.thaw : 0);
    const step = top > 24 ? 10 : top > 12 ? 4 : 2, max = Math.ceil(top / step) * step;
    const X0 = 48, X1 = 660, Y0 = 14, Y1 = 196, x = t => X0 + (clamp(t, -15, 15) + 15) / 30 * (X1 - X0), y = c => Y1 - clamp(c, 0, max) / max * (Y1 - Y0);
    let g = "";
    for (let c = 0; c <= max; c += step) g += `<line class="grid" x1="${X0}" y1="${y(c)}" x2="${X1}" y2="${y(c)}"/><text x="${X0 - 8}" y="${y(c)}" text-anchor="end" dominant-baseline="central">${c}</text>`;
    for (let t = -15; t <= 15; t += 5) g += `<text x="${x(t)}" y="${Y1 + 14}" text-anchor="middle" dominant-baseline="hanging">${this.fmt(t, 0)}°</text>`;
    const tip = p => `${this.fmt(p.t, 1)} °C, ${this.fmt(p.thaw, 0)} ${T.y}${Number.isFinite(p.thaw_kwh) ? `, ${this.fmt(p.thaw_kwh, 2)} kWh` : ""}`;
    const dots = days.map(p => `<circle class="pt" cx="${x(p.t).toFixed(1)}" cy="${y(p.thaw).toFixed(1)}" r="4.5"><title>${esc(p.d)}: ${tip(p)}</title></circle>`).join("");
    const now = today && Number.isFinite(today.t) && Number.isFinite(today.thaw)
      ? `<circle class="pt now" cx="${x(today.t).toFixed(1)}" cy="${y(today.thaw).toFixed(1)}" r="5.5"><title>${h.now}: ${tip(today)}</title></circle>` : "";
    const html = `${g}${dots}${now}`;
    if (svg.innerHTML !== html) svg.innerHTML = html;
    const last = days.slice(-7), avg = k => last.length ? last.reduce((a, p) => a + (Number.isFinite(p[k]) ? p[k] : 0), 0) / last.length : null;
    const ct = last.filter(p => Number.isFinite(p.thaw_ct)), cost = ct.length ? ct.reduce((a, p) => a + p.thaw_ct, 0) / ct.length / 100 : null;
    setText(note, !last.length ? T.empty : fill(T.note, { n: days.length, a: this.fmt(avg("thaw"), 1), k: this.fmt(avg("thaw_kwh"), 2),
      c: cost === null ? "" : fill(T.cost, { v: this._money(cost) }) }));
  }
  // how it runs by outdoor temperature (the sensor "run per start"): a bar per 2 degrees, the hours it runs a day, its starts above
  _hpRuns() {
    const svg = this.$("hp-runs"), note = this.$("hp-runs-note"); if (!svg) return;
    const R = this.t.hps.rp, a = (this.st("KompressorLaufJeStart") || {}).attributes || {}, list = (Array.isArray(a.classes) ? a.classes : []).filter(c => Number.isFinite(c.t));
    svg.toggleAttribute("hidden", !list.length); if (!list.length) { setText(note, R.empty); return; }
    const X0 = 48, X1 = 660, Y0 = 26, Y1 = 196, lo = list[0].t, n = (list[list.length - 1].t - lo) / 2 + 1, w = Math.min(90, (X1 - X0) / n);
    const x = t => X0 + (t - lo) / 2 * w, y = h => Y1 - h / 24 * (Y1 - Y0), every = Math.ceil(44 / w);
    let g = "";
    for (let h = 0; h <= 24; h += 6) g += `<line class="grid" x1="${X0}" y1="${y(h)}" x2="${X1}" y2="${y(h)}"/><text x="${X0 - 8}" y="${y(h)}" text-anchor="end" dominant-baseline="central">${h}</text>`;
    for (let i = 0; i <= n; i += every) g += `<text x="${x(lo + 2 * i).toFixed(1)}" y="${Y1 + 14}" text-anchor="middle" dominant-baseline="hanging">${this.fmt(lo + 2 * i, 0)}°</text>`;
    const bars = list.map(c => { const h = c.share * 0.24, top = y(h);
      const tip = fill(R.tip, { a: this.fmt(c.t, 0), b: this.fmt(c.t + 2, 0), h: this.fmt(h, 1), n: this.fmt(c.per_day, c.per_day < 10 ? 1 : 0), r: c.run_min ? fill(R.run, { m: this.fmt(c.run_min, 0) }) : "" });
      return `<g><title>${esc(tip)}</title><rect class="bar" x="${(x(c.t) + 2).toFixed(1)}" y="${top.toFixed(1)}" width="${(w - 4).toFixed(1)}" height="${(Y1 - top).toFixed(1)}" rx="3"/>
        <text class="n" x="${(x(c.t) + w / 2).toFixed(1)}" y="${(top - 6).toFixed(1)}" text-anchor="middle">${this.fmt(c.per_day, 0)}</text></g>`; }).join("");
    const html = `${g}${bars}`;
    if (svg.innerHTML !== html) svg.innerHTML = html;
    setText(note, [Number.isFinite(a.through_below) ? fill(R.through, { t: this.fmt(a.through_below, 0) }) : "", Number.isFinite(a.short_from) ? fill(R.short, { t: this.fmt(a.short_from, 0) }) : "", fill(R.mid, { n: a.days || 0 })].filter(Boolean).join(" "));
  }
  // the unit's lifetime counters: heating, cooling, defrosting (with its share of the heating), preheater
  _hpHours() {
    const el = this.$("hps-hrs"); if (!el) return;
    const r = this.t.hps.hrs, hh = k => this.num(k), f = v => `${this.fmt(v, 0)} h`;
    const heat = hh("StundenKompressorHeizen"), cool = hh("StundenKompressorKuehlen"), thaw = hh("StundenAbtauen"), pre = hh("StundenVorwaerme");
    const html = [heat === null ? null : `${r.heat} <b>${f(heat)}</b>`, cool === null || !this.id("StundenKompressorKuehlen") ? null : `${r.cool} <b>${f(cool)}</b>`,
      thaw === null ? null : `${r.thaw} <b>${f(thaw)}</b>${heat ? `${GAP}${fill(r.share, { p: this.fmt(thaw / heat * 100, 1) })}` : ""}`,
      pre ? `${r.pre} <b>${f(pre)}</b>` : null].filter(Boolean).map(x => `<span>${x}</span>`).join("");
    if (el.innerHTML !== html) el.innerHTML = html;
  }
  // the evaporator's ice: its air pressure difference against the threshold where a defrost starts, and the unit's settings
  _hpIce() {
    const box = this.$("hps-ice"); if (!box) return;
    const h = this.t.hps, ice = this.num("Vereisung"), p = this.num("AbtauDruck"), lim = this.num("AbtauSchwelle"), deg = k => { const v = this.num(k); return v === null ? "–" : `${this.fmt(v, 1)} °C`; };
    setText(this.$("hps-ice-v"), ice === null ? "–" : `${this.fmt(ice, 0)} %`);
    setAttr(this.$("hps-ice-bar"), "style", `transform: scaleX(${(clamp(ice || 0, 0, 100) / 100).toFixed(3)})`);
    box.classList.toggle("high", (ice || 0) >= 80);
    setText(this.$("hps-ice-sub"), p === null || lim === null ? "" : fill(h.iceSub, { p: this.fmt(p, 1), s: this.fmt(lim, 1) }));
    const a = this.num("AbtauStartDruck20"), b = this.num("AbtauStartDruck80"), m = this.num("AbtauSperrzeit"), c = this.num("AbtauKompressorLeistung"), zmax = this.num("ZuluftMaxTemperatur");
    setText(this.$("hps-ice-set"), [a !== null && b !== null ? fill(h.iceSet, { a: this.fmt(a, 0), b: this.fmt(b, 0), t: deg("AbtauEndeTemperatur"), m: this.fmt(m, 0), c: this.fmt(c, 0) }) : null,
      zmax !== null ? fill(h.supplyMax, { t: deg("ZuluftMaxTemperatur") }) : null].filter(Boolean).join(", "));
  }
  // where the supply air's heat comes from: heat exchanger and heat pump now and today, COP (heat.py)
  _hpHeat() {
    const el = this.$("hps-heat"); if (!el) return;
    const h = this.t.hps, kw = w => `${this.fmt(w / 1000, 1)} kW`, kwh = v => `${this.fmt(v, v >= 10 ? 0 : 1)} kWh`;
    const hx = this.num("WaermeleistungWaermetauscher"), hp = this.num("WaermeleistungWaermepumpe"), share = this.num("AnteilWaermetauscher");
    const cop = this.num("COPWaermepumpe"), copAll = this.num("COPGesamt"), flow = this.num("LuftmengeAktuell");
    const dHp = this.num("WaermeWaermepumpeHeute"), dHx = this.num("WaermeWaermetauscherHeute"), dCop = this.num("COPWaermepumpeHeute");
    const est = !!((this.st("LuftmengeAktuell") || {}).attributes || {}).estimated;
    const price = this.num("WaermepreisHeute"), cmp = ((this.st("WaermepreisHeute") || {}).attributes || {}).compare || null;
    const parts = [
      hx === null ? null : `${h.hx} <b>${kw(hx)}</b>`, hp === null ? null : `${h.hpHeat} <b>${kw(hp)}</b>`,
      share === null ? null : `${h.fromHx} <b>${this.fmt(share, 0)} %</b>`,
      cop === null ? null : `${h.cop} <b>${this.fmt(cop, 1)}</b>`, copAll === null ? null : `${h.copAll} <b>${this.fmt(copAll, 1)}</b>`,
      dHp === null ? null : `${h.todayHeat} <b>${kwh(dHp + (dHx || 0))}</b>`, dCop === null ? null : `${h.copDay} <b>${this.fmt(dCop, 1)}</b>`,
      price === null ? null : `${h.price} <b>${this.fmt(price, 1)} ct/kWh</b>${cmp ? ` <span class="cmp">${fill(h.compare, { v: this.fmt(cmp, 1) })}</span>` : ""}`,
    ].filter(Boolean);
    const note = flow !== null ? `<span class="hps-note">${fill(est ? h.flowEst : h.flow, { v: this.fmt(flow, 0) })}</span>` : "";
    const html = parts.map(p => `<span>${p}</span>`).join("") + note;
    if (el.innerHTML !== html) el.innerHTML = html;
    this._hpCop();
  }
  // the COP curve: this unit's days (outdoor average, COP of the whole unit) over the datasheet's curves (read off the
  // FWT 2 datasheet, "COP-Gesamt-Unit" at 320 m³/h, by compressor speed)
  _hpCop() {
    const svg = this.$("hp-cop"), note = this.$("hp-cop-note"); if (!svg) return;
    const h = this.t.hps, attrs = (this.st("COPWaermepumpeHeute") || {}).attributes || {};
    const days = Array.isArray(attrs.days) ? attrs.days : [], today = attrs.today || null;
    const X0 = 48, X1 = 660, Y0 = 14, Y1 = 196, x = t => X0 + (clamp(t, -15, 15) + 15) / 30 * (X1 - X0), y = c => Y1 - clamp(c, 0, 10) / 10 * (Y1 - Y0);
    let g = "";
    for (let c = 0; c <= 10; c += 2) g += `<line class="grid" x1="${X0}" y1="${y(c)}" x2="${X1}" y2="${y(c)}"/><text x="${X0 - 8}" y="${y(c)}" text-anchor="end" dominant-baseline="central">${c}</text>`;
    for (let t = -15; t <= 15; t += 5) g += `<text x="${x(t)}" y="${Y1 + 14}" text-anchor="middle" dominant-baseline="hanging">${this.fmt(t, 0)}°</text>`;
    const line = pts => pts.map(([t, c], i) => `${i ? "L" : "M"}${x(t).toFixed(1)} ${y(c).toFixed(1)}`).join(" ");
    const sheet = DATASHEET_COP.map(([rpm, pts]) => { const [lt, lc] = pts[pts.length - 1];
      return `<path class="ds" d="${line(pts)}"/><text class="ds-l" x="${x(lt) - 2}" y="${y(lc) - 7}" text-anchor="end">${this.fmt(rpm, 0)}</text>`; }).join("");
    const dots = days.filter(p => Number.isFinite(p.t) && Number.isFinite(p.cop))
      .map(p => `<circle class="pt" cx="${x(p.t).toFixed(1)}" cy="${y(p.cop).toFixed(1)}" r="4.5"><title>${esc(p.d)}: ${this.fmt(p.t, 1)} °C, COP ${this.fmt(p.cop, 1)}</title></circle>`).join("");
    const now = today && Number.isFinite(today.t) && Number.isFinite(today.cop)
      ? `<circle class="pt now" cx="${x(today.t).toFixed(1)}" cy="${y(today.cop).toFixed(1)}" r="5.5"><title>${h.now}: ${this.fmt(today.t, 1)} °C, COP ${this.fmt(today.cop, 1)}</title></circle>` : "";
    const html = `${g}${sheet}${dots}${now}`;
    if (svg.innerHTML !== html) svg.innerHTML = html;
    const n = days.filter(p => Number.isFinite(p.cop)).length;
    setText(note, n || now ? fill(h.curveNote, { n }) : h.curveEmpty);
  }
  // today's history of the compressor's speed (Home Assistant's recorder); read on opening and every few minutes
  _hpFetch() {
    const id = this.id("DrehzahlKompressor"); if (!id || !this._hass.callWS) { this._hpDay = { runs: [], none: true }; this._hpDraw(); return; }
    const start = new Date(); start.setHours(0, 0, 0, 0);
    const thawId = this.id("Abtauen");  // the defrosts, drawn over the runs
    this._hass.callWS({ type: "history/history_during_period", start_time: start.toISOString(), entity_ids: thawId ? [id, thawId] : [id], minimal_response: true, no_attributes: true, significant_changes_only: false })
      .then(res => {
        const at = r => ((r.lu ?? r.last_updated_ts ?? 0) * 1000) || Date.parse(r.last_updated || r.lu);
        const rows = (res && res[id]) || [], pts = rows.map(r => [at(r), parseFloat(r.s ?? r.state)]).filter(([t]) => Number.isFinite(t));
        const thaw = ((thawId && res && res[thawId]) || []).map(r => [at(r), (r.s ?? r.state) === "on"]).filter(([t]) => Number.isFinite(t));
        this._hpDay = { start: start.getTime(), pts, thaw, none: !pts.length }; this._hpDraw();
      }, () => { this._hpDay = { none: true, pts: [] }; this._hpDraw(); });
    clearTimeout(this._hpTimer); this._hpTimer = setTimeout(() => { if (this._sheetRefresh && this.$("hpd")) this._hpFetch(); }, 300000);
  }
  _hpDraw() {
    const svg = this.$("hpd"), sum = this.$("hps-sum"); if (!svg || !sum) return;
    const h = this.t.hps, day = this._hpDay, W = 640, X0 = 20, now = Date.now();
    const start = day && day.start ? day.start : new Date().setHours(0, 0, 0, 0), x = at => X0 + clamp((at - start) / 864e5, 0, 1) * W;
    let bars = "", path = "", longest = 0;
    if (day && day.pts && day.pts.length) {
      const pts = [...day.pts, [now, (this.num("DrehzahlKompressor") || 0)]];
      let runFrom = null;
      pts.forEach(([at, v], i) => {
        const on = Number.isFinite(v) && v > 0, y = 108 - clamp((v - 2000) / 4500, 0, 1) * 86;
        if (on && runFrom === null) { runFrom = at; path += `M${x(at).toFixed(1)} 108 L${x(at).toFixed(1)} ${y.toFixed(1)} `; }
        else if (on) path += `L${x(at).toFixed(1)} ${y.toFixed(1)} `;
        const next = pts[i + 1];
        if (runFrom !== null && (!on || !next)) {
          const end = on ? at : at; longest = Math.max(longest, end - runFrom);
          bars += `<rect class="bar" x="${x(runFrom).toFixed(1)}" y="112" width="${Math.max(1.5, x(end) - x(runFrom)).toFixed(1)}" height="14" rx="2"/>`;
          path += `L${x(end).toFixed(1)} 108 `; runFrom = null;
        }
        if (on && next) path += `L${x(next[0]).toFixed(1)} ${y.toFixed(1)} `;
      });
    }
    // defrosting: a cold mark over the run (from on to the next off, or to now)
    const thaw = (day && day.thaw) || [];
    thaw.forEach(([at, on], i) => {
      if (!on) return;
      const end = i + 1 < thaw.length ? thaw[i + 1][0] : now;
      bars += `<rect class="thaw" x="${x(at).toFixed(1)}" y="112" width="${Math.max(2, x(end) - x(at)).toFixed(1)}" height="14" rx="1"/>`
        + `<circle class="thaw" cx="${((x(at) + x(end)) / 2).toFixed(1)}" cy="134" r="2.5"/>`;  // a dot below: a few minutes are only a sliver
    });
    const hours = [0, 6, 12, 18].map(hh => `<text x="${X0 + hh / 24 * W}" y="153">${hh}</text>`).join("") + `<text x="${X0 + W}" y="153" text-anchor="end">24</text>`;
    const html = `<line class="ax" x1="${X0}" y1="128" x2="${X0 + W}" y2="128"/>${hours}${bars}<path class="rpm" d="${path}"/>
      <line class="nowl" x1="${x(now).toFixed(1)}" y1="8" x2="${x(now).toFixed(1)}" y2="128"/><text ${x(now) > X0 + W - 40 ? `x="${(x(now) - 4).toFixed(1)}" text-anchor="end"` : `x="${(x(now) + 4).toFixed(1)}"`} y="18">${h.now}</text>
      ${day && day.none ? `<text x="${X0}" y="70">${h.noHist}</text>` : ""}`;
    if (svg.innerHTML !== html) svg.innerHTML = html;
    const dur = hrs => { const m = Math.round(hrs * 60); return m >= 60 ? fill(h.hm, { h: Math.floor(m / 60), m: m % 60 }) : fill(h.m, { m }); };
    const starts = this.num("KompressorStartsHeute"), run = this.hours("KompressorLaufzeitHeute"), kwh = this.num("EnergieKompressorHeute"), thaws = this.num("AbtauenStartsHeute");
    const thawH = this.hours("AbtauenLaufzeitHeute") || 0, thawKwh = this.num("AbtauenEnergieHeute");  // share: of the compressor's running time
    const parts = [starts === null ? null : `${h.starts} <b>${this.fmt(starts, 0)}</b>`, run === null ? null : `${h.run} <b>${dur(run)}</b>`,
      kwh === null ? null : `${h.energy} <b>${this.fmt(kwh, kwh >= 10 ? 1 : 2)} kWh</b>`, longest ? `${h.longest} <b>${dur(longest / 36e5)}</b>` : null,
      thaws ? `<span class="thaw-k">${h.defrost}</span> <b>${[`${this.fmt(thaws, 0)}×`, dur(thawH), fill(h.avg, { n: this.fmt(thawH * 60 / thaws, 1) }),
        !thawKwh ? null : `${this.fmt(thawKwh, thawKwh >= 10 ? 1 : 2)} kWh`,
        run ? fill(h.share, { n: this.fmt(Math.min(100, thawH / run * 100), 0) }) : null].filter(Boolean).join(", ")}</b>` : null].filter(Boolean);
    const s = parts.map(p => `<span>${p}</span>`).join(""); if (sum.innerHTML !== s) sum.innerHTML = s;
  }
  // the history of one value (a tap on a temperature, fan, chip …): its day as a curve (on/off values as bars), min, max and
  // average, a day back and forth; Home Assistant's own dialog one tap further. Text values go straight to Home Assistant.
  _history(id, from) {
    const st = this._hass.states[id];
    if (!st) return;
    const binary = id.startsWith("binary_sensor.") || id.startsWith("switch.");
    if (!binary && !Number.isFinite(parseFloat(st.state)) && !["unavailable", "unknown"].includes(st.state)) { this.moreInfo(id); return; }
    const h = this.t.hist, name = this._short(String(st.attributes.friendly_name || id));
    this._hs = { id, binary, day: 0, data: null };
    this._openSheet(`<h3>${esc(name)}</h3><p class="sub" id="hist-sub"></p>${this._hsHtml(id, name)}
      <button class="link" id="hs-ha">${h.ha}</button>`, from, () => {
      this.$("hs-ha").addEventListener("click", () => this.moreInfo(id));
      this._hsWire();
    }, () => {
      const s = this._hass.states[id];
      setText(this.$("hist-sub"), s ? this._said(s) : "");
      if (this._hs && this._hs.day === 0) this._hsDraw();
    });
  }
  // the day chart with its day keys and summary: in the history sheet and under a room's settings
  _hsHtml(id, name) {
    const h = this.t.hist;
    return `<div class="hs-nav"><p><b id="hs-day"></b><span id="hs-lit"></span></p><span><button id="hs-prev" aria-label="${h.earlier}">‹</button><button id="hs-next" aria-label="${h.later}">›</button></span></div>
      <svg class="hpd hs" viewBox="0 0 680 158" id="hsd" data-entity="${esc(id)}" role="img" aria-label="${esc(name)}"></svg>
      <div class="hps-sum" id="hs-sum"></div>
      <div class="hs-ev" id="hs-ev" hidden><h4>${this.t.ev.title}</h4><ol id="hs-ev-list"></ol><button class="link" id="hs-ev-all" hidden></button></div>`;
  }
  _hsWire() {
    const go = d => { Object.assign(this._hs, { day: clamp(this._hs.day + d, 0, 6), data: null, hit: null, evAll: false, evFrom: 0 }); this._hsAt = null; this._hsFetch(); };
    this.$("hs-prev").addEventListener("click", () => go(1));
    this.$("hs-next").addEventListener("click", () => go(-1));
    const svg = this.$("hsd");
    // over the curve: the values at that time; over the marks below it: the nearest one (after a tap it stays lit)
    const point = e => {
      const hs = this._hs, m = svg.getScreenCTM(); if (!hs || !m || !m.a) return;
      const px = (e.clientX - m.e) / m.a, py = (e.clientY - m.f) / m.d, near = (hs.marks || []).reduce((b, g) => (!b || Math.abs(g.cx - px) < Math.abs(b.cx - px) ? g : b), null);
      const lane = near && py > hs.lane;
      hs.hit = lane && Math.abs(near.cx - px) < (PHONE.matches ? 44 : 22) ? near.keys : null; this._hsAt = lane ? null : px; this._hsDraw();
    };
    svg.addEventListener("pointermove", point); svg.addEventListener("pointerdown", point);
    svg.addEventListener("pointerleave", e => { this._hsAt = null; if (this._hs && e.pointerType !== "touch") this._hs.hit = null; this._hsDraw(); });
    const list = this.$("hs-ev-list");
    list.addEventListener("pointerover", e => { const li = e.target.closest("li"); if (li && this._hs) { this._hs.hit = [li.dataset.k]; this._hsDraw(); } });
    list.addEventListener("pointerleave", e => { if (this._hs && e.pointerType !== "touch") { this._hs.hit = null; this._hsDraw(); } });
    this.$("hs-ev-all").addEventListener("click", () => { this._hs.evAll = !this._hs.evAll; this._hsDraw(); });
    this._hsAt = null; this._hsFetch();
  }
  _hsFetch() {
    const hs = this._hs; if (!hs) return;
    const start = new Date(); start.setHours(0, 0, 0, 0); start.setDate(start.getDate() - hs.day);
    const end = new Date(start); end.setDate(end.getDate() + 1);
    hs.start = start.getTime(); hs.end = end.getTime(); this._hsDraw();
    if (!this._hass.callWS) { hs.data = []; this._hsDraw(); return; }
    const want = `${hs.id}|${hs.day}`; hs.want = want;
    const at = r => ((r.lu ?? r.last_updated_ts ?? 0) * 1000) || Date.parse(r.last_updated || r.lu);
    const span = { type: "history/history_during_period", start_time: start.toISOString(), end_time: end.toISOString(), significant_changes_only: false };
    const room = hs.room, ids = hs.rooms ? hs.rooms.map(r => r.id) : [hs.id, room && room.elem].filter(Boolean);
    const main = this._hass.callWS({ ...span, entity_ids: ids, minimal_response: true, no_attributes: true });
    // the target lives in the thermostat's attributes: read with them (only for a room)
    const tgt = room ? this._hass.callWS({ ...span, entity_ids: [room.climate], minimal_response: false, no_attributes: false }).catch(() => null) : Promise.resolve(null);
    Promise.all([main, tgt])
      .then(([res, tres]) => {
        if (this._hs !== hs || hs.want !== want) return;
        const rows = k => ((res && res[k]) || []).map(r => [at(r), r.s ?? r.state]).filter(([t]) => Number.isFinite(t));
        if (hs.rooms) { hs.multi = Object.fromEntries(hs.rooms.map(r => [r.id, rows(r.id)])); hs.data = []; this._hsDraw(); return; }
        hs.data = rows(hs.id);
        if (room) {
          hs.heat = room.elem ? rows(room.elem) : [];
          hs.target = ((tres && tres[room.climate]) || []).map(r => [at(r), parseFloat((r.a || r.attributes || {}).temperature)])
            .filter(([t, v]) => Number.isFinite(t) && Number.isFinite(v));
        }
        this._hsDraw();
      }, () => { if (this._hs === hs) { hs.data = []; this._hsDraw(); } });
    clearTimeout(this._hsTimer); this._hsTimer = setTimeout(() => { if (this._hs === hs && this.$("hsd") && hs.day === 0) this._hsFetch(); }, 300000);
  }
  // what happened on the day of the open history, as far as it concerns that value: changed settings, hot-water charges,
  // faults, filter changes (from the logs the review shows): { k, t, end, icon, bad, text, side }, the earliest first
  _hsEvents() {
    const hs = this._hs, E = this.t.ev, C = this.t.ch, ents = (this._config || {}).entities || {}, out = [];
    const key = hs.room || hs.rooms ? "" : Object.keys(ents).find(k => ents[k] === hs.id) || "", all = hs.id === "timeline", rooms = hs.id === "rooms";
    const n = hs.room ? String(hs.room.n) : (/^NBE(\d+)/.exec(key) || [])[1], ofRoom = n !== undefined, power = /^(Leistung|Energie|Strom)/.test(key), water = !power && WATER_KEYS.test(key);
    const takes = item => all || (/^room\d/.test(item) ? rooms || (ofRoom && item === `room${n}`) : EV_WATER.includes(item) ? water || power : item === "Betriebsart" ? !water : !water && !ofRoom && !rooms);
    const history = k => { const h = ((this.st(k) || {}).attributes || {}).history; return Array.isArray(h) ? h : []; };
    const clock = at => new Date(at).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" });
    const add = (iso, end, e) => { const at = Date.parse(iso); if (at < hs.end && (end ?? at) >= hs.start) out.push({ ...e, t: at, end, k: `${iso}|${e.span ? "" : e.text}` }); };
    for (const e of history("LetzteAenderung")) {
      if (!takes(e.item)) continue;
      const s = ofRoom && /^room/.test(e.item) ? this.t.target : this._setName(e.item), a = this._setVal(e.item, e.from), b = this._setVal(e.item, e.to);
      const text = e.item === "schedule" ? fill(E.is, { s, b: C.changed }) : b === C.on || b === C.off ? fill(E.is, { s, b }) : fill(a ? E.from : E.to, { s, a, b });
      const icon = /^room|Temperatur|temperatur/.test(e.item) ? "temp" : /^(Luefterstufe|Intensivlueftung|schedule|ZeitprogrammAktiv)$/.test(e.item) ? "vent" : "set";
      add(e.t, null, { icon, text, side: e.src === "ha" ? C.ha : C.other });
    }
    if (all || water || power) {
      const run = ((this.st("LetzteWarmwasserLadung") || {}).attributes || {}).running, deg = v => (Number.isFinite(v) ? this.fmt(v, 0) : "–");
      for (const e of [...(run ? [{ ...run, on: true }] : []), ...history("LetzteWarmwasserLadung")])
        add(e.start, e.on ? Date.now() : Date.parse(e.end), { icon: "water", span: true, text: fill(E.charge, { a: deg(e.from), b: deg(e.to) }), side: e.on ? E.on : fill(E.until, { t: clock(e.end) }) });
    }
    for (const e of history("Stoerung")) {
      const tank = !(e.unit || []).length && (e.t300_keys || e.t300 || []).length > 0;
      if (all || power || tank === water) add(e.start, e.end ? Date.parse(e.end) : Date.now(), { icon: "fault", bad: true, text: fill(E.fault, { f: this._faultName(e) }), side: e.end ? fill(E.until, { t: clock(e.end) }) : E.on });
    }
    if (all || (!water && !ofRoom && !rooms)) for (const e of history("FilterGewechselt")) add(e.t, null, { icon: "filter", text: E.filter, side: "" });
    return out.sort((a, b) => a.t - b.t);
  }
  // those events in the chart: [what goes behind the curves, the marks below the hours]; `base` is the chart's height without
  // marks, its curves lie between `top` and `bottom`. Marks that would touch become one with their number. Fills the list too
  _hsMarks(svg, x, base, top, bottom) {
    const hs = this._hs, evs = this._hsEvents(), r = PHONE.matches ? 19 : 13, cy = base + r + 4, f = v => v.toFixed(1), groups = [], hit = hs.hit || [];
    setAttr(svg, "viewBox", `0 0 680 ${evs.length ? base + 2 * r + 9 : base}`); svg.classList.toggle("mk", evs.length > 0);
    const at = evs.map(e => ({ ...e, a: x(Math.max(e.t, hs.start)), b: x(e.end ?? e.t) })).map(e => ({ ...e, cx: e.span ? (e.a + e.b) / 2 : e.a })).sort((p, q) => p.cx - q.cx);
    for (const e of at) { const g = groups[groups.length - 1]; if (g && e.cx - g.cx < 2 * r + 3) g.list.push(e); else groups.push({ cx: e.cx, list: [e] }); }
    hs.lane = base; hs.marks = groups.map(g => ({ cx: g.cx, keys: g.list.map(e => e.k) }));
    const cls = l => `${l.some(e => e.bad) ? "bad" : ""}${l.some(e => hit.includes(e.k)) ? " on" : ""}`;
    const back = at.map(e => `<g class="${cls([e])}">${e.span ? `<rect class="mk-a" x="${f(e.a)}" y="${top}" width="${f(Math.max(2, e.b - e.a))}" height="${bottom - top}"/>`
      : `<line class="mk-l" x1="${f(e.a)}" y1="${top}" x2="${f(e.a)}" y2="${bottom}"/>`}</g>`).join("");
    const front = groups.map(g => `<g class="${cls(g.list)}"><circle class="mk-c" cx="${f(g.cx)}" cy="${cy}" r="${r}"/>${g.list.length > 1 ? `<text class="mk-n" x="${f(g.cx)}" y="${f(cy + r * .38)}">${g.list.length}</text>`
      : `<g class="mk-i" transform="translate(${f(g.cx - r * .62)} ${f(cy - r * .62)}) scale(${(r * 1.24 / 24).toFixed(3)})">${EV_ICONS[g.list[0].icon]}</g>`}</g>`).join("");
    this._hsList(evs, hit);
    return [back, front];
  }
  // the list below the chart: the first few (always as many, so that the sheet doesn't move under the pointer; those of a
  // lit mark come into view), or all of them
  _hsList(evs, hit) {
    const hs = this._hs, box = this.$("hs-ev"), list = this.$("hs-ev-list"), all = this.$("hs-ev-all"); if (!box) return;
    const many = evs.length > EV_SHOWN, lit = evs.findIndex(e => hit.includes(e.k)), last = evs.findLastIndex(e => hit.includes(e.k)), from = hs.evFrom || 0, day = at => new Date(at).toLocaleDateString(this._hass.language || undefined, { day: "numeric", month: "numeric" });
    hs.evFrom = !many || hs.evAll || lit < 0 ? 0 : lit >= from && last < from + EV_SHOWN ? from : Math.min(lit, evs.length - EV_SHOWN);
    const shown = many && !hs.evAll ? evs.slice(hs.evFrom, hs.evFrom + EV_SHOWN) : evs;
    const when = e => (e.t < hs.start ? day(e.t) : new Date(e.t).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" }));
    list.pxHtml = shown.map(e => `<li data-k="${esc(e.k)}">${ICON(EV_ICONS[e.icon])}<span class="num">${esc(when(e))}</span><span>${esc(e.text)}</span>${e.side ? `<small>${esc(e.side)}</small>` : ""}</li>`).join("");
    // what is lit also stands above the chart: the list may lie far below it
    const on = evs.filter(e => hit.includes(e.k));
    setText(this.$("hs-lit"), !on.length ? "" : on.length === 1 ? `${when(on[0])} ${on[0].text}` : fill(this.t.ev.many, { a: when(on[0]), b: when(on[on.length - 1]), n: on.length }));
    [...list.children].forEach((li, i) => { li.classList.toggle("on", hit.includes(li.dataset.k)); li.classList.toggle("bad", !!shown[i].bad); });
    setHidden(all, !many); setText(all, hs.evAll ? this.t.ms.fewer : fill(this.t.ms.all, { n: evs.length })); setHidden(box, !evs.length);
  }
  _hsDraw() {
    const hs = this._hs, svg = this.$("hsd"), sum = this.$("hs-sum"); if (!hs || !svg || !sum) return;
    const t = this.t, h = t.hist, W = 640, X0 = 20, now = Date.now(), today = hs.day === 0, endAt = today ? now : hs.end;
    const x = at => X0 + clamp((at - hs.start) / 864e5, 0, 1) * W;
    const ent = (this._hass.entities || {})[hs.id] || {}, st = this._hass.states[hs.id] || { attributes: {} };
    const unit = st.attributes.unit_of_measurement || "", u = unit ? (unit === "°C" ? "°" : ` ${this._unitText(unit)}`) : "";
    const day = new Date(hs.start);
    setText(this.$("hs-day"), hs.day === 0 ? h.today : hs.day === 1 ? h.yesterday : day.toLocaleDateString(this._hass.language || undefined, { weekday: "short", day: "numeric", month: "short" }));
    const prev = this.$("hs-prev"), next = this.$("hs-next"); if (prev.disabled !== (hs.day >= 6)) prev.disabled = hs.day >= 6; if (next.disabled !== (hs.day === 0)) next.disabled = hs.day === 0;
    const hours = [0, 6, 12, 18].map(hh => `<text x="${X0 + hh / 24 * W}" y="153">${hh}</text>`).join("") + `<text x="${X0 + W}" y="153" text-anchor="end">24</text>`;
    let body = "", parts = [], limTx = "";
    // the day as segments [from, to, value]: each state holds until the next one (the last one until now or midnight)
    const rows = (hs.data || []).map(([at, v]) => [Math.max(at, hs.start), v]).filter(([at]) => at < endAt);
    if (today && rows.length && st.state !== undefined) rows.push([now, st.state]);
    const toSegs = rows => rows.slice(0, -1).map(([at, v], i) => [at, rows[i + 1][0], v]).concat(rows.length && !today ? [[rows[rows.length - 1][0], endAt, rows[rows.length - 1][1]]] : []);
    const segs = toSegs(rows);
    // a room: its target and its heating panel over the same day (each holds until its next change, like the temperature)
    const room = hs.room && hs.data ? this._room(hs.room.n) : null, along = (list, cur) => {
      const r = (list || []).map(([at, v]) => [Math.max(at, hs.start), v]).filter(([at]) => at < endAt);
      if (today && r.length && cur !== undefined && cur !== null) r.push([now, cur]);
      return toSegs(r);
    };
    const tSegs = room ? along(hs.target, room.target) : [], heatSegs = room ? along(hs.heat, room.element).filter(([, , v]) => v === "heating") : [];
    const dur = ms => { const m = Math.round(ms / 6e4); return m >= 60 ? fill(t.hps.hm, { h: Math.floor(m / 60), m: m % 60 }) : fill(t.hps.m, { m }); };
    let at = null;  // the point under the pointer: time, its value
    if (this._hsAt !== null && this._hsAt !== undefined) {
      const time = hs.start + clamp((this._hsAt - X0) / W, 0, 1) * 864e5, seg = segs.find(([a, b]) => time >= a && time < b);
      if (seg && time <= endAt) at = { time, v: seg[2] };
    }
    const side = cx => (cx > X0 + W / 2 ? `x="${(cx - 6).toFixed(1)}" text-anchor="end"` : `x="${(cx + 6).toFixed(1)}"`);
    const clock = ms => new Date(ms).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" });
    if (hs.rooms) { (hs.bands ? this._tlDraw : this._roomsDraw).call(this, { svg, sum, hs, x, X0, W, now, today, endAt, toSegs, side, clock, hours }); return; }
    if (hs.binary) {
      const on = segs.filter(([, , v]) => v === "on");
      body = on.map(([a, b]) => `<rect class="onbar" x="${x(a).toFixed(1)}" y="70" width="${Math.max(1.5, x(b) - x(a)).toFixed(1)}" height="40" rx="3"/>`).join("");
      const total = on.reduce((n, [a, b]) => n + b - a, 0), starts = on.filter(([a], i) => a > hs.start || i > 0).length;
      const onName = this._hass.formatEntityState ? this._hass.formatEntityState({ ...st, state: "on" }) : h.on;  // "open" for the bypass
      if (segs.length) parts = [`${esc(onName)} <b>${dur(total)}</b>`, `<b>${fill(h.times, { n: starts })}</b>`];
      if (at) body += `<line class="cur" x1="${x(at.time).toFixed(1)}" y1="22" x2="${x(at.time).toFixed(1)}" y2="128"/><text class="curtx" ${side(x(at.time))} y="16">${clock(at.time)}${GAP}${esc(this._hass.formatEntityState ? this._hass.formatEntityState({ ...st, state: at.v }) : at.v)}</text>`;
    } else {
      const num = segs.map(([a, b, v]) => [a, b, parseFloat(v)]).filter(([, , v]) => Number.isFinite(v));
      if (num.length) {
        const vs = num.map(s => s[2]), lo0 = Math.min(...vs), hi0 = Math.max(...vs), tv = tSegs.map(s => s[2]);
        const lo1 = Math.min(lo0, ...tv), hi1 = Math.max(hi0, ...tv);  // the scale also holds the target
        // a least height of the scale, so that a tenth of a degree doesn't look like a jump
        const least = { "°C": 2, K: 2, "%": 10, bar: .5, "U/min": 300, rpm: 300, W: 50, ppm: 100 }[unit] ?? Math.max(Math.abs(hi0) * .1, 1);
        const mid = (lo1 + hi1) / 2, half = Math.max((hi1 - lo1) * 1.08, least) / 2, lo = mid - half, hi = mid + half, y = v => 108 - (v - lo) / (hi - lo) * 80;
        const prec = Number.isInteger(ent.display_precision) ? ent.display_precision : (Math.abs(hi0) >= 100 || unit === "%" ? 0 : 1);
        const f = v => `${this.fmt(v, prec)}${u}`;
        // each value holds until the next change (as Home Assistant records it): a step line; a gap (unavailable) breaks it
        let d = "", area = "", run = [];
        const flush = () => { if (!run.length) return;
          const pts = run.flatMap(([a, b, v]) => [`${x(a).toFixed(1)} ${y(v).toFixed(1)}`, `${x(b).toFixed(1)} ${y(v).toFixed(1)}`]);
          d += `M${pts.join(" L")} `; area += `M${x(run[0][0]).toFixed(1)} 112 L${pts.join(" L")} L${x(run[run.length - 1][1]).toFixed(1)} 112 Z `; run = []; };
        segs.forEach(([a, b, v]) => { const n = parseFloat(v); if (!Number.isFinite(n)) { flush(); return; } run.push([a, b, n]); });
        flush();
        const yl = y(hi0), yo = y(lo0); limTx = f(hi0);
        body = `<line class="grid" x1="${X0}" y1="${yl.toFixed(1)}" x2="${X0 + W}" y2="${yl.toFixed(1)}"/><line class="grid" x1="${X0}" y1="${yo.toFixed(1)}" x2="${X0 + W}" y2="${yo.toFixed(1)}"/>
          <path class="area" d="${area}"/><path class="val" d="${d}"/>
          <text class="lim" x="${X0 + W}" y="${(yl - 4).toFixed(1)}" text-anchor="end">${f(hi0)}</text><text class="lim" x="${X0 + W}" y="${(yo + 4).toFixed(1)}" text-anchor="end" dominant-baseline="hanging">${f(lo0)}</text>`;
        if (tSegs.length) {  // the target: dashed, as steps
          const td = tSegs.map(([a, b, v]) => `M${x(a).toFixed(1)} ${y(v).toFixed(1)} L${x(b).toFixed(1)} ${y(v).toFixed(1)}`).join(" ")
            + tSegs.slice(1).map(([a, , v], i) => ` M${x(a).toFixed(1)} ${y(tSegs[i][2]).toFixed(1)} L${x(a).toFixed(1)} ${y(v).toFixed(1)}`).join("");
          body = `<path class="tgt" d="${td}"/>` + body;
        }
        body += heatSegs.map(([a, b]) => `<rect class="heat" x="${x(a).toFixed(1)}" y="114" width="${Math.max(1.5, x(b) - x(a)).toFixed(1)}" height="12" rx="2"/>`).join("");
        const span = num.reduce((n, [a, b]) => n + b - a, 0), avg = span ? num.reduce((n, [a, b, v]) => n + (b - a) * v, 0) / span : null;
        parts = [`${h.min} <b>${f(lo0)}</b>`, `${h.max} <b>${f(hi0)}</b>`, avg === null ? null : `${h.avg} <b>${f(avg)}</b>`].filter(Boolean);
        if (tSegs.length) parts.push(`<span class="tgt-k">${t.target}</span>`);
        if (heatSegs.length) {
          const ms = heatSegs.reduce((n, [a, b]) => n + b - a, 0), watts = this.num(`NBE${hs.room.n}HeizpanelLeistung`), kwh = watts ? ms / 36e5 * watts / 1000 : null;
          parts.push(`<span class="heat-k">${t.element.heating}</span> <b>${dur(ms)}${kwh === null ? "" : ` (${this.fmt(kwh, 2)} kWh)`}</b>`);
        }
        if (at && Number.isFinite(parseFloat(at.v))) {
          const cx = x(at.time), cy = y(parseFloat(at.v));
          body += `<line class="cur" x1="${cx.toFixed(1)}" y1="22" x2="${cx.toFixed(1)}" y2="128"/><circle class="curdot" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="4"/>
            <text class="curtx" ${side(cx)} y="16">${clock(at.time)}${GAP}${f(parseFloat(at.v))}${(() => {
              const ts = tSegs.find(([a, b]) => at.time >= a && at.time < b); return ts ? `${GAP}${t.target} ${f(ts[2])}` : ""; })()}</text>`;
        }
      }
    }
    const none = hs.data && !segs.length, loading = !hs.data;
    const [back, marks] = this._hsMarks(svg, x, 158, 22, 128);
    const html = `${back}<line class="ax" x1="${X0}" y1="128" x2="${X0 + W}" y2="128"/>${hours}${body}${marks}
      ${today && !at ? `${nowMark(x(now), X0, W, t.hps.now, limTx)}` : ""}
      ${none || loading ? `<text x="${X0}" y="70">${loading ? h.load : h.none}</text>` : ""}`;
    svg.pxHtml = html;
    const s = parts.map(p => `<span>${p}</span>`).join(""); if (sum.innerHTML !== s) sum.innerHTML = s;
  }
  // the unit's day at a glance: air, refrigerant circuit, drives and power in bands over one time axis (a name opens its history)
  _sheetTimeline(from) {
    const t = this.t, s = t.tl.s, g = t.tl.groups;
    const bands = [
      { n: g.air, u: "°C", least: 4, keys: [["T7Abluft", t.extract], ["T1Zuluft", t.supply], ["T3Frischluft", t.fresh], ["T4Fortluft", t.exhaust]] },
      { n: g.circ, u: "°C", least: 6, keys: [["T13Kompressor", s.hot], ["T12VorKondensator", s.pre], ["T11Sauggas", s.suc], ["T6Verdampfer", s.evap]] },
      { n: g.drive, u: this.t.dk.rpm, least: 300, keys: [["DrehzahlZuluft", s.sup], ["DrehzahlAbluft", s.ext], ["DrehzahlKompressor", s.comp]] },
      { n: g.power, u: "W", least: 50, keys: [["LeistungGesamt", s.all], ["LeistungKompressor", s.comp], ["LeistungLueftung", s.vent]] },
    ].map(b => ({ ...b, series: b.keys.map(([k, name], c) => ({ k, name, c, id: this.id(k) })).filter(x => x.id) })).filter(b => b.series.length);
    this._hs = { id: "timeline", rooms: bands.flatMap(b => b.series), bands, binary: false, day: 0, data: null };
    this._openSheet(`<h3>${t.tl.title}</h3><p class="sub">${t.tl.sub}</p>${this._hsHtml("timeline", t.tl.title)}`, from, () => {
      this.$("hsd").classList.add("tl");
      this._hsWire();
      this.$("hs-sum").addEventListener("click", e => { const b = e.target.closest(".rleg"); if (b) this._history(b.dataset.id, from); });
    }, () => { if (this._hs && this._hs.bands && this._hs.day === 0) this._hsDraw(); });
  }
  _tlDraw({ svg, sum, hs, x, X0, W, now, today, endAt, toSegs, side, clock }) {
    const h = this.t.hist, H = tlBand(), pad = PHONE.matches ? 34 : 28, bottom = hs.bands.length * H + 8, colors = ["var(--accent)", "#e8833a", "#5b8def", "#c95fb0"];
    let time = null;
    if (this._hsAt !== null && this._hsAt !== undefined) { const tm = hs.start + clamp((this._hsAt - X0) / W, 0, 1) * 864e5; if (tm <= endAt) time = tm; }
    const valueAt = (l, tm) => { const sg = l.segs.find(([a, b]) => tm >= a && tm < b); return sg ? sg[2] : null; };
    let body = "", any = false, leg = "";
    hs.bands.forEach((b, i) => {
      const top = i * H + 8, y0 = top + pad, y1 = top + H - (PHONE.matches ? 36 : 26);
      const lines = b.series.map(r => {
        const st = this._hass.states[r.id], rows = (((hs.multi || {})[r.id]) || []).map(([a, v]) => [Math.max(a, hs.start), v]).filter(([a]) => a < endAt);
        if (today && rows.length && st) rows.push([now, st.state]);
        return { ...r, color: colors[r.c % colors.length], segs: toSegs(rows).map(([a, c, v]) => [a, c, parseFloat(v)]).filter(sg => Number.isFinite(sg[2])) };
      });
      const all = lines.flatMap(l => l.segs.map(sg => sg[2])), u = b.u === "°C" ? "°" : ` ${b.u}`, prec = b.u === "°C" ? 1 : 0, f = v => `${this.fmt(v, prec)}${u}`;
      body += `<text class="tl-n" x="${X0}" y="${top + (PHONE.matches ? 18 : 13)}">${esc(b.n)}</text>`;
      if (all.length) {
        any = true;
        const lo0 = Math.min(...all), hi0 = Math.max(...all), mid = (lo0 + hi0) / 2, half = Math.max((hi0 - lo0) * 1.08, b.least) / 2, lo = mid - half, hi = mid + half;
        const y = v => y1 - (v - lo) / (hi - lo) * (y1 - y0), yl = y(hi0), yo = y(lo0);
        body += `<line class="grid" x1="${X0}" y1="${yl.toFixed(1)}" x2="${X0 + W}" y2="${yl.toFixed(1)}"/><line class="grid" x1="${X0}" y1="${yo.toFixed(1)}" x2="${X0 + W}" y2="${yo.toFixed(1)}"/>
          <text class="lim" x="${X0 + W}" y="${(yl - 4).toFixed(1)}" text-anchor="end">${f(hi0)}</text><text class="lim" x="${X0 + W}" y="${(yo + 4).toFixed(1)}" text-anchor="end" dominant-baseline="hanging">${f(lo0)}</text>`;
        lines.forEach(l => {
          let d = "", end = null;
          l.segs.forEach(([a, c, v]) => { d += `${end === a ? "L" : "M"}${x(a).toFixed(1)} ${y(v).toFixed(1)} L${x(c).toFixed(1)} ${y(v).toFixed(1)} `; end = c; });
          if (d) body += `<path class="rl" style="stroke: ${l.color}" d="${d}"/>`;
          if (time !== null) { const v = valueAt(l, time); if (v !== null) body += `<circle class="curdot" style="fill: ${l.color}" cx="${x(time).toFixed(1)}" cy="${y(v).toFixed(1)}" r="3.5"/>`; }
        });
      }
      // the legend of the band: each value at the pointer (or its latest); a tap opens its own history
      leg += `<div class="tl-leg"><span class="tl-h">${esc(b.n)}</span>${lines.map(l => { const v = time !== null ? valueAt(l, time) : (l.segs.length ? l.segs[l.segs.length - 1][2] : null);
        return `<button class="rleg" data-id="${esc(l.id)}"><i style="background: ${l.color}"></i>${esc(l.name)} <b>${v === null ? "–" : f(v)}</b></button>`; }).join("")}</div>`;
    });
    const hours = [0, 6, 12, 18].map(hh => `<text x="${X0 + hh / 24 * W}" y="${bottom + 18}">${hh}</text>`).join("") + `<text x="${X0 + W}" y="${bottom + 18}" text-anchor="end">24</text>`;
    if (time !== null) { const cx = x(time); body += `<line class="cur" x1="${cx.toFixed(1)}" y1="14" x2="${cx.toFixed(1)}" y2="${bottom}"/><text class="curtx" ${side(cx)} y="10">${clock(time)}</text>`; }
    const loading = !hs.multi && !hs.data;
    const [back, marks] = this._hsMarks(svg, x, hs.bands.length * H + (PHONE.matches ? 36 : 30), 14, bottom);
    const html = `${back}<line class="ax" x1="${X0}" y1="${bottom}" x2="${X0 + W}" y2="${bottom}"/>${hours}${body}${marks}
      ${today && time === null ? `<line class="nowl" x1="${x(now).toFixed(1)}" y1="14" x2="${x(now).toFixed(1)}" y2="${bottom}"/>` : ""}
      ${loading || (hs.data && !any) ? `<text x="${X0}" y="60">${loading ? h.load : h.none}</text>` : ""}`;
    svg.pxHtml = html;
    if (sum.innerHTML !== leg) sum.innerHTML = leg;
  }
  // every room's temperature over one day, one line each (a name in the legend opens the room)
  _sheetRooms(from) {
    const t = this.t, rooms = ((this._config || {}).rooms || []).map(r => ({ n: r.n, id: this.id(`NBE${r.n}Temperatur`), name: (this._room(r.n) || {}).name }))
      .filter(r => r.id && r.name).map((r, c) => ({ ...r, c }))  // a room keeps its colour when others are hidden
      .filter(r => !((this._layout || {}).rooms || []).includes(r.n))  // rooms hidden on the start page: not in the chart either
      .sort((a, b) => this._roomOrder().indexOf(a.n) - this._roomOrder().indexOf(b.n));  // and in the user's order
    this._hs = { id: "rooms", rooms, binary: false, day: 0, data: null };
    this._openSheet(`<h3>${t.roomsHistTitle}</h3><p class="sub">${t.roomsHistSub}</p>${this._hsHtml("rooms", t.roomsHistTitle)}`, from, () => {
      this._hsWire();
      this.$("hs-sum").addEventListener("click", e => { const b = e.target.closest(".rleg"); if (b) this._sheetRoom(+b.dataset.room, from); });
    }, () => { if (this._hs && this._hs.rooms && this._hs.day === 0) this._hsDraw(); });
  }
  _roomsDraw({ svg, sum, hs, x, X0, W, now, today, endAt, toSegs, side, clock, hours }) {
    const h = this.t.hist, f = v => `${this.fmt(v, 1)}°`;
    const lines = hs.rooms.map((r, i) => {
      const st = this._hass.states[r.id], rows = (((hs.multi || {})[r.id]) || []).map(([a, v]) => [Math.max(a, hs.start), v]).filter(([a]) => a < endAt);
      if (today && rows.length && st) rows.push([now, st.state]);
      return { ...r, color: ROOM_COLORS[(r.c ?? i) % ROOM_COLORS.length], segs: toSegs(rows).map(([a, b, v]) => [a, b, parseFloat(v)]).filter(sg => Number.isFinite(sg[2])) };
    });
    let time = null;
    if (this._hsAt !== null && this._hsAt !== undefined) { const tm = hs.start + clamp((this._hsAt - X0) / W, 0, 1) * 864e5; if (tm <= endAt) time = tm; }
    const valueAt = (l, tm) => { const sg = l.segs.find(([a, b]) => tm >= a && tm < b); return sg ? sg[2] : null; };
    const all = lines.flatMap(l => l.segs.map(sg => sg[2]));
    let body = "", limTx = "";
    if (all.length) {
      const lo0 = Math.min(...all), hi0 = Math.max(...all), mid = (lo0 + hi0) / 2, half = Math.max((hi0 - lo0) * 1.08, 2) / 2, lo = mid - half, hi = mid + half;
      const y = v => 108 - (v - lo) / (hi - lo) * 80, yl = y(hi0), yo = y(lo0); limTx = f(hi0);
      body = `<line class="grid" x1="${X0}" y1="${yl.toFixed(1)}" x2="${X0 + W}" y2="${yl.toFixed(1)}"/><line class="grid" x1="${X0}" y1="${yo.toFixed(1)}" x2="${X0 + W}" y2="${yo.toFixed(1)}"/>
        <text class="lim" x="${X0 + W}" y="${(yl - 4).toFixed(1)}" text-anchor="end">${f(hi0)}</text><text class="lim" x="${X0 + W}" y="${(yo + 4).toFixed(1)}" text-anchor="end" dominant-baseline="hanging">${f(lo0)}</text>`;
      lines.forEach(l => {  // steps, broken where a value is missing
        let d = "", end = null;
        l.segs.forEach(([a, b, v]) => { d += `${end === a ? "L" : "M"}${x(a).toFixed(1)} ${y(v).toFixed(1)} L${x(b).toFixed(1)} ${y(v).toFixed(1)} `; end = b; });
        if (d) body += `<path class="rl" style="stroke: ${l.color}" d="${d}"/>`;
      });
      if (time !== null) {
        const cx = x(time);
        body += `<line class="cur" x1="${cx.toFixed(1)}" y1="22" x2="${cx.toFixed(1)}" y2="128"/>` + lines.map(l => { const v = valueAt(l, time);
          return v === null ? "" : `<circle class="curdot" style="fill: ${l.color}" cx="${cx.toFixed(1)}" cy="${y(v).toFixed(1)}" r="3.5"/>`; }).join("")
          + `<text class="curtx" ${side(cx)} y="16">${clock(time)}</text>`;
      }
    }
    const none = hs.data && !all.length, loading = !hs.data;
    const [back, marks] = this._hsMarks(svg, x, 158, 22, 128);
    const html = `${back}<line class="ax" x1="${X0}" y1="128" x2="${X0 + W}" y2="128"/>${hours}${body}${marks}
      ${today && time === null ? `${nowMark(x(now), X0, W, this.t.hps.now, limTx)}` : ""}
      ${none || loading ? `<text x="${X0}" y="70">${loading ? h.load : h.none}</text>` : ""}`;
    svg.pxHtml = html;
    // the legend: each room's value at the pointer (or its latest), a tap opens the room
    const leg = lines.map(l => { const v = time !== null ? valueAt(l, time) : (l.segs.length ? l.segs[l.segs.length - 1][2] : null);
      return `<button class="rleg" data-room="${l.n}"><i style="background: ${l.color}"></i>${esc(l.name)} <b>${v === null ? "–" : f(v)}</b></button>`; }).join("");
    if (sum.innerHTML !== leg) sum.innerHTML = leg;
  }
  _sheetWater(from) {
    const t = this.t, n = this.st("SollWassertemperatur");
    this._openSheet(`<h3>${t.water}</h3><p class="sub" id="w-sub"></p><div class="why" id="why" hidden></div><p class="hint" id="w-stop" hidden></p>
      ${n ? `<div class="row"><span class="row-label">${t.waterTarget}</span><div class="stepper"><button id="wt-dn" aria-label="${t.colder}">−</button><output class="num" id="wt-out"></output><button id="wt-up" aria-label="${t.warmer}">+</button></div></div>` : ""}
      ${this.id("T300Betriebsart") ? this._sw("s-pump", t.pump, t.pumpSub) : ""}${this.id("E-Heizstab") ? this._sw("s-heater", t.heater, t.heaterSub) : ""}
      ${this.st("T300Verdampfer") ? `<button class="day sched" id="w-t3"><span>${t.t3.title}</span><span class="num" id="w-t3-st"></span></button>` : ""}
      <button class="link" id="w-more">${t.more}</button>`, from, () => {
      const t3 = this.$("w-t3"); if (t3) t3.addEventListener("click", () => this._sheetT300(from));
      this._sheetCtl = n ? [this._stepper(this.$("wt-dn"), this.$("wt-up"), this.$("wt-out"), "SollWassertemperatur", { fmt: v => `${this.fmt(v, 0)} °C` })] : [];
      ["s-pump", "s-heater"].forEach((id, i) => { const b = this.$(id); if (b) b.addEventListener("click", () => (i ? this._rodToggle() : this._toggle("T300Betriebsart"))); });
      this.$("w-more").addEventListener("click", () => this._sheetAll("water", from));
    }, () => {
      this._whyDraw("water");
      setText(this.$("w-sub"), `${this.$("w-temp").textContent}, ${t.bottom} ${this.$("w-bottom").textContent}`);
      // which temperature stops the heat pump on this unit (learned when it stops; "full at" follows it)
      const full = this.st("WarmwasserVollUm"), stop = full ? (full.attributes || {}).stop_sensor : undefined, has = !!full && !!this.st("WarmwasserUntenTemperatur");
      setHidden(this.$("w-stop"), !has || stop === undefined);
      setText(this.$("w-stop"), stop === "bottom" ? t.stopBottom : stop === "mid" ? t.stopMid : t.stopUnknown);
      if (this.$("w-t3-st")) setText(this.$("w-t3-st"), this._t3State());
      (this._sheetCtl || []).forEach(c => c.sync());
      [["s-pump", "T300Betriebsart"], ["s-heater", "E-Heizstab"]].forEach(([id, k]) => this._swDraw(id, k));
    });
  }
  // ---------- the T300's own heat pump: a drawing after the manual's layout (module with fan, evaporator and compressor on top,
  // the tank below with the condenser coil round its lower part, the heating rod on the side) and its values in place ----------
  // ---------- notices: only what needs attention, at the top, each with its own action (nothing shows while all is well) ----------
  // the evaporator temperature below which the T300 defrosts (null: not known, then no notice), and whether it runs below it
  _t3Limit() { const v = ((this.st("T300Verdampfer") || {}).attributes || {}).defrost_below; return Number.isFinite(v) ? v : null; }
  _t3Cold() { const v = this.num("T300Verdampfer"), g = this._t3Limit(); return this.swOn("T300RelaisKompressor") && v !== null && g !== null && v < g; }
  _alertList() {
    const t = this.t, A = t.al, list = [];
    const fault = this.st("Stoerung"), fa = (fault || {}).attributes || {}, t3 = Array.isArray(fa.hot_water_module) ? fa.hot_water_module : [];
    const more = k => () => { const id = this.id(k); if (id) this.moreInfo(id); };
    if (t3.length) list.push({ k: "t300", lvl: "bad", text: fill(A.t300, { t: t3.join(", ") }), go: more("Stoerung") });
    else if (fault && fault.state === "on") list.push({ k: "unit", lvl: "bad", text: A.unit, go: more("Stoerung") });
    const fw = this.st("FilterRestStunden_warning");
    if (fw && fw.state === "on" && (this.hours("FilterRestStunden") === 0 || (fw.attributes || {}).unit_reports_due === true))
      list.push({ k: "filter", lvl: this.num("FilterAbschaltungTage") !== null && this.num("FilterAbschaltungTage") <= 7 ? "bad" : "warn",
        text: this.num("FilterAbschaltungTage") === null ? A.filter : `${A.filter}, ${fill(this.t.filterStop, { n: this.fmt(this.num("FilterAbschaltungTage"), 0) })}`, go: el => { const id = this.id("FilterRestStunden"); if (id) this._history(id, el); } });
    const hol = (this.st("Urlaubsmodus") || {}).attributes || {};
    if (hol.open_late) list.push({ k: "holiday", lvl: "warn", text: fill(A.holiday, { n: hol.open_values }), go: () => this._openSetting("holiday") });
    const drift = this.num("UhrAbweichung");
    if (drift !== null && Math.abs(drift) >= 10)  // as the repair notice
      list.push({ k: "clock", lvl: "info", text: fill(A.clock, { n: this.fmt(Math.abs(drift), 0) }), go: () => this._openSetting("conn") });
    // the T300's evaporator colder than where the T300 defrosts (its own setting; below 0 °C alone is normal in winter), while it
    // runs: only once it stays so, timed while the page is open
    const limit = this._t3Limit(), cold = this._t3Cold();
    this._iceSince = cold ? this._iceSince || Date.now() : 0;
    this._shSince = this._shFar() ? this._shSince || Date.now() : 0;  // the superheat swings while the valve regulates: timed likewise
    const iceMin = this._iceSince ? (Date.now() - this._iceSince) / 60000 : 0;
    if (iceMin >= 30) list.push({ k: "ice", lvl: "cold", text: fill(A.ice, { n: this.fmt(iceMin, 0), g: this.fmt(limit, 0) }), go: el => this._sheetT300(el) });
    if (this.swOn("T300RelaisHeizstab")) list.push({ k: "rod", lvl: "warn", text: A.rod, go: el => this._sheetWater(el) });
    // the heat recovery of the last week clearly below this unit's best week: filters or exchanger getting dirty
    const rw = this.num("WaermerueckgewinnungWoche"), rb = this.num("WaermerueckgewinnungBest");
    if (rw !== null && rb !== null && rb - rw >= 5)
      list.push({ k: "rec", lvl: "warn", text: fill(A.rec, { a: this.fmt(rw, 0), b: this.fmt(rb, 0) }), go: el => { const id = this.id("Waermerueckgewinnung"); if (id) this._history(id, el); } });
    const starts = this.num("KompressorStartsHeute");
    if (starts !== null && starts >= 30)  // as the repair notice
      list.push({ k: "cycling", lvl: "warn", text: fill(A.cycling, { n: this.fmt(starts, 0) }), go: el => this._sheetHeatPump(el) });
    // a heating panel heating for hours without its room getting warmer (sensor per room)
    const stuck = ((this._config || {}).rooms || []).filter(r => this.swOn(`NBE${r.n}HeiztNicht`));
    if (stuck.length) list.push({ k: "panel", lvl: "warn", text: fill(A.panel, { r: stuck.map(r => (this._room(r.n) || {}).name || String(r.n)).join(", ") }),
      go: el => this._sheetRoom(stuck[0].n, el) });
    const mold = this._moldRooms();  // humid at the coldest spot of a room's walls for hours
    if (mold.length) list.push({ k: "mold", lvl: "warn", text: fill(A.mold, { r: mold.join(", ") }), go: () => this._openSetting("mold") });
    // the bypass flap not doing what the air says (closed in a warm house with cool fresh air, or open in the cold)
    const cd = this.st("KuehlTaupunkt");  // cooling the supply air down close to the dew point
    if (cd && cd.state === "on") list.push({ k: "cooldew", lvl: "warn", text: cd.attributes.cooling_paused ? A.coolDewPaused : fill(A.coolDew, { m: this.fmt(cd.attributes.margin ?? 0, 1) }), go: () => this._openSetting("cooldew") });
    const bp = this.st("BypassKlemmt");
    if (bp && bp.state === "on") list.push({ k: "bypass", lvl: "warn", text: bp.attributes.reason === "open" ? A.bypassOpen : A.bypassClosed, go: () => this._openSetting("vent") });
    // settings that differ after a break (power cut, no connection): the snapshot from before it, opened (admins), else the entity
    const og = this.st("EinstellungenNachAusfall"), oa = (og || {}).attributes || {};
    if (og && og.state === "on" && Array.isArray(oa.changes) && oa.changes.length) {
      const d = oa.on ? new Date(oa.on).toLocaleString(this._hass.language || undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "";
      list.push({ k: "outage", lvl: "warn", text: fill(A.outage, { d, n: oa.changes.length }),
        go: () => { if (!this._isAdmin()) { more("EinstellungenNachAusfall")(); return; }
          this._snapOpen = oa.snapshot; this._snapSure = null; this._openSetting("data"); this._updateSnapshots(); } });
    }
    // the unit's outdoor sensor against the weather service: sun on it by day, or off for days
    const od = this.st("AussenfuehlerAbweichung"), oda = (od || {}).attributes || {};
    if (od && od.state === "on") {
      const sun = oda.reason === "sun", k = sun ? (oda.difference_day ?? 0) - (oda.difference_night ?? 0) : (oda.difference_night ?? oda.difference ?? 0);
      list.push({ k: "outdoor", lvl: "info", text: fill(sun ? A.outdoorSun : A.outdoorOff, { k: this.fmt(Math.abs(k), 0), w: k >= 0 ? A.warmer : A.colder }),
        go: el => { const id = this.id("T3Frischluft"); if (id) this._history(id, el); } });
    }
    return list;
  }
  _updateAlerts() {
    const list = this._alerts = this._alertList();
    const box = this.$("alerts"), sig = list.map(a => `${a.k}|${a.text}`).join("\n");
    if (box._sig !== sig) {  // rebuilt only when it changes (iOS)
      box._sig = sig;
      box.innerHTML = list.map((a, i) => `<button class="card alert ${a.lvl}" data-i="${i}"><i aria-hidden="true"></i><span>${esc(a.text)}</span><svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button>`).join("");
    }
    if (box.hidden !== !list.length) setHidden(box, !list.length);
  }
  // the heating rod costs power: allowing it says so, with undo (switching it off needs no notice)
  _rodToggle() {
    const k = "E-Heizstab", e = this.id(k); if (!e || this.swBusy(k)) return;
    const on = !this.swOn(k);
    this._toggle(k);
    if (on) this._toast(this.t.t3.rodOnDone, () => {  // also while the unit has not reported it yet
      this._swPending.set(k, { want: false, at: Date.now() }); this._update();
      return this.call("switch", "turn_off", { entity_id: e }).catch(() => { this._swPending.delete(k); this._update(); });
    });
  }
  // the hot water card: the heating rod's switch, the T300's values as tiles and its fan in the tank picture
  _updateT300Card() {
    const hide = (el, v) => { if (el.hidden !== !!v) setHidden(el, !!v); };  // only when it changes (iOS)
    const t = this.t, T = t.t3, rodSt = this.st("E-Heizstab"), relayRod = this.swOn("T300RelaisHeizstab"), hp = this.swOn("T300RelaisKompressor");
    const rod = this.$("rod"); hide(rod, !rodSt);
    if (rodSt) {
      setAttr(rod, "aria-pressed", String(this.swOn("E-Heizstab"))); setAttr(this.$("rod-sw"), "aria-checked", String(this.swOn("E-Heizstab")));
      setAttr(this.$("rod-sw"), "aria-busy", String(this.swBusy("E-Heizstab")));
      hide(this.$("rod-left"), !this.swOn("E-Heizstab")); setText(this.$("rod-left"), relayRod ? T.on : T.rodAllowed);
    }
    const has = !!this.st("T300Verdampfer"); hide(this.$("w-chips"), !has); hide(this.$("w-t3-line"), !has);
    const deg = k => { const v = this.num(k); return v === null ? "–" : `${this.fmt(v, 1)} °C`; };
    const rpm = this.num("T300LuefterDrehzahl"), rpmTx = rpm === null ? "–" : `${Math.round(rpm).toLocaleString(this._hass.language || undefined)} ${this.t.dk.rpm}`;
    if (has) {
      setText(this.$("w-hp-st"), hp ? T.on : T.idle);
      setText(this.$("w-line-v"), [hp ? T.on : T.idle, this.st("T300Kompressor") ? deg("T300Kompressor") : null, rpm === null ? null : rpmTx].filter(Boolean).join(GAP));
      setAttr(this.$("w-line-dot"), "style", `background: ${hp ? "var(--water-hot)" : "var(--fg-3)"}`);
      const dot = hp ? "var(--water-hot)" : "var(--fg-3)"; if (this.$("w-hp-dot").style.background !== dot) this.$("w-hp-dot").style.background = dot;
      hide(this.$("w-ch-comp"), !this.st("T300Kompressor")); setText(this.$("w-comp"), deg("T300Kompressor"));
      hide(this.$("w-ch-fan"), rpm === null); setText(this.$("w-fan"), rpmTx);
      setText(this.$("w-evap"), deg("T300Verdampfer"));
      const h = this.hours("WarmwasserKompressorLaufzeitHeute"), n = this.num("WarmwasserKompressorStartsHeute");  // today, small below
      setText(this.$("w-hp-today"), h === null ? "" : `${T.today} ${h < 1 ? `${Math.round(h * 60)} min` : `${this.fmt(h, 1)} h`}${n === null ? "" : `${GAP}${n === 1 ? t.e.start : fill(t.e.starts, { n: this.fmt(n, 0) })}`}`);
    }
    // the control desk: the same key and figures
    const dkRod = this.$("dk-rod"); if (dkRod.hidden !== !rodSt) setHidden(dkRod, !rodSt);
    if (rodSt) { setAttr(dkRod, "aria-pressed", String(this.swOn("E-Heizstab"))); setText(this.$("dk-rod-left"), relayRod ? T.on : "");
      setAttr(this.$("dk-rod-led"), "class", `led${relayRod ? " heat" : this.swOn("E-Heizstab") ? " ok" : ""}`); }
    hide(this.$("dk-w-comp-wrap"), !this.st("T300Kompressor")); setText(this.$("dk-w-comp"), deg("T300Kompressor"));
    hide(this.$("dk-w-fan-wrap"), rpm === null); setText(this.$("dk-w-fan"), rpmTx);
    // the fan of the module on top of the tank: turning while it runs, with its speed
    const fan = this.$("w-fan-g"), fanDisp = rpm === null ? "none" : ""; if (fan.style.display !== fanDisp) fan.style.display = fanDisp;
    fan.classList.toggle("on", (rpm || 0) > 0);
    hide(this.$("w-fan-lbl"), rpm === null); setText(this.$("w-fan-rpm"), rpmTx);
  }
  _t3State() {
    const T = this.t.t3, hp = this.swOn("T300RelaisKompressor"), rod = this.swOn("T300RelaisHeizstab");
    return hp && rod ? T.both : hp ? T.hpRuns : rod ? T.rodRuns : T.idle;
  }
  _sheetT300(from) {
    const t = this.t, T = t.t3;
    const val = (k, x, y, label, a = "middle") => `<g class="t3v" data-k="${k}" id="t3g-${k}" role="button" tabindex="0">
      <text class="t3k" x="${x}" y="${y}" text-anchor="${a}">${label}</text><text class="t3n num" x="${x}" y="${y + 19}" text-anchor="${a}" id="t3-${k}">–</text></g>`;
    const blade = r => `<path d="M0 -4 C 8 -14, 22 -12, 24 -3 L 4 2 Z" transform="rotate(${r})"/>`;
    this._openSheet(`<h3>${T.title}</h3><p class="sub" id="t3-sub"></p>
      <svg class="t3d" viewBox="0 0 480 600" id="t3d" role="group" aria-label="${T.title}">
        <defs><linearGradient id="t3-water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" class="t3w-hot"/><stop offset=".6" class="t3w-mid"/><stop offset="1" class="t3w-cool"/></linearGradient>
          <pattern id="t3-fins" width="6" height="6" patternUnits="userSpaceOnUse"><line x1="3" y1="0" x2="3" y2="6" class="t3fin"/></pattern></defs>
        <text class="t3k" x="110" y="14" text-anchor="middle">${T.airIn} ↓</text><text class="t3k" x="370" y="14" text-anchor="middle">${T.airOut} ↑</text>
        <path class="t3gas" d="M394 150 H456 V453 H362"/>
        <rect class="t3box" x="50" y="48" width="380" height="175" rx="22"/>
        <rect class="t3stub" x="92" y="22" width="36" height="30" rx="4"/><rect class="t3stub" x="352" y="22" width="36" height="30" rx="4"/>
        <path class="t3air" d="M110 30 V96 H370 V30"/>
        <g class="t3fan" transform="translate(110 112)"><circle r="30" class="t3ring"/><g class="t3blades">${blade(0)}${blade(120)}${blade(240)}</g><circle r="5" class="t3hub"/></g>
        <rect class="t3evap" x="225" y="66" width="44" height="88" rx="4"/>
        <path class="t3suc" d="M269 150 H350"/>
        <circle class="t3comp" cx="372" cy="150" r="22"/><path class="t3compi" d="M364 150a8 8 0 1 1 16 0M372 142v-4"/>
        <rect class="t3tank" x="110" y="238" width="260" height="322" rx="34"/>
        <path class="t3coil" d="M362 453 H118 V467 H362 V481 H118 V495 H362 V509 H118 V523 H362"/>
        <rect class="t3rod" x="250" y="326" width="122" height="8" rx="4"/>
        <path class="t3pipe hot" d="M110 276 H16"/><path class="t3pipe" d="M110 540 H16"/>
        <text class="t3k" x="14" y="264">${T.hot}</text><text class="t3k" x="14" y="528">${T.cold}</text>
        <text class="t3k" x="240" y="580" text-anchor="middle">${T.coil}</text>
        <text class="t3k" x="380" y="318">${T.rod}</text><text class="t3n" x="380" y="342" id="t3-rod-st">–</text>
        ${val("T300LuefterDrehzahl", 110, 162, T.fan)}${val("T300VorVerdampfer", 182, 64, T.pre)}${val("T300Verdampfer", 247, 176, T.evap)}
        ${val("T300Saugleitung", 318, 120, T.suction)}${val("T300Kompressor", 372, 192, T.comp)}
        ${val("WarmwasserLadezustand", 240, 266, T.charge)}${val("WarmwasserIstTemperatur", 190, 300, T.middle)}${val("WarmwasserUntenTemperatur", 240, 414, T.bottom)}
      </svg>
      <p class="hps-note t3-ice" id="t3-ice" hidden></p>
      <div class="hps-h">${T.today}</div>
      <div class="t3rows"><button class="t3row" data-k="WarmwasserKompressorLaufzeitHeute"><span>${T.hp}</span><b class="num" id="t3-today-hp">–</b></button>
        <button class="t3row" data-k="HeizstabLaufzeitHeute"><span>${T.rod}</span><b class="num" id="t3-today-rod">–</b></button></div>
      <p class="hint" style="margin-top: 14px">${T.note}</p>
      <button class="link" id="t3-all">${T.all}</button>`, from, () => {
      const open = el => { const g = el && el.closest("[data-k]"), id = g && this.id(g.dataset.k); if (id) this._history(id, from); };
      const body = this.$("sheet-body");
      body.addEventListener("click", e => { if (e.target.closest(".t3v, .t3row")) open(e.target); });
      body.addEventListener("keydown", e => { if ((e.key === "Enter" || e.key === " ") && e.target.closest(".t3v")) { e.preventDefault(); open(e.target); } });
      this.$("t3-all").addEventListener("click", () => this._sheetAll("water", from));
    }, () => {
      const svg = this.$("t3d"); if (!svg) return;
      const hp = this.swOn("T300RelaisKompressor"), rod = this.swOn("T300RelaisHeizstab");
      svg.classList.toggle("hp", hp); svg.classList.toggle("rod", rod);
      const deg = k => { const v = this.num(k); return v === null ? "–" : `${this.fmt(v, 1)} °C`; };
      for (const k of ["T300VorVerdampfer", "T300Verdampfer", "T300Saugleitung", "T300Kompressor", "WarmwasserIstTemperatur", "WarmwasserUntenTemperatur"]) {
        const g = this.$(`t3g-${k}`); g.style.display = this.st(k) ? "" : "none"; setText(this.$(`t3-${k}`), deg(k));
        setAttr(g, "aria-label", `${g.querySelector(".t3k").textContent}: ${deg(k)}`);
      }
      const rpm = this.num("T300LuefterDrehzahl"), ch = this.num("WarmwasserLadezustand");
      this.$("t3g-T300LuefterDrehzahl").style.display = rpm === null ? "none" : "";
      setText(this.$("t3-T300LuefterDrehzahl"), rpm === null ? "–" : `${Math.round(rpm).toLocaleString(this._hass.language || undefined)} ${this.t.dk.rpm}`);
      this.$("t3g-WarmwasserLadezustand").style.display = ch === null ? "none" : "";
      setText(this.$("t3-WarmwasserLadezustand"), ch === null ? "–" : `${this.fmt(ch, 0)} %`);
      setText(this.$("t3-rod-st"), rod ? T.on : T.off);
      const target = this.num("SollWassertemperatur");
      setText(this.$("t3-sub"), [this._t3State(), target === null ? null : `${t.target} ${this.fmt(target, 0)} °C`].filter(Boolean).join(", "));
      const cold = this._t3Cold(); setHidden(this.$("t3-ice"), !cold); if (cold) setText(this.$("t3-ice"), fill(T.ice, { g: this.fmt(this._t3Limit(), 0) }));
      const run = (h, s) => { const hrs = this.hours(h), n = this.num(s); if (hrs === null) return "–";
        const m = Math.round(hrs * 60), d = m >= 60 ? `${this.fmt(hrs, 1)} h` : `${m} min`;
        return n === null ? d : `${d}${GAP}${n === 1 ? t.e.start : fill(t.e.starts, { n: this.fmt(n, 0) })}`; };
      setText(this.$("t3-today-hp"), run("WarmwasserKompressorLaufzeitHeute", "WarmwasserKompressorStartsHeute"));
      setText(this.$("t3-today-rod"), run("HeizstabLaufzeitHeute", "HeizstabStartsHeute"));
    });
  }
  _sheetRoom(n, from) {
    const t = this.t, r = this._room(n), d = r.step < 1 ? 1 : 0, tempId = this.id(`NBE${n}Temperatur`);
    // the room's day: its temperature, target and heating panel (from Home Assistant's recorder)
    this._hs = tempId ? { id: tempId, binary: false, day: 0, data: null, room: { n, climate: r.entity, elem: this.id(`NBE${n}Waermeelement`) } } : null;
    this._openSheet(`<h3>${esc(r.name)}</h3><p class="sub" id="r-sub">${t.now} <span class="num" id="r-now"></span><span id="r-rest"></span></p>
      <div class="row"><span class="row-label">${t.target}<small id="rt-range"></small></span>
        <div class="stepper"><button id="rt-dn" aria-label="${t.colder}">−</button><output class="num" id="rt-out"></output><button id="rt-up" aria-label="${t.warmer}">+</button></div></div>
      ${this._sw("s-elem", t.released, t.releasedSub)}${this.st(`NBE${n}Tastensperre`) ? `<div class="row"><span class="row-label">${t.keyLock}<small>${t.keyLockSub}</small></span><b id="r-lock"></b></div>` : ""}
      ${this.st(`NBE${n}Korrektur`) ? `<div class="row"><span class="row-label">${t.tempCorr}<small>${t.tempCorrSub}</small></span>
        <div class="stepper"><button id="rc-dn" aria-label="−">−</button><output class="num" id="rc-out"></output><button id="rc-up" aria-label="+">+</button></div></div>` : ""}
      ${this.st(`NBE${n}HeizpanelLeistung`) ? `<div class="row"><span class="row-label">${t.panelPower}<small>${t.panelPowerSub}</small></span>
        <div class="stepper"><button id="rp-dn" aria-label="−">−</button><output class="num" id="rp-out"></output><button id="rp-up" aria-label="+">+</button></div></div>` : ""}
      ${this._hass.user && this._hass.user.is_admin ? `<div class="row"><span class="row-label">${t.limits}<small>${t.limitsSub}</small></span>
        <span class="hs-in lim-in">${t.limLow} <input class="num" id="rl-lo" type="number" inputmode="decimal" min="10" max="30" step="${r.step}" placeholder="–" aria-label="${t.limits} ${t.limLow}">
        ${t.limHigh} <input class="num" id="rl-hi" type="number" inputmode="decimal" min="10" max="30" step="${r.step}" placeholder="–" aria-label="${t.limits} ${t.limHigh}"> °C</span></div>` : ""}
      ${tempId ? this._hsHtml(tempId, r.name) : ""}<button class="link" id="r-more">${t.more}</button>`, from, () => {
      this.$("rt-dn").addEventListener("click", () => this._roomStep(n, -1));
      this.$("rt-up").addEventListener("click", () => this._roomStep(n, 1));
      this.$("s-elem").addEventListener("click", () => {
        const cur = this._room(n);
        this.call("climate", "set_hvac_mode", { entity_id: cur.entity, hvac_mode: cur.mode === "heat" ? "auto" : "heat" }).catch(() => {});
      });
      this.$("r-more").addEventListener("click", () => { this._closeSheet(); this.moreInfo(r.entity); });
      const lo = this.$("rl-lo"), hi = this.$("rl-hi");
      if (lo) {
        const val = el => (el.value === "" || !Number.isFinite(+el.value) ? null : clamp(+el.value, 10, 30));
        const send = () => this.call("proxon_control", "set_room_limits", { room: n, min_temp: val(lo), max_temp: val(hi) }).catch(() => {});
        lo.addEventListener("change", send); hi.addEventListener("change", send);
      }
      this._sheetCtl = [];
      if (this.$("rp-dn")) this._sheetCtl.push(this._stepper(this.$("rp-dn"), this.$("rp-up"), this.$("rp-out"), `NBE${n}HeizpanelLeistung`,
        { factor: 5, fmt: v => (v ? `${this.fmt(v, 0)} W` : t.notSet) }));
      if (this.$("rc-dn")) this._sheetCtl.push(this._stepper(this.$("rc-dn"), this.$("rc-up"), this.$("rc-out"), `NBE${n}Korrektur`,
        { fmt: v => `${v > 0 ? "+" : v < 0 ? "−" : "±"}${this.fmt(Math.abs(v), 1)} K` }));
      if (tempId) this._hsWire();
    }, () => {
      const cur = this._room(n); if (!cur) return;
      const wa = this._warmAt(n);
      rollText(this.$("r-now"), `${this.fmt(cur.temp)}°`);  // rolls like on the tile
      setText(this.$("r-rest"), [t.element[cur.element], wa ? fill(t.warmAt, { t: wa }) : null].filter(Boolean).map(x => `, ${x}`).join(""));
      rollText(this.$("rt-out"), `${this.fmt(cur.target, Number.isInteger(cur.target) ? 0 : d)} °C`);
      setText(this.$("rt-range"), fill(t.range, { a: this.fmt(cur.min, Number.isInteger(cur.min) ? 0 : 1), b: this.fmt(cur.max, Number.isInteger(cur.max) ? 0 : 1), s: this.fmt(cur.step, d) }));
      this.$("rt-dn").disabled = !cur.available || cur.target <= cur.min; this.$("rt-up").disabled = !cur.available || cur.target >= cur.max;
      setAttr(this.$("s-elem"), "aria-checked", cur.mode === "heat");
      if (this.$("r-lock")) setText(this.$("r-lock"), this.swOn(`NBE${n}Tastensperre`) ? t.yes : t.no);
      const st = this.st(`NBE${n}Thermostat`), la = (st || {}).attributes || {};
      for (const [id, v] of [["rl-lo", la.limit_low], ["rl-hi", la.limit_high]]) {  // not while typing in it
        const el = this.$(id), want = typeof v === "number" ? String(v) : "";
        if (el && this.shadowRoot.activeElement !== el && el.value !== want) el.value = want;
      }
      (this._sheetCtl || []).forEach(c => c.sync());
      if (this._hs && this._hs.room && this._hs.day === 0) this._hsDraw();
    });
  }

  // ---------- all values of the unit or the hot water: every entity of that part, grouped, live; tap for its history ----------
  _sheetAll(kind, from) {
    const t = this.t, ents = (this._config || {}).entities || {};
    const skip = /^(NBE\d|ZP\d|Zeitprogramm|Urlaub|Waermeelemente|Saison|Nachtkuehl|Kuehl|Nachtabsenkung|Stromkosten|Energie|Leistung)/;
    const keys = Object.keys(ents).filter(k => !skip.test(k) && ents[k] !== (this._config || {}).co2_sensor && (kind === "water" ? WATER_KEYS.test(k) : !WATER_KEYS.test(k)) && this._hass.states[ents[k]]);
    const domain = k => ents[k].split(".")[0];
    const group = k => {
      const st = this._hass.states[ents[k]], d = domain(k);
      if (d === "sensor" && (st.attributes.unit_of_measurement || "") === "°C") return "temp";
      if (d === "sensor") return "meas";
      if (d === "binary_sensor") return "state";
      return ["button", "image"].includes(d) ? null : "set";
    };
    const name = k => this._short(this._hass.states[ents[k]].attributes.friendly_name || k);
    const groups = ["temp", "meas", "state", "set"].map(g => [g, keys.filter(k => group(k) === g).sort((a, b) => name(a).localeCompare(name(b)))]).filter(([, l]) => l.length);
    const device = (this._config || {}).device_id;
    this._openSheet(`<h3>${kind === "water" ? t.water : t.unit}</h3><p class="sub">${t.more}</p>
      ${groups.map(([g, list]) => `<div class="label" style="margin-top:14px">${t.groups[g]}</div>
        ${list.map(k => `<button class="day val" data-e="${esc(ents[k])}"><span>${esc(name(k))}</span><span class="num" data-v="${esc(ents[k])}"></span></button>`).join("")}`).join("")}
      ${device ? `<button class="link" id="all-device">${t.device}</button>` : ""}`, from, () => {
      this.shadowRoot.querySelectorAll("#sheet-body [data-e]").forEach(b => b.addEventListener("click", () => this.moreInfo(b.dataset.e)));
      const dev = this.$("all-device");
      if (dev) dev.addEventListener("click", () => {
        this._closeSheet();
        history.pushState(null, "", `/config/devices/device/${device}`);
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
      });
    }, () => {
      this.shadowRoot.querySelectorAll("#sheet-body [data-v]").forEach(el => {
        const st = this._hass.states[el.dataset.v];
        setText(el, st ? this._said(st) : "–");
      });
    });
  }

  // ---------- undo toast ----------
  _buildToast() {
    const el = this.$("toast");
    this._toastY = new Spring(1.6, v => { el.style.transform = `translate(-50%, ${(v * 100).toFixed(1)}%)`; });
    this.$("toast-undo").addEventListener("click", () => { const u = this._undo; this._hideToast(); if (u) Promise.resolve(u()).catch(() => {}); });
  }
  _toast(text, undo) {
    setText(this.$("toast-text"), text); this._undo = undo; setHidden(this.$("toast-undo"), !undo); setHidden(this.$("toast"), false);
    this._toastY.to(0, { damping: 0.85, response: 0.35 });
    clearTimeout(this._toastTimer); this._toastTimer = setTimeout(() => this._hideToast(), clamp(text.length * 60, undo ? 8000 : 5000, 12000));  // long hints stay longer
  }
  _hideToast() { this._undo = null; this._toastY.to(1.6, { damping: 1, response: 0.3, onRest: () => { setHidden(this.$("toast"), true); } }); }
}

if (!customElements.get("proxon-panel")) customElements.define("proxon-panel", ProxonPanel);
