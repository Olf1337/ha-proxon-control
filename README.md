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

<p align="center"><a href="README.en.md">English version</a> · <a href="#neu-in-250">Neu in 2.5.0</a> · <a href="#installation">Installation</a> · <a href="#einrichtung">Einrichtung</a> · <a href="#mehrere-anlagen">Mehrere Anlagen</a> · <a href="CHANGELOG.md">Änderungen</a></p>

Die Proxon-Anlage (Frischluft-Wärmetechnik, Warmwasser-Wärmepumpe T300) komplett in Home Assistant – mit derselben Anmeldung wie die
Proxon-App: **Device ID + Passwort**. Lokal im Heimnetz, der Proxon-Server als Ausweichweg.

> **Erst ansehen, dann entscheiden – Demo-Modus:** Installieren, bei der Einrichtung **„Demo“** wählen. Eine simulierte Anlage
> zeigt alle Funktionen mit lebendigen Werten: Schaubild, Warmwasser, Räume, Energie, Rückblick, Automationen, alle Designs. Keine Anlage,
> kein Konto, kein Netzwerk nötig. Später mit *⋮ → Neu konfigurieren* die echte Anlage verbinden – die Demo verschwindet spurlos.

<p align="center">
  <img src="docs/panel-tiles.png" width="49%" alt="Seite Proxon, Design Kachelwand">
  <img src="docs/panel-relief.png" width="49%" alt="Seite Proxon, Design Relief">
</p>
<p align="center">
  <img src="docs/panel-tiles-phone.png" width="24%" alt="Kachelwand auf dem Handy">
  <img src="docs/panel-relief-phone.png" width="24%" alt="Relief auf dem Handy">
  <img src="docs/panel-energy.png" width="49%" alt="Energie: Jetzt, Laufzeit und Diagramm">
</p>
<p align="center">
  <img src="docs/panel-review.png" width="49%" alt="Rückblick: Jahr, Monat, Spar-Rechner und Monate">
  <img src="docs/panel-kiosk.png" width="49%" alt="Wand-Tablet: Uhr, Zustand, Lüftung, Warmwasser und Räume">
</p>
<p align="center"><sub>Aufnahmen mit der eingebauten Demo-Anlage.</sub></p>


## Neu in 2.5.0

Das hat sich seit 2.4.1 geändert. Die vollständige Liste steht im [Änderungsprotokoll](CHANGELOG.md).

**Seite „Proxon“**

- **Karten einklappen:** „Weniger zeigen“ unter „Lüftungsanlage“ und „Warmwasser“ lässt nur die wichtigsten Werte und den Schalter stehen. Anlagenbild, Speicher und die Werte der T300 kommen mit „Mehr zeigen“ zurück. Gilt je Benutzer, nicht im Leitstand.
- **Links und Tasten klar getrennt:** Was ein Fenster öffnet (Lüftung, Wärmepumpe, T300, Verlauf), ist ein Link mit Symbol und Pfeil. Was etwas schaltet, ist eine Taste mit Schalter.
- **Erster Besuch:** Jeder neue Benutzer wählt zwischen „Nur das Wichtigste“ (Räume, Warmwasser, Lüftungsstufe) und „Alles zeigen“ mit Tour. Später umstellen: *Einstellungen → Darstellung → Einfache Ansicht*.
- **Schmale Handys:** Leiste unten, Raumkacheln, Jahresrückblick und die Liste aller Werte passen auf den Bildschirm.

**Verbindung**

- **Schnellerer Neustart:** etwa 2 statt 6 Sekunden (gemessen mit einer simulierten Anlage). Die Anlage wird zuerst unter ihrer letzten Adresse angesprochen und nur gesucht, wenn sie dort nicht antwortet. Das Wochenprogramm folgt ein paar Sekunden später.
- **Wiederholte Anfragen:** *Einstellungen → Verbindung* zeigt, wie viele Anfragen im Heimnetz in den letzten 24 Stunden wiederholt werden mussten, mit Bewertung und ab 5 % mit Tipps. Auch als Sensor „Wiederholte Anfragen“.
- **Wiederholen abschaltbar:** mit dem Schalter „Verlorene Anfragen wiederholen“, ab Werk an. Ist er aus, fällt die Abfrage bei einer verlorenen Antwort aus oder läuft über den Proxon-Server.
- **Bericht kopieren:** *Einstellungen → Verbindung* kopiert einen kurzen Text für GitHub oder das Forum: Versionen, Verbindung, Betriebsart, Störungen, Hinweise und Gesundheitscheck. Ohne Geräte-ID, Zugangsdaten und Raumnamen.

