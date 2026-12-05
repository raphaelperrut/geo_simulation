"""HTTPS transport for the Raster AOI cache TileFetcher port."""

import http.client
import ipaddress
import re
import socket
import ssl
from collections.abc import Collection, Iterator, Sequence
from contextlib import AbstractContextManager, contextmanager
from typing import Protocol
from urllib.parse import urlsplit

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TileAddress
from contexts.raster.application.geo_0701_cache_aoi import TileFetcher, TransientFetchError
from contexts.raster.domain.geo_0701_cache_aoi import (
    CONNECT_TIMEOUT_S,
    MAX_TILE_BYTES,
    READ_TIMEOUT_S,
    TILE_USER_AGENT,
    DisallowedHostError,
    InvalidTileResponseError,
    UnsafeDestinationError,
)

IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address
_TILE_ACCEPT = "image/png, image/jpeg, image/webp"
_TILE_FIELD = re.compile(r"\{[zxy]\}")


class Resolver(Protocol):
    def __call__(self, host: str, port: int) -> Sequence[str]: ...


class TileResponse(Protocol):
    @property
    def status(self) -> int: ...

    @property
    def length(self) -> int | None: ...

    def getheader(self, name: str, default: str) -> str: ...

    def readinto(self, buffer: bytearray, /) -> int: ...


class Connector(Protocol):
    def __call__(
        self,
        *,
        ip: IPAddress,
        host: str,
        port: int,
        target: str,
        connect_timeout: int,
        read_timeout: int,
    ) -> AbstractContextManager[TileResponse]: ...


def _resolve(host: str, port: int) -> Sequence[str]:
    return tuple(
        str(endpoint[0])
        for _, _, _, _, endpoint in socket.getaddrinfo(
            host, port, type=socket.SOCK_STREAM, proto=socket.IPPROTO_TCP
        )
    )


def _public_ip(value: str) -> IPAddress:
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        raise UnsafeDestinationError("Invalid tile destination address") from None
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.scope_id is not None or ip.is_site_local:
            raise UnsafeDestinationError("Non-public tile destination")
        if ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
    if not ip.is_global or ip.is_multicast or ip.is_reserved:
        raise UnsafeDestinationError("Non-public tile destination")
    return ip


@contextmanager
def _connect(
    *,
    ip: IPAddress,
    host: str,
    port: int,
    target: str,
    connect_timeout: int,
    read_timeout: int,
) -> Iterator[TileResponse]:
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    tls.load_default_certs()
    family = socket.AF_INET if ip.version == 4 else socket.AF_INET6
    with socket.socket(family, socket.SOCK_STREAM) as raw:
        raw.settimeout(connect_timeout)
        raw.connect((str(ip), port))
        with tls.wrap_socket(raw, server_hostname=host) as secured:
            secured.settimeout(read_timeout)
            connection = http.client.HTTPConnection(host, port)
            connection.sock = secured
            try:
                connection.request(
                    "GET",
                    target,
                    headers={
                        "Host": _host_header(host, port),
                        "User-Agent": TILE_USER_AGENT,
                        "Accept": _TILE_ACCEPT,
                    },
                )
                with connection.getresponse() as response:
                    yield response
            finally:
                connection.close()


def _host_header(host: str, port: int) -> str:
    authority = f"[{host}]" if ":" in host else host
    return authority if port == 443 else f"{authority}:{port}"


def _read_tile(response: TileResponse) -> bytes:
    status = response.status
    if status == 429 or 500 <= status < 600:
        raise TransientFetchError("Tile provider temporarily unavailable")
    if not 200 <= status < 300:
        raise InvalidTileResponseError("Unexpected tile response status")

    content_type = response.getheader("Content-Type", "").partition(";")[0].strip().lower()
    if content_type not in {"image/png", "image/jpeg", "image/webp"}:
        raise InvalidTileResponseError("Unsupported tile content type")

    length = response.length
    if length is not None and length > MAX_TILE_BYTES:
        raise InvalidTileResponseError("Tile exceeds the size limit")
    # A fixed buffer also bounds reads from the HTTP chunked decoder.
    buffer = bytearray(MAX_TILE_BYTES + 1 if length is None else length)
    size = response.readinto(buffer)
    if size > MAX_TILE_BYTES:
        raise InvalidTileResponseError("Tile exceeds the size limit")
    if length is not None and size < length:
        raise TransientFetchError("Tile response was interrupted")
    content = bytes(memoryview(buffer)[:size])

    match content_type:
        case "image/png":
            valid = content.startswith(b"\x89PNG\r\n\x1a\n")
        case "image/jpeg":
            valid = content.startswith(b"\xff\xd8\xff")
        case _:
            valid = content.startswith(b"RIFF") and content[8:12] == b"WEBP"
    if not valid:
        raise InvalidTileResponseError("Tile signature does not match its content type")
    return content


class HttpTileFetcher(TileFetcher):
    def __init__(
        self,
        url_template: str,
        allowed_hosts: Collection[str],
        resolver: Resolver = _resolve,
        connector: Connector = _connect,
    ) -> None:
        try:
            url = urlsplit(url_template)
            host = url.hostname
        except ValueError:
            raise UnsafeDestinationError("Invalid tile URL") from None
        if url.scheme != "https" or url.username is not None or url.password is not None:
            raise UnsafeDestinationError("Tile URLs require HTTPS without userinfo")
        remaining = _TILE_FIELD.sub("", url_template)
        if "{" in remaining or "}" in remaining or _TILE_FIELD.search(url.netloc):
            raise ValueError("Tile template supports only z, x and y fields outside the authority")
        if host is None or host not in allowed_hosts:
            raise DisallowedHostError("Tile host is outside the allowlist")
        if not url_template.isascii() or any(
            char <= " " or char == "\x7f" or char == "\\" for char in url_template
        ):
            raise UnsafeDestinationError("Invalid character in tile URL")
        try:
            port = url.port
        except ValueError:
            raise UnsafeDestinationError("Invalid tile destination port") from None
        if port == 0:
            raise UnsafeDestinationError("Invalid tile destination port")

        self._host = host
        self._port = 443 if port is None else port
        self._target = (url.path or "/") + (f"?{url.query}" if url.query else "")
        self._resolver = resolver
        self._connector = connector

    def fetch_tile(self, address: TileAddress) -> bytes:
        target = self._target.format(z=address.z, x=address.x, y=address.y)
        try:
            addresses = tuple(_public_ip(value) for value in self._resolver(self._host, self._port))
            if not addresses:
                raise UnsafeDestinationError("Tile host has no resolved addresses")
            with self._connector(
                ip=addresses[0],
                host=self._host,
                port=self._port,
                target=target,
                connect_timeout=CONNECT_TIMEOUT_S,
                read_timeout=READ_TIMEOUT_S,
            ) as response:
                return _read_tile(response)
        except (ssl.SSLCertVerificationError, http.client.InvalidURL):
            raise UnsafeDestinationError("Tile destination verification failed") from None
        except (OSError, http.client.IncompleteRead):
            raise TransientFetchError("Tile transport failed") from None
        except http.client.HTTPException:
            raise InvalidTileResponseError("Malformed tile response") from None
