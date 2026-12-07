"""List and download the artifacts of a real preview job (API + worker, Postgres and Redis)."""

import io
from hashlib import sha256
from typing import Any
from uuid import UUID, uuid4

import pytest

from tests.integration.jobs.test_previa_api_worker import PreviewApi
from tests.integration.jobs.test_previa_api_worker import preview_api as preview_api
from tests.integration.jobs.test_redis_worker import redis_url as redis_url
from tests.integration.jobs.test_redis_worker import transactions as transactions

pytestmark = pytest.mark.integration_database

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
TIFF_SIGNATURES = (b"II*\x00", b"MM\x00*")
TYPES = {
    "patch": "image/tiff",
    "mask": "image/png",
    "output": "image/tiff",
    "overlay": "image/png",
}


def published(api: PreviewApi) -> str:
    job = api.create()
    api.wait_for_job(job, "SUCCEEDED")
    return str(job)


def problem(response: Any) -> tuple[int, str, dict[str, Any]]:
    body = response.json()
    del body["correlation_id"]
    return response.status_code, response.headers["content-type"], body


def test_list_and_download_the_published_artifacts(preview_api: PreviewApi) -> None:
    job = published(preview_api)
    base = f"{preview_api.path}/jobs/{job}/artifacts"
    listing = preview_api.client.get(base)
    assert listing.status_code == 200
    rows = {row["role"]: row for row in listing.json()}
    assert set(rows) == set(TYPES) and len(listing.json()) == 4
    for row in rows.values():
        assert set(row) == {
            "role", "artifact_type", "media_type", "size_bytes", "sha256", "created_at"
        }  # fmt: skip
    assert "artifact://" not in listing.text and "tenant-a" not in listing.text

    overlay = preview_api.client.get(f"{base}/overlay")
    assert overlay.status_code == 200
    assert overlay.content.startswith(PNG_SIGNATURE)
    assert sha256(overlay.content).hexdigest() == rows["overlay"]["sha256"]
    assert overlay.headers["content-type"] == "image/png"
    assert overlay.headers["content-disposition"] == 'inline; filename="overlay.png"'
    assert overlay.headers["cache-control"] == "private, no-store"
    assert overlay.headers["x-content-type-options"] == "nosniff"
    assert overlay.headers["etag"] == f'"{rows["overlay"]["sha256"]}"'

    for role, media_type in TYPES.items():
        response = preview_api.client.get(f"{base}/{role}")
        assert response.status_code == 200 and response.headers["content-type"] == media_type
        assert len(response.content) == rows[role]["size_bytes"]
        starts = (PNG_SIGNATURE,) if media_type == "image/png" else TIFF_SIGNATURES
        assert response.content.startswith(starts)
    assert io.BytesIO(overlay.content).read(8) == PNG_SIGNATURE


def test_other_tenant_wrong_project_and_unknown_job_are_identical(
    preview_api: PreviewApi,
) -> None:
    job = published(preview_api)
    own = f"{preview_api.path}/jobs/{job}/artifacts"
    missing = f"{preview_api.path}/jobs/{uuid4()}/artifacts"
    reference = [problem(preview_api.client.get(missing + s)) for s in ("", "/overlay")]
    assert {item[0] for item in reference} == {404}

    preview_api.tenant = "tenant-b"
    foreign = [problem(preview_api.client.get(own + s)) for s in ("", "/overlay")]
    assert foreign == reference
    preview_api.tenant = "tenant-a"

    wrong_project = f"/projects/{uuid4()}/jobs/{job}/artifacts"
    wrong = [problem(preview_api.client.get(wrong_project + s)) for s in ("", "/overlay")]
    assert wrong == reference
    assert preview_api.client.get(f"{own}/not-a-role").status_code == 404


def test_file_replaced_by_a_symlink_is_refused(preview_api: PreviewApi) -> None:
    job = published(preview_api)
    run = preview_api.run
    row = next(r for r in run.artifacts.list_by_job(run.tenant, UUID(job)) if r.role == "overlay")
    path = run.artifact_root / row.storage_uri.split("/", 3)[-1]
    copy = run.artifact_root.parent / "outside.png"
    copy.write_bytes(path.read_bytes())
    path.unlink()
    path.symlink_to(copy)
    response = preview_api.client.get(f"{preview_api.path}/jobs/{job}/artifacts/overlay")
    assert response.status_code == 500
    assert not response.content.startswith(PNG_SIGNATURE)
