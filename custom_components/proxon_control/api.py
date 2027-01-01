"""The ways the integration reaches the unit. All are blocking; Home Assistant runs them in its executor.

LocalApi   - directly in the home network (plain Python, no cloud while running; a portal-signed certificate is fetched once).
DirectApi  - through the Proxon server / Nabto cloud (needs the Nabto library to load on this system).
HybridApi  - local first, the cloud when the unit can't be reached locally (and local again a few minutes later).
BridgeApi  - talks to the "Proxon Bridge" add-on over the home network.
"""
from __future__ import annotations

from datetime import UTC, datetime
import json
import logging
import threading
import time
import urllib.error
import urllib.request

from . import local, local_cert, registers
from .link_quality import SHORT, Drops
from .nabto import NabtoError, create_client

_LOGGER = logging.getLogger(__name__)

# connection modes of a Device ID login
MODE_AUTO = "auto"  # home network first, cloud as fallback
MODE_LOCAL = "local"  # home network only
MODE_CLOUD = "cloud"  # Proxon server / Nabto cloud only
MODES = [MODE_AUTO, MODE_LOCAL, MODE_CLOUD]
# seconds: after a failed local attempt, the auto mode uses the cloud this long before trying again - a lost answer is over
# soon, a home network that keeps failing is asked less and less
LOCAL_RETRIES = (60, 120, 300, 600)
LOCAL_RETRY = LOCAL_RETRIES[-1]
CERT_RENEW_AFTER = 24 * 3600  # seconds: a refused certificate younger than this is kept
CERT_RENEW_NEW_AFTER = 7 * 24 * 3600  # one the unit has never accepted is kept longer: a new one would start from the beginning
PATH_KEY = "Verbindung"  # value added to the data: "local" or "cloud"


class ProxonError(Exception):
    """Could not talk to the unit."""


class RefusedError(ProxonError):
    """The unit answers in the home network, but refuses the connection."""


class AuthError(ProxonError):
    """Device ID or password rejected."""


class TokenError(ProxonError):
    """The bridge wants another access key."""


class WriteNotAccepted(ProxonError):
    """The unit was written to, but reports another value when read back. `values` holds what it reports."""

    def __init__(self, key: str, wanted: float, got: float | None, values: dict) -> None:
        super().__init__(f"{key}: wanted {wanted}, the unit reports {got}")
        self.key, self.wanted, self.got, self.values = key, wanted, got, values


class DirectApi:
    def __init__(self, device_id: str, password: str, storage_dir: str) -> None:
        self.device_id = device_id.strip()
        self._password = password
        self._dir = storage_dir
        self._client = None
        self._lock = threading.Lock()
        self._names = registers.NameCache()

    def _connect(self):
        try:
            client = create_client(self._dir)
            client.login(self.device_id, self._password)
        except NabtoError as err:
            if err.status in (5, 6, 7, 8):  # certificate / portal login problems
                raise AuthError(str(err)) from err
            raise ProxonError(str(err)) from err
        except OSError as err:
            raise ProxonError(f"Download der Nabto-Dateien fehlgeschlagen: {err}") from err
        return client

    def _call(self, fn):
        with self._lock:
            for attempt in range(2):
                if self._client is None:
                    self._client = self._connect()
                try:
                    return fn(self._client)
                except NabtoError as err:
                    # session lost: log in again once
                    self._client.close()
                    self._client = None
                    if attempt == 1:
                        raise ProxonError(str(err)) from err
        raise ProxonError("unreachable")

    def test(self) -> dict[str, float]:
        return self.read()

    def read(self) -> dict[str, float]:
        return {**self._call(self._names.read), PATH_KEY: "cloud"}

    def read_schedule(self) -> dict[str, float]:
        return self._call(registers.read_schedule)

    def read_raw(self, chunks: list[list[tuple[int, int]]], data: bool = False) -> dict[str, int | None]:
        """Raw set points (or data points) for the diagnostics (one session)."""
        return self._call(lambda c: registers.read_raw(c, chunks, data))

    def write(self, key: str, value: float) -> dict:
        """Write and read back; returns the values the unit reports afterwards."""
        try:
            return self._call(lambda c: registers.write_and_verify(c, key, value))
        except registers.WriteMismatch as err:
            raise WriteNotAccepted(key, err.wanted, err.got, err.values) from err

    def close(self) -> None:
        with self._lock:
            if self._client:
                self._client.close()
                self._client = None


