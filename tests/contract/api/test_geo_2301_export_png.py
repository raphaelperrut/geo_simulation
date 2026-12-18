"""GEO-2301 export route contract."""

import json
from pathlib import Path

import pytest

from apps.api.main import app

pytestmark = pytest.mark.contract_api


def test_export_png_openapi() -> None:
    spec = app.openapi()
    assert spec == json.loads(Path("openapi.json").read_text())
    for prefix in ("", "/v1", "/api/v1"):
        post = spec["paths"][prefix + "/projects/{project_id}/exports/png"]["post"]
        ok = post["responses"]["200"]
        assert "image/png" in ok["content"]
        assert "X-Content-SHA256" in ok["headers"]
        assert {"403", "404", "409", "422", "503"} <= set(post["responses"])
