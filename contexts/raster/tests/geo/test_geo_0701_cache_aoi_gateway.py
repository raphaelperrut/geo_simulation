"""Offline tests of the AOI tile transport and its destination validation."""

import ast
import http.client
import ipaddress
import socket
import ssl
import traceback
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from contexts.raster.adapters import geo_0701_cache_aoi_gateway as gateway
from contexts.raster.adapters.geo_0701_cache_aoi_gateway import HttpTileFetcher, IPAddress
from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0701_cache_aoi import TransientFetchError
from contexts.raster.domain.geo_0701_cache_aoi import (
    MAX_TILE_BYTES,
    DisallowedHostError,
    InvalidTileResponseError,
    UnsafeDestinationError,
)

pytestmark = pytest.mark.geo

HOST = "tiles.example.com"
TEMPLATE = f"https://{HOST}/{{z}}/{{x}}/{{y}}?scale=2"
TILE = TileAddress(3, 4, 5)
PUBLIC_IP = "8.8.8.8"
PNG = b"\x89PNG\r\n\x1a\n" + b"tile"
JPEG = b"\xff\xd8\xff" + b"tile"
WEBP = b"RIFF\x04\x00\x00\x00WEBP"


class FakeResolver:
    def __init__(self, answers: Sequence[Sequence[str]] = ((PUBLIC_IP,),)) -> None:
        self.answers = iter(answers)
        self.calls: list[tuple[str, int]] = []

    def __call__(self, host: str, port: int) -> Sequence[str]:
        self.calls.append((host, port))
        return next(self.answers)


class FakeResponse:
    def __init__(
        self,
        status: int = 200,
        content_type: str = "image/png",
        body: bytes = PNG,
        length: int | None = None,
    ) -> None:
        self.status = status
        self.content_type = content_type
        self.body = body
        self.length = length
        self.reads: list[int] = []

    def getheader(self, name: str, default: str) -> str:
        return self.content_type if name == "Content-Type" else default

    def readinto(self, buffer: bytearray, /) -> int:
        self.reads.append(len(buffer))
        size = min(len(buffer), len(self.body))
        buffer[:size] = self.body[:size]
        return size


class FakeConnector:
    def __init__(
        self, response: FakeResponse | None = None, failure: Exception | None = None
    ) -> None:
        self.response = response if response is not None else FakeResponse()
        self.failure = failure
        self.calls: list[tuple[IPAddress, str, int, str, int, int]] = []
        self.closed = False

    @contextmanager
    def __call__(
        self,
        *,
        ip: IPAddress,
        host: str,
        port: int,
        target: str,
        connect_timeout: int,
        read_timeout: int,
    ) -> Iterator[FakeResponse]:
        self.calls.append((ip, host, port, target, connect_timeout, read_timeout))
        if self.failure is not None:
            raise self.failure
        try:
            yield self.response
        finally:
            self.closed = True


@pytest.mark.parametrize(
    "blocked_ip",
    [
        "127.1.2.3",
        "10.1.2.3",
        "172.16.2.3",
        "192.168.2.3",
        "169.254.169.254",
        "100.64.1.2",
        "0.1.2.3",
        "224.1.2.3",
        "240.1.2.3",
        "0.0.0.0",
        "::",
        "::1",
        "fc00::1",
        "fd00::1",
        "fe80::1",
        "fec0::1",
        "ff02::1",
        "2001:db8::1",
        "::ffff:127.1.2.3",
        "::ffff:10.1.2.3",
        "::ffff:169.254.169.254",
        "::ffff:100.64.1.2",
        "::ffff:0.1.2.3",
        "::ffff:224.1.2.3",
        "::ffff:240.1.2.3",
        "::ffff:0.0.0.0",
        "invalid-address",
    ],
)
def test_every_resolved_ip_must_be_public(blocked_ip: str) -> None:
    resolver = FakeResolver(((PUBLIC_IP, blocked_ip),))
    connector = FakeConnector()
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, resolver, connector)
    with pytest.raises(UnsafeDestinationError):
        fetcher.fetch_tile(TILE)
    assert resolver.calls == [(HOST, 443)]
    assert not connector.calls


def test_empty_resolution_is_rejected() -> None:
    connector = FakeConnector()
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, FakeResolver(((),)), connector)
    with pytest.raises(UnsafeDestinationError):
        fetcher.fetch_tile(TILE)
    assert not connector.calls


@pytest.mark.parametrize(
    ("template", "error"),
    [
        (f"https://other.{HOST}/{{z}}", DisallowedHostError),
        (f"http://{HOST}/{{z}}", UnsafeDestinationError),
        (f"https://user:password@{HOST}/{{z}}", UnsafeDestinationError),
        (f"https://@{HOST}/{{z}}", UnsafeDestinationError),
        (f"https://{HOST}/{{zoom}}", ValueError),
        (f"https://{HOST}/{{x:02d}}", ValueError),
        (f"https://{{x}}.{HOST}/tile", ValueError),
    ],
)
def test_invalid_template_is_rejected_at_construction(
    template: str, error: type[Exception]
) -> None:
    with pytest.raises(error):
        HttpTileFetcher(template, {HOST}, FakeResolver(), FakeConnector())