class LocalApi:
    """Directly in the home network. The certificate is fetched from the Proxon portal once (with Device ID and password),
    the unit is found by a broadcast unless its address is given (of several, the one that lets the certificate in). One session per task, closed afterwards."""

    def __init__(self, device_id: str, password: str, storage_dir: str, host: str | None = None, port: int = local.PORT) -> None:
        self.device_id = device_id.strip()
        self._password = password
        self._dir = storage_dir
        self._fixed_host = (host or "").strip() or None
        self.host = self._fixed_host
        self.port = port
        self._fp: bytes | None = None
        self._accepted: str | None = None  # the address that let the certificate in
        self._lock = threading.Lock()
        self.tasks = 0  # done or tried, for the diagnostics
        self.asked = self.resent = 0  # requests, and how many of them had to be sent again (link_quality.py)
        self.resend = True  # a request without an answer goes out once more (switch AnfragenWiederholen)
        self.drops = Drops()  # readings the unit left without an answer
        self._unheard = 0  # connections in a row nobody answered
        self._unheard_at = 0.0
        self._names = registers.NameCache()

    def _client(self, host: str, sends: int | None = None) -> local.LocalClient:
        client = local.LocalClient(host, self.port, self.device_id, self._certificate())
        client.sends = sends or self._sends
        return client

    @property
    def _sends(self) -> int:
        return local.SENDS if self.resend else 1

    def _certificate(self) -> bytes:
        if self._fp is None:
            try:
                self._fp = local.fingerprint(local_cert.ensure(self._dir, self.device_id, self._password))
            except local_cert.PortalRejected as err:
                raise AuthError(f"Proxon-Portal: {err}") from err
            except local_cert.CertificateError as err:
                raise ProxonError(f"Zertifikat für die lokale Verbindung: {err}") from err
        return self._fp

    def _open(self) -> local.LocalClient:
        """A connected client. Without a fixed address every unit that answers the search is tried until one lets the certificate in:
        a second home in the building may have a unit of its own (issue 17). A unit refuses before anything is read or written."""
        if self.host:
            client = self._client(self.host)
            try:
                client.connect()
                return client
            except local.LocalRejected as err:
                if self._fixed_host or not err.certificate:
                    raise self._refused({self.host: err}) from err
                self.host = None  # another unit may have this address now: search again
        home = local_cert.home(self._dir, self.device_id)
        refused: dict[str, local.LocalRejected] = {}
        if home:  # where it let us in before (kept across restarts): the search always takes its full 3 seconds
            client = self._client(home, 1)  # no answer: the search finds it, also at a new address
            try:
                client.connect()
            except local.LocalRejected as err:
                refused[home] = err
            except local.LocalError as err:
                _LOGGER.debug("Nothing at the unit's last address, searching: %s", err)
            else:
                client.sends = self._sends
                self.host = home
                return client
        hosts = sorted((f.host for f in local.discover(self.port)), key=lambda h: h != home)  # the one that let us in before comes first
        if not hosts and not refused:
            raise ProxonError("Die Anlage wurde im Heimnetz nicht gefunden (UDP-Port 5570).")
        silent: local.LocalError | None = None
        for host in hosts:
            if host in refused:
                continue
            client = self._client(host)
            try:
                client.connect()
            except local.LocalRejected as err:
                refused[host] = err
            except local.LocalError as err:
                silent = err
            else:
                self.host = host
                _LOGGER.info("Proxon unit found in the home network at %s (%s answered the search)", host, len(hosts))
                return client
        if refused:
            raise self._refused(refused, len({*hosts, *refused})) from next(iter(refused.values()))
        raise ProxonError(str(silent)) from silent

    def _refused(self, refused: dict[str, local.LocalRejected], found: int = 1) -> RefusedError:
        """What to say when no unit let us in, and whether the certificate is given up."""
        err = next(iter(refused.values()))
        text = str(err)
        if found > 1:
            text = f"Im Heimnetz antworten {found} Anlagen, keine nimmt die Verbindung an ({', '.join(refused)}): {err}"
        if len(refused) < found or not all(e.certificate for e in refused.values()):  # e.g. busy: nothing a new certificate would change
            return RefusedError(f"{text}. Die Anlage antwortet, nimmt aber gerade keine Verbindung an.")
        home = local_cert.home(self._dir, self.device_id)
        if home and home not in refused and not self._fixed_host:  # most likely someone else's unit, while the own one is off
            return RefusedError(f"{text}. Die eigene Anlage war zuletzt unter {home} erreichbar und antwortet nicht. Das Zertifikat bleibt "
                                "gespeichert. Hat sie eine neue Adresse, diese in den Verbindungsdaten eintragen.")
        # the unit gives this certificate no access. One that worked before is renewed (at most once a day, so the portal
        # isn't asked again and again); one that never did is kept for a week, so the unit has time to learn it.
        age = local_cert.age(self._dir, self.device_id)
        worked = local_cert.was_accepted(self._dir, self.device_id)
        if age is None or age > (CERT_RENEW_AFTER if worked else CERT_RENEW_NEW_AFTER):
            local_cert.forget(self._dir, self.device_id)
            self._fp, self._accepted = None, None
            return RefusedError(f"{text}. Die Anlage gibt dem Zertifikat keinen Zugriff. Beim nächsten Versuch wird ein neues geholt.")
        return RefusedError(f"{text}. Die Anlage antwortet, gibt dem Zertifikat aber noch keinen Zugriff. Es bleibt gespeichert.")

    def _call(self, fn):
        with self._lock:
            client = None
            self.tasks += 1
            try:
                client = self._open()
                if self._unheard and time.monotonic() - self._unheard_at <= SHORT.total_seconds():
                    self.asked += self._unheard  # not for a unit that was switched off
                    self.resent += self._unheard
                self._unheard = 0
                result = fn(client)
                if self._accepted != client.host:
                    local_cert.set_accepted(self._dir, self.device_id, client.host)
                    self._accepted = client.host
                return result
            except local.LocalRejected as err:  # let in at first, then refused in the middle of the task
                raise RefusedError(f"{err}. Die Anlage antwortet, nimmt aber gerade keine Verbindung an.") from err
            except local.LocalError as err:
                if client is None and self.resend:  # it was asked twice, and nothing was counted yet
                    self._unheard_at = self._unheard_at if self._unheard else time.monotonic()
                    self._unheard += 1
                if not self._fixed_host:
                    self.host = None  # the unit may have a new address: look again next time
                raise ProxonError(str(err)) from err
            finally:
                if client is not None:
                    client.close()
                    if client.sends > 1:  # not the scan for the diagnostics: it asks only once
                        self.asked += client.asked
                        self.resent += client.resent

    def test(self) -> dict[str, float]:
        return self.read()

    def read(self) -> dict[str, float]:
        try:
            values = self._call(self._names.read)
        except AuthError:
            raise
        except ProxonError as err:
            self.drops.failed(datetime.now(UTC), str(err))
            raise
        self.drops.works(datetime.now(UTC))
        return {**values, PATH_KEY: "local"}

    def read_schedule(self) -> dict[str, float]:
        return self._call(registers.read_schedule)

    def read_raw(self, chunks: list[list[tuple[int, int]]], data: bool = False) -> dict[str, int | None]:
        """Raw set points (or data points) for the diagnostics (one session)."""
        def scan(client: local.LocalClient) -> dict[str, int | None]:
            client.sends = 1  # an object the unit doesn't have may stay unanswered: asking again would only take long
            return registers.read_raw(client, chunks, data)

        return self._call(scan)

    def write(self, key: str, value: float) -> dict:
        try:
            return self._call(lambda c: registers.write_and_verify(c, key, value))
        except registers.WriteMismatch as err:
            raise WriteNotAccepted(key, err.wanted, err.got, err.values) from err

    def close(self) -> None:
        pass


