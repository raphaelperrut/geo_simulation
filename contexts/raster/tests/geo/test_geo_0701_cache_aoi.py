"""GEO-0701 lote 4a: AOI cache domain + application, with in-memory fakes."""

import hashlib
import threading
import time
from datetime import UTC, datetime, timedelta

import pytest

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0701_cache_aoi import (
    CacheDecision,
    PreloadResult,
    TransientFetchError,
    clear_tenant_cache,
    decide_cache_allowed,
    expire_idle_entries,
    plan_aoi_tiles,
    preload_aoi,
    sanitize_url_template,
)
from contexts.raster.domain.geo_0701_cache_aoi import (
    CACHE_IDLE_TTL,
    AoiCacheError,
    AoiRequest,
    AoiTooLargeError,
    CacheEntry,
    CacheNotAllowedError,
    InvalidAoiError,
    PreloadIncompleteError,
    Provenance,
    make_cache_key,
)

pytestmark = pytest.mark.geo

T0 = datetime(2026, 1, 1, tzinfo=UTC)
BBOX = (-10.0, -10.0, 10.0, 10.0)
URL = "https://user:pass@tiles.example.com:8443/{z}/{x}/{y}.png?key=SECRET&style=sat"


class FakeClock:
    def __init__(self) -> None:
        self.current = T0
        self._lock = threading.Lock()

    def now(self) -> datetime:
        return self.current

    def advance(self, seconds: float) -> None:
        with self._lock:
            self.current += timedelta(seconds=seconds)


class FakeSleeper:
    def __init__(self, clock: FakeClock) -> None:
        self.clock = clock
        self.durations: list[float] = []

    def sleep(self, seconds: float) -> None:
        self.durations.append(seconds)
        self.clock.advance(seconds)


class FakeFetcher:
    def __init__(
        self,
        *,
        fail_always: bool = False,
        fail_tiles: set[TileAddress] | None = None,
        delay: float = 0.0,
    ) -> None:
        self.fail_always = fail_always
        self.fail_tiles = fail_tiles or set()
        self.delay = delay
        self.calls: list[TileAddress] = []
        self.active = 0
        self.max_active = 0
        self._lock = threading.Lock()

    def fetch_tile(self, address: TileAddress) -> bytes:
        with self._lock:
            self.calls.append(address)
            self.active += 1
            self.max_active = max(self.max_active, self.active)
        try:
            if self.delay:
                time.sleep(self.delay)
            if self.fail_always or address in self.fail_tiles:
                raise TransientFetchError("503")
            return f"tile-{address.z}-{address.x}-{address.y}".encode()
        finally:
            with self._lock:
                self.active -= 1


class FakeStore:
    def __init__(self, clock: FakeClock) -> None:
        self.clock = clock
        self.data: dict[str, tuple[CacheEntry, bytes]] = {}
        self._lock = threading.Lock()

    def put_tile(self, key: str, content: bytes) -> None:
        with self._lock:
            if key in self.data:
                raise FileExistsError(key)
            now = self.clock.now()
            self.data[key] = (CacheEntry(key, now, now), content)

    def get_tile(self, key: str) -> bytes | None:
        item = self.data.get(key)
        return item[1] if item else None

    def touch(self, key: str, *, at: datetime | None = None) -> None:
        entry, content = self.data[key]
        self.data[key] = (CacheEntry(key, entry.created_at, at or self.clock.now()), content)

    def list_expired(self, now: datetime) -> tuple[str, ...]:
        return tuple(k for k, (e, _) in self.data.items() if e.is_expired(now))

    def delete(self, key: str) -> None:
        self.data.pop(key, None)

    def delete_tenant(self, tenant: str) -> int:
        keys = [k for k in self.data if k.startswith(f"{tenant}/")]
        for k in keys:
            del self.data[k]
        return len(keys)


class FakeCatalog:
    def __init__(self, *, granted: bool = False, require_attestation: bool = False) -> None:
        self.granted = granted
        self.require_attestation = require_attestation

    def decide(
        self, provider_policy_id: str | None, capability: str, at: datetime, **kwargs: object
    ) -> str:
        assert capability == "can_persist_source_pixels"
        if not self.granted:
            return "DENY"
        if self.require_attestation and kwargs.get("expected_text_hash") is None:
            return "REQUIRE_ATTESTATION"
        return "ALLOW"


class RaisingCatalog:
    def decide(
        self, provider_policy_id: str | None, capability: str, at: datetime, **kwargs: object
    ) -> str:
        raise RuntimeError("catalog down")


def _request(zoom: int = 2, bbox: tuple[float, float, float, float] = BBOX) -> AoiRequest:
    return AoiRequest("t1", "p1", "src", bbox, zoom)


def _env() -> tuple[FakeClock, FakeSleeper, FakeStore]:
    clock = FakeClock()
    return clock, FakeSleeper(clock), FakeStore(clock)


