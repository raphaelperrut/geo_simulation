"""Tenant-scoped RunRegistry and immutable reference versions owned by Processing."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID, uuid4, uuid5

from pydantic import JsonValue, TypeAdapter

from contexts.processing.adapters.persistence.workflow_job_repository import (
    RUN_TYPE,
    Connection,
    RunStatus,
)

ArtifactType = Literal["RUN_METADATA", "MODEL_METADATA", "LOG", "REFERENCE"]
JsonObject = dict[str, JsonValue]
ArtifactRow = tuple[UUID, ArtifactType, str, int, str, str, JsonObject | None]
_JSON_OBJECT = TypeAdapter[JsonObject](JsonObject)


@dataclass(frozen=True, slots=True)
class RunScope:
    tenant_id: str
    organization_id: str
    project_id: UUID

    @property
    def filters(self) -> tuple[str, str, UUID]:
        return (self.tenant_id, self.organization_id, self.project_id)


@dataclass(frozen=True, slots=True)
class Run:
    run_id: UUID
    status: RunStatus


@dataclass(frozen=True, slots=True)
class ArtifactReference:
    artifact_id: UUID
    artifact_type: ArtifactType
    sha256: str
    size_bytes: int
    media_type: str
    logical_key: str


def canonical_json(value: JsonObject) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _artifact_type(name: str) -> ArtifactType:
    if name == "run_metadata.json":
        return "RUN_METADATA"
    if name == "model_metadata.json":
        return "MODEL_METADATA"
    if re.fullmatch(r"logs/(?:0|[1-9][0-9]*)", name):
        return "LOG"
    if re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", name):
        return "REFERENCE"
    raise ValueError("Invalid artifact name")


class RunRegistryRepository:
    def __init__(self, connection: Connection, scope: RunScope) -> None:
        self._connection = connection
        self._scope = scope

    def create_run(
        self, workflow_name: str, workflow_version: str, inputs: JsonObject
    ) -> Run | None:
        run_id = uuid4()
        inputs_digest = hashlib.sha256(canonical_json(inputs).encode()).hexdigest()
        lineage: JsonObject = {
            "workflow_name": workflow_name,
            "workflow_version": workflow_version,
            "inputs_digest": inputs_digest,
            "generated_at": datetime.now(UTC).isoformat(),
        }
        row = self._connection.execute(
            """
            INSERT INTO run_registry (run_id, project_id, status, lineage, run_type)
            SELECT %s, p.project_id, 'QUEUED', %s, %s FROM project p
            WHERE p.tenant_id = %s AND p.organization_id = %s AND p.project_id = %s
            RETURNING run_id, status
            """,
            (run_id, canonical_json(lineage), RUN_TYPE, *self._scope.filters),
        ).fetchone()
        if row is None:
            return None

        # A queued run has no model execution metadata yet. Publish the initial version
        # in the same transaction as the run and allow trusted producers to append later.
        self._insert_metadata(run_id, "run_metadata.json", lineage)
        self._insert_metadata(run_id, "model_metadata.json", {})
        return Run(*row)

    def get_run(self, run_id: UUID) -> Run | None:
        row = self._connection.execute(
            """
            SELECT r.run_id, r.status FROM run_registry r
            JOIN project p ON p.project_id = r.project_id
            WHERE p.tenant_id = %s AND p.organization_id = %s AND p.project_id = %s
                AND r.run_id = %s AND r.run_type = %s
            """,
            (*self._scope.filters, run_id, RUN_TYPE),
        ).fetchone()
        return Run(*row) if row is not None else None

    def _insert_metadata(self, run_id: UUID, name: str, content: JsonObject) -> None:
        if self.insert_artifact(run_id, name, content=content) is None:
            raise RuntimeError("Could not register run metadata")

    def insert_artifact(
        self,
        run_id: UUID,
        name: str,
        *,
        content: JsonObject | None = None,
        sha256: str | None = None,
        size_bytes: int | None = None,
        media_type: str | None = None,
    ) -> ArtifactReference | None:
        """Append a version from a trusted producer using an allowlisted logical name."""
        artifact_type = _artifact_type(name)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", self._scope.tenant_id):
            raise ValueError("Invalid tenant key segment")
        logical_key = f"{self._scope.tenant_id}/runs/{run_id}/{name}"
        artifact_id = uuid5(run_id, name)
        encoded = None
        if artifact_type in ("RUN_METADATA", "MODEL_METADATA"):
            if content is None or any(v is not None for v in (sha256, size_bytes, media_type)):
                raise ValueError("Metadata requires JSON content")
            encoded = canonical_json(_JSON_OBJECT.validate_python(content, strict=True))
            data = encoded.encode()
            sha256, size_bytes, media_type = (
                hashlib.sha256(data).hexdigest(),
                len(data),
                "application/json",
            )
        elif content is not None or sha256 is None or size_bytes is None or media_type is None:
            raise ValueError("A reference requires a digest, size and media type")

        row = self._connection.execute(
            """
            INSERT INTO run_artifact
                (artifact_id, run_id, logical_key, artifact_type, sha256, size_bytes,
                 media_type, content)
            SELECT %s, r.run_id, %s, %s, %s, %s, %s, %s::jsonb FROM run_registry r
            JOIN project p ON p.project_id = r.project_id
            WHERE p.tenant_id = %s AND p.organization_id = %s AND p.project_id = %s
                AND r.run_id = %s AND r.run_type = %s
            RETURNING artifact_id, artifact_type, sha256, size_bytes, media_type, logical_key
            """,
            (
                artifact_id,
                logical_key,
                artifact_type,
                sha256,
                size_bytes,
                media_type,
                encoded,
                *self._scope.filters,
                run_id,
                RUN_TYPE,
            ),
        ).fetchone()
        return ArtifactReference(*row) if row is not None else None

    def list_artifacts(
        self, run_id: UUID, *, limit: int, offset: int
    ) -> list[ArtifactReference] | None:
        rows = self._connection.execute(
            """
            SELECT a.artifact_id, a.artifact_type, a.sha256, a.size_bytes,
                a.media_type, a.logical_key
            FROM run_registry r
            JOIN project p ON p.project_id = r.project_id
            LEFT JOIN LATERAL (
                SELECT * FROM (
                    SELECT DISTINCT ON (artifact_id)
                        artifact_id, artifact_type, sha256, size_bytes, media_type, logical_key, seq
                    FROM run_artifact WHERE run_id = r.run_id
                    ORDER BY artifact_id, seq DESC
                ) latest
                ORDER BY seq
                LIMIT %s OFFSET %s
            ) a ON true
            WHERE p.tenant_id = %s AND p.organization_id = %s AND p.project_id = %s
                AND r.run_id = %s AND r.run_type = %s
            ORDER BY a.seq
            """,
            (limit, offset, *self._scope.filters, run_id, RUN_TYPE),
        ).fetchall()
        if not rows:
            return None
        return [ArtifactReference(*row) for row in rows if row[0] is not None]

    def _get_artifact_row(self, run_id: UUID, artifact_id: UUID) -> ArtifactRow | None:
        row: ArtifactRow | None = self._connection.execute(
            """
            SELECT a.artifact_id, a.artifact_type, a.sha256, a.size_bytes,
                a.media_type, a.logical_key, a.content
            FROM run_artifact a
            JOIN run_registry r ON r.run_id = a.run_id
            JOIN project p ON p.project_id = r.project_id
            WHERE p.tenant_id = %s AND p.organization_id = %s AND p.project_id = %s
                AND r.run_id = %s AND r.run_type = %s AND a.artifact_id = %s
            ORDER BY a.seq DESC LIMIT 1
            """,
            (*self._scope.filters, run_id, RUN_TYPE, artifact_id),
        ).fetchone()
        return row

    def get_artifact(self, run_id: UUID, artifact_id: UUID) -> ArtifactReference | None:
        row = self._get_artifact_row(run_id, artifact_id)
        if row is None:
            return None
        identifier, kind, digest, size, media_type, key, _ = row
        return ArtifactReference(identifier, kind, digest, size, media_type, key)

    def get_content(self, run_id: UUID, artifact_id: UUID) -> JsonObject | None:
        row = self._get_artifact_row(run_id, artifact_id)
        if row is None or row[6] is None:
            return None
        return _JSON_OBJECT.validate_python(row[6], strict=True)