class HybridApi:
    """Home network first, the cloud as fallback (mode "auto"), or only one of them."""

    SCHEDULE_LATER = True  # a real unit takes 1 to 2 seconds for the weekly schedule: at a restart it is read after the start

    def __init__(self, mode: str, local_api: LocalApi | None, cloud_api: DirectApi | None) -> None:
        self.mode = mode
        self.local = local_api
        self.cloud = cloud_api
        self.path: str | None = None
        self.failures: dict[str, ProxonError] = {}  # why each way failed when the last call reached the unit on none of them
        self._local_failed_at: float | None = None
        self._local_failures = 0  # in a row, without an answer in between
        # reading and writing can run at the same time (in different worker threads): the shared state is guarded
        self._state = threading.Lock()

    @property
    def link_counts(self) -> tuple[int, int] | None:
        """Requests in the home network and how many were sent again (None: only over the Proxon server)."""
        return (self.local.asked, self.local.resent) if self.local is not None and self.mode != MODE_CLOUD else None

    @property
    def resend(self) -> bool:
        """Whether a request in the home network goes out once more when no answer comes."""
        return self.local is None or self.local.resend

    @resend.setter
    def resend(self, on: bool) -> None:
        if self.local is not None:
            self.local.resend = on

    def _ways(self) -> list:
        if self.mode == MODE_LOCAL or self.cloud is None:
            return [self.local]
        if self.mode == MODE_CLOUD or self.local is None:
            return [self.cloud]
        with self._state:
            pause = LOCAL_RETRIES[min(max(self._local_failures, 1), len(LOCAL_RETRIES)) - 1]
            local_paused = self._local_failed_at is not None and time.monotonic() - self._local_failed_at < pause
        # while the home network pauses after a failure, it is still the last resort when the cloud fails too
        return [self.cloud, self.local] if local_paused else [self.local, self.cloud]

    def _run(self, action) -> tuple:
        """Try the ways in turn; returns (result, "local" / "cloud"). When all fail, the error names each way's reason
        (home network first) - the cloud's message alone ("check your firewall") hides why the home network failed."""
        last: ProxonError | None = None
        failed: dict[str, ProxonError] = {}
        ways = self._ways()
        for api in ways:
            try:
                result = action(api)
            except WriteNotAccepted:
                raise  # the unit answered but didn't take over the value: the other way wouldn't change that
            except ProxonError as err:
                if isinstance(err, AuthError) and api is ways[-1]:
                    raise  # Device ID / password wrong: Home Assistant asks to log in again
                last = err
                failed["local" if api is self.local else "cloud"] = err
                if api is self.local and self.mode == MODE_AUTO and self.cloud is not None:
                    with self._state:
                        if self._local_failed_at is None:
                            _LOGGER.warning("Proxon: home network connection failed (%s) - using the Proxon server for now", err)
                        self._local_failed_at = time.monotonic()
                        self._local_failures += 1
                continue
            path = "local" if api is self.local else "cloud"
            with self._state:
                if api is self.local:
                    if self._local_failed_at is not None:
                        _LOGGER.info("Proxon: home network connection works again")
                    self._local_failed_at = None
                    self._local_failures = 0
                self.path = path
            return result, path
        self.failures = failed
        if len(failed) > 1:
            raise ProxonError(f"Heimnetz: {failed['local']} · Proxon-Server: {failed['cloud']}") from last
        raise last or ProxonError("keine Verbindung")

    def test(self) -> dict[str, float]:
        return self._run(lambda api: api.test())[0]

    def read(self) -> dict[str, float]:
        data, path = self._run(lambda api: api.read())
        return {**data, PATH_KEY: path}

    def read_schedule(self) -> dict[str, float]:
        return self._run(lambda api: api.read_schedule())[0]

    def read_raw(self, chunks: list[list[tuple[int, int]]], data: bool = False) -> dict[str, int | None]:
        return self._run(lambda api: api.read_raw(chunks, data))[0]

    def write(self, key: str, value: float) -> dict:
        return self._run(lambda api: api.write(key, value))[0]

    def close(self) -> None:
        for api in (self.local, self.cloud):
            if api is not None:
                api.close()