def _run(
    fetcher: FakeFetcher,
    clock: FakeClock,
    sleeper: FakeSleeper,
    store: FakeStore,
    request: AoiRequest,
    url: str = URL,
) -> PreloadResult:
    decision = decide_cache_allowed(
        source_id=request.source_id,
        provider_policy_id="pol",
        at=T0,
        owner_exception_source_ids=frozenset(),
        catalog=FakeCatalog(granted=True),
    )
    return preload_aoi(
        request,
        fetcher=fetcher,
        store=store,
        clock=clock,
        sleeper=sleeper,
        url_template=url,
        decision=decision,
    )


def test_plan_exact_for_known_bbox() -> None:
    plan = plan_aoi_tiles(_request())
    assert plan.tiles == (
        TileAddress(2, 1, 1),
        TileAddress(2, 2, 1),
        TileAddress(2, 1, 2),
        TileAddress(2, 2, 2),
    )
    assert plan.count == 4 and len(set(plan.tiles)) == 4


def test_limit_refused_before_any_fetch() -> None:
    clock, sleeper, store = _env()
    fetcher = FakeFetcher()
    with pytest.raises(AoiTooLargeError):
        _run(fetcher, clock, sleeper, store, _request(zoom=10))
    assert fetcher.calls == []


@pytest.mark.parametrize(
    "bbox",
    [
        (170.0, -10.0, -170.0, 10.0),  # antimeridian
        (-10.0, 85.5, 10.0, 89.0),  # pole
        (-10.0, 10.0, 10.0, -10.0),  # inverted
        (-10.0, -10.0, float("nan"), 10.0),
    ],
)
def test_invalid_bbox_refused(bbox: tuple[float, float, float, float]) -> None:
    with pytest.raises(InvalidAoiError):
        plan_aoi_tiles(_request(bbox=bbox))


def test_concurrency_never_exceeds_four() -> None:
    clock, sleeper, store = _env()
    fetcher = FakeFetcher(delay=0.03)
    result = _run(fetcher, clock, sleeper, store, _request(zoom=3, bbox=(-60, -40, 60, 40)))
    assert result.manifest.complete
    assert len(fetcher.calls) >= 8
    assert fetcher.max_active == 4


def test_rate_limited_to_ten_per_second() -> None:
    clock, sleeper, store = _env()
    fetcher = FakeFetcher()
    request = _request(zoom=4, bbox=(-120, -40, 5, 40))
    n = plan_aoi_tiles(request).count
    assert n >= 25
    _run(fetcher, clock, sleeper, store, request)
    elapsed = (clock.now() - T0).total_seconds()
    # n tiles at 10/s: the first 10 are free, the rest wait whole windows.
    assert elapsed >= (n - 1) // 10 - 1e-9 and elapsed >= 2.0


def test_retry_backoff_and_giveup_after_three() -> None:
    clock, sleeper, store = _env()
    fetcher = FakeFetcher(fail_always=True)
    request = _request(zoom=0, bbox=(-10, -10, 10, 10))
    with pytest.raises(PreloadIncompleteError) as info:
        _run(fetcher, clock, sleeper, store, request)
    assert len(fetcher.calls) == 4
    assert sleeper.durations == pytest.approx([0.1, 0.2, 0.4])
    assert info.value.manifest.obtained == 0
    assert "nothing is released" in str(info.value)


def test_partial_failure_releases_nothing_and_resume_fetches_only_missing() -> None:
    clock, sleeper, store = _env()
    plan = plan_aoi_tiles(_request()).tiles
    bad = {plan[0], plan[3]}
    first = FakeFetcher(fail_tiles=bad)
    with pytest.raises(PreloadIncompleteError) as info:
        _run(first, clock, sleeper, store, _request())
    assert info.value.manifest.obtained == 2 < info.value.manifest.expected
    second = FakeFetcher()
    result = _run(second, clock, sleeper, store, _request())
    assert result.manifest.complete
    assert set(second.calls) == bad
    assert len(store.data) == 4


def test_sha256_in_manifest() -> None:
    clock, sleeper, store = _env()
    result = _run(FakeFetcher(), clock, sleeper, store, _request())
    for address, digest in result.manifest.tile_sha256.items():
        expected = f"tile-{address.z}-{address.x}-{address.y}".encode()
        assert digest == hashlib.sha256(expected).hexdigest()
    assert result.manifest.expected == result.manifest.obtained == 4


def test_google_with_owner_exception_allowed() -> None:
    decision = decide_cache_allowed(
        source_id="google-sat",
        provider_policy_id="google",
        at=T0,
        owner_exception_source_ids=frozenset({"google-sat"}),
        catalog=FakeCatalog(granted=False),
    )
    assert decision.allowed and decision.owner_exception


def test_source_without_exception_and_null_hash_refused() -> None:
    with pytest.raises(CacheNotAllowedError):
        decide_cache_allowed(
            source_id="local",
            provider_policy_id="pol",
            at=T0,
            owner_exception_source_ids=frozenset({"other"}),
            catalog=FakeCatalog(granted=True, require_attestation=True),
            decision_context={"expected_text_hash": None},
        )


