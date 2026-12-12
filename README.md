<p align="center">
  <img src="docs/logo.svg" width="128" alt="Proxon Control">
</p>

<h1 align="center">Proxon Control für Home Assistant</h1>

<p align="center">Lüftung, Wärmepumpe, Räume und Warmwasser (T300) der Proxon-Anlage in Home Assistant – lokal, mit Demo-Modus.</p>

<p align="center">
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Default-41BDF5" alt="HACS Default"></a>
  <a href="https://github.com/Olf1337/ha-proxon-control/releases/latest"><img src="https://img.shields.io/github/v/release/Olf1337/ha-proxon-control" alt="Release"></a>
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.3%2B-41BDF5?logo=homeassistant&amp;logoColor=white" alt="Home Assistant 2026.3+">
  <a href="https://github.com/Olf1337/ha-proxon-control/actions/workflows/validate.yml"><img src="https://github.com/Olf1337/ha-proxon-control/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="https://github.com/Olf1337/ha-proxon-control/actions/workflows/tests.yml"><img src="https://github.com/Olf1337/ha-proxon-control/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Olf1337/ha-proxon-control" alt="Lizenz MIT"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=Olf1337&amp;repository=ha-proxon-control&amp;category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="In HACS öffnen"></a>
  <a href="https://www.paypal.com/paypalme/olf1337"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-PayPal-00457C?logo=paypal&amp;logoColor=white" alt="Buy me a coffee"></a>
</p>

<p align="center"><a href="#english-summary">English summary</a> · <a href="#installation">Installation</a> · <a href="#einrichtung">Einrichtung</a> · <a href="CHANGELOG.md">Änderungen</a></p>

Die Proxon-Anlage (Frischluft-Wärmetechnik, Warmwasser-Wärmepumpe T300) komplett in Home Assistant – mit derselben Anmeldung wie die
Proxon-App: **Device ID + Passwort**. Lokal im Heimnetz, der Proxon-Server als Ausweichweg.

> **Erst ansehen, dann entscheiden – Demo-Modus:** Installieren, bei der Einrichtung **„Demo“** wählen. Eine simulierte Anlage
> zeigt alle Funktionen mit lebendigen Werten: Schaubild, Warmwasser, Räume, Energie, Automationen, alle Designs. Keine Anlage,
> kein Konto, kein Netzwerk nötig. Später mit *⋮ → Neu konfigurieren* die echte Anlage verbinden – die Demo verschwindet spurlos.

<p align="center">
  <img src="docs/panel-tiles.png" width="49%" alt="Seite Proxon, Design Kachelwand">
  <img src="docs/panel-glass.png" width="49%" alt="Seite Proxon, Design Liquid Glass">
</p>
<p align="center">
  <img src="docs/panel-tiles-phone.png" width="24%" alt="Kachelwand auf dem Handy">
  <img src="docs/panel-soft-phone.png" width="24%" alt="Soft auf dem Handy">
  <img src="docs/panel-energy.png" width="49%" alt="Energie mit Kosten und CSV-Download">
</p>
<p align="center"><sub>Aufnahmen mit der eingebauten Demo-Anlage.</sub></p>


## Funktionen

- **Jeder Raum ein Thermostat** – Ist, Soll, Wärmeelement, eigenes Gerät je Raum (einem Bereich zuordenbar).
- **Lüftung als Ventilator** – Stufe 1–4, Intensivlüftung, Betriebsart, Wochenprogramm ansehen und bearbeiten.
- **Warmwasser** – Temperatur, Ladezustand, warme Liter, **Duschminuten**, „voll um“.
- **Wärmepumpe** – Drehzahl, Leistung, Druckgas, Verdampferdruck als Instrumente, Takte und Laufzeiten von heute.
- **Energie und Kosten** – je Tag, Woche, Monat, Jahr; Hochrechnung, Vergleich, CSV-Export.
- **Eigene Seite „Proxon“** – Anlage als animiertes Schaubild, Warmwasser, Räume, Energie, Einstellungen. Vier Designs
  (Liquid Glass, Soft, Leitstand, Kachelwand), hell und dunkel, Handy bis Desktop.
- **Meldungen** – Filterwechsel, Störung, falsch gehende Uhr, fehlender Legionellenschutz, Anlage offline.
- **Jede Änderung wird zurückgelesen** – angezeigt wird, was die Anlage wirklich übernommen hat.

