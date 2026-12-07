# Proxon Control for Home Assistant

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Olf1337&repository=ha-proxon-control&category=integration)
[![Add the add-on repository to your Home Assistant.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FOlf1337%2Fha-proxon-control)
[![Buy me a coffee / Spendier mir einen Kaffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-PayPal-00457C?logo=paypal&logoColor=white)](https://www.paypal.com/paypalme/olf1337)

Control and monitor a **Proxon** fresh-air heat/ventilation unit from Home Assistant: every connected room as its own thermostat, the ventilation as a fan (level 1–4, boost as preset),
hot water as a water heater, **hot water as a store for solar surplus and cheap electricity**, **summer night cooling**, a **hot-water boost** with the immersion heater, an **animated dashboard** (unit, hot water, house), the weekly ventilation schedule (view and edit), operating mode, CO₂/humidity limits and all readings. You log in with the same **Device ID and password** as in the
Proxon Control phone app. Every change is read back from the unit, and the polling interval is adjustable (5–3600 s). A diagnostics download helps with support.

<p align="center">
  <img src="docs/panel-tiles.png" width="49%" alt="Page Proxon, look Tile wall (dark) / Seite Proxon, Design Kachelwand (dunkel)">
  <img src="docs/panel-glass.png" width="49%" alt="Page Proxon, look Liquid Glass (light) / Seite Proxon, Design Liquid Glass (hell)">
</p>
<p align="center">
  <img src="docs/panel-tiles-phone.png" width="24%" alt="Tile wall on a phone / Kachelwand auf dem Handy">
  <img src="docs/panel-soft-phone.png" width="24%" alt="Soft on a phone / Soft auf dem Handy">
  <img src="docs/panel-energy.png" width="49%" alt="Energy tab with costs and CSV download / Tab Energie mit Kosten und CSV-Download">
</p>
<p align="center"><sub>Screenshots from a test installation with a simulated unit. / Aufnahmen aus einer Testinstallation mit nachgebildeter Anlage.</sub></p>

**Home network first, cloud as fallback (new in 0.8.0).** Home Assistant talks to the unit directly in your home network (UDP port 5570, plain Python,
fast, keeps working when the internet is down) and falls back to Proxon's remote-access server when the unit can't be reached there. You can also choose
*home network only* or *Proxon server only*. A certificate is fetched once from the Proxon portal with your Device ID and password; after that the home
network connection needs no internet. Through the Proxon server it also works from elsewhere (no VPN or port forwarding needed).

**Unofficial.** This project is not made, endorsed or supported by Proxon or Nabto. "Proxon" and "Nabto" belong to their owners. It talks to the unit the
same ways the phone app does (in the home network, or through Proxon's remote-access server and Nabto's connection library), and may stop working if
those change. Use at your own risk. The home network protocol follows the [ha-lan-proxon](https://github.com/Fummy1990/ha-lan-proxon) project (MIT, see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

**Not included:** logos, images or texts of the original app, and Nabto's library. The library is downloaded from Nabto's own release on first use
(on Home Assistant OS also some Debian system files, see below). The small helper program that runs the library on Home Assistant OS is in `helper/`, its
source is included.

**Install:** In HACS (from Home Assistant 2026.11: *Settings → Marketplace*) search for **Proxon Control** → install → restart
Home Assistant → *Settings → Devices & services → Add integration → Proxon Control*. If it doesn't show up yet: three-dot
menu → *Custom repositories* → `https://github.com/Olf1337/ha-proxon-control` (type *Integration*), then the same steps.

**Raspberry Pi / ARM: supported from 0.8.0** over the home network (Home Assistant and the unit in the same network). The Proxon server fallback needs
Nabto's library, which only exists for Linux x86-64 (including Home Assistant OS on Intel/AMD) and macOS on Apple chips. The Proxon Bridge is no longer
needed on a Raspberry Pi; it stays for special cases (e.g. Home Assistant in a different network than the unit, on ARM).

**The page "Proxon"** in the sidebar shows the unit, hot water and every room, with tabs for energy (costs, forecast, CSV
download) and settings. It comes in four looks, chosen on the page itself under *Settings → Look*: **Liquid Glass**, **Soft**, **Control desk** and **Tile wall**,
each light and dark. Password, connection and address can be changed later with *⋮ → Reconfigure*, without removing the
integration; rooms the unit reports later appear without a restart.

**Set up:** *Settings → Devices & services → Add integration → Proxon Control* → "Log in with Device ID + password" → enter
the Device ID and password from the Proxon app → OK. Step-by-step pictures are in the German part below (*Einrichtung*).

**Try it without a unit (demo):** choose "Demo" in the same dialog. A simulated unit shows every function with values that move like a real
installation's and react to what you change; nothing goes over the network. Its entities are called `…proxon_demo_…`. To connect your
real unit later: *⋮ → Reconfigure* → log in. As soon as the login works, the demo is removed completely (entities, devices, their
history and statistics, its settings); only the look of the page stays. Own automations or cards that used demo entities have to be
pointed at the new ones. If the login fails, the demo stays.

**Quality:** new features run as betas on a real Proxon unit (FWT with T300) before they become a full release; every
change runs 330+ automated tests (including browser tests of the page) with at least 95 % coverage, plus hassfest, HACS,
mypy, ruff and bandit.

**What's new:** see [CHANGELOG.md](CHANGELOG.md).

**Other ways:** to read the unit without a Modbus module, straight from its HESP bus, there is the project **PROXON HESP for Home Assistant** (DNier/proxon-hesp-homeassistant on GitHub).

---

# Proxon Control – Integration für Home Assistant

Bringt die Proxon-Anlage (Frischluft-Wärmetechnik) als eigenes Gerät in Home Assistant – mit derselben
Anmeldung wie die App „Proxon Control“: **Device ID + Passwort**.

> ### Heimnetz zuerst, Proxon-Server als Ausweichweg (neu in 0.8.0)
> Die Integration spricht die Anlage **direkt im Heimnetz** an (schnell, funktioniert auch ohne Internet, auch auf dem **Raspberry Pi**). Ist sie dort
> nicht erreichbar, nimmt sie automatisch den **Proxon-Server** – denselben Fernzugriff wie die Proxon-App. Damit funktioniert sie weiterhin auch von außerhalb
> des Heimnetzes, ohne VPN und Portfreigabe. Wer möchte, stellt „Nur Heimnetz“ oder „Nur Proxon-Server“ ein.

## Installation

Proxon Control steht im **offiziellen HACS-Katalog**. Zwei Wege:

### Weg 1: über HACS (empfohlen)

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Olf1337&repository=ha-proxon-control&category=integration)

1. In Home Assistant **HACS** öffnen (ab Home Assistant 2026.11 fest eingebaut: *Einstellungen → Marketplace*) – oder einfach
   den Knopf oben anklicken, dann öffnet sich die Integration direkt.
2. Nach **Proxon Control** suchen und **Herunterladen** wählen.
3. **Home Assistant neu starten** (*Einstellungen → System → ⏻ → Home Assistant neu starten*).

Updates kommen danach von selbst über HACS. *Findet die Suche die Integration nicht* (ältere HACS-Version): Menü oben rechts ⋮ →
*Benutzerdefinierte Repositories* → `https://github.com/Olf1337/ha-proxon-control`, Typ *Integration* → dann wie oben.

### Weg 2: von Hand (ohne HACS)

1. Unter [Releases](https://github.com/Olf1337/ha-proxon-control/releases/latest) die neueste Version als *Source code (zip)*
   herunterladen und entpacken.
2. Den Ordner `custom_components/proxon_control` in den Konfigurationsordner von Home Assistant kopieren (z. B. mit der Samba-
   oder File-Editor-App), sodass er unter `/config/custom_components/proxon_control` liegt.
3. **Home Assistant neu starten.** Updates macht man auf diesem Weg ebenfalls von Hand (Ordner ersetzen, neu starten).

## Einrichtung

Die Anmeldung ist dieselbe wie in der App **Proxon Control**: **Device ID und Passwort** der Anlage.

**1. Integration hinzufügen:** *Einstellungen → Geräte & Dienste → Integration hinzufügen* → nach **Proxon** suchen →
**Proxon Control** wählen.

<img src="docs/setup-1-search.png" width="520" alt="Suche nach Proxon im Dialog Integration hinzufügen">

**2. Anmeldeart wählen:** fast immer **„Mit Device ID + Passwort anmelden“**. Das Bridge-Add-on ist nur für Sonderfälle (siehe unten).

<img src="docs/setup-2-choose.png" width="520" alt="Auswahl: mit Device ID und Passwort, über das Bridge-Add-on oder als Demo ohne Anlage">

**3. Device ID und Passwort eingeben** und **OK**. Die Verbindung „Heimnetz zuerst, Proxon-Server als Ausweichweg“ passt
für fast alle. Die IP-Adresse der Anlage nur eintragen, wenn sie nicht von selbst gefunden wird (z. B. anderes Subnetz oder
VLAN). Auf dem Raspberry Pi gibt es nur den Heimnetz-Weg, die Auswahl entfällt dort.

<img src="docs/setup-3-login.png" width="520" alt="Formular mit Device ID, Passwort, Verbindung und optionaler IP-Adresse">

**4. Fertig:** Unter *Einstellungen → Geräte & Dienste → Proxon Control* stehen jetzt das Gerät „Proxon“ und jeder
angeschlossene Raum als eigenes Gerät; in der Seitenleiste erscheint die Seite **„Proxon“** (Bilder oben).

<img src="docs/setup-4-integration.png" width="640" alt="Die Integration Proxon Control mit dem Gerät Proxon und den Räumen">

**Erst ausprobieren – Demo ohne Anlage:** Im Schritt 2 gibt es auch **„Demo“**. Dann richtet die Integration eine
simulierte Anlage ein: Alle Funktionen und die Seite „Proxon“ lassen sich ansehen und bedienen; die Werte bewegen sich wie bei
einer echten Anlage (Tagesverlauf, Wärmepumpe, Warmwasser mit Duschen, Räume) und reagieren auf Änderungen. Es geht nichts
über das Netzwerk. Die Entitäten heißen `…proxon_demo_…`, die Seite zeigt oben einen Hinweis „Demo“.

Die **echte Anlage verbinden** Sie später unter *⋮ → Neu konfigurieren* (oder über den Link im Demo-Hinweis): Anmeldeart
wählen, Device ID und Passwort bzw. Bridge eintragen. Sobald die Anmeldung klappt, wird die Demo vollständig entfernt –
Entitäten, Geräte, deren Verlauf und Langzeitstatistiken und ihre Einstellungen; nur der gewählte Look der Seite bleibt.
Klappt die Anmeldung nicht, bleibt die Demo unverändert. Eigene Automationen oder Dashboard-Karten, die Demo-Entitäten
verwenden, müssen danach auf die neuen Entitäten umgestellt werden.

**Später ändern:** Strompreis, Abfrageintervall, IP-Adresse und Ähnliches über das **Zahnrad**
(*Konfigurieren*) neben dem Eintrag. Passwort, Verbindungsart oder Adresse der Bridge über *⋮ → Neu konfigurieren* – ohne die
Integration zu löschen; die Verbindung wird vor dem Speichern getestet, Entitäten und Verlauf bleiben.

## Was die Integration anlegt

Nach der Einrichtung gibt es unter *Einstellungen → Geräte & Dienste → Proxon Control* ein Gerät „Proxon“ mit:

| Art | Entitäten |
|---|---|
| Thermostate | **Jeder angeschlossene Raum als eigenes Gerät mit Thermostat und Temperatur** (einem Bereich zuordenbar) (bis zu 20 Nebenräume, wie die Anlage sie meldet): Ist- und Soll-Temperatur, Modus „Wärmeelement aus“ oder „Wärmeelement freigegeben“, Sensor „Wärmeelement“ (nicht freigegeben / bereit / heizt), und was die Anlage gerade macht (Heizen / Kühlen / Lüften). Wohnzimmer 10–30 °C in 0,5-°C-Schritten, andere Räume 14–26 °C in ganzen Grad (wie in der Proxon-App) |
| Lüftung | **Als Ventilator**: Stufe 1–4 als Geschwindigkeit (25/50/75/100 %), Intensivlüftung als Voreinstellung „Intensivlüftung“. Passt zu den Ventilator-Karten und zu Sprachassistenten. Ausschalten geht nur über die Betriebsart „Aus“ (das würde die ganze Anlage ausschalten) |
| Warmwasser | **Als Warmwasserbereiter**: Ist- und Soll-Temperatur (20–55 °C) und Betriebsart Aus / Wärmepumpe / Wärmepumpe + E-Heizstab / nur E-Heizstab (nur mit Warmwasser-Wärmepumpe T300) |
| Wochenprogramm | **Lüftungs-Zeitprogramm der Anlage**: je Wochentag ein Sensor („06:00–08:00 Stufe 2 · 17:00–22:00 Stufe 3“, die drei Phasen als Attribute), „Zeitprogramm aktiv“, Uhr der Anlage. Bearbeiten direkt in den Geräten „Proxon Zeitprogramm Montag“ … „Sonntag“ (je Phase Beginn, Ende, Lüftungsstufe), Knöpfe „Montag → Di–Fr / alle Tage“, oder über die Aktionen *Zeitprogramm-Phase setzen* und *Zeitprogramm-Tag kopieren* |
| Auswahl | Betriebsart (ECO Komfort, Winter, Sommer, Ofenbetrieb, Aus; Urlaub wird angezeigt) |
| Zahlen | Lüftungsstufe 1–4, Grenzwert CO₂ 400–1500 ppm (nur mit CO₂-Sensor), Grenzwert Feuchte 0–100 %, Warmwasser 20–55 °C, E-Heizstab 20–70 °C, Dauer der Intensivlüftung |
| Schalter | Intensivlüftung, Kühlung, Warmwasser-Wärmepumpe, E-Heizstab, Legionellenschaltung, Legionellenschutz mit Sonne / planen (mit Tag und Uhrzeit), Wärmeelemente aller Räume |
| Sensoren | Raumtemperaturen, Innen (Mittel aller Räume), Frisch-/Zu-/Ab-/Fortluft, Warmwasser, Drehzahlen, CO₂, Feuchte, Lüftungsstufe (Ist), Restzeit Intensivlüftung, Restlaufzeit Filter (nach der an der Anlage eingestellten Standzeit), Betriebsstunden, 4-Wegeventil, Firmware, Warmwasser unten, Warmwasser-Ladezustand, Duschvorrat, Aktueller Betrieb, Wärmerückgewinnung, Stromkosten (mit Preis-Sensor) |
| Meldungen | „Filterwechsel bald nötig“, „Kompressor läuft“, „Störung“ (Fehlerwörter der Anlage als Attribute), Bypass, Erdwärmetauscher, PV-Eingang; Filterwechsel, Störung und eine falsch gehende Anlagenuhr erscheinen zusätzlich unter *Einstellungen → Reparaturen*, ebenso eine Woche ohne 60 °C im Warmwasser ohne Legionellenschutz |
| Urlaubsmodus | Schalter: Lüftung Stufe 1, Wohnzimmer 18 °C, übrige Räume −3 °C, Wärmeelemente aus, Warmwasser aus – beim Ausschalten werden die vorherigen Werte wiederhergestellt. Dazu ein Urlaubsplan mit Abreise und Rückkehr, der ihn selbst ein- und rechtzeitig vor der Rückkehr ausschaltet |
| Diagnose | Antwortzeit der Anlage, Verbindungsweg (Heimnetz / direkt über das Internet / über Vermittlungsserver; im Heimnetz exakt, über den Proxon-Server geschätzt), Uhr der Anlage und ihre Abweichung, Firmware (auch des Warmwasser-Moduls), Betriebsstunden, letzter Schreibfehler, Temperaturen, Druck und Ventile des Kältekreises |

**Was neu ist:** in [CHANGELOG.md](CHANGELOG.md) (und in den Release-Hinweisen auf GitHub). **Qualität:** Bronze, Silber und Gold der
Qualitätsstufen von Home Assistant, Selbsteinschätzung in [docs/quality-scale.md](docs/quality-scale.md).

## Die Seite „Proxon“

In der Seitenleiste erscheint die Seite **„Proxon“** – in einem von drei Designs (Bilder ganz oben) und für Handy, Tablet und Computer:

* **Zuhause:** die Anlage im Schnitt (Frisch-, Zu-, Ab- und Fortluft mit Temperaturen, Lüfter mit Drehzahl, Wärmepumpe), der Warmwasserspeicher
  (warmes Wasser in Litern, Duschminuten, Temperaturen) und jeder Raum als Kachel. Eingeschaltete Funktionen (Urlaub, Legionellenschutz,
  PV-Überschuss, Sommer/Winter …) stehen als kleine Kapseln in der Statuszeile; ein Tipp öffnet ihre Einstellung.
* **Energie:** der Verbrauch als Säulendiagramm, gestapelt aus Kompressor, Lüftung und Warmwasser – je Tag (Woche, Monat)
  oder je Monat (Jahr), mit Kosten und Hochrechnung; mit „‹ ›“ geht es zu früheren Wochen, Monaten und Jahren (aus der
  Statistik von Home Assistant). Darunter die **Kosten** – bisher (heute, Woche, Monat, Jahr) und voraussichtlich (Monat,
  Jahr, Schnitt pro Monat) –, die Leistung jetzt und die Laufzeiten von heute. Für die Kosten unter *Konfigurieren* einen
  Strompreis eintragen. Warmwasser ist **geschätzt** (die Anlage misst es nicht):
  Laufzeit von Wärmepumpe und Heizstab × ihre Leistung laut Datenblatt T300 (430 W und 1500 W, unter *Konfigurieren*
  änderbar, z. B. für einen BOOST-Heizstab). Der Knopf mit dem Pfeil lädt den gezeigten Zeitraum als **CSV-Datei**
  herunter (eine Zeile je Tag bzw. Monat; auf Deutsch mit „;“ und Dezimalkomma, damit Excel und Numbers Zahlen erkennen).
  Der Knopf daneben vergleicht mit dem Zeitraum davor (ein Strich je Säule, oben die Veränderung in Prozent); darunter gibt
  es den Zeitraum aufklappbar als Tabelle mit Summe, Durchschnitt, niedrigstem und höchstem Tag.
* **Warmwasser als Duschvorrat:** Wer lieber in Minuten Duschen als in Grad denkt, schaltet unter *Einstellungen →
  Automatiken* „Duschvorrat statt Temperatur“ ein. Dann stellen − und + auf „Zuhause“ 35–55 Minuten ein (40 °C, 8 l pro
  Minute, voller Speicher); die Integration wählt die niedrigste Solltemperatur, die dafür reicht. Duschtemperatur und
  Durchfluss (z. B. 6 l/min für einen Sparduschkopf) stellt man unter *Konfigurieren* ein. Der Sensor **„Warmwasser
  knapp“** ist an, solange der Duschvorrat unter einer einstellbaren Grenze liegt – praktisch für Automationen.
* **Kühlen:** Der Bereich „Kühlen“ schaltet die Kühlfreigabe der Wärmepumpe (sie kühlt im ECO-Komfort- und Sommerbetrieb);
  unter *Automatiken* gibt es **„Kühlen mit PV-Überschuss“**, das die Kühlung freigibt, solange genug Solarstrom übrig und
  es innen wärmer als gewünscht ist.
* **Einstellungen:** links die Bereiche (Lüftung, Wochenprogramm, Urlaub, Warmwasser, Automatiken, Kühlen, Nachtabsenkung) mit Kurzinfo, rechts der
  gewählte Bereich; auf dem Handy erst die Liste, dann der Bereich.
* **Sollwerte nur mit − und +** (gedrückt halten wiederholt): Wischen beim Scrollen verstellt nichts.
* **Vier Designs** (auf der Seite selbst unter *Einstellungen → Darstellung*, für Administratoren; gilt für alle): **Liquid Glass** – durchscheinende Karten über
  farbigen Flächen –, **Soft** – erhabene Karten und gedrückte Knöpfe auf einer ruhigen Fläche (angelehnt an
  Neumorphismus, aber mit vollem Textkontrast und farbigen Zuständen) –, **Leitstand** – ein ganz anderer Aufbau: kein Kartenstapel, sondern ein Pult aus Feldern mit feinen Linien;
  links die Luft mit Messanzeigen und den Stufen-Tasten, in der Mitte die Anlage, rechts das Warmwasser als Füllstand, unten
  die Räume wie Kanäle eines Mischpults; Ziffern in Monospace, Zustände als kleine Leuchten; auf dem Handy die Felder als
  Wisch-Seiten – oder **Kachelwand** – oben groß „Alles läuft.“,
  Räume als Reihe von Kacheln in der Farbe ihrer Temperatur, ein Tipp öffnet den Raum mit − und +, auf breiten
  Bildschirmen die Navigation links. Alle hell und dunkel wie das Gerät. Die Kachelwand lässt sich dort ebenfalls
  anpassen: Räume als Reihe oder Raster, Kachelgröße, Akzentfarbe.

Das frühere fertige Dashboard „Proxon Control“ (Aktion *Dashboard erstellen*, nur für Administratoren) ist **abgekündigt**: Es
funktioniert bis Version 2.0 weiter, danach entfällt es. Solange es existiert, steht ein Hinweis unter *Einstellungen → Reparaturen*.

**Theme des alten Dashboards:** Die Integration schreibt nichts in den Konfigurationsordner. Wer das Dashboard im Look „Proxon
Bento“ (oder „Proxon Glas“) möchte, lädt [`themes/proxon_control.yaml`](themes/proxon_control.yaml) aus diesem Repository nach
`/config/themes/`, achtet darauf, dass `configuration.yaml` unter `frontend:` die Zeile `themes: !include_dir_merge_named themes`
enthält, und führt danach unter *Werkzeuge → Aktionen* (vor Home Assistant 2026.8: *Entwicklerwerkzeuge*) „Frontend: Themes neu laden“ aus. Für die Seite „Proxon“ ist
kein Theme nötig.

## Qualitätssicherung

* **Neue Funktionen laufen zuerst an einer echten Anlage.** Sie erscheinen als Beta und werden an einer Proxon-Anlage
  (FWT mit Warmwasser-Wärmepumpe T300) im Alltag getestet – Raumtemperaturen, Warmwasser, Lüftung, die Seite „Proxon“ auf Handy
  und Computer. Erst wenn sich eine Beta dort bewährt hat, wird sie zur vollen Version (1.1.0 z. B. nach drei Betas).
* **Automatische Tests bei jeder Änderung:** über 330 Tests gegen eine nachgebildete Anlage mit dem aktuellen Home Assistant,
  darunter Browser-Tests der Seite „Proxon“ in Handy- und Desktop-Breite; mindestens 95 % des Codes sind abgedeckt. Dazu die
  Prüfungen von Home Assistant (hassfest) und HACS sowie Typ-, Stil- und Sicherheitsprüfungen (mypy, ruff, bandit). Ohne
  grüne Tests wird nichts veröffentlicht.
* **Geprüft von außen:** Die Aufnahme in den HACS-Katalog war mit einer Code-Prüfung durch das HACS-Team verbunden; die Integration
  erfüllt die Qualitätsstufen Bronze, Silber und Gold von Home Assistant (Selbsteinschätzung in
  [docs/quality-scale.md](docs/quality-scale.md)).
* **Nachvollziehbar gebaut:** Das kleine Hilfsprogramm für den Proxon-Server wird nur von GitHub Actions aus dem Quelltext
  gebaut und mit einem Herkunftsnachweis versehen (siehe unten).
* **Was wir nicht selbst testen können:** andere Firmware-Stände, Anlagen ohne T300 und echte Störungen. Wer so eine Anlage hat
  oder etwas Seltsames sieht: bitte ein [Issue](https://github.com/Olf1337/ha-proxon-control/issues) mit den Diagnosedaten
  (*Proxon Control → ⋮ → Diagnosedaten herunterladen*, ohne Passwort und IP-Adresse).

## Bekannte Grenzen

* Die **Uhr der Anlage** lässt sich nicht stellen – die Anlage lehnt das Schreiben übers Netz ab (die offizielle Registerliste
  erlaubt es nur mit Service-Berechtigung). Gestellt wird sie am Bedienpanel der Anlage.
* Der Ausweichweg über den **Proxon-Server** braucht Nabtos Bibliothek, die es nur für Linux auf Intel/AMD und Mac mit Apple-Chip gibt
  (Raspberry Pi: nur Heimnetz).
* **Eine Anlage pro Home Assistant.** Eine zweite lässt sich nicht hinzufügen; mehrere Anlagen kommen frühestens in einem
  späteren Release.
* Grenzwert CO₂ wirkt nur mit CO₂-Fühler; Grenzwert CO₂ und Feuchte steuern die Lüftung nur im ECO-Komfortbetrieb.

## Hinweise zu den Werten

Die Werte werden im eingestellten Intervall (Standard alle 10 Sekunden) gelesen. Es werden nur die Räume angelegt, die die Anlage als angeschlossen meldet
(wie die Raumliste der Proxon-App), und die Raumnamen stammen aus der Anlage. Welche Räume die Anlage meldet, steht beim ersten Abruf im
Home-Assistant-Protokoll („Proxon rooms: …“). Meldet die Anlage später einen weiteren Raum, bekommt er beim nächsten Abruf
sein Thermostat und seine Sensoren – ohne Neustart.

Raumtemperaturen: Das Wohnzimmer wird in hundertstel Grad gespeichert und lässt sich deshalb in 0,5-°C-Schritten einstellen. Die anderen Räume zeigen – wie in der
Proxon-App – ihren eigenen Grundwert plus ihren Versatz; die Anlage speichert den Versatz nur in ganzen Grad, deshalb gehen dort nur ganze Grad.

**Voraussetzung: Home Assistant 2026.3 oder neuer.** Die automatischen Tests laufen bei jeder Änderung mit dem aktuellen Home Assistant gegen eine
nachgebildete Anlage; im Alltag läuft die Integration mit Home Assistant 2026.11 an einer echten Anlage.

## Welche Systeme funktionieren?

* **Heimnetz-Verbindung: überall**, auch auf **Raspberry Pi / ARM**. Voraussetzung: Home Assistant und die Anlage sind im selben Netz (bzw. die Anlage ist
  per IP-Adresse erreichbar, UDP-Port 5570).
* **Proxon-Server (Ausweichweg)** läuft – wie in der Original-App – über die Nabto-Bibliothek. Diese gibt es nur für **Linux auf Intel/AMD (x86-64)** und
  **Mac mit Apple-Chip**:
  * **Home Assistant OS / Supervised / Container auf Intel- oder AMD-PC:** Home Assistant läuft dort auf Alpine Linux, in das Nabtos Bibliothek eigentlich
    nicht passt. Die Integration bringt deshalb ein kleines Hilfsprogramm (`bin/proxon-nabto-helper-linux-x86_64`) mit und lädt bei der ersten Verbindung
    über den Proxon-Server die passenden Debian-12-Systemdateien (glibc, ca. 5 MB) und Nabtos Bibliothek herunter (`/config/proxon_control/`). Es werden
    nur genau festgelegte Dateien geladen und mit ihrer SHA-256-Prüfsumme geprüft (die Debian-Pakete von deb.debian.org, sonst unverändert aus
    snapshot.debian.org); passt eine Prüfsumme nicht, bricht die Integration mit einer Meldung ab.
  * **Das Hilfsprogramm** wird ausschließlich von GitHub Actions aus dem Quelltext in `helper/` gebaut (Workflow „Build helper“) und mit einem
    Herkunftsnachweis versehen. Prüfen lässt sich eine Kopie mit
    `gh attestation verify custom_components/proxon_control/bin/proxon-nabto-helper-linux-x86_64 --repo Olf1337/ha-proxon-control`.
  * **Home Assistant Core auf Debian/Ubuntu (x86-64):** die Bibliothek wird direkt geladen.
  * **Raspberry Pi / ARM:** Hier gibt es keinen Ausweichweg über den Proxon-Server; die Integration nutzt nur das Heimnetz.

Die **Proxon-Bridge** (Add-on oder Docker-Container) ist nur noch für Sonderfälle gedacht, z. B. Home Assistant auf ARM in einem anderen Netz als die Anlage.

## Wie wird die Anlage angesprochen?

* **Im Heimnetz:** Home Assistant sucht die Anlage per Broadcast (oder nimmt die eingetragene IP-Adresse) und spricht sie direkt über UDP-Port 5570 an –
  so wie die Proxon-App, wenn das Handy im selben WLAN ist. Die Anlage nimmt nur Verbindungen mit einem vom Proxon-Portal unterschriebenen Zertifikat an;
  dieses holt die Integration einmalig. **Hinweis:** Die Daten laufen im Heimnetz unverschlüsselt (so arbeitet die Anlage lokal) – also nur in einem
  vertrauenswürdigen Netz verwenden.
* **Über den Proxon-Server:** Anmeldung mit Device ID und Passwort und die Fernzugriffs-Technik Nabto, wie in der Original-App. Die Anlage meldet sich selbst
  dort an; das funktioniert auch von außerhalb des Heimnetzes. Nabto entscheidet dabei selbst, ob die Daten direkt oder über seinen Vermittlungsserver laufen;
  der Diagnose-Sensor „Verbindungsweg“ schätzt das aus der Antwortzeit.

Welcher Weg gerade genutzt wird, zeigt das Attribut `via` des Sensors „Verbindungsweg“ (`local` oder `cloud`). Wechsel stehen im Protokoll.

## Sonderfall: Bridge auf einem anderen Rechner

Ab 0.8.0 braucht der Raspberry Pi keine Bridge mehr. Nur wenn Home Assistant auf ARM läuft **und** die Anlage nicht im selben Netz ist, kann die Verbindung
über die Proxon-Bridge auf einem x86-64-Rechner laufen (NAS mit Intel/AMD-Prozessor, Mini-PC, Server) mit Docker:

1. [`proxon_bridge/docker-compose.yml`](proxon_bridge/docker-compose.yml) in einen leeren Ordner auf diesem Rechner legen, Device ID, Passwort und einen
   langen, zufälligen **Zugriffsschlüssel** eintragen.
2. `docker compose up -d` – im Log sollte „logged in to …“ erscheinen.
3. In Home Assistant: *Integration hinzufügen → Proxon Control → „Über das Proxon-Bridge-Add-on“* – Adresse des Rechners, Port `8765` und derselbe Zugriffsschlüssel.

Ohne Zugriffsschlüssel kann jeder im Heimnetz die Anlage über die Bridge steuern – deshalb bitte immer einen setzen. Das gilt auch für das Add-on (Option „token“).

## Sonderfall: Proxon-Bridge-Add-on (nur amd64)

*Einstellungen → Add-ons → Add-on Store → ⋮ → Repositories* → Adresse dieses Repositories hinzufügen →
„Proxon Bridge“ installieren → im Reiter *Konfiguration* **Device ID** und **Passwort** eintragen → starten.
Im Protokoll des Add-ons sollte „logged in to …“ erscheinen. Das Add-on bietet die Werte auf Port 8765 an.

## Entfernen

1. *Einstellungen → Geräte & Dienste → Proxon Control* → ⋮ → **Löschen**. Damit verschwinden Geräte, Entitäten und die Seite „Proxon“.
2. In HACS (*Einstellungen → Marketplace*) „Proxon Control“ → ⋮ → **Entfernen**, dann Home Assistant neu starten.
3. Optional: den Ordner `/config/proxon_control/` (heruntergeladene Bibliothek und Zertifikat) löschen, ebenso ein früher
   angelegtes Dashboard „Proxon Control“ (*Einstellungen → Dashboards*) und – von älteren Versionen oder von Hand angelegt – die
   Theme-Datei `/config/themes/proxon_control.yaml`.

Ein Raum, den die Anlage nicht mehr meldet, lässt sich auf seiner Geräteseite einzeln löschen.

## Hinweise

* Der Proxon-Server und die Nabto-Bibliothek gehören den jeweiligen Herstellern; ändern diese ihren Dienst, kann die Verbindung über den Server ausfallen.
  Die Heimnetz-Verbindung braucht nach dem einmaligen Zertifikat keinen Dienst mehr.
* Im Heimnetz sind die Daten unverschlüsselt (wie bei der Anlage üblich). Die Anlage erlaubt pro Sitzung nur eine begrenzte Zahl von Abfragen; die
  Integration öffnet für jede Abfrage eine eigene Sitzung und schließt sie danach wieder.
* Das Bridge-Add-on ist im Heimnetz ohne Passwort erreichbar. Wer das nicht möchte, entfernt unter *Add-on → Netzwerk* den Port 8765
  und trägt in der Integration statt `homeassistant.local` den internen Namen des Add-ons ein (steht oben auf der Add-on-Seite als „Hostname“).
* Änderungen am Warmwasser (Temperatur, Wärmepumpe, E-Heizstab) übernimmt das Warmwasser-Modul der Anlage langsam. Die Integration wartet darauf bis zu
  einer Minute (Wärmepumpe an/aus bis zu 1,5 Minuten) und schickt den Wert zwischendurch noch zweimal. So lange dreht sich in Home Assistant der Ladekreis.
* Die Grenze für „Filterwechsel bald nötig“ (30 Tage) ist geschätzt; die Original-App nennt keine feste Grenze.

## Fehlersuche

* „Die Anlage hat im Heimnetz nicht geantwortet“: Ist Home Assistant im selben Netz? Hilft eine feste IP-Adresse der Anlage im Router, die unter
  *Konfigurieren* eingetragen wird? UDP-Port 5570 darf nicht von einer Firewall/VLAN-Regel blockiert sein. Wird das Zertifikat abgelehnt, holt die
  Integration beim nächsten Versuch automatisch ein neues; die Anlage muss dafür einmal online gewesen sein.
* Home Assistant in **Docker Desktop unter Windows (oder macOS)**: Die automatische Suche per Broadcast erreicht die Anlage dort nicht (die Broadcasts
  kommen nicht durch das Netz von Docker Desktop). Die IP-Adresse der Anlage unter *Konfigurieren* eintragen, dann klappt die Verbindung.

* „Permission denied“ beim Starten des Hilfsprogramms: Die Integration setzt die nötige Berechtigung jetzt selbst und weicht notfalls auf einen
  temporären Ordner aus, falls Home Assistant in `/config` keine Programme starten lässt.
* Fehlermeldung beim Anmelden: Unter *Einstellungen → System → Protokolle* steht der genaue Grund. Das Hilfsprogramm schreibt zusätzlich
  nach `/config/proxon_control/helper.log`.
* Nach dem Aktualisieren der Dateien Home Assistant neu starten. Heruntergeladene Dateien bleiben erhalten (`/config/proxon_control/`).
  Soll alles neu geladen werden, den Unterordner `runtime` darin über den File-Editor entfernen.

## Weitere Möglichkeiten

Wer seine Anlage ohne Modbus-Modul direkt am HESP-Bus mitlesen möchte, findet mit **PROXON HESP für Home Assistant** (DNier/proxon-hesp-homeassistant auf GitHub) einen anderen Weg.

## Support / Unterstützen

If this integration is useful to you, you can buy me a coffee. / Wenn dir die Integration gefällt, kannst du mir gerne einen Kaffee spendieren.

[![Buy me a coffee via PayPal](https://img.shields.io/badge/Buy%20me%20a%20coffee-PayPal-00457C?logo=paypal&logoColor=white&style=for-the-badge)](https://www.paypal.com/paypalme/olf1337)
