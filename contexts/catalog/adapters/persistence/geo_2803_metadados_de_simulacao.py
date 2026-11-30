"""Tenant-scoped, append-only repository for labelled synthetic simulation metadata."""

from __future__ import annotations

import json
from typing import Any
from uuid import UUID

from contexts.catalog.adapters.persistence.source_terms_repository import Connection
from contexts.catalog.domain.simulation_metadata import SimulationMetadata


class SimulationMetadataRepository:
    def __init__(self, connection: Connection, *, tenant_id: str) -> None:
        if not isinstance(tenant_id, str) or not tenant_id.strip():
            raise ValueError("tenant_id must not be blank")
        self._connection = connection
        self._tenant_id = tenant_id

    def save(self, metadata: SimulationMetadata) -> None:
        self._connection.execute(
            "INSERT INTO simulation_metadata (tenant_id, simulation_id, project_id, source_id, "
            "created_by, created_at, label, output_sha256, output_media_type, prompt_text, "
            "prompt_sha256, engine_name, engine_version, seed, parameters, correlation_id) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s)",
            (
                self._tenant_id,
                metadata.simulation_id,
                metadata.project_id,
                metadata.source_id,
                metadata.created_by,
                metadata.created_at,
                metadata.label,
                metadata.output_sha256,
                metadata.output_media_type,
                metadata.prompt_text,
                metadata.prompt_sha256,
                metadata.engine_name,
                metadata.engine_version,
                metadata.seed,
                json.dumps(metadata.parameters, allow_nan=False),
                metadata.correlation_id,
            ),
        )

    def by_id(self, simulation_id: UUID) -> SimulationMetadata | None:
        row = self._connection.execute(
            "SELECT simulation_id, project_id, source_id, created_by, created_at, label, "
            "output_sha256, output_media_type, prompt_text, prompt_sha256, engine_name, "
            "engine_version, seed, parameters, correlation_id "
            "FROM simulation_metadata WHERE tenant_id = %s AND simulation_id = %s",
            (self._tenant_id, simulation_id),
        ).fetchone()
        return None if row is None else self._load(row)

    def list_by_project(self, project_id: str) -> list[SimulationMetadata]:
        rows = self._connection.execute(
            "SELECT simulation_id, project_id, source_id, created_by, created_at, label, "
            "output_sha256, output_media_type, prompt_text, prompt_sha256, engine_name, "
            "engine_version, seed, parameters, correlation_id "
            "FROM simulation_metadata WHERE tenant_id = %s AND project_id = %s "
            "ORDER BY created_at, simulation_id",
            (self._tenant_id, project_id),
        ).fetchall()
        return [self._load(row) for row in rows]

    @staticmethod
    def _load(row: tuple[Any, ...]) -> SimulationMetadata:
        parameters = row[13]
        return SimulationMetadata(
            simulation_id=row[0],
            project_id=row[1],
            source_id=row[2],
            created_by=row[3],
            created_at=row[4],
            label=row[5],
            output_sha256=row[6],
            output_media_type=row[7],
            prompt_text=row[8],
            prompt_sha256=row[9],
            engine_name=row[10],
            engine_version=row[11],
            seed=row[12],
            parameters=json.loads(parameters) if isinstance(parameters, str) else parameters,
            correlation_id=row[14],
        )
