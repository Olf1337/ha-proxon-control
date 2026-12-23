"""The connection check: each way to the unit on its own, with a tip where it fails."""
from __future__ import annotations

from types import SimpleNamespace

from custom_components.proxon_control import api as A
from custom_components.proxon_control import check as C


class Way:
    def __init__(self, error: Exception | None = None, host: str | None = None) -> None:
        self.error, self._fixed_host = error, host

    def test(self) -> dict:
        if self.error:
            raise self.error
        return {}


def found(*hosts):
    return lambda: [SimpleNamespace(host=h, port=5570) for h in hosts]


def keys(steps):
    return {s.key: s.ok for s in steps}


def test_all_fine(tmp_path) -> None:
    api = A.HybridApi(A.MODE_AUTO, Way(), Way())
    steps, closing = C.run_check(api, "abc", str(tmp_path), "de", discover=found("192.168.1.9"), portal=lambda: None)
    assert keys(steps) == {"search": True, "cert": None, "portal": True, "local": True, "cloud": True}
    assert steps[0].detail == "Anlage antwortet unter 192.168.1.9" and closing.startswith("Die Integration erreicht")


def test_the_unit_moved_to_another_address(tmp_path) -> None:
    api = A.HybridApi(A.MODE_AUTO, Way(A.ProxonError("timeout"), host="192.168.1.9"), Way())
    steps, _ = C.run_check(api, "abc", str(tmp_path), "de", discover=found("192.168.1.44"), portal=lambda: None)
    assert steps[0].ok is False and "192.168.1.44" in steps[0].detail and "192.168.1.9" in steps[0].detail


def test_nothing_answers_says_it_is_the_unit(tmp_path) -> None:
    """charma's case (Dec 2026): neither the app nor the integration - most likely the unit is offline."""
    api = A.HybridApi(A.MODE_AUTO, Way(A.ProxonError("nicht gefunden")), Way(A.ProxonError("servers could not be reached")))
    steps, closing = C.run_check(api, "abc", str(tmp_path), "en", discover=found(), portal=lambda: "timed out")
    assert keys(steps) == {"search": False, "cert": None, "portal": False, "local": False, "cloud": False}
    assert "router" in steps[0].detail and "offline" in closing
    text = C.render(steps, closing, "en")
    assert text.startswith("- ❌ **Search in the home network:**") and "❌ **Proxon server:** servers could not be reached" in text


def test_a_unit_that_refuses_is_not_called_offline(tmp_path) -> None:
    api = A.HybridApi(A.MODE_AUTO, Way(A.RefusedError("code 32772"), host="10.0.0.5"), None)
    steps, closing = C.run_check(api, "abc", str(tmp_path), "de", discover=found("10.0.0.5"), portal=lambda: None)
    assert keys(steps)["local"] is False and "lehnt die Verbindung aber ab" in closing and "offline" not in closing


def test_fixed_address_without_broadcast_and_no_cloud(tmp_path) -> None:
    """Docker without host network: no broadcast answers, the entered address is tried directly; no Nabto library."""
    api = A.HybridApi(A.MODE_AUTO, Way(host="10.0.0.5"), None)
    steps, closing = C.run_check(api, "abc", str(tmp_path), "en", discover=found(), portal=lambda: None)
    assert keys(steps) == {"search": None, "cert": None, "portal": True, "local": True, "cloud": None}
    assert "10.0.0.5" in steps[0].detail and "Raspberry" in steps[-1].detail and "reaches" in closing


def test_cloud_only_and_a_failing_search(tmp_path) -> None:
    def broken():
        raise OSError("no broadcast")
    api = A.HybridApi(A.MODE_CLOUD, None, Way())
    steps, _ = C.run_check(api, "abc", str(tmp_path), "de", discover=broken)
    assert keys(steps) == {"local": None, "cloud": True}
    api = A.HybridApi(A.MODE_AUTO, Way(), Way())
    steps, _ = C.run_check(api, "abc", str(tmp_path), "de", discover=broken, portal=lambda: None)
    assert steps[0].ok is False  # an error while searching is "nothing found"


def test_the_portal_answering_with_an_error_status_is_reachable(monkeypatch) -> None:
    import urllib.error

    def http_error(*a, **k):
        raise urllib.error.HTTPError("u", 404, "nope", None, None)
    monkeypatch.setattr(C.urllib.request, "urlopen", http_error)
    assert C._portal("https://x", 1) is None

    def down(*a, **k):
        raise urllib.error.URLError("no route")
    monkeypatch.setattr(C.urllib.request, "urlopen", down)
    assert C._portal("https://x", 1) == "no route"

    class Ok:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False
    monkeypatch.setattr(C.urllib.request, "urlopen", lambda *a, **k: Ok())
    assert C._portal("https://x", 1) is None
