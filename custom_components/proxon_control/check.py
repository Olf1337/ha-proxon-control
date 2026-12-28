"""The connection check ("Reconfigure" -> "Check the connection"): each way to the unit on its own, with a tip where it fails.

Works while the integration doesn't load (Home Assistant offers no diagnostics then): the home network search (UDP broadcast),
the certificate, the Proxon portal that signs it, the home network connection and the Proxon server (Nabto cloud). Blocking;
Home Assistant runs it in its executor.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import re
import urllib.error
import urllib.request

from . import local, local_cert
from .api import HybridApi, ProxonError, RefusedError

PORTAL_URL = "https://lscontrol.nabto.com/"


@dataclass
class Step:
    key: str
    ok: bool | None  # None: not used / only for information
    detail: str
    refused: bool = False  # the unit answered, but refused the connection


TEXT = {
    "de": {
        "search": "Suche im Heimnetz", "cert": "Zertifikat", "portal": "Proxon-Portal", "local": "Verbindung im Heimnetz",
        "cloud": "Proxon-Server",
        "found": "Anlage antwortet unter {h}", "found_fixed": "Anlage antwortet unter {h} (fest eingetragen)",
        "found_many": "{n} Anlagen antworten: {h}. Genommen wird die, die deine Zugangsdaten annimmt.",
        "moved": "Eingetragen ist {f}, die Anlage antwortet aber unter {h}. Die IP-Adresse in den Verbindungsdaten anpassen oder leeren.",
        "none_fixed": "Keine Antwort auf die Suche (UDP-Port 5570). Eingetragen ist {f} – wird direkt versucht.",
        "none": "Keine Anlage antwortet (UDP-Port 5570). Taucht sie in der Geräteliste des Routers auf? Gleiches Netz wie Home "
                "Assistant (kein Gast-WLAN)? Läuft Home Assistant in Docker ohne Host-Netzwerk, die IP-Adresse fest eintragen.",
        "cert_ok": "vorhanden, {a} alt, {w}", "worked": "von der Anlage schon angenommen", "never": "von der Anlage noch nie angenommen",
        "hours": "{n} Std.", "days": "{n} Tage", "cert_none": "noch keines – wird beim ersten Kontakt vom Proxon-Portal geholt",
        "portal_ok": "erreichbar", "portal_bad": "nicht erreichbar ({e}) – nur für ein neues Zertifikat nötig",
        "answer": "Antwort in {ms} ms", "answer_plain": "Anlage antwortet", "unused": "nicht genutzt (Verbindungsart)",
        "no_lib": "auf diesem System nicht möglich (Nabto-Bibliothek fehlt, z. B. Raspberry Pi) – nur Heimnetz",
        "fine": "Die Integration erreicht die Anlage.",
        "offline": "Weder im Heimnetz noch über den Proxon-Server erreichbar. Meist liegt es an der Anlage selbst: einmal stromlos "
                   "machen (Sicherung ein paar Minuten aus), Netzwerkkabel bzw. WLAN prüfen. Geht auch die Proxon-App nicht, ist die "
                   "Anlage offline.",
        "refused": "Die Anlage ist im Heimnetz erreichbar, lehnt die Verbindung aber ab. Netzwerk und Adresse stimmen also. Das "
                   "Zertifikat bleibt gespeichert: Anlage online lassen und später noch einmal prüfen.",
        "refused_many": "Im Heimnetz antworten mehrere Anlagen, keine nimmt die Verbindung an. Prüfen, ob Device ID und Passwort zur "
                        "eigenen Anlage gehören und ob sie online ist. Das Zertifikat bleibt gespeichert: später noch einmal prüfen.",
        "refused_other": "Die Anlage unter {f} lehnt die Verbindung ab, im Heimnetz antwortet aber noch eine andere ({h}). Die IP-Adresse "
                         "leeren, dann werden alle probiert.",
        "wrong_address": "Die eingetragene IP-Adresse stimmt nicht. Adresse anpassen oder leeren und noch einmal versuchen.",
        "seen": "Die Anlage antwortet auf die Suche, eine Verbindung kommt aber nicht zustande. In ein paar Minuten noch einmal "
                "versuchen. Hilft das nicht, den Bericht in ein Issue auf GitHub stellen.",
    },
    "en": {
        "search": "Search in the home network", "cert": "Certificate", "portal": "Proxon portal", "local": "Home network connection",
        "cloud": "Proxon server",
        "found": "The unit answers at {h}", "found_fixed": "The unit answers at {h} (entered)",
        "found_many": "{n} units answer: {h}. The one that accepts your login is used.",
        "moved": "{f} is entered, but the unit answers at {h}. Change or clear the IP address in the connection settings.",
        "none_fixed": "No answer to the search (UDP port 5570). {f} is entered – tried directly.",
        "none": "No unit answers (UDP port 5570). Is it in the router's device list? Same network as Home Assistant (no guest "
                "Wi-Fi)? With Home Assistant in Docker without host network, enter the IP address.",
        "cert_ok": "present, {a} old, {w}", "worked": "accepted by the unit before", "never": "never accepted by the unit yet",
        "hours": "{n} h", "days": "{n} days", "cert_none": "none yet – fetched from the Proxon portal on the first contact",
        "portal_ok": "reachable", "portal_bad": "not reachable ({e}) – only needed for a new certificate",
        "answer": "Answer in {ms} ms", "answer_plain": "The unit answers", "unused": "not used (connection setting)",
        "no_lib": "not possible on this system (no Nabto library, e.g. Raspberry Pi) – home network only",
        "fine": "The integration reaches the unit.",
        "offline": "Reachable neither in the home network nor through the Proxon server. Mostly it is the unit itself: switch it off "
                   "for a few minutes (fuse), check its network cable or Wi-Fi. If the Proxon app doesn't work either, the unit is "
                   "offline.",
        "refused": "The unit can be reached in the home network but refuses the connection. So network and address are right. The "
                   "certificate is kept: leave the unit online and check again later.",
        "refused_many": "Several units answer in the home network, none accepts the connection. Check that Device ID and password belong "
                        "to your own unit and that it is online. The certificate is kept: check again later.",
        "refused_other": "The unit at {f} refuses the connection, but another one answers in the home network ({h}). Clear the IP address, "
                         "then all of them are tried.",
        "wrong_address": "The IP address entered is not right. Change or clear it and try again.",
        "seen": "The unit answers the search, but no connection comes about. Try again in a few minutes. If that doesn't help, put "
                "the report into an issue on GitHub.",
    },
}


def _portal(url: str, timeout: float) -> str | None:
    """None when the portal answers (any HTTP status), else the reason."""
    try:
        with urllib.request.urlopen(url, timeout=timeout):  # noqa: S310 - fixed https address of the portal
            return None
    except urllib.error.HTTPError:
        return None
    except (urllib.error.URLError, OSError) as err:
        return str(getattr(err, "reason", err))


def _certificate(storage_dir: str, device_id: str, t: dict[str, str]) -> Step:
    if local_cert.load(storage_dir, device_id) is None:
        return Step("cert", None, t["cert_none"])
    hours = max(0, round((local_cert.age(storage_dir, device_id) or 0) / 3600))
    age = t["hours"].format(n=hours) if hours < 48 else t["days"].format(n=round(hours / 24))
    return Step("cert", True, t["cert_ok"].format(a=age, w=t["worked" if local_cert.was_accepted(storage_dir, device_id) else "never"]))


def _answer(api, t: dict[str, str], failed: ProxonError | None = None) -> Step:
    """Whether the unit answers this way; `failed`: it was just tried, with this error."""
    if failed is not None:
        return Step("", False, str(failed), isinstance(failed, RefusedError))
    try:
        values = api.test()
    except ProxonError as err:
        return Step("", False, str(err), isinstance(err, RefusedError))
    # the unit's own answer, as on the page: the whole task also holds the search (always 3 s) and the pauses between the queries (issue 17)
    ms = (values or {}).get("Antwortzeit")
    return Step("", True, t["answer_plain"] if ms is None else t["answer"].format(ms=max(1, round(ms))))


def run_check(api: HybridApi, device_id: str, storage_dir: str, language: str = "en",
              discover: Callable[[], list] = local.discover, portal: Callable[[], str | None] | None = None,
              failures: dict[str, ProxonError] | None = None) -> tuple[list[Step], str]:
    """Each step's result, and a closing sentence. `failures`: the ways just tried ("local", "cloud") aren't tried again."""
    failures = failures or {}
    t = TEXT["de" if language.startswith("de") else "en"]
    steps: list[Step] = []
    hosts: list[str] = []
    fixed: str | None = None
    if api.local is not None:
        fixed = api.local._fixed_host  # noqa: SLF001 - the address entered in the settings
        try:
            hosts = sorted({f.host for f in discover()})
        except OSError:
            hosts = []
        if fixed and fixed in hosts:
            steps.append(Step("search", True, t["found_fixed"].format(h=fixed)))
        elif fixed and hosts:
            steps.append(Step("search", False, t["moved"].format(f=fixed, h=", ".join(hosts))))
        elif fixed:
            steps.append(Step("search", None, t["none_fixed"].format(f=fixed)))
        elif len(hosts) > 1:
            steps.append(Step("search", True, t["found_many"].format(n=len(hosts), h=", ".join(hosts))))
        elif hosts:
            steps.append(Step("search", True, t["found"].format(h=", ".join(hosts))))
        else:
            steps.append(Step("search", False, t["none"]))
        steps.append(_certificate(storage_dir, device_id, t))
        reason = (portal or (lambda: _portal(PORTAL_URL, 10)))()
        steps.append(Step("portal", reason is None, t["portal_ok"] if reason is None else t["portal_bad"].format(e=reason)))
        res = _answer(api.local, t, failures.get("local"))
        steps.append(Step("local", res.ok, res.detail, res.refused))
    else:
        steps.append(Step("local", None, t["unused"]))
    if api.cloud is not None:
        res = _answer(api.cloud, t, failures.get("cloud"))
        steps.append(Step("cloud", res.ok, res.detail))
    else:
        steps.append(Step("cloud", None, t["unused"] if api.mode == "local" else t["no_lib"]))
    reached = any(s.ok for s in steps if s.key in ("local", "cloud"))
    if reached:
        return steps, t["fine"]
    if any(s.refused for s in steps):
        others = [h for h in hosts if h != fixed]
        if fixed and others:
            return steps, t["refused_other"].format(f=fixed, h=", ".join(others))
        if len(hosts) > 1:
            return steps, t["refused_many"]
        return steps, t["refused"]
    if hosts:  # the unit is there: not offline
        return steps, t["wrong_address" if steps[0].ok is False else "seen"]
    return steps, t["offline"]


def render(steps: list[Step], closing: str, language: str = "en") -> str:
    """The result as Markdown lines for the dialog."""
    t = TEXT["de" if language.startswith("de") else "en"]
    mark = {True: "✅", False: "❌", None: "➖"}
    return "\n".join([*(f"- {mark[s.ok]} **{t[s.key]}:** {s.detail}" for s in steps), "", f"**{closing}**"])


def report(steps: list[Step], closing: str, language: str, device_id: str, about: list[str]) -> str:
    """The result as plain text to copy into an issue or a forum: without the Device ID, e-mail and IP addresses."""
    t = TEXT["de" if language.startswith("de") else "en"]
    mark = {True: "OK", False: "X", None: "-"}
    text = "\n".join([*about, *(f"[{mark[s.ok]}] {t[s.key]}: {s.detail}" for s in steps), closing])
    if device_id.strip():
        text = re.sub(re.escape(device_id.strip()), "***", text, flags=re.IGNORECASE)
    text = re.sub(r"\S+@[\w-]+(?:\.[\w-]+)+", "***", text)
    return re.sub(r"\b(\d{1,3})\.(\d{1,3})\.\d{1,3}\.\d{1,3}\b", r"\1.\2.x.x", text)
