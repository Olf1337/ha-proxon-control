"""The connection check: each way to the unit on its own, with a tip where it fails."""
from __future__ import annotations

from types import SimpleNamespace

from custom_components.proxon_control import api as A
from custom_components.proxon_control import check as C

from .test_local import CERT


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


def test_two_units_in_the_network(tmp_path) -> None:
    two = found("192.168.1.9", "192.168.1.8")
    steps, closing = C.run_check(A.HybridApi(A.MODE_LOCAL, Way(), None), "abc", str(tmp_path), "de", discover=two, portal=lambda: None)
    assert steps[0].ok and steps[0].detail.startswith("2 Anlagen antworten: 192.168.1.8, 192.168.1.9") and "erreicht" in closing
    api = A.HybridApi(A.MODE_LOCAL, Way(A.RefusedError("code 32772")), None)
    assert "mehrere Anlagen" in C.run_check(api, "abc", str(tmp_path), "de", discover=two, portal=lambda: None)[1]
    api = A.HybridApi(A.MODE_LOCAL, Way(A.RefusedError("code 32772"), host="192.168.1.9"), None)
    closing = C.run_check(api, "abc", str(tmp_path), "en", discover=two, portal=lambda: None)[1]
    assert "192.168.1.8" in closing and "Clear the IP address" in closing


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


def test_a_unit_found_by_the_search_is_not_called_offline(tmp_path) -> None:
    for host, said in (("192.168.1.7", "IP address entered is not right"), (None, "answers the search")):
        way = Way(A.ProxonError("no answer"), host=host)
        _steps, closing = C.run_check(A.HybridApi(A.MODE_LOCAL, way, None), "abc", str(tmp_path), "en", discover=found("192.168.1.9"),
                                      portal=lambda: None)
        assert said in closing and "offline" not in closing


def test_the_report_to_copy_holds_nothing_personal(tmp_path) -> None:
    folder = tmp_path / "local" / "Abc.123"
    folder.mkdir(parents=True)
    (folder / "certificate.pem").write_text(CERT)
    failures = {"local": A.RefusedError("the unit refused the connection (code 32772)"), "cloud": A.ProxonError("user-abc.123@phc.proxon.de unknown at 80.1.2.3")}
    way = Way(AssertionError("tried again"), host="192.168.178.99")
    steps, closing = C.run_check(A.HybridApi(A.MODE_AUTO, way, way), "Abc.123", str(tmp_path), "de", discover=found("192.168.178.99"),
                                 portal=lambda: None, failures=failures)
    text = C.report(steps, closing, "de", "Abc.123", ["Proxon Control 9.9"])
    assert "0 Std. alt, von der Anlage noch nie angenommen" in text and "code 32772" in text and "192.168.x.x" in text
    assert "178" not in text and "abc.123" not in text.lower() and "@" not in text and "80.1.2" not in text


def test_the_answer_time_is_the_units_own() -> None:
    """Neither the search nor the pauses between the queries count (issue 17: 5005 ms in the check, 1 ms on the page)."""
    t = C.TEXT["de"]
    for values, said in (({"Antwortzeit": 1.2}, "Antwort in 1 ms"), ({"Antwortzeit": 0.3}, "Antwort in 1 ms"),
                         ({"Antwortzeit": 48.6}, "Antwort in 49 ms"), ({}, "Anlage antwortet")):
        step = C._answer(SimpleNamespace(test=lambda v=values: v), t)
        assert step.ok and step.detail == said
