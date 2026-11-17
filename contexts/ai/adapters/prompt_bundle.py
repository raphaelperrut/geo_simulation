"""Safe YAML authoring boundary for the AI public JSON contract (YAML 1.2 core)."""

import copy
import json
import re
from typing import Any

import yaml  # type: ignore[import-untyped]
from yaml.tokens import AliasToken, AnchorToken, TagToken  # type: ignore[import-untyped]


class _BundleLoader(yaml.SafeLoader):  # type: ignore[misc]
    pass


# Do not mutate PyYAML's global YAML 1.1 resolver table. JSON-compatible YAML 1.2
# scalars: dates stay strings; yes/no/on/off and leading-zero integers stay strings.
_BundleLoader.yaml_implicit_resolvers = copy.deepcopy(yaml.SafeLoader.yaml_implicit_resolvers)
for _key, _resolvers in _BundleLoader.yaml_implicit_resolvers.items():
    _BundleLoader.yaml_implicit_resolvers[_key] = [
        (tag, pattern)
        for tag, pattern in _resolvers
        if tag
        not in {
            "tag:yaml.org,2002:bool",
            "tag:yaml.org,2002:int",
            "tag:yaml.org,2002:float",
            "tag:yaml.org,2002:timestamp",
        }
    ]
for _tag, _pattern, _initial in (
    ("bool", r"^(?:true|True|TRUE|false|False|FALSE)$", "tTfF"),
    ("int", r"^[-+]?(?:0|[1-9][0-9]*)$", "-+0123456789"),
    (
        "float",
        r"^[-+]?(?:[0-9]+\.[0-9]*(?:[eE][-+]?[0-9]+)?|[0-9]+[eE][-+]?[0-9]+)$",
        "-+0123456789",
    ),
):
    _BundleLoader.add_implicit_resolver(
        "tag:yaml.org,2002:" + _tag, re.compile(_pattern), list(_initial)
    )


def _mapping(loader: _BundleLoader, node: yaml.MappingNode, deep: bool = False) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key_node, value_node in node.value:
        if key_node.value == "<<":
            raise ValueError("YAML merge keys are forbidden")
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str) or key in result:
            raise ValueError("YAML keys must be unique strings")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


_BundleLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def load_bundle_yaml(source: str) -> dict[str, Any]:
    """Parse safe authoring data; callers must then apply the shared JSON Schema v2.

    No template lookup, authorization, compiler, canonicalizer or signer is implied.
    """
    try:
        if any(
            isinstance(token, (AliasToken, AnchorToken, TagToken)) for token in yaml.scan(source)
        ):
            raise ValueError("YAML anchors, aliases and tags are forbidden")
        result = yaml.load(source, Loader=_BundleLoader)
        if not isinstance(result, dict):
            raise ValueError("PromptBundle must be an object, never free text")
        json.dumps(result, allow_nan=False)  # reject non-JSON values and non-finite numbers
        return result
    except (yaml.YAMLError, TypeError, OverflowError) as exc:
        raise ValueError("invalid safe YAML PromptBundle") from exc


def validate_persistence_record(record: dict[str, Any]) -> None:
    """Validate the public contract locally and enforce equality of persistence bindings.

    This is structural validation, not principal authorization or Artifact existence
    verification. Those checks remain with the application and owning services.
    """
    from pathlib import Path

    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]
    from referencing import Registry, Resource

    public = Path(__file__).resolve().parents[1] / "contracts-public"
    shared = json.loads((public / "schemas/prompt-bundle.schema.json").read_text())
    contract = json.loads(
        (public / "found_0034_materializar_prompt_bundle_contract.json").read_text()
    )
    registry = Registry().with_resource(shared["$id"], Resource.from_contents(shared))
    Draft202012Validator(
        contract, registry=registry, format_checker=bundle_format_checker()
    ).validate(record)
    bundle = record["bundle"]
    event = record["outbox"]
    expected = {
        "prompt_bundle_id": bundle["prompt_bundle_id"],
        "revision": bundle["revision"],
        "tenant_id": bundle["tenant_id"],
        "payload_hash": bundle["integrity"]["payload_hash"],
        "correlation_id": bundle["provenance"]["correlation_id"],
    }
    if any(event[key] != value for key, value in expected.items()):
        raise ValueError("outbox binding differs from PromptBundle")
    lineage = record["lineage"]
    if (
        lineage["source_request_id"] != bundle["provenance"]["source_request_id"]
        or lineage["template_snapshot_id"] != bundle["template_ref"].get("catalog_snapshot_id")
        or lineage["input_artifact_ids"] != [item["artifact_id"] for item in bundle["inputs"]]
    ):
        raise ValueError("lineage differs from PromptBundle")


def bundle_format_checker() -> Any:
    """Enable RFC3339 checking even without jsonschema's optional format extras."""
    from datetime import datetime

    from jsonschema import FormatChecker

    checker = FormatChecker()

    def date_time(value: object) -> bool:
        if not isinstance(value, str):
            return True
        if not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})",
            value,
        ):
            return False
        datetime.fromisoformat(value.upper())
        return True

    checker.checks("date-time", raises=ValueError)(date_time)
    return checker
