"""Pure, view-only satellite configuration for GEO-0303."""

import re
from dataclasses import dataclass
from urllib.parse import urlsplit

ENV_NAME = "NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL"
_TERMS = "Uso sujeito aos termos do provedor"
_TEMPLATE = re.compile(r"(?ai:https://(?:[a-z0-9.-]+|\[[a-f0-9:.]+\])(?::[0-9]+)?)[/?][^#\\\s]*")
_PLACEHOLDERS = ("{z}", "{x}", "{y}")


@dataclass(frozen=True)
class SatelliteLayer:
    visivel: bool
    id: str = "geo-google-satellite"
    nome: str = "Google Satellite"
    atribuicao: str = "Imagens © Google"
    opacidade: float = 1.0
    ordem: int = 2
    tipo: str = "base"
    policy: str = "VIEW_ONLY"
    termos: str = _TERMS
    indisponibilidade: str | None = None


def parse_satellite_url(raw: object) -> str | None:
    """Return a fixed-origin HTTPS XYZ template, or None for invalid configuration."""
    if not isinstance(raw, str):
        return None
    template = raw.strip()
    if not _TEMPLATE.fullmatch(template) or not all(part in template for part in _PLACEHOLDERS):
        return None
    try:
        url = urlsplit(template)
        if not url.hostname:
            return None
        _ = url.port  # A URL with an out-of-range port is invalid.
    except ValueError:
        return None
    return template


def satellite_layer(raw: object) -> SatelliteLayer:
    configured = parse_satellite_url(raw) is not None
    return SatelliteLayer(
        visivel=configured,
        indisponibilidade=None if configured else f"Não configurada: defina {ENV_NAME}",
    )
