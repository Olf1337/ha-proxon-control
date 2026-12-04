# Sicherheit / Security

## Unterstützte Versionen / Supported versions

Sicherheitskorrekturen gibt es für die jeweils neueste Version (siehe [Releases](https://github.com/Olf1337/ha-proxon-control/releases/latest)).
Security fixes are made for the latest release.

## Eine Lücke melden / Reporting a vulnerability

Bitte **nicht** als öffentliches Issue, sondern vertraulich über
[„Report a vulnerability“](https://github.com/Olf1337/ha-proxon-control/security/advisories/new) im Reiter *Security* des
Repositorys. Beschreibe, was betroffen ist und wie es sich zeigt; Passwörter, Seriennummern oder vollständige
Diagnose-Dateien bitte nur, wenn sie nötig sind.

Please do **not** open a public issue; report privately via "Report a vulnerability" in the repository's *Security* tab.

Du bekommst in der Regel innerhalb einer Woche eine Antwort. Eine Korrektur erscheint als neue Version mit einem Hinweis
in den Release-Notizen. / You will usually get an answer within a week; a fix ships as a new release with a note.

## Was die Integration schützt / What the integration protects

- Zugangsdaten der Proxon-App liegen nur im Konfigurationseintrag von Home Assistant und gehen nur an Proxon bzw. die
  eigene Anlage. / Credentials stay in Home Assistant's config entry and go only to Proxon or your own unit.
- Das Hilfsprogramm in `custom_components/proxon_control/bin/` wird nur von GitHub Actions aus `helper/` gebaut und
  mit einem Herkunftsnachweis versehen; prüfen mit / The helper binary is built only by GitHub Actions and attested; verify with:
  `gh attestation verify custom_components/proxon_control/bin/proxon-nabto-helper-linux-x86_64 --repo Olf1337/ha-proxon-control`