**Automatiken**

- **Werte gehen zuverlässig zurück:** Antwortet die Anlage beim Zurückstellen nicht, wird es spätestens nach 5 Minuten erneut versucht. Bisher konnte zum Beispiel das Warmwasser-Soll erhöht bleiben. Gilt für Warmwasser, Heizstab, Lüftungsstufe, Kühlung, Heizsperren, Schnellaktionen und Partymodus.
- **Legionellenschutz der Anlage:** wird nach einem Lauf der Automatik sicher wieder eingeschaltet.
- **Urlaub und gesicherte Einstellungen:** merken sich die üblichen Werte, nicht die vorübergehend erhöhten.

**Bedienung und Anzeige**

- **Schnell hin und zurück:** Wer Raum, Warmwasser oder Lüftungsstufe ändert und gleich zurückstellt, verliert die zweite Änderung nicht mehr. „Rückgängig“ beim Heizstab wirkt sofort.
- **Laufender Monat und laufendes Jahr:** werden stündlich aktualisiert, auch wenn die Seite auf dem Wand-Tablet tagelang offen ist.

**Weniger Fehlalarme**

- **T300-Verdampfer:** Hinweis erst, wenn er 30 Minuten unter der Abtau-Grenze der T300 bleibt. Werte unter 0 °C sind im Winter normal.
- **Überhitzung:** Hinweis im Gesundheitscheck erst, wenn sie 30 Minuten weit vom Soll liegt, nicht beim Abtauen.
- **Berichte und Meilensteine:** kommen nicht mehr doppelt.

## Funktionen

- **Eigene Seite „Proxon“** – Tabs Zuhause, Energie, Rückblick, Einstellungen; Anlage als animiertes Schaubild.
  Drei Designs (Relief in vier Farben, Leitstand, Kachelwand), hell und dunkel, Handy bis Desktop. Räume als Kacheln oder kompakt als Zeilen.
- **Jeder Raum ein Thermostat** – Ist, Soll, Wärmeelement, eigenes Gerät je Raum (einem Bereich zuordenbar).
- **Warm um** – liegt ein Raum unter Soll, zeigt die Kachel, wann er es erreicht; jeder Raum lernt sein Tempo.
- **Grenzen je Raum** – niedrigstes und höchstes Soll (Admins), z. B. Kinderzimmer bis 22 °C; ein Soll außerhalb wird zurückgesetzt.
- **Fenster offen** – erkannt am Temperaturabfall, Sensor je Raum.
- **Warum gerade?** – bei Lüftung, Warmwasser und Kühlung steht, welche Automatik eingreift, warum und was danach passiert.
- **Markierungen in den Verläufen** – im Tagesverlauf eines Raums und aller anderen Werte steht, was an dem Tag war: verstellte Werte (und von wo),
  Warmwasserladungen, Störungen, Filterwechsel.
- **Schimmel-Wächter** – je Raum die Feuchte an der kältesten Wandstelle; Hinweis bei Gefahr, auf Wunsch mehr lüften.
- **Wärmeelement-Check** – Hinweis, wenn ein Wärmeelement über 3 h heizt und der Raum nicht wärmer wird.
- **Lüftung als Ventilator** – Stufe 1–4, Intensivlüftung, Betriebsart, Wochenprogramm ansehen und bearbeiten.
- **Schnellaktionen** – eigene Knöpfe wie „Kochen“: setzen ein paar Werte und stellen sie nach der Zeit zurück; auch als Schalter in Home Assistant
  (Wandtaster, NFC-Tag, Handy-Widget), als Dashboard-Karte, auf dem Wand-Tablet und per Sprache. Auf Wunsch eine Handy-Nachricht 3 Minuten vor dem Ende.
- **Warmwasser** – Temperatur, Ladezustand, warme Liter, **Duschminuten**, „voll um“.
- **Heizstab-Bilanz** – Energie, Kosten, Stunden und Boost-Anteil des Heizstabs je Monat.
- **Wärmepumpe** – Drehzahl, Leistung, Druckgas, Verdampferdruck als Instrumente, Takte und Laufzeiten von heute,
  Vereisung und Abtauen je Tag, Betriebsstunden, Laufverhalten nach Außentemperatur.
