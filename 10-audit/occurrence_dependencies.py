"""Occurrence-aware dependency contracts and pure validation (no import-time I/O).

B and F retain separate authority; bindings never promote a derived pair to B.
Planned evidence paths describe obligations, not successful runtime evidence.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ISSUE_CLOSURE = "ISSUE_CLOSURE"
OCCURRENCE_EVIDENCE = "OCCURRENCE_EVIDENCE"
FIELDS = {
    "depends_on", "blocked_occurrence", "required_blocker_occurrence",
    "dependency_mode", "required_capability", "required_artifact",
    "satisfaction_evidence", "native_projectable",
}


def decode(value, label, errors):
    try:
        records = json.loads(value)
        if not isinstance(records, list) or any(not isinstance(x, dict) for x in records):
            raise ValueError("expected array of objects")
        return records
    except (ValueError, TypeError) as exc:
        errors.append(f"{label}: invalid requirements JSON: {exc}")
        return []


def cyclic_components(edges):
    """Tarjan SCCs, including self loops; arrows mean 'requires'."""
    graph = defaultdict(set)
    for consumer, producer in edges:
        graph[consumer].add(producer)
        graph[producer]
    stack, active, indices, low, components = [], set(), {}, {}, []

    def visit(node):
        indices[node] = low[node] = len(indices)
        stack.append(node)
        active.add(node)
        for target in sorted(graph[node]):
            if target not in indices:
                visit(target)
                low[node] = min(low[node], low[target])
            elif target in active:
                low[node] = min(low[node], indices[target])
        if low[node] == indices[node]:
            component = []
            while True:
                member = stack.pop()
                active.remove(member)
                component.append(member)
                if member == node:
                    break
            if len(component) > 1 or node in graph[node]:
                components.append(sorted(component))

    for node in sorted(graph):
        if node not in indices:
            visit(node)
    return components


def sprint_key(sprint):
    phase, number = sprint.split(".")
    return (-1 if phase == "A0" else int(phase), int(number))


def native_projectable(requirements, consumer_occurrences):
    """Whole-Issue projection is safe only for closure applicable to ALL work."""
    return bool(requirements) and all(
        item.get("dependency_mode") == ISSUE_CLOSURE for item in requirements
    ) and {item.get("blocked_occurrence") for item in requirements} == set(consumer_occurrences)


def dependency_satisfied(requirement, evidence, closed_issues, closure_authorities):
    """Evidence is an already verified mapping: path -> occurrence ID.

    Callers must verify hashes, artifact lineage, scope and review acceptance
    before supplying this mapping. A planned path or truthy status is not proof.
    """
    if set(requirement) != FIELDS:
        return False
    producer = requirement["depends_on"]
    occurrence = requirement["required_blocker_occurrence"]
    paths = requirement["satisfaction_evidence"]
    if not requirement["required_capability"] or not requirement["required_artifact"]:
        return False
    if not isinstance(paths, list) or not paths or any(
        evidence.get(path) != occurrence for path in paths
    ):
        return False
    mode = requirement["dependency_mode"]
    if mode == OCCURRENCE_EVIDENCE:
        return True  # Deliberately independent of canonical Issue OPEN/CLOSED.
    return mode == ISSUE_CLOSURE and producer in closed_issues and (
        closure_authorities.get(producer) == occurrence
    )


def ready(*, dependencies_satisfied, issue_open, occurrence_sprint,
          authorized_sprint, gates_satisfied, explicit_status, execution_authorized):
    return all((
        dependencies_satisfied, issue_open,
        occurrence_sprint == authorized_sprint, gates_satisfied,
        explicit_status not in {"Blocked", "In Review"}, execution_authorized,
    ))


def plan_identity(plans, issue_ids):
    """Validate physical name + identity; never equate glob count to issue count."""
    errors, canonical, supplemental = [], [], []
    for filename, text in plans.items():
        match = re.fullmatch(r"((?:FOUND|GEO)-[0-9]{4})\.md", filename)
        headings = re.findall(r"^# Plano de arquivos — ((?:FOUND|GEO)-[0-9]{4})\s*$",
                              text, re.MULTILINE)
        if match:
            issue = match[1]
            if headings != [issue] or re.search(r"^plan_kind:\s*SUPPLEMENTAL\s*$", text, re.MULTILINE):
                errors.append(f"canonical file plan identity mismatch: {filename}")
            canonical.append(issue)
        else:
            metadata = re.match(r"\A---\n(.*?)\n---\n", text.replace("\r\n", "\n"), re.DOTALL)
            fields = {}
            if metadata:
                for line in metadata[1].splitlines():
                    key, sep, value = line.partition(":")
                    if sep:
                        if key in fields:
                            errors.append(f"duplicate supplemental metadata: {filename}")
                        fields[key] = value.strip()
            owner = fields.get("canonical_owner_issue")
            if fields.get("plan_kind") != "SUPPLEMENTAL" or owner not in issue_ids or not (
                filename.startswith(str(owner) + "-") and filename.endswith(".md")
            ) or headings:
                errors.append(f"unrecognized/duplicate canonical file plan: {filename}")
            supplemental.append(filename)
    if len(canonical) != len(set(canonical)) or set(canonical) != set(issue_ids):
        errors.append("canonical file plan coverage/identity duplication")
    return {
        "physical_file_plans": len(plans), "canonical_file_plans": len(canonical),
        "supplemental_plans": len(supplemental), "errors": errors,
    }


def validate_model(occurrences, sprints, relations, file_rows):
    """Validate explicit bindings and four graphs, without reading or writing."""
    errors = []
    index = {r["occurrence_id"]: r for r in occurrences}
    by_issue = defaultdict(list)
    for row in occurrences:
        by_issue[row["issue_id"]].append(row)
        if row["occurrence_id"] != row["issue_id"] + "@" + row["sprint"]:
            errors.append("occurrence identity mismatch: " + row["occurrence_id"])
        if row.get("closure_authority") not in {"YES", "NO"}:
            errors.append("invalid closure authority: " + row["occurrence_id"])
    if len(index) != len(occurrences):
        errors.append("duplicate occurrence identity")
    closure = {}
    for issue, items in by_issue.items():
        authorities = [r for r in items if r.get("closure_authority") == "YES"]
        if len(authorities) != 1:
            errors.append(f"{issue}: exactly one closure authority required")
        else:
            final = authorities[0]
            closure[issue] = final["occurrence_id"]
            if final.get("role") == "ENABLING_SLICE" or any(
                sprint_key(r["sprint"]) > sprint_key(final["sprint"]) for r in items
            ):
                errors.append(f"{issue}: enabling slice confused with closure authority")
    sprint_ids = {r["sprint"] for r in sprints}
    gate_edges = []
    for row in sprints:
        for predecessor in filter(None, row["depends_on"].split(";")):
            gate_edges.append((row["sprint"], predecessor))
            if predecessor not in sprint_ids:
                errors.append("unknown sprint predecessor: " + predecessor)
    artifact_paths, evidence_paths = defaultdict(set), defaultdict(set)
    for row in file_rows:
        target = artifact_paths if row["plan_category"] == "DELIVERY" else evidence_paths
        if row["plan_category"] in {"DELIVERY", "EVIDENCE"}:
            target[row["occurrence_id"]].add(row["path"])

    bindings, temporal, pairs = [], [], set()
    incompatible = 0
    normative_modes, normative_native, derived_native = Counter(), 0, 0
    for relation in relations:
        consumer, producer, provenance = relation["issue_id"], relation["depends_on"], relation["dependency_type"]
        pair = (consumer, producer)
        if pair in pairs:
            errors.append(f"duplicate dependency pair: {pair}")
        pairs.add(pair)
        if provenance not in {"PHASE_B_NORMATIVE", "PHASE_F_DERIVED_EXECUTION"}:
            errors.append(f"invalid dependency provenance: {pair}")
        if consumer not in by_issue or producer not in by_issue or consumer == producer:
            errors.append(f"unknown/self dependency: {pair}")
        requirements = relation["requirements"]
        if not requirements:
            errors.append(f"missing dependency binding: {pair}")
        eligible = native_projectable(requirements, [r["occurrence_id"] for r in by_issue[consumer]])
        if relation["native_projectable"] != ("YES" if eligible else "NO"):
            errors.append(f"native projection prolongs/changes occurrence scope: {pair}")
        if provenance == "PHASE_B_NORMATIVE":
            modes = {r.get("dependency_mode") for r in requirements}
            if len(modes) != 1:
                errors.append(f"mixed normative relation modes: {pair}")
            else:
                normative_modes.update(modes)
            normative_native += eligible
        else:
            derived_native += eligible
        seen = set()
        for requirement in requirements:
            if set(requirement) != FIELDS:
                errors.append(f"binding fields mismatch: {pair}")
                continue
            b, p = requirement["blocked_occurrence"], requirement["required_blocker_occurrence"]
            if b in seen:
                errors.append(f"duplicate binding: {pair}/{b}")
            seen.add(b)
            bindings.append((provenance, requirement))
            if b not in index or p not in index:
                errors.append(f"required/consumer occurrence does not exist: {b}->{p}")
                continue
            if index[b]["issue_id"] != consumer or index[p]["issue_id"] != producer or requirement["depends_on"] != producer:
                errors.append(f"binding identity differs from relation: {pair}")
            mode = requirement["dependency_mode"]
            if mode not in {ISSUE_CLOSURE, OCCURRENCE_EVIDENCE}:
                errors.append(f"invalid dependency mode: {b}->{p}")
            if mode == ISSUE_CLOSURE and closure.get(producer) != p:
                errors.append(f"closure authority differs from required occurrence: {b}->{p}")
            if requirement["native_projectable"] != relation["native_projectable"]:
                errors.append(f"binding/native pair mismatch: {b}->{p}")
            if mode == OCCURRENCE_EVIDENCE and requirement["native_projectable"] != "NO":
                errors.append(f"occurrence evidence projected as canonical closure: {b}->{p}")
            capability = requirement["required_capability"]
            if not isinstance(capability, str) or not capability.strip():
                errors.append(f"missing required capability: {b}->{p}")
            for field, declared in (
                ("required_artifact", artifact_paths[p]),
                ("satisfaction_evidence", evidence_paths[p]),
            ):
                paths = requirement[field]
                if not isinstance(paths, list) or not paths or any(
                    not isinstance(path, str) or path not in declared for path in paths
                ) or len(paths) != len(set(paths)) or (field == "satisfaction_evidence" and set(paths) != declared):
                    errors.append(f"missing/undeclared {field}: {b}->{p}")
            if sprint_key(index[p]["sprint"]) > sprint_key(index[b]["sprint"]):
                incompatible += 1
                errors.append(f"producer later than consumer: {b}->{p}")
            temporal.append((b, p))

    # Canonical closure includes all its earlier occurrence evidence.
    for issue, final in closure.items():
        temporal.extend((final, r["occurrence_id"]) for r in by_issue[issue] if r["occurrence_id"] != final)
    combined = list(temporal)
    for row in occurrences:
        sprint, occurrence = row["sprint"], row["occurrence_id"]
        if sprint not in sprint_ids:
            errors.append("unknown occurrence sprint: " + occurrence)
        combined.extend(((occurrence, "start:" + sprint), ("done:" + sprint, occurrence)))
    for sprint in sprint_ids:
        combined.append(("done:" + sprint, "start:" + sprint))
    combined.extend(("start:" + sprint, "done:" + predecessor) for sprint, predecessor in gate_edges)
    metrics = {
        "normative_relations": sum(r["dependency_type"] == "PHASE_B_NORMATIVE" for r in relations),
        "issue_closure_relations": normative_modes[ISSUE_CLOSURE],
        "occurrence_evidence_relations": normative_modes[OCCURRENCE_EVIDENCE],
        "native_projectable_normative": normative_native,
        "derived_relations": sum(r["dependency_type"] == "PHASE_F_DERIVED_EXECUTION" for r in relations),
        "native_projectable_derived": derived_native,
        "total_pairs": len(relations), "total_bindings": len(bindings),
        "issue_closure_bindings": sum(r["dependency_mode"] == ISSUE_CLOSURE for _, r in bindings),
        "occurrence_evidence_bindings": sum(r["dependency_mode"] == OCCURRENCE_EVIDENCE for _, r in bindings),
        "producer_later_incompatible_bindings": incompatible,
    }
    graphs = {
        "issue_cycles": [(r["issue_id"], r["depends_on"]) for r in relations if r["dependency_type"] == "PHASE_B_NORMATIVE"],
        "all_pair_cycles": list(pairs), "occurrence_cycles": temporal,
        "sprint_cycles": gate_edges, "combined_cyclic_components": combined,
    }
    for name, edges in graphs.items():
        components = cyclic_components(edges)
        metrics[name] = len(components)
        if components:
            errors.append(f"{name}: {components}")
    metrics["errors"] = errors
    return metrics


def repository_model(root):
    def rows(name):
        with (root / "10-audit" / name).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))
    errors, relations = [], []
    b_rows = rows("PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv")
    f_rows = rows("PHASE_F_ISSUE_REVIEW_MATRIX.csv")
    occurrences = rows("PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv")
    b_index = {r["issue_id"]: r for r in b_rows}
    all_bindings = defaultdict(list)
    for sources, pair_field, binding_field, provenance in (
        (b_rows, "explicit_issue_dependencies", "dependency_requirements", "PHASE_B_NORMATIVE"),
        (f_rows, "phase_f_derived_dependencies", "derived_dependency_requirements", "PHASE_F_DERIVED_EXECUTION"),
    ):
        for row in sources:
            issue = row["issue_id"]
            requirements = decode(row.get(binding_field), issue + "/" + binding_field, errors)
            pairs = list(filter(None, row[pair_field].split(";")))
            if set(pairs) != {r.get("depends_on") for r in requirements}:
                errors.append(f"pair/binding coverage mismatch: {issue}/{binding_field}")
            all_bindings[issue].extend(requirements)
            for producer in pairs:
                applicable = [r for r in requirements if r.get("depends_on") == producer]
                eligible = native_projectable(applicable, [r["occurrence_id"] for r in occurrences if r["issue_id"] == issue])
                relations.append({
                    "issue_id": issue, "depends_on": producer, "dependency_type": provenance,
                    "requirements": applicable, "native_projectable": "YES" if eligible else "NO",
                })
    for row in f_rows:
        expected = decode(b_index.get(row["issue_id"], {}).get("dependency_requirements"), "B source", errors)
        if decode(row.get("dependency_requirements"), "F issue projection", errors) != expected:
            errors.append("B/F requirements projection drift: " + row["issue_id"])
    for row in occurrences:
        expected = [r for r in all_bindings[row["issue_id"]] if r.get("blocked_occurrence") == row["occurrence_id"]]
        if decode(row.get("dependency_requirements"), "occurrence projection", errors) != expected:
            errors.append("occurrence requirements projection drift: " + row["occurrence_id"])
    projected = rows("PHASE_F_DEPENDENCY_MATRIX.csv")
    expected_index = {(r["issue_id"], r["depends_on"]): r for r in relations}
    if len(projected) != len(relations):
        errors.append("dependency projection cardinality drift")
    for row in projected:
        expected = expected_index.get((row["issue_id"], row["depends_on"]))
        if not expected or row["dependency_type"] != expected["dependency_type"] or (
            decode(row.get("requirements"), "dependency projection", errors) != expected["requirements"]
        ) or row.get("native_projectable") != expected["native_projectable"]:
            errors.append("dependency requirements projection drift: " + row["issue_id"] + "->" + row["depends_on"])
    metrics = validate_model(occurrences, rows("PHASE_B_SPRINT_MATRIX.csv"), relations,
                             rows("PHASE_F_FILE_PLAN_MATRIX.csv"))
    if not errors and not metrics["errors"]:
        errors.extend(validate_current_projections(root, rows, occurrences, metrics))
    metrics["source_projection_drift"] = len(errors)
    metrics["errors"][:0] = errors
    return metrics


def render_review_table(occurrences):
    lines = [
        "| Ocorrência | Issue | Papel | Dependências B/F | Arquivos | Testes | Encerramento | Review |",
        "|---|---|---|---|---|---|---:|---|",
    ]
    for row in occurrences:
        requirements = json.loads(row["dependency_requirements"])
        dependencies = ";".join(
            item["required_blocker_occurrence"] + " [" + item["dependency_mode"] + "]"
            for item in requirements
        ) or "—"
        issue = row["issue_id"]
        lines.append(
            f'| `{row["occurrence_id"]}` | [{issue}](../../08-delivery/issues/{issue}.md) — '
            f'{row["title"]} | `{row["role"]}` | {dependencies} | '
            f'[plano](../../08-delivery/file-plans/{issue}.md) | '
            f'[plano](../../08-delivery/test-plans/{issue}.md) | '
            f'{row["closure_authority"]} | `{row["review_status"]}` |'
        )
    return "\n".join(lines)


def validate_current_projections(root, read_rows, occurrences, metrics):
    """Check projections affected by this amendment, not archived evidence."""
    errors = []
    sprint_sources = {r["sprint"]: r for r in read_rows("PHASE_B_SPRINT_MATRIX.csv")}
    affected = {"0.1", "0.2", "1.4", "1.9", "1.11", "2.2", "2.9", "2.11", "3.2"}
    for row in read_rows("PHASE_F_SPRINT_REVIEW_MATRIX.csv"):
        source = sprint_sources.get(row["sprint"])
        if not source or row["depends_on"] != source["depends_on"]:
            errors.append("Sprint B/F gate projection drift: " + row["sprint"])
        if row["sprint"] not in affected:
            continue
        scoped = [r for r in occurrences if r["sprint"] == row["sprint"]]
        text = (root / row["review_file"]).read_text(encoding="utf-8")
        match = re.search(
            r"<!-- OCCURRENCE_DEPENDENCY_PROJECTION_START -->\n(.*?)\n"
            r"<!-- OCCURRENCE_DEPENDENCY_PROJECTION_END -->", text, re.DOTALL,
        )
        if not match or match[1] != render_review_table(scoped):
            errors.append("review dependency projection drift: " + row["review_file"])
        for label, field in (("API", "api"), ("Banco", "database"),
                             ("Frontend", "frontend"), ("Geo", "geo"), ("IA", "ai")):
            expected = "| " + label + " | " + " | ".join(
                str(sum(r[field + "_mode"] == mode for r in scoped))
                for mode in ("DIRECT", "CONTRACT", "TEST_ONLY", "CONSUMER", "N/A")
            ) + " |"
            if expected not in text:
                errors.append("review surface projection drift: " + row["review_file"])
        if int(row["occurrence_count"]) != len(scoped):
            errors.append("sprint occurrence count drift: " + row["sprint"])
    for row in occurrences:
        source = sprint_sources.get(row["sprint"])
        if source:
            gate = row["sprint"] + "<-" + (source["depends_on"].replace(";", ",") or "ENTRY")
            if row["sprint_gate"] != gate:
                errors.append("occurrence Sprint gate projection drift: " + row["occurrence_id"])
    f_issues = read_rows("PHASE_F_ISSUE_REVIEW_MATRIX.csv")
    for row in read_rows("PHASE_B_ISSUE_MATRIX.csv"):
        actual = [r["sprint"] for r in occurrences if r["issue_id"] == row["issue_id"]]
        projected = next((r for r in f_issues if r["issue_id"] == row["issue_id"]), {})
        if set(actual) != set(row["sprints"].split(";")) or projected.get("sprints") != row["sprints"]:
            errors.append("issue occurrence allocation drift: " + row["issue_id"])
    f_criteria = read_rows("PHASE_F_CRITERIA_TEST_MATRIX.csv")
    for row in read_rows("PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv"):
        if row["owner_id"] != "GEO-3205":
            continue
        projected = next((r for r in f_criteria if r["criterion_id"] == row["criterion_id"]), {})
        if row["sprint_ids"] != "3.2" or projected.get("sprint_ids") != "3.2":
            errors.append("GEO-3205 criterion occurrence drift: " + row["criterion_id"])
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    for field, metric in (
        ("phase_b_explicit_issue_dependency_edges", "normative_relations"),
        ("phase_f_explicit_dependency_edges", "normative_relations"),
        ("phase_f_derived_dependency_edges", "derived_relations"),
        ("phase_f_dependency_edges", "total_pairs"),
        ("dependency_issue_closure_relations", "issue_closure_relations"),
        ("dependency_occurrence_evidence_relations", "occurrence_evidence_relations"),
        ("dependency_native_projectable_normative", "native_projectable_normative"),
        ("dependency_total_bindings", "total_bindings"),
        ("dependency_occurrence_evidence_bindings", "occurrence_evidence_bindings"),
    ):
        if manifest.get(field) != metrics[metric]:
            errors.append("manifest dependency projection drift: " + field)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    result = repository_model(args.root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return bool(result["errors"])


if __name__ == "__main__":
    raise SystemExit(main())