## Automationen – eingebaut, ohne YAML

Unter *Einstellungen → Automatiken* auf der Seite „Proxon“ ein- und ausschalten:

| Automation | Was sie tut |
|---|---|
| Warmwasser mit PV-Überschuss | lädt den Speicher höher, solange Solarstrom übrig ist |
| Warmwasser mit günstigem Strom | lädt bei niedrigem Strompreis (dynamischer Tarif) |
| Warmwasser-Boost | Heizstab springt ein, wenn das Warmwasser unter eine Grenze fällt |
| Duschvorrat statt Temperatur | Soll in Minuten Duschen statt in Grad |
| Legionellenschutz mit Sonne / geplant | 60 °C bevorzugt mit Solarstrom oder zu festem Termin |
| Kühlen mit PV-Überschuss | gibt die Kühlung frei, wenn Solarstrom übrig und es zu warm ist |
| Sommer-Nachtkühlung | lüftet stärker, wenn es draußen kühler ist; Hitzeschutz, wenn draußen wärmer |
| Sommer/Winter automatisch | wechselt die Betriebsart nach Außentemperatur |
| Elektrisches Heizen sperren | kein Raum heizt elektrisch; danach gelten die alten Freigaben wieder |
| Urlaub mit Plan | Abreise und Rückkehr; alles wird danach wiederhergestellt |

Dazu **Vorlagen (Blueprints)**: Störung melden, Anlage offline, Filter erinnern, Duschen/Feuchte-Boost, niemand zu Hause,
Abwesenheit, Ofenbetrieb, Außenluft.

## Installation

1. In HACS (ab Home Assistant 2026.11: *Einstellungen → Marketplace*) nach **Proxon Control** suchen → herunterladen.
2. Home Assistant neu starten.

