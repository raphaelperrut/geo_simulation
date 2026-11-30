"""GEO-2803: invariants for labelled synthetic simulation metadata."""

import ast
import hashlib
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import pytest

from contexts.catalog.domain.simulation_metadata import SimulationMetadata, prompt_digest

pytestmark = pytest.mark.unit

PROMPT = "Flooded urban block, árvores"
VALID = SimulationMetadata(
    simulation_id=UUID("019b76da-a800-7000-8000-000000000001"),
    project_id="proj",
    created_by="u1",
    created_at=datetime(2026, 1, 1, tzinfo=UTC),
    output_sha256="a" * 64,
    output_media_type="image/png",
    prompt_text=PROMPT,
    prompt_sha256=hashlib.sha256(PROMPT.encode("utf-8")).hexdigest(),
    engine_name="engine",
    engine_version="1.0",
    seed=42,
    parameters={"steps": 30, "nested": {"scale": [1, 2.5]}},
)


def _with_prompt(text: str) -> SimulationMetadata:
    return replace(VALID, prompt_text=text, prompt_sha256=prompt_digest(text))


def test_minimal_and_complete_records_build() -> None:
    assert VALID.label == "SYNTHETIC"
    full = replace(
        VALID,
        source_id="src",
        correlation_id="corr",
        seed=-(2**63),
    )
    assert full.seed == -(2**63)
    assert _with_prompt("x" * 4000).prompt_text == "x" * 4000


@pytest.mark.parametrize("label", ["REAL", "synthetic", "", None])
def test_label_must_be_synthetic(label: Any) -> None:
    with pytest.raises(ValueError, match="SYNTHETIC"):
        replace(VALID, label=label)


def test_prompt_hash_must_match_prompt_text() -> None:
    with pytest.raises(ValueError, match="does not match"):
        replace(VALID, prompt_sha256="0" * 64)
    with pytest.raises(ValueError, match="does not match"):
        replace(VALID, prompt_text=PROMPT + " ")


@pytest.mark.parametrize("digest", ["abc", "g" * 64, "a" * 63, VALID.prompt_sha256.upper(), None])
def test_digests_must_be_64_lowercase_hex(digest: Any) -> None:
    with pytest.raises(ValueError, match="SHA-256"):
        replace(VALID, prompt_sha256=digest)
    with pytest.raises(ValueError, match="SHA-256"):
        replace(VALID, output_sha256=digest)


@pytest.mark.parametrize("field", ["output_media_type", "engine_name", "engine_version"])
@pytest.mark.parametrize("value", [None, " "])
def test_output_and_engine_text_are_required(field: str, value: Any) -> None:
    with pytest.raises(ValueError, match=field):
        replace(VALID, **{field: value})


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_prompt_is_rejected(text: str) -> None:
    with pytest.raises(ValueError, match="prompt_text"):
        _with_prompt(text)


def test_long_prompt_is_rejected() -> None:
    with pytest.raises(ValueError, match="4000"):
        _with_prompt("x" * 4001)


@pytest.mark.parametrize("seed", [True, 1.0, "1", None, 2**63])
def test_seed_must_be_a_bigint(seed: Any) -> None:
    with pytest.raises(ValueError, match="seed"):
        replace(VALID, seed=seed)


@pytest.mark.parametrize(
    "parameters",
    [
        {"api_key": "x"},
        {"accessToken": "x"},
        {"nested": {"client-secret": 1}},
        {"items": [{"password": "x"}]},
        {"Authorization": "Bearer x"},
        {"APIKEY": "x"},
        {"db.passwd": "x"},
        {"clientAuth": "x"},
        {"clientCredential": "x"},
        {"serviceCredentials": "x"},
    ],
)
def test_secret_like_parameter_keys_are_rejected(parameters: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="secret"):
        replace(VALID, parameters=parameters)


@pytest.mark.parametrize("key", ["max_tokens", "keyframe", "monkey"])
def test_keys_without_secret_parts_are_accepted(key: str) -> None:
    parameters = {"nested": [{key: 1}]}
    assert replace(VALID, parameters=parameters).parameters == parameters


@pytest.mark.parametrize("parameters", [[1], "x", None, {"a": object()}, {"a": float("nan")}])
def test_parameters_must_be_a_serializable_object(parameters: Any) -> None:
    with pytest.raises(ValueError, match="parameters"):
        replace(VALID, parameters=parameters)


def test_parameters_over_16_kb_are_rejected() -> None:
    with pytest.raises(ValueError, match="16 KB"):
        replace(VALID, parameters={"blob": "x" * 16384})


def test_identity_and_time_rules() -> None:
    with pytest.raises(ValueError, match="UUIDv7"):
        replace(VALID, simulation_id=UUID(int=1))
    with pytest.raises(ValueError, match="timezone-aware"):
        replace(VALID, created_at=datetime(2026, 1, 1))
    with pytest.raises(ValueError, match="project_id"):
        replace(VALID, project_id=" ")


def test_repository_is_append_only() -> None:
    path = Path("contexts/catalog/adapters/persistence/geo_2803_metadados_de_simulacao.py")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    methods = {
        node.name
        for cls in tree.body
        if isinstance(cls, ast.ClassDef)
        for node in cls.body
        if isinstance(node, ast.FunctionDef)
    }
    assert not {m for m in methods if m.lstrip("_").startswith(("update", "delete"))}
    source = path.read_text(encoding="utf-8").upper()
    assert "UPDATE " not in source and "DELETE " not in source and "SELECT *" not in source
