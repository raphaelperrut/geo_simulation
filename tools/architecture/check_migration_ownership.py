"""Validate the machine-readable migration ownership policy without dependencies."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any, Final

POLICY_REL: Final = Path("platform/architecture/policies/migration-ownership.json")
SCHEMA_REL: Final = Path("platform/architecture/policies/migration-ownership.schema.json")
DRAFT_2020_12: Final = "https://json-schema.org/draft/2020-12/schema"
GENERIC_NAMES: Final = {"common", "generic", "helpers", "misc", "shared", "utils"}


class ConfigurationError(RuntimeError):
    """Expected configuration failure rendered without a traceback."""


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigurationError(f"missing file: {path}") from exc
    except (OSError, UnicodeError) as exc:
        raise ConfigurationError(f"cannot read {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigurationError(
            f"invalid JSON: {path}:{exc.lineno}:{exc.colno}: {exc.msg}"
        ) from exc


def _resolve(rule: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    reference = rule.get("$ref")
    if reference is None:
        return rule
    prefix = "#/$defs/"
    if not isinstance(reference, str) or not reference.startswith(prefix):
        raise ConfigurationError(f"unsupported schema reference: {reference!r}")
    name = reference.removeprefix(prefix)
    target = schema.get("$defs", {}).get(name)
    if not isinstance(target, dict):
        raise ConfigurationError(f"unresolved schema reference: {reference}")
    return target


def _type_matches(value: Any, expected: str) -> bool:
    checks = {
        "object": lambda item: isinstance(item, dict),
        "array": lambda item: isinstance(item, list),
        "string": lambda item: isinstance(item, str),
        "integer": lambda item: isinstance(item, int) and not isinstance(item, bool),
        "boolean": lambda item: isinstance(item, bool),
        "null": lambda item: item is None,
    }
    if expected not in checks:
        raise ConfigurationError(f"unsupported schema type: {expected!r}")
    return checks[expected](value)


def _validate_object(
    value: dict[str, Any], rule: dict[str, Any], schema: dict[str, Any], path: str
) -> list[str]:
    errors: list[str] = []
    properties = rule.get("properties", {})
    required = rule.get("required", [])
    if not isinstance(properties, dict) or not isinstance(required, list):
        raise ConfigurationError(f"invalid object schema at {path}")
    for name in required:
        if name not in value:
            errors.append(f"SCHEMA {path}: missing required property {name!r}")
    if rule.get("additionalProperties") is False:
        for name in sorted(set(value) - set(properties)):
            errors.append(f"SCHEMA {path}: unknown property {name!r}")
    for name in sorted(set(value) & set(properties)):
        child = properties[name]
        if not isinstance(child, dict):
            raise ConfigurationError(f"invalid property schema at {path}.{name}")
        errors.extend(_validate_node(value[name], child, schema, f"{path}.{name}"))
    return errors


def _validate_array(
    value: list[Any], rule: dict[str, Any], schema: dict[str, Any], path: str
) -> list[str]:
    errors: list[str] = []
    minimum = rule.get("minItems")
    maximum = rule.get("maxItems")
    if isinstance(minimum, int) and len(value) < minimum:
        errors.append(f"SCHEMA {path}: expected at least {minimum} items")
    if isinstance(maximum, int) and len(value) > maximum:
        errors.append(f"SCHEMA {path}: expected at most {maximum} items")
    if rule.get("uniqueItems") is True:
        encoded = [json.dumps(item, sort_keys=True, separators=(",", ":")) for item in value]
        if len(encoded) != len(set(encoded)):
            errors.append(f"SCHEMA {path}: duplicate array item")
    item_rule = rule.get("items")
    if isinstance(item_rule, dict):
        for index, item in enumerate(value):
            errors.extend(_validate_node(item, item_rule, schema, f"{path}[{index}]"))
    return errors


def _validate_node(
    value: Any, rule: dict[str, Any], schema: dict[str, Any], path: str
) -> list[str]:
    rule = _resolve(rule, schema)
    alternatives = rule.get("oneOf")
    if alternatives is not None:
        return _validate_one_of(value, alternatives, schema, path)
    errors: list[str] = []
    if "const" in rule and value != rule["const"]:
        errors.append(f"SCHEMA {path}: expected constant {rule['const']!r}")
    enum = rule.get("enum")
    if isinstance(enum, list) and value not in enum:
        errors.append(f"SCHEMA {path}: value {value!r} is not in the closed enum")
    expected = rule.get("type")
    if isinstance(expected, str) and not _type_matches(value, expected):
        errors.append(f"SCHEMA {path}: expected {expected}, got {type(value).__name__}")
        return errors
    if isinstance(value, dict):
        errors.extend(_validate_object(value, rule, schema, path))
    elif isinstance(value, list):
        errors.extend(_validate_array(value, rule, schema, path))
    else:
        errors.extend(_validate_scalar(value, rule, path))
    return errors


def _validate_one_of(
    value: Any, alternatives: Any, schema: dict[str, Any], path: str
) -> list[str]:
    if not isinstance(alternatives, list) or not all(isinstance(item, dict) for item in alternatives):
        raise ConfigurationError(f"invalid oneOf schema at {path}")
    matches = sum(not _validate_node(value, item, schema, path) for item in alternatives)
    if matches != 1:
        return [f"SCHEMA {path}: expected exactly one semantic variant"]
    return []


def _validate_scalar(value: Any, rule: dict[str, Any], path: str) -> list[str]:
    errors: list[str] = []
    minimum = rule.get("minLength")
    if isinstance(value, str) and isinstance(minimum, int) and len(value) < minimum:
        errors.append(f"SCHEMA {path}: string is shorter than {minimum}")
    pattern = rule.get("pattern")
    if isinstance(value, str) and isinstance(pattern, str):
        if re.fullmatch(pattern, value) is None:
            errors.append(f"SCHEMA {path}: value does not match {pattern!r}")
    lower_bound = rule.get("minimum")
    if isinstance(value, int) and not isinstance(value, bool):
        if isinstance(lower_bound, int) and value < lower_bound:
            errors.append(f"SCHEMA {path}: value is lower than {lower_bound}")
    return errors


def _enum(schema: dict[str, Any], definition: str) -> set[str]:
    rule = schema.get("$defs", {}).get(definition, {})
    values = rule.get("enum") if isinstance(rule, dict) else None
    if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
        raise ConfigurationError(f"schema definition {definition!r} must contain an enum")
    return set(values)


def _duplicates(values: list[str]) -> list[str]:
    return sorted(value for value, count in Counter(values).items() if count > 1)


def _normalized_path(value: str) -> bool:
    path = PurePosixPath(value)
    return (
        value == value.lower()
        and "\\" not in value
        and not path.is_absolute()
        and str(path) == value
        and all(part not in {"", ".", ".."} for part in path.parts)
    )


def _check_contexts(
    policy: dict[str, Any], schema: dict[str, Any], root: Path
) -> list[str]:
    contexts = policy.get("contexts")
    if not isinstance(contexts, list) or not all(isinstance(item, dict) for item in contexts):
        return ["CONTEXT contexts must be an array of objects"]
    errors: list[str] = []
    ids = [str(item.get("id", "")) for item in contexts]
    schemas = [str(item.get("schema", "")) for item in contexts]
    paths = [str(item.get("migration_path", "")) for item in contexts]
    expected = _enum(schema, "context_id")
    if set(ids) != expected:
        errors.append(f"CONTEXT canonical set mismatch missing={sorted(expected-set(ids))} extra={sorted(set(ids)-expected)}")
    for label, values in (("context", ids), ("schema", schemas), ("path", paths)):
        duplicate = _duplicates(values)
        if duplicate:
            errors.append(f"CONTEXT duplicate {label}: {duplicate}")
    human_owner = policy.get("authority", {}).get("effective_human_owner")
    for item in contexts:
        errors.extend(_check_context(item, root, human_owner))
    return errors


def _check_context(item: dict[str, Any], root: Path, human_owner: Any) -> list[str]:
    errors: list[str] = []
    context = str(item.get("id", ""))
    schema = str(item.get("schema", ""))
    path = str(item.get("migration_path", ""))
    if context in GENERIC_NAMES or schema in GENERIC_NAMES:
        errors.append(f"CONTEXT generic owner is prohibited: {context}")
    if schema != context or item.get("semantic_owner") != context:
        errors.append(f"CONTEXT {context}: schema and semantic owner must equal the context")
    normalized = _normalized_path(path)
    if path != f"migrations/{context}" or not normalized:
        errors.append(f"PATH {context}: migration path is not canonical: {path!r}")
    if normalized and not (root / PurePosixPath(path)).is_dir():
        errors.append(f"PATH {context}: declared migration directory does not exist: {path}")
    if item.get("effective_human_owner") != human_owner:
        errors.append(f"OWNER {context}: effective owner differs from policy authority")
    return errors


def _check_closed_set(
    actual: list[Any], expected: set[str], label: str
) -> list[str]:
    values = [str(value) for value in actual]
    errors: list[str] = []
    if set(values) != expected:
        errors.append(f"SET {label}: missing={sorted(expected-set(values))} extra={sorted(set(values)-expected)}")
    duplicate = _duplicates(values)
    if duplicate:
        errors.append(f"SET {label}: duplicates={duplicate}")
    return errors


def _check_policy_sets(policy: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    roles = policy.get("roles", [])
    role_ids = [item.get("role") for item in roles if isinstance(item, dict)]
    errors.extend(_check_closed_set(role_ids, _enum(schema, "logical_role"), "roles"))
    human_owner = policy.get("authority", {}).get("effective_human_owner")
    for item in roles:
        if isinstance(item, dict) and item.get("effective_human_owner") != human_owner:
            errors.append(f"OWNER {item.get('role')}: effective owner differs from policy authority")
    ownership = policy.get("ownership", {})
    errors.extend(_check_closed_set(ownership.get("roles_required", []), _enum(schema, "logical_role"), "required roles"))
    errors.extend(_check_closed_set(ownership.get("separated_responsibilities", []), _enum(schema, "ownership_role"), "ownership responsibilities"))
    revision = policy.get("revision_conventions", {})
    errors.extend(_check_closed_set(revision.get("required_metadata", []), _enum(schema, "metadata_id"), "revision metadata"))
    classes = [item.get("id") for item in policy.get("migration_classes", []) if isinstance(item, dict)]
    errors.extend(_check_closed_set(classes, _enum(schema, "migration_class_id"), "migration classes"))
    immutability = policy.get("immutability", {})
    errors.extend(_check_closed_set(immutability.get("states", []), _enum(schema, "immutability_state"), "immutability states"))
    data = policy.get("data_changes", {})
    errors.extend(_check_closed_set(data.get("categories", []), _enum(schema, "data_change_id"), "data change categories"))
    deferred = [item.get("id") for item in policy.get("deferred", {}).get("items", []) if isinstance(item, dict)]
    errors.extend(_check_closed_set(deferred, _enum(schema, "deferred_id"), "deferred items"))
    return errors


def _check_controls(
    policy: dict[str, Any], schema: dict[str, Any], section: str, definition: str
) -> list[str]:
    controls = policy.get(section, {}).get("controls", [])
    if not isinstance(controls, list):
        return [f"CONTROL {section}: controls must be an array"]
    items = [item for item in controls if isinstance(item, dict)]
    ids = [item.get("id") for item in items]
    errors = _check_closed_set(ids, _enum(schema, definition), f"{section} controls")
    for item in items:
        gates = item.get("required_gates")
        if item.get("elevated_gate") is not True or not isinstance(gates, list) or len(gates) < 2:
            errors.append(f"CONTROL {section}.{item.get('id')}: elevated gate and two controls required")
    return errors


def _check_invariants(policy: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    graph = policy.get("graph", {})
    ownership = policy.get("ownership", {})
    if graph.get("single_writer") is not True or ownership.get("single_writer") is not True:
        errors.append("GRAPH single-writer must be active globally")
    if graph.get("topology") != "GLOBAL_SINGLE_DAG" or graph.get("multiple_heads") != "BLOCK":
        errors.append("GRAPH one global DAG with blocking multiple heads is required")
    cross = policy.get("cross_context", {})
    if cross.get("cross_schema_write_default") != "PROHIBITED":
        errors.append("CROSS cross-schema writes must be prohibited by default")
    if cross.get("cross_context_fk_default") != "PROHIBITED":
        errors.append("CROSS cross-context foreign keys must be prohibited by default")
    if (
        cross.get("cross_context_write") != "PROHIBITED_BY_DEFAULT"
        or cross.get("exception_requires") != "ACCEPTED_SUCCESSOR_ADR"
        or cross.get("owner_decision_alone") != "INSUFFICIENT"
    ):
        errors.append("CROSS cross-context writes require an accepted successor ADR; owner decision alone is insufficient")
    data = policy.get("data_changes", {})
    if data.get("large_backfill_inside_deploy_migration") is not False:
        errors.append("DATA large backfills must remain outside deploy migrations")
    scope = policy.get("scope", {})
    framework = scope.get("approved_framework", {})
    if scope.get("runtime_materialized") is not False or framework.get("materialized") is not False:
        errors.append("DEFERRED Alembic runtime must remain unmaterialized")
    return errors


def check_root(root: Path) -> list[str]:
    """Return stable diagnostics; an empty list means the policy is valid."""

    root = root.resolve()
    try:
        policy = _load_json(root / POLICY_REL)
        schema = _load_json(root / SCHEMA_REL)
        if not isinstance(policy, dict) or not isinstance(schema, dict):
            raise ConfigurationError("policy and schema roots must be JSON objects")
        if schema.get("$schema") != DRAFT_2020_12:
            raise ConfigurationError("schema must declare JSON Schema Draft 2020-12")
        if schema.get("additionalProperties") is not False:
            raise ConfigurationError("top-level schema must be closed")
        errors = _validate_node(policy, schema, schema, "$")
        errors.extend(_check_contexts(policy, schema, root))
        errors.extend(_check_policy_sets(policy, schema))
        errors.extend(_check_controls(policy, schema, "security", "security_control_id"))
        errors.extend(_check_controls(policy, schema, "geospatial", "geospatial_control_id"))
        errors.extend(_check_invariants(policy))
        return sorted(set(errors))
    except ConfigurationError as exc:
        return [f"CONFIG {exc}"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    errors = check_root(args.root)
    if errors:
        print("migration-ownership: FAIL")
        for error in errors:
            print(f"ERROR {error}")
        return 1
    policy = _load_json(args.root.resolve() / POLICY_REL)
    scope = policy["scope"]
    print(
        "migration-ownership: PASS "
        f"contexts={len(policy['contexts'])} revisions={scope['revision_count']} "
        f"heads={scope['head_count']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