def test_connection_uses_the_first_validated_ip_without_resolving_again() -> None:
    resolver = FakeResolver(((PUBLIC_IP, "2606:4700:4700::1111"), ("127.0.0.1",)))
    connector = FakeConnector()
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, resolver, connector)

    assert fetcher.fetch_tile(TILE) == PNG
    assert resolver.calls == [(HOST, 443)]
    assert connector.calls == [
        (ipaddress.ip_address(PUBLIC_IP), HOST, 443, "/3/4/5?scale=2", 5, 10)
    ]
    assert connector.closed


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (302, InvalidTileResponseError),
        (404, InvalidTileResponseError),
        (429, TransientFetchError),
        (500, TransientFetchError),
        (503, TransientFetchError),
    ],
)
def test_response_status_is_classified_without_retry_or_body_read(
    status: int, error: type[Exception]
) -> None:
    response = FakeResponse(status)
    connector = FakeConnector(response)
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, FakeResolver(), connector)
    with pytest.raises(error):
        fetcher.fetch_tile(TILE)
    assert len(connector.calls) == 1
    assert connector.closed
    assert not response.reads


@pytest.mark.parametrize(
    "failure", [TimeoutError, ConnectionResetError, http.client.RemoteDisconnected]
)
def test_transport_failure_is_transient_and_redacted(failure: type[OSError]) -> None:
    url = f"https://{HOST}/tile?private=secret"
    internal_ip = "169.254.169.254"
    connector = FakeConnector(failure=failure(f"{url} {internal_ip}"))
    fetcher = HttpTileFetcher(url, {HOST}, FakeResolver(), connector)
    with pytest.raises(TransientFetchError) as caught:
        fetcher.fetch_tile(TILE)
    rendered = "".join(traceback.format_exception(caught.value))
    assert url not in rendered
    assert "private=secret" not in rendered
    assert internal_ip not in rendered
    assert caught.value.__cause__ is None


@pytest.mark.parametrize(
    ("content_type", "body"),
    [("image/png", PNG), ("image/jpeg", JPEG), ("image/webp", WEBP)],
)
def test_supported_mime_types_and_signatures(content_type: str, body: bytes) -> None:
    connector = FakeConnector(FakeResponse(content_type=content_type, body=body))
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, FakeResolver(), connector)
    assert fetcher.fetch_tile(TILE) == body


@pytest.mark.parametrize(
    ("content_type", "body"),
    [("text/html", PNG), ("image/png", JPEG), ("image/webp", b"RIFF\x00\x00\x00\x00WAVE")],
)
def test_invalid_content_type_or_signature(content_type: str, body: bytes) -> None:
    connector = FakeConnector(FakeResponse(content_type=content_type, body=body))
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, FakeResolver(), connector)
    with pytest.raises(InvalidTileResponseError):
        fetcher.fetch_tile(TILE)
    assert connector.closed


@pytest.mark.parametrize("known_length", [False, True])
def test_oversized_body_is_rejected_without_reading_the_rest(known_length: bool) -> None:
    body = PNG + b"x" * (2 * MAX_TILE_BYTES)
    response = FakeResponse(body=body, length=len(body) if known_length else None)
    connector = FakeConnector(response)
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, FakeResolver(), connector)
    with pytest.raises(InvalidTileResponseError):
        fetcher.fetch_tile(TILE)
    assert response.reads == ([] if known_length else [MAX_TILE_BYTES + 1])
    assert connector.closed


def test_truncated_body_is_transient_even_with_valid_signature() -> None:
    connector = FakeConnector(FakeResponse(length=len(PNG) + 1))
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, FakeResolver(), connector)
    with pytest.raises(TransientFetchError):
        fetcher.fetch_tile(TILE)
    assert connector.closed


def test_default_connector_pins_socket_and_preserves_verified_tls_host(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw_socket = MagicMock()
    secured_socket = MagicMock()
    socket_factory = MagicMock()
    socket_factory.return_value.__enter__.return_value = raw_socket
    tls_context = MagicMock()
    tls_context.wrap_socket.return_value.__enter__.return_value = secured_socket
    tls_context_factory = MagicMock(return_value=tls_context)
    connection = MagicMock()
    connection.getresponse.return_value.__enter__.return_value = FakeResponse()
    http_factory = MagicMock(return_value=connection)
    monkeypatch.setattr(socket, "socket", socket_factory)
    monkeypatch.setattr(ssl, "SSLContext", tls_context_factory)
    monkeypatch.setattr(http.client, "HTTPConnection", http_factory)
    monkeypatch.setenv("HTTPS_PROXY", "http://untrusted.example.com:8080")
    fetcher = HttpTileFetcher(TEMPLATE, {HOST}, FakeResolver())

    assert fetcher.fetch_tile(TILE) == PNG
    socket_factory.assert_called_once_with(socket.AF_INET, socket.SOCK_STREAM)
    raw_socket.settimeout.assert_called_once_with(5)
    raw_socket.connect.assert_called_once_with((PUBLIC_IP, 443))
    tls_context_factory.assert_called_once_with(ssl.PROTOCOL_TLS_CLIENT)
    tls_context.load_default_certs.assert_called_once_with()
    tls_context.wrap_socket.assert_called_once_with(raw_socket, server_hostname=HOST)
    secured_socket.settimeout.assert_called_once_with(10)
    assert connection.sock is secured_socket
    connection.request.assert_called_once_with(
        "GET",
        "/3/4/5?scale=2",
        headers={
            "Host": HOST,
            "User-Agent": "GeoSimulation/0.1",
            "Accept": "image/png, image/jpeg, image/webp",
        },
    )
    sent = connection.request.call_args.kwargs["headers"]
    assert set(sent) == {"Host", "User-Agent", "Accept"}
    assert all("\r" not in v and "\n" not in v for v in sent.values())
    connection.close.assert_called_once_with()


def test_adapter_does_not_import_proxy_aware_http_clients() -> None:
    imported: set[str] = set()
    for node in ast.walk(ast.parse(Path(gateway.__file__).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            imported.update(name.name.split(".")[0] for name in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            imported.add(node.module.split(".")[0])
    assert imported.isdisjoint({"requests", "httpx", "urllib3"})