def test_catalog_failure_is_fail_closed_and_denied_decision_blocks_preload() -> None:
    with pytest.raises(CacheNotAllowedError):
        decide_cache_allowed(
            source_id="s",
            provider_policy_id="pol",
            at=T0,
            owner_exception_source_ids=frozenset(),
            catalog=RaisingCatalog(),
        )
    clock, sleeper, store = _env()
    from contexts.raster.application.geo_0701_cache_aoi import CacheDecision

    fetcher = FakeFetcher()
    with pytest.raises(CacheNotAllowedError):
        preload_aoi(
            _request(),
            fetcher=fetcher,
            store=store,
            clock=clock,
            sleeper=sleeper,
            url_template=URL,
            decision=CacheDecision(False, None, None, False),
        )
    assert fetcher.calls == []


def test_attested_source_allowed_with_hash() -> None:
    decision = decide_cache_allowed(
        source_id="local",
        provider_policy_id="pol",
        at=T0,
        owner_exception_source_ids=frozenset(),
        catalog=FakeCatalog(granted=True, require_attestation=True),
        decision_context={"expected_text_hash": "abc"},
    )
    assert decision.allowed and not decision.owner_exception
    assert decision.license_text_hash == "abc"


def test_provenance_has_no_credentials() -> None:
    clock, sleeper, store = _env()
    result = _run(FakeFetcher(), clock, sleeper, store, _request())
    url = result.provenance.url_template
    assert "user" not in url and "pass" not in url and "SECRET" not in url and "key=" not in url
    assert url == "https://tiles.example.com:8443/{z}/{x}/{y}.png?style=sat"
    assert result.provenance.fetched_at_utc == T0
    assert sanitize_url_template("https://h/{z}/{x}/{y}.png") == "https://h/{z}/{x}/{y}.png"
    for bad in (URL, "https://h/{z}/{x}/{y}?token=1", "https://u:p@h/{z}"):
        with pytest.raises(InvalidAoiError):
            Provenance("s", bad, T0, None, None, False)
    with pytest.raises(InvalidAoiError):
        Provenance("s", "https://h/{z}", datetime(2026, 1, 1), None, None, False)


def test_expiry_at_fifteen_days_and_touch_renews() -> None:
    clock, sleeper, store = _env()
    store.put_tile("t1/p/s/1/0/0", b"x")
    clock.advance((CACHE_IDLE_TTL - timedelta(hours=1)).total_seconds())
    assert expire_idle_entries(clock.now(), store) == 0  # 14d23h
    store.touch("t1/p/s/1/0/0")
    clock.advance((CACHE_IDLE_TTL - timedelta(hours=1)).total_seconds())
    assert expire_idle_entries(clock.now(), store) == 0  # renewed
    clock.advance(timedelta(hours=1).total_seconds())
    assert expire_idle_entries(clock.now(), store) == 1
    assert store.data == {}


def test_clear_tenant_does_not_touch_other_tenant() -> None:
    clock, _, store = _env()
    store.put_tile("t1/p/s/1/0/0", b"a")
    store.put_tile("t1/p/s/1/0/1", b"b")
    store.put_tile("t2/p/s/1/0/0", b"c")
    assert clear_tenant_cache("t1", store) == 2
    assert list(store.data) == ["t2/p/s/1/0/0"]


@pytest.mark.parametrize("bad", ["../../etc", "a/b", "", "-x", "a..b", ".hidden"])
def test_unsafe_identifiers_refused(bad: str) -> None:
    for field in range(3):
        args = ["t", "p", "s"]
        args[field] = bad
        with pytest.raises(InvalidAoiError):
            AoiRequest(args[0], args[1], args[2], BBOX, 2)


def test_cache_key_is_logical_and_error_family() -> None:
    template = "https://h/{z}/{x}/{y}"
    key = make_cache_key("t", "p", "s", 5, TileAddress(5, 3, 4), template)
    assert key == f"t/p/s/5/3/4/{hashlib.sha256(template.encode()).hexdigest()}"
    assert issubclass(PreloadIncompleteError, AoiCacheError)
    assert issubclass(AoiTooLargeError, AoiCacheError)


def test_request_rejects_bad_types() -> None:
    with pytest.raises(InvalidAoiError):
        AoiRequest("t", "p", "s", (1.0, 2.0, 3.0), 2)  # type: ignore[arg-type]
    with pytest.raises(InvalidAoiError):
        AoiRequest("t", "p", "s", BBOX, 2.5)  # type: ignore[arg-type]


def test_total_deadline_checked_by_clock_between_tiles_makes_preload_incomplete() -> None:
    clock, sleeper, store = _env()
    decision = CacheDecision(True, "pol", None, owner_exception=False)
    kwargs = {
        "store": store,
        "clock": clock,
        "sleeper": sleeper,
        "url_template": URL,
        "decision": decision,
    }
    expired = FakeFetcher()
    with pytest.raises(PreloadIncompleteError) as info:
        preload_aoi(_request(), fetcher=expired, deadline_s=0, **kwargs)  # type: ignore[arg-type]
    assert info.value.manifest.obtained == 0
    assert expired.calls == []
    in_time = preload_aoi(_request(), fetcher=FakeFetcher(), deadline_s=600, **kwargs)  # type: ignore[arg-type]
    assert in_time.manifest.complete
