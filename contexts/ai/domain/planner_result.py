"""Validated PlannerResult.v1 values, independent of any planner runtime."""

import json
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from functools import cache
from pathlib import Path
from types import MappingProxyType
from typing import Any, Never

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

_SCHEMA = (
    Path(__file__).resolve().parents[1] / "contracts-public/schemas/planner-result.schema.json"
)


class PlannerResultInvalid(ValueError):
    """Malformed or semantically invalid planner output."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise PlannerResultInvalid("duplicate JSON property")
        result[key] = value
    return result


def _invalid_constant(_: str) -> Never:
    raise PlannerResultInvalid("non-finite JSON number")


def _finite_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        _invalid_constant(value)
    return number


def decode_planner_json(raw: bytes) -> Any:
    """Decode one strict UTF-8 JSON document, including runtime transport envelopes."""
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
            parse_float=_finite_float,
        )
    except (ValueError, RecursionError) as exc:
        raise PlannerResultInvalid("invalid planner JSON") from exc


@cache
def planner_result_schema() -> str:
    return _SCHEMA.read_text(encoding="utf-8")


@cache
def _validator() -> Any:
    checker = FormatChecker()

    def date_time(value: object) -> bool:
        if not isinstance(value, str):
            return True
        if not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})",
            value,
            re.ASCII,
        ):
            return False
        datetime.fromisoformat(value.upper())
        return True

    checker.checks("date-time", raises=ValueError)(date_time)
    return Draft202012Validator(json.loads(planner_result_schema()), format_checker=checker)


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return value


def _to_json_value(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _to_json_value(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_to_json_value(item) for item in value]
    return value


@dataclass(frozen=True)
class PlannerResult:
    schema_version: str
    planner_result_id: str
    status: str
    intent: Mapping[str, Any]
    mask_plan: Mapping[str, Any]
    prompt_plan: Mapping[str, Any]
    execution_preferences: Mapping[str, Any]
    warnings: tuple[str, ...]
    provenance: Mapping[str, Any]

    def __post_init__(self) -> None:
        if self.status == "READY" and not self.intent.get("targets"):
            raise PlannerResultInvalid("READY requires targets")
        if self.provenance.get("fallback_used") is True:
            reason = self.provenance.get("fallback_reason")
            if not isinstance(reason, str) or not reason.strip() or not self.warnings:
                raise PlannerResultInvalid("fallback requires a reason and warnings")
        for name in self.__dataclass_fields__:
            object.__setattr__(self, name, _freeze(getattr(self, name)))

    def to_record(self) -> dict[str, Any]:
        return {name: _to_json_value(getattr(self, name)) for name in self.__dataclass_fields__}

    def validate(self) -> None:
        _validate_record(self.to_record())

    @classmethod
    def parse(cls, raw: bytes) -> "PlannerResult":
        record = decode_planner_json(raw)
        _validate_record(record)
        return cls(**record)


def _validate_record(record: Any) -> None:
    try:
        json.dumps(record, allow_nan=False, ensure_ascii=False).encode("utf-8")
        _validator().validate(record)
    except (ValidationError, TypeError, ValueError, RecursionError) as exc:
        raise PlannerResultInvalid("output violates PlannerResult.v1") from exc
