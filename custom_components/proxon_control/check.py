"""The connection check ("Reconfigure" -> "Check the connection"): each way to the unit on its own, with a tip where it fails.

Works while the integration doesn't load (Home Assistant offers no diagnostics then): the home network search (UDP broadcast),
the certificate, the Proxon portal that signs it, the home network connection and the Proxon server (Nabto cloud). Blocking;
Home Assistant runs it in its executor.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import time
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
        "moved": "Eingetragen ist {f}, die Anlage antwortet aber unter {h}. Unter „Verbindung ändern“ die IP-Adresse anpassen oder leeren.",
        "none_fixed": "Keine Antwort auf die Suche (UDP-Port 5570). Eingetragen ist {f} – wird direkt versucht.",
        "none": "Keine Anlage antwortet (UDP-Port 5570). Taucht sie in der Geräteliste des Routers auf? Gleiches Netz wie Home "
                "Assistant (kein Gast-WLAN)? Läuft Home Assistant in Docker ohne Host-Netzwerk, die IP-Adresse fest eintragen.",
        "cert_ok": "vorhanden", "cert_none": "noch keines – wird beim ersten Kontakt vom Proxon-Portal geholt",
        "portal_ok": "erreichbar", "portal_bad": "nicht erreichbar ({e}) – nur für ein neues Zertifikat nötig",
        "answer": "Antwort in {ms} ms", "answer_plain": "Anlage antwortet", "unused": "nicht genutzt (Verbindungsart)",
        "no_lib": "auf diesem System nicht möglich (Nabto-Bibliothek fehlt, z. B. Raspberry Pi) – nur Heimnetz",
        "fine": "Die Integration erreicht die Anlage.",
        "offline": "Weder im Heimnetz noch über den Proxon-Server erreichbar. Meist liegt es an der Anlage selbst: einmal stromlos "
                   "machen (Sicherung ein paar Minuten aus), Netzwerkkabel bzw. WLAN prüfen. Geht auch die Proxon-App nicht, ist die "
                   "Anlage offline.",
        "refused": "Die Anlage ist im Heimnetz erreichbar, lehnt die Verbindung aber ab. Netzwerk und Adresse stimmen also. Das "
                   "Zertifikat bleibt gespeichert: Anlage online lassen und später noch einmal prüfen.",
    },
    "en": {
        "search": "Search in the home network", "cert": "Certificate", "portal": "Proxon portal", "local": "Home network connection",
        "cloud": "Proxon server",
        "found": "The unit answers at {h}", "found_fixed": "The unit answers at {h} (entered)",
        "moved": "{f} is entered, but the unit answers at {h}. Change or clear the IP address under \"Change the connection\".",
        "none_fixed": "No answer to the search (UDP port 5570). {f} is entered – tried directly.",
        "none": "No unit answers (UDP port 5570). Is it in the router's device list? Same network as Home Assistant (no guest "
                "Wi-Fi)? With Home Assistant in Docker without host network, enter the IP address.",
        "cert_ok": "present", "cert_none": "none yet – fetched from the Proxon portal on the first contact",
        "portal_ok": "reachable", "portal_bad": "not reachable ({e}) – only needed for a new certificate",
        "answer": "Answer in {ms} ms", "answer_plain": "The unit answers", "unused": "not used (connection setting)",
        "no_lib": "not possible on this system (no Nabto library, e.g. Raspberry Pi) – home network only",
        "fine": "The integration reaches the unit.",
        "offline": "Reachable neither in the home network nor through the Proxon server. Mostly it is the unit itself: switch it off "
                   "for a few minutes (fuse), check its network cable or Wi-Fi. If the Proxon app doesn't work either, the unit is "
                   "offline.",
        "refused": "The unit can be reached in the home network but refuses the connection. So network and address are right. The "
                   "certificate is kept: leave the unit online and check again later.",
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


def _answer(api, t: dict[str, str]) -> Step:
    started = time.monotonic()
    try:
        api.test()
    except ProxonError as err:
        return Step("", False, str(err), isinstance(err, RefusedError))
    return Step("", True, t["answer"].format(ms=round((time.monotonic() - started) * 1000)))


def run_check(api: HybridApi, device_id: str, storage_dir: str, language: str = "en",
              discover: Callable[[], list] = local.discover, portal: Callable[[], str | None] | None = None) -> tuple[list[Step], str]:
    """Each step's result, and a closing sentence."""
    t = TEXT["de" if language.startswith("de") else "en"]
    steps: list[Step] = []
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
        elif hosts:
            steps.append(Step("search", True, t["found"].format(h=", ".join(hosts))))
        else:
            steps.append(Step("search", False, t["none"]))
        has_cert = local_cert.load(storage_dir, device_id) is not None
        steps.append(Step("cert", True if has_cert else None, t["cert_ok"] if has_cert else t["cert_none"]))
        reason = (portal or (lambda: _portal(PORTAL_URL, 10)))()
        steps.append(Step("portal", reason is None, t["portal_ok"] if reason is None else t["portal_bad"].format(e=reason)))
        res = _answer(api.local, t)
        steps.append(Step("local", res.ok, res.detail, res.refused))
    else:
        steps.append(Step("local", None, t["unused"]))
    if api.cloud is not None:
        res = _answer(api.cloud, t)
        steps.append(Step("cloud", res.ok, res.detail))
    else:
        steps.append(Step("cloud", None, t["unused"] if api.mode == "local" else t["no_lib"]))
    reached = any(s.ok for s in steps if s.key in ("local", "cloud"))
    return steps, t["fine"] if reached else t["refused"] if any(s.refused for s in steps) else t["offline"]


def render(steps: list[Step], closing: str, language: str = "en") -> str:
    """The result as Markdown lines for the dialog."""
    t = TEXT["de" if language.startswith("de") else "en"]
    mark = {True: "✅", False: "❌", None: "➖"}
    return "\n".join([*(f"- {mark[s.ok]} **{t[s.key]}:** {s.detail}" for s in steps), "", f"**{closing}**"])