class BridgeApi:
    def __init__(self, host: str, port: int, token: str | None = None) -> None:
        self._token = (token or "").strip()
        h = host.strip().rstrip("/")
        if not h.startswith(("http://", "https://")):
            h = f"http://{h}"
        self.base = f"{h}:{port}" if h.count(":") < 2 else h

    def _req(self, path: str, body: dict | None = None, timeout: float = 30) -> dict:
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        req = urllib.request.Request(self.base + path, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - local add-on address
                out = json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as err:
            answer: dict = {}
            try:
                answer = json.loads(err.read().decode())
                msg = answer.get("error", str(err))
            except ValueError:
                msg = str(err)
            if err.code == 401:
                raise AuthError(msg) from err
            if err.code == 403:  # access key of the bridge missing or wrong
                raise TokenError(msg) from err
            if err.code == 409:  # the unit did not take over the written value
                raise WriteNotAccepted(
                    str(answer.get("key", "")), float(answer.get("wanted", 0)), answer.get("got"), answer.get("values", {})
                ) from err
            raise ProxonError(msg) from err
        except (urllib.error.URLError, OSError, ValueError) as err:
            raise ProxonError(f"Bridge nicht erreichbar: {err}") from err
        return out

    def test(self) -> dict[str, float | str]:
        return self.read()

    def read(self) -> dict[str, float | str]:
        return {k: (v if isinstance(v, str) else float(v)) for k, v in self._req("/values").get("values", {}).items()}

    def read_schedule(self) -> dict[str, float]:
        """The add-on reads the weekly schedule itself (every few minutes) and includes it in /values."""
        return {}

    def write(self, key: str, value: float) -> dict:
        """The add-on writes and reads back; returns the values the unit reports afterwards."""
        # the add-on may wait up to 90 s for the hot-water module to take over a value
        return self._req("/write", {"key": key, "value": value}, timeout=150).get("values", {})

    def close(self) -> None:
        pass


def connect(device_id: str, password: str, storage_dir: str, mode: str = MODE_AUTO, host: str | None = None,
            cloud_possible: bool = True) -> HybridApi:
    """The way to the unit for a login with Device ID + password. Without Nabto's library (e.g. Raspberry Pi) only the
    home network is possible, whatever the mode says."""
    cloud = DirectApi(device_id, password, storage_dir) if mode != MODE_LOCAL and cloud_possible else None
    local_api = LocalApi(device_id, password, storage_dir, host) if mode != MODE_CLOUD or cloud is None else None
    return HybridApi(mode, local_api, cloud)