Ohne HACS: `custom_components/proxon_control` aus dem [neuesten Release](https://github.com/Olf1337/ha-proxon-control/releases/latest)
nach `/config/custom_components/` kopieren, neu starten.

## Einrichtung

*Einstellungen → Geräte & Dienste → Integration hinzufügen → **Proxon Control***

<img src="docs/setup-2-choose.png" width="520" alt="Auswahl: Device ID und Passwort, Bridge-Add-on oder Demo">

- **Mit Device ID + Passwort** – die Daten aus der Proxon-App eintragen, fertig. Die Anlage wird im Heimnetz automatisch gefunden.
- **Demo** – simulierte Anlage zum Ausprobieren, ohne Netzwerk. Später unter *⋮ → Neu konfigurieren* die echte Anlage verbinden;
  die Demo wird dabei vollständig entfernt.
- **Bridge** – nur für Sonderfälle (siehe unten).

<img src="docs/setup-3-login.png" width="520" alt="Device ID, Passwort, Verbindung">

Danach gibt es das Gerät „Proxon“, jeden Raum als eigenes Gerät und die Seite **„Proxon“** in der Seitenleiste.
Strompreis, Abfrageintervall, Sensoren für PV und Strompreis: *Konfigurieren*. Passwort oder Verbindung: *⋮ → Neu konfigurieren*.

<img src="docs/setup-4-integration.png" width="640" alt="Integration mit Gerät Proxon und Räumen">

## Voraussetzungen

- Home Assistant **2026.3** oder neuer.
- **Heimnetz:** überall, auch Raspberry Pi. UDP-Port 5570 zur Anlage.
- **Proxon-Server (Ausweichweg):** nur Linux x86-64 (auch Home Assistant OS auf Intel/AMD) und macOS mit Apple-Chip –
  dafür lädt die Integration Nabtos Bibliothek einmalig nach (mit Prüfsumme). Raspberry Pi: nur Heimnetz.
- Eine Anlage pro Home Assistant.

## Qualität

- Jede Beta läuft erst an einer echten Anlage (FWT mit T300), bevor sie Version wird.
- Über 380 automatische Tests (inkl. Browser-Tests der Seite), mind. 95 % Abdeckung; hassfest, HACS, mypy, ruff, bandit.
- Im offiziellen HACS-Katalog; Qualitätsstufe Gold (Selbsteinschätzung: [docs/quality-scale.md](docs/quality-scale.md)).

## Grenzen

- Die Uhr der Anlage lässt sich nur am Bedienteil stellen.
- Grenzwert CO₂ nur mit CO₂-Fühler; CO₂- und Feuchtegrenze wirken nur im ECO-Komfortbetrieb.
- Im Heimnetz sind die Daten unverschlüsselt (so arbeitet die Anlage) – nur in vertrauenswürdigen Netzen nutzen.

## Sonderfall Bridge

Nur nötig, wenn Home Assistant auf ARM läuft **und** die Anlage in einem anderen Netz ist.

- **Add-on (amd64):** *Einstellungen → Add-ons → Repositories* → dieses Repository → „Proxon Bridge“ installieren, Device ID,
  Passwort und Zugriffsschlüssel (`token`) eintragen.
- **Docker auf x86-64:** [`proxon_bridge/docker-compose.yml`](proxon_bridge/docker-compose.yml) ausfüllen, `docker compose up -d`.

In der Integration dann „Über das Proxon-Bridge-Add-on“ mit Adresse, Port `8765` und demselben Schlüssel.

## Fehlersuche

- **Anlage im Heimnetz nicht gefunden:** feste IP-Adresse im Router vergeben und unter *Konfigurieren* eintragen; UDP 5570 nicht blockieren.
- **Docker Desktop (Windows/macOS):** Broadcasts kommen nicht durch – IP-Adresse der Anlage eintragen.
- **Anmeldung schlägt fehl:** Grund steht unter *Einstellungen → System → Protokolle* und in `/config/proxon_control/helper.log`.
- **Fehler melden:** [Issue](https://github.com/Olf1337/ha-proxon-control/issues) mit Diagnosedaten (*Proxon Control → ⋮ → Diagnosedaten herunterladen*;
  ohne Passwort und IP-Adresse).

## Entfernen

*Einstellungen → Geräte & Dienste → Proxon Control → ⋮ → Löschen*, danach in HACS entfernen und neu starten.
Optional `/config/proxon_control/` löschen.

## Hinweise

Inoffiziell – nicht von Proxon oder Nabto. Spricht die Anlage auf denselben Wegen an wie die Proxon-App; ändern die Hersteller ihren Dienst,
kann der Server-Weg ausfallen. Heimnetz-Protokoll nach [ha-lan-proxon](https://github.com/Fummy1990/ha-lan-proxon) (MIT,
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Das Hilfsprogramm für den Server-Weg wird nur von GitHub Actions aus `helper/` gebaut
(prüfbar mit `gh attestation verify … --repo Olf1337/ha-proxon-control`).

**Weitere Möglichkeiten:**
- Ohne Modbus-Modul am HESP-Bus mitlesen: **PROXON HESP für Home Assistant** (DNier/proxon-hesp-homeassistant auf GitHub).
- Mit dem Modbus-Modul der FWT (Modbus TCP oder RTU): **Proxon FWT (Modbus)** (bertel2020/HA-Proxon_FWT auf GitHub).

Änderungen: [CHANGELOG.md](CHANGELOG.md)

---

## English summary

Your **Proxon** fresh-air heat/ventilation unit (with T300 hot-water heat pump) in Home Assistant, using the **Device ID and password**
of the Proxon app. Local in the home network, Proxon's server as fallback.

- **Rooms** as thermostats, **ventilation** as a fan (level 1–4, boost), **hot water** with shower minutes and "full at", heat pump
  gauges, energy and costs with CSV export.
- **Page "Proxon"** in the sidebar: animated diagram of the unit, hot water, rooms, energy, settings – four looks, light and dark.
- **Built-in automations, no YAML:** hot water with solar surplus or cheap power, hot-water boost, legionella protection with sun
  or on schedule, cooling with solar surplus, summer night cooling, automatic summer/winter, holiday plan. Plus blueprints.
- **Demo mode – see everything before you decide:** choose "Demo" in the setup dialog. A simulated unit shows every function with
  live values; no unit, account or network needed. Connect your real unit later via *Reconfigure*; the demo is removed without a trace.

**Install:** HACS (*Settings → Marketplace*) → **Proxon Control** → restart → *Add integration → Proxon Control*.
Requires Home Assistant 2026.3+. Home network works everywhere (incl. Raspberry Pi); the server fallback needs Linux x86-64 or macOS on Apple silicon.

Unofficial; not made or endorsed by Proxon or Nabto.