- **Energie** – Jetzt und Laufzeit, je Tag, Woche, Monat, Jahr; Hochrechnung, Vergleich, CSV-Export, Kosten, Wochen-Ausblick.
- **Energie-Dashboard per Klick** – trägt den Strom der Anlage ins Energie-Dashboard von Home Assistant ein.
- **Rückblick** – eigener Tab:
  - Jahres- und Monatsrückblick als Karten zum Wischen: Wärme, COP, CO₂ gegenüber Gas, Kosten, kältester Tag, Abtauen,
    Wärmerückgewinnung, Wohlfühlen je Raum; als Bild oder PDF
  - Spar-Rechner: was 1 °C weniger (oder mehr) im Jahr an Strom und Euro ändert
  - Monate mit COP, Strom, Kosten, Abtauen und Wärmerückgewinnung
  - Haus-Check: Heizwärme am Tag bei 0 °C, Heizgrenze, mit Wohnfläche die geschätzte KfW-Stufe
  - Meilensteine: Wärme, CO₂ gespart, kalte Tage, bester COP, Tage ohne Störung
  - Warmwasser-Protokoll: jedes Aufheizen mit Dauer, Temperaturen, Strom und Heizstab-Anteil
  - Spar-Versuch: testet eine andere Lüftungsstufe, eine andere Warmwasser-Temperatur oder die Nachtabsenkung und rechnet das Wetter heraus
- **Berichte** – am 1. der Monatsbericht, jeden Montag der Wochenbericht, auf Wunsch aufs Handy.
- **Wand-Tablet** – eigene Ansicht `/proxon?kiosk`: Uhr, Zustand, Lüftung, Speicher mit Füllstand, Heizstab, Intensiv/Party, Räume; Vollbild, nachts gedimmt.
- **Dashboard-Karte** – „Proxon“ für eigene Dashboards, normal oder kompakt; dazu „Proxon Raum“, „Proxon Räume“ und „Proxon Warmwasser“.
- **Aktivität** – Home Assistant zeigt in ganzen Sätzen, was passiert ist: Schnellaktion gestartet, Warmwasser geladen, Filter gewechselt, Störung, Änderung am Gerät.
- **Automatiken pausieren** – alle Automatiken für 2 Stunden, bis morgen oder bis zum Beenden anhalten, z. B. für den Kundendienst.
- **Mehrere Anlagen** – z. B. Haupthaus und Einliegerwohnung in einem Home Assistant, jede mit eigener Seite, im Tab „Energie“ im Vergleich ([mehr](#mehrere-anlagen)).
- **Einfache Ansicht** – für Mitbewohner oder Kinder: nur Räume, Warmwasser und Lüftungsstufe (je Benutzer, beim ersten Besuch wählbar, sonst unter „Anpassen“ oder in den Einstellungen unter „Darstellung“).
- **Karten einklappen** – „Lüftungsanlage“ und „Warmwasser“ kurz oder ausführlich, je Benutzer.
- **Tour und Neuigkeiten** – geführte Tour durch die Seite; nach einem Update zeigt sie jede Neuerung einmal an ihrer Stelle.
- **Meldungen** – Filterwechsel (mit Tagen bis zur Abschaltung), Störung, falsch gehende Uhr, fehlender Legionellenschutz,
  Anlage offline, Wärmeelement ohne Wirkung, sinkende Wärmerückgewinnung.
- **Daten sichern** – Tageswerte als Datei herunterladen und einspielen, jeden Montag automatisch in `proxon_control_backups`.
- **Jede Änderung wird zurückgelesen** – angezeigt wird, was die Anlage wirklich übernommen hat.

<p align="center"><img src="docs/jahresrueckblick.png" width="100%" alt="Jahresrückblick: Karten zu Jahr, Wärme, kältestem Tag und Wärmerückgewinnung"></p>

## Dashboard-Karte

- Karte „Proxon“ für eigene Dashboards: Dashboard bearbeiten → Karte hinzufügen → Proxon.
- Zeigt Betrieb, wählbare Werte (Außen, Zuluft, Abluft, COP, CO₂, Feuchte, Leistung), Lüfterstufe 1–4 und Warmwasser, auf Wunsch die Betriebsart zum Umstellen (`mode: true`).
- Größe Normal oder Kompakt, im Look der Seite (Relief, Leitstand, Kachelwand); kommt mit der Integration, keine Ressource nötig. Ein Tipp öffnet die Seite „Proxon“.

```yaml
type: custom:proxon-card
size: normal        # oder compact
show: [aussen, zuluft, cop]
```

<p align="center"><img src="docs/dashboard-cards.png" width="100%" alt="Dashboard-Karten: Energie, Warmwasser und Räume"></p>

- Karte „Proxon Raum“: ein Raum mit Temperatur, Soll, − und +. Knopf für das Wärmeelement, auf Wunsch die Luftfeuchte. Glüht beim Heizen, ein Tipp öffnet das Thermostat.

```yaml
type: custom:proxon-control-room-card
room: 1             # Nummer des Raums, im Editor als Liste
name: Wohnzimmer    # optional
size: normal        # oder compact: eine Zeile
element: true       # Knopf für das Wärmeelement
humidity: sensor.wohnzimmer_luftfeuchte   # optional
```

- Karte „Proxon Räume“: alle Räume auf einmal, nach Stockwerk oder nur eines davon, normal oder kompakt.

```yaml
type: custom:proxon-rooms-card
floor: all          # oder "0" (Erdgeschoss), "1" (Obergeschoss), "-1" (Keller)
size: normal        # oder compact: eine Zeile je Raum
```

- Karte „Proxon Warmwasser“: Füllstand, Duschminuten, Temperaturen, Soll mit − und +. Der Speicher glüht beim Laden.

```yaml
type: custom:proxon-water-card
name: Warmwasser    # optional
```

- Karte „Proxon Energie“: Strom und Wärme von heute, COP der Wärmepumpe, Strom der letzten sieben Tage mit Warmwasser-Anteil.

```yaml
type: custom:proxon-energy-card
name: Energie       # optional
```

- Karte „Proxon Schnellaktionen“: deine Schnellaktionen als Knöpfe, mit Restzeit und „+15 min“. Im Editor alle oder nur einzelne.

```yaml
type: custom:proxon-quick-card
name: Küche         # optional; die Aktionen wählst du im Editor
```

## Assist (Sprache und Chat)

Ohne YAML, deutsch und englisch, zum Beispiel:

- „Wie lange kann ich noch duschen?“
- „Wie war der COP gestern?“
- „Wie geht es der Lüftungsanlage?“
- „Wann muss der Filter gewechselt werden?“
- „Stelle die Lüftung auf Stufe 3“
- „Wie viel Strom hat die Anlage heute verbraucht?“ · „Wie wird die nächste Woche?“
- „Starte den Partymodus“ · „Partymodus aus“
- „Starte Kochen“ · „Beende Kochen“ · „Verlängere Kochen“ (Namen deiner Schnellaktionen)

## Automationen – eingebaut, ohne YAML

Unter *Einstellungen → Automatiken* auf der Seite „Proxon“ ein- und ausschalten:

| Automation | Was sie tut |
|---|---|
| Warmwasser mit PV-Überschuss | lädt den Speicher höher, solange Solarstrom übrig ist |
| Warmwasser mit günstigem Strom | lädt bei niedrigem Strompreis (dynamischer Tarif) |
| Warmwasser-Boost | Heizstab springt ein, wenn das Warmwasser unter eine Grenze fällt (Warmwasser-Soll solange auf 55 °C, Heizstab-Soll auf 60 °C) |
| Duschvorrat statt Temperatur | Soll in Minuten Duschen statt in Grad |
| Legionellenschutz mit Sonne / geplant | 60 °C bevorzugt mit Solarstrom oder zu festem Termin |
| Legionellen-Prüfung | meldet, wenn das Warmwasser 7 Tage nicht 60 °C erreicht hat (ab Werk an, abschaltbar) |
| Kühlen mit PV-Überschuss | gibt die Kühlung frei, wenn Solarstrom übrig und es zu warm ist |
| Sommer-Nachtkühlung | lüftet stärker, wenn es draußen kühler ist; Hitzeschutz, wenn draußen wärmer |
| Sommer/Winter automatisch | wechselt die Betriebsart nach Außentemperatur |
| Fenster offen: Heizen sperren | sperrt das Wärmeelement eines Raums, solange dort ein Fenster offen ist |
| Schimmel-Wächter: mehr lüften | Lüftung eine Stufe höher (im ECO-Komfortbetrieb stündlich kurze Intensivlüftung), solange ein Raum an der kältesten Wandstelle zu feucht ist |
| Elektrisches Heizen sperren | kein Raum heizt elektrisch; danach gelten die alten Freigaben wieder |
| Raum-Wochenplan | je Raum Komfort- und Absenkzeiten (Mo–Fr, Sa–So); Handänderungen bleiben bis zum nächsten Wechsel |
| Partymodus | Intensivlüftung und alle Räume 1 °C wärmer für 3 Stunden, danach von selbst zurück |
| Urlaub sofort oder geplant | sofort per Schalter oder mit Abreise und Rückkehr; alles wird danach wiederhergestellt |

Dazu **Vorlagen (Blueprints)**: Störung melden, Anlage offline, Filter erinnern, Wärmepumpe auffällig, Duschen/Feuchte-Boost,
niemand zu Hause, Abwesenheit, Ofenbetrieb, Außenluft.

## Installation

1. In HACS (ab Home Assistant 2026.11: *Einstellungen → Marketplace*) nach **Proxon Control** suchen → herunterladen.
2. Home Assistant neu starten.

Ohne HACS: `custom_components/proxon_control` aus dem [neuesten Release](https://github.com/Olf1337/ha-proxon-control/releases/latest)
nach `/config/custom_components/` kopieren, neu starten.

**Update auf 2.0:** Das fertige Dashboard und die Aktion `proxon_control.create_dashboard` gibt es nicht mehr – die Seite
„Proxon“ ersetzt sie. Ein früher angelegtes Dashboard unter *Einstellungen → Dashboards* löschen.

## Einrichtung

*Einstellungen → Geräte & Dienste → Integration hinzufügen → **Proxon Control***

<img src="docs/setup-2-choose.png" width="520" alt="Auswahl: Device ID und Passwort, Bridge-Add-on oder Demo">

- **Mit Device ID + Passwort** – die Daten aus der Proxon-App eintragen, fertig. Die Anlage wird im Heimnetz automatisch gefunden.
- **Demo** – simulierte Anlage zum Ausprobieren, ohne Netzwerk. Später unter *⋮ → Neu konfigurieren* die echte Anlage verbinden;
  die Demo wird dabei vollständig entfernt.
- **Bridge** – nur für Sonderfälle (siehe unten).

<img src="docs/setup-3-login.png" width="520" alt="Device ID, Passwort, Verbindung">

Danach gibt es das Gerät „Proxon“, jeden Raum als eigenes Gerät und die Seite **„Proxon“** in der Seitenleiste.
Strompreis, Abfrageintervall, Sensoren für PV und Strompreis, eigener CO₂-Sensor (nur Anzeige, für Anlagen ohne CO₂-Fühler): *Konfigurieren*. Passwort oder Verbindung: *⋮ → Neu konfigurieren*.

<img src="docs/setup-4-integration.png" width="640" alt="Integration mit Gerät Proxon und Räumen">

## Mehrere Anlagen

Für Einliegerwohnung oder Doppelhaus: mehrere Proxon-Anlagen in einem Home Assistant (ab 2.4.0).

<p align="center">
  <img src="docs/units-main.png" width="49%" alt="Seite Haupthaus im Design Relief, beide Anlagen in der Seitenleiste">
  <img src="docs/units-flat.png" width="49%" alt="Seite Einliegerwohnung im Design Kachelwand">
</p>

- **Hinzufügen:** *Einstellungen → Geräte & Dienste → Integration hinzufügen → Proxon Control*, mit Device ID und Passwort der weiteren Anlage und einem Namen.
- **Eigene Seite** in der Seitenleiste, mit eigenem Design und eigener Anordnung.
- **Wechseln:** auf den Namen oben auf der Seite tippen. Die Auswahl zeigt auch, ob bei einer Anlage etwas zu prüfen ist.
- **Umbenennen:** bei der Anlage unter *Konfigurieren* „Name der Anlage“ oder *⋮ → Umbenennen*. Adresse der Seite und Entitäten bleiben gleich.
- **Dashboard-Karten:** im Editor unter „Anlage“ wählen, welche gemeint ist.
- **Sprache:** ohne Namen ist die erste Anlage gemeint, sonst „Stelle die Lüftung auf Stufe 3 in der Einliegerwohnung“.
- **Meldungen und Berichte** nennen die Anlage.
- **Eigene Automationen:** bei Proxon-Aktionen die Anlage auswählen.
- Bisher nur mit simulierten Anlagen getestet, Rückmeldungen gern als [Issue](https://github.com/Olf1337/ha-proxon-control/issues).

<p align="center"><img src="docs/units-cards.png" width="100%" alt="Dashboard-Karten von Haupthaus und Einliegerwohnung nebeneinander"></p>

<img src="docs/setup-5-second-unit.png" width="520" alt="Einrichtung der zweiten Anlage mit dem Feld Name der Anlage">

## Voraussetzungen

- Eine Proxon-Anlage, die mit der Proxon-App läuft (Device ID + Passwort). Getestet mit FWT 2 und T300.
  Für die FWT 1.0 mit Modbus Bridge siehe [Weitere Möglichkeiten](#hinweise).
- Home Assistant **2026.3** oder neuer.
- **Heimnetz:** überall, auch Raspberry Pi. UDP-Port 5570 zur Anlage.
- **Proxon-Server (Ausweichweg):** nur Linux x86-64 (auch Home Assistant OS auf Intel/AMD) und macOS mit Apple-Chip –
  dafür lädt die Integration Nabtos Bibliothek einmalig nach (mit Prüfsumme). Raspberry Pi: nur Heimnetz.

## Qualität

- Jede Beta läuft erst an einer echten Anlage (FWT mit T300), bevor sie Version wird.
- Über 400 automatische Tests (inkl. Browser-Tests der Seite), mind. 95 % Abdeckung; hassfest, HACS, mypy, ruff, bandit.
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

- **Verbindung prüfen:** *Proxon Control → ⋮ → Neu konfigurieren → Verbindung prüfen* testet Suche im Heimnetz, Zertifikat,
  Heimnetz und Proxon-Server einzeln, mit Tipps – auch wenn die Integration nicht startet. Nach einer Stunde ohne Antwort
  steht ein Hinweis unter *Reparaturen*.
- **Einzelne Abfragen fallen aus:** Auf der Proxon-Seite unter *Einstellungen → Verbindung* steht, wie viele Anfragen im Heimnetz wiederholt werden mussten, mit Tipps, wenn es zu viele sind. Das Wiederholen lässt sich dort auch ausschalten.
- **Anlage im Heimnetz nicht gefunden:** feste IP-Adresse im Router vergeben und unter *Konfigurieren* eintragen; UDP 5570 nicht blockieren.
- **Mehrere Proxon-Anlagen im selben Netz:** Die Suche nimmt die, die deine Zugangsdaten annimmt. Klappt das nicht, die IP-Adresse der eigenen Anlage eintragen. Beide nutzen: [Mehrere Anlagen](#mehrere-anlagen).
- **Docker Desktop (Windows/macOS):** Broadcasts kommen nicht durch – IP-Adresse der Anlage eintragen.
- **Anmeldung schlägt fehl:** Der Dialog zeigt, was klappt und was nicht, mit einem Text zum Kopieren. Mehr steht unter *Einstellungen → System → Protokolle* und in `/config/proxon_control/helper.log`.
- **Rückmeldung geben:** Auf der Proxon-Seite kopiert *Einstellungen → Verbindung → Bericht kopieren* einen kurzen Text mit Versionen, Verbindung, Störungen und Hinweisen, ohne Geräte-ID und Raumnamen.
- **Fehler melden:** [Issue](https://github.com/Olf1337/ha-proxon-control/issues) mit diesem Bericht und den Diagnosedaten (*Proxon Control → ⋮ → Diagnosedaten herunterladen*;
  ohne Passwort und IP-Adresse). Startet die Integration nicht, gibt es keine Diagnosedaten – dann den Bericht aus *Verbindung prüfen* und das Debug-Protokoll
  (*⋮ → Protokolle → Debug-Protokollierung aktivieren*, *Neu laden*, nach 1–2 Minuten wieder ausschalten).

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
- **FWT 1.0 mit Modbus Bridge** (Modbus TCP oder RTU): [Proxon FWT (Modbus)](https://github.com/bertel2020/HA-Proxon_FWT) von bertel2020.

Änderungen: [CHANGELOG.md](CHANGELOG.md)

---

English: [README.en.md](README.en.md)
