#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from collections.abc import Callable
from itertools import combinations
from pathlib import Path

from repository_scan import sha256_portable_text
from occurrence_dependencies import decode, plan_identity, repository_model


ROOT = Path(__file__).resolve().parents[1]
AUDIT_DIRECTORY = '10-audit'
EXPECTED_COUNTS = {
    'issues': 230,
    'sprints': 35,
    'occurrences': 245,
    'criteria': 1611,
}
CANONICAL_DEPENDENCY_TYPES = {
    'PHASE_B_NORMATIVE',
    'PHASE_F_DERIVED_EXECUTION',
}
CANONICAL_COLLISION_CLASSIFICATIONS = {
    'MIXED_SERIALIZED_AND_SEQUENTIAL_REUSE',
    'MULTI_SPRINT_SAME_ISSUE',
    'SEQUENTIAL_REUSE',
    'SERIALIZED_SAME_SPRINT',
}
CANONICAL_COLLISION_STATUSES = {'RESOLVED'}
DEPENDENCY_FIELDS = (
    'issue_id',
    'depends_on',
    'dependency_type',
    'basis',
    'blocking',
    'requirements',
    'native_projectable',
)
PHASE_B_DEPENDENCY_FIELDS = (
    'issue_id',
    'sprints',
    'explicit_issue_dependencies',
    'explicit_dependency_count',
    'inherited_sprint_gates',
    'dependency_basis',
    'unknown_dependency',
    'cycle_status',
    'dependency_requirements',
)
PHASE_B_NORMATIVE_TYPE = 'PHASE_B_NORMATIVE'
PHASE_B_NORMATIVE_BASIS = 'PHASE_B_ISSUE_DEPENDENCY_MATRIX'
BLOCKING_DEPENDENCY = 'YES'
SPRINT_ID_PATTERN = re.compile(r'(?:A0|\d+)\.\d+')
DEPENDENCY_EVIDENCE_PATTERN = re.compile(
    r'([A-Z]+-\d{4})->([A-Z]+-\d{4})\[([A-Z0-9_]+)\]'
)
SAME_SPRINT_PAIR_PATTERN = re.compile(
    r'((?:A0|\d+)\.\d+):([A-Z]+-\d{4})<->([A-Z]+-\d{4})'
)
OWNER_PATTERN = re.compile(
    r'[A-Za-z][A-Za-z0-9]*'
    r'(?:[ -][A-Za-z0-9]+)*'
    r'(?:/[A-Za-z][A-Za-z0-9]*(?:[ -][A-Za-z0-9]+)*)*'
)
WINDOWS_FORBIDDEN_CHARACTERS = frozenset('<>:"\\|?*')
WINDOWS_RESERVED_NAMES = frozenset(
    {'CON', 'PRN', 'AUX', 'NUL'}
    | {f'COM{number}' for number in range(1, 10)}
    | {f'LPT{number}' for number in range(1, 10)}
)


class ValidationError(ValueError):
    pass


ErrorReporter = Callable[[str], None]
DependencyIndex = dict[tuple[str, str], str]
DependencySpecification = tuple[str, str, str]
PhaseBDependencyProjection = dict[str, tuple[str, ...]]
SprintDependencyGraph = dict[str, set[str]]


def rows(
    path: Path,
    root: Path,
    report_error: ErrorReporter,
    *,
    expected_fields: tuple[str, ...] | None = None,
) -> list[dict[str, str]]:
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        data = list(reader)
        if not reader.fieldnames:
            report_error(f'CSV without header: {path.relative_to(root)}')
            return data
        if expected_fields is not None and tuple(reader.fieldnames) != expected_fields:
            report_error(
                f'CSV header mismatch: {path.relative_to(root)} '
                f'expected={list(expected_fields)!r} actual={reader.fieldnames!r}'
            )
        for line_number, row in enumerate(data, start=2):
            if None in row or any(value is None for value in row.values()):
                report_error(
                    f'CSV width mismatch: {path.relative_to(root)}:{line_number}'
                )
        return data


def strict_split(
    value: object,
    field: str,
    *,
    allow_empty: bool = False,
) -> list[str]:
    if not isinstance(value, str):
        raise ValidationError(f'{field} is null or missing')
    if value == '':
        if allow_empty:
            return []
        raise ValidationError(f'{field} is empty')
    parts = value.split(';')
    if any(part == '' for part in parts):
        raise ValidationError(f'{field} contains empty participant')
    if any(part != part.strip() for part in parts):
        raise ValidationError(f'{field} contains non-canonical whitespace')
    duplicates = sorted(item for item, count in Counter(parts).items() if count > 1)
    if duplicates:
        raise ValidationError(f'{field} contains duplicates {duplicates}')
    return parts


def canonical_nonempty_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValidationError(f'{field} is empty, null, or missing')
    if value != value.strip():
        raise ValidationError(f'{field} contains non-canonical whitespace')
    if any(ord(character) <= 0x1F for character in value):
        raise ValidationError(f'{field} contains a control character')
    return value


def validate_owner(value: object, field: str = 'owner') -> str:
    owner = canonical_nonempty_text(value, field)
    if not OWNER_PATTERN.fullmatch(owner):
        raise ValidationError(f'{field} has invalid format: {owner!r}')
    return owner


def canonical_path_key(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValidationError('path is empty, null, or missing')
    if not value.startswith('/'):
        raise ValidationError(f'path must start with /: {value!r}')
    if value == '/' or value.endswith('/'):
        raise ValidationError(
            f'path must identify a file without trailing slash: {value!r}'
        )
    if '//' in value:
        raise ValidationError(f'path contains repeated slash: {value!r}')

    segments = value[1:].split('/')
    for segment in segments:
        if not segment:
            raise ValidationError(f'path contains empty segment: {value!r}')
        if segment in {'.', '..'}:
            raise ValidationError(f'path contains dot segment: {value!r}')
        if segment.endswith('.'):
            raise ValidationError(
                f'path segment ends with a dot: {segment!r} in {value!r}'
            )
        if segment.endswith(' '):
            raise ValidationError(
                f'path segment ends with a space: {segment!r} in {value!r}'
            )
        forbidden = sorted(
            {character for character in segment if character in WINDOWS_FORBIDDEN_CHARACTERS}
        )
        if forbidden:
            if '\\' in forbidden:
                raise ValidationError(f'path must use POSIX separators: {value!r}')
            raise ValidationError(
                f'path contains Windows-forbidden character {forbidden[0]!r}: '
                f'{value!r}'
            )
        controls = [character for character in segment if ord(character) <= 0x1F]
        if controls:
            raise ValidationError(
                f'path contains control character U+{ord(controls[0]):04X}: {value!r}'
            )
        reserved_stem = segment.split('.', 1)[0].upper()
        if reserved_stem in WINDOWS_RESERVED_NAMES:
            raise ValidationError(
                f'path contains Windows-reserved name {reserved_stem!r}: {value!r}'
            )
    return value.casefold()


def validate_paths(
    file_rows: list[dict[str, str]],
    collision_rows: list[dict[str, str]],
    report_error: ErrorReporter,
) -> set[int]:
    invalid_file_rows: set[int] = set()
    casefold_paths: dict[str, str] = {}
    for source, source_rows in (
        ('file plan', file_rows),
        ('collision register', collision_rows),
    ):
        for index, row in enumerate(source_rows):
            value = row.get('path')
            try:
                key = canonical_path_key(value)
            except ValidationError as exc:
                report_error(f'{source} non-canonical path: {exc}')
                if source == 'file plan':
                    invalid_file_rows.add(index)
                continue
            previous = casefold_paths.get(key)
            if previous is not None and previous != value:
                report_error(f'case-fold path collision: {previous} <-> {value}')
            else:
                casefold_paths[key] = value
    return invalid_file_rows


def validate_sprint_dag(
    sprint_rows: list[dict[str, str]],
    report_error: ErrorReporter,
) -> SprintDependencyGraph:
    sprint_ids = [row.get('sprint', '') for row in sprint_rows]
    for sprint_id in sprint_ids:
        if not SPRINT_ID_PATTERN.fullmatch(sprint_id):
            report_error(f'invalid sprint_id {sprint_id!r}')
    for sprint_id, count in Counter(sprint_ids).items():
        if count > 1:
            report_error(f'duplicate sprint_id {sprint_id!r}')

    nodes = {
        sprint_id
        for sprint_id in sprint_ids
        if SPRINT_ID_PATTERN.fullmatch(sprint_id)
    }
    graph: SprintDependencyGraph = {sprint_id: set() for sprint_id in nodes}
    for row in sprint_rows:
        sprint_id = row.get('sprint', '')
        if sprint_id not in nodes:
            continue
        try:
            dependencies = strict_split(
                row.get('depends_on'),
                f'sprint {sprint_id} depends_on',
                allow_empty=True,
            )
        except ValidationError as exc:
            report_error(str(exc))
            continue
        for predecessor in dependencies:
            if not SPRINT_ID_PATTERN.fullmatch(predecessor):
                report_error(
                    f'sprint {sprint_id} malformed dependency {predecessor!r}'
                )
                continue
            if predecessor not in nodes:
                report_error(
                    f'sprint {sprint_id} depends on unknown sprint {predecessor}'
                )
                continue
            if predecessor == sprint_id:
                report_error(f'sprint self-edge {sprint_id}')
                continue
            graph[sprint_id].add(predecessor)

    state: dict[str, int] = {}

    def visit_sprint(sprint_id: str) -> None:
        if state.get(sprint_id) == 1:
            report_error(f'sprint dependency cycle at {sprint_id}')
            return
        if state.get(sprint_id) == 2:
            return
        state[sprint_id] = 1
        for predecessor in graph.get(sprint_id, set()):
            visit_sprint(predecessor)
        state[sprint_id] = 2

    for sprint_id in nodes:
        visit_sprint(sprint_id)
    return graph


def sprint_precedes(
    earlier_sprint: str,
    later_sprint: str,
    sprint_dependencies: SprintDependencyGraph,
) -> bool:
    if (
        not earlier_sprint
        or not later_sprint
        or earlier_sprint == later_sprint
        or earlier_sprint not in sprint_dependencies
        or later_sprint not in sprint_dependencies
    ):
        return False
    pending = list(sprint_dependencies[later_sprint])
    visited: set[str] = set()
    while pending:
        sprint = pending.pop()
        if sprint == earlier_sprint:
            return True
        if sprint not in visited:
            visited.add(sprint)
            pending.extend(sprint_dependencies.get(sprint, set()))
    return False


def validate_phase_b_dependency_source(
    phase_b_rows: list[dict[str, str]],
    issue_ids: set[str],
    report_error: ErrorReporter,
) -> tuple[
    PhaseBDependencyProjection,
    dict[tuple[str, str], DependencySpecification],
    bool,
]:
    valid_source = True

    def reject(message: str) -> None:
        nonlocal valid_source
        valid_source = False
        report_error(message)

    rows_by_issue: dict[str, list[tuple[str, ...]]] = defaultdict(list)
    row_dependencies: list[tuple[str, tuple[str, ...], bool]] = []

    for line_number, row in enumerate(phase_b_rows, start=2):
        row_is_valid = True
        if tuple(row.keys()) != PHASE_B_DEPENDENCY_FIELDS:
            reject(
                f'Phase B dependency row field cardinality mismatch at line '
                f'{line_number}: {list(row.keys())!r}'
            )
            row_is_valid = False

        issue_id = row.get('issue_id') or ''
        if not issue_id:
            reject(f'Phase B dependency issue_id is empty at line {line_number}')
            row_is_valid = False
        elif issue_id != issue_id.strip():
            reject(
                f'Phase B dependency issue_id has non-canonical whitespace at '
                f'line {line_number}'
            )
            row_is_valid = False
        elif issue_id not in issue_ids:
            reject(
                f'Phase B dependency references unknown issue {issue_id!r} at '
                f'line {line_number}'
            )
            row_is_valid = False

        for field in (
            'sprints',
            'explicit_dependency_count',
            'inherited_sprint_gates',
            'dependency_basis',
            'unknown_dependency',
            'cycle_status',
        ):
            try:
                canonical_nonempty_text(
                    row.get(field),
                    f'Phase B dependency {issue_id or "<missing>"} {field}',
                )
            except ValidationError as exc:
                reject(f'{exc} at line {line_number}')
                row_is_valid = False

        try:
            sprints = strict_split(
                row.get('sprints'),
                f'Phase B dependency {issue_id or "<missing>"} sprints',
            )
        except ValidationError as exc:
            reject(f'{exc} at line {line_number}')
            sprints = []
            row_is_valid = False
        for sprint in sprints:
            if not SPRINT_ID_PATTERN.fullmatch(sprint):
                reject(
                    f'Phase B dependency {issue_id or "<missing>"} has invalid '
                    f'sprint {sprint!r} at line {line_number}'
                )
                row_is_valid = False

        try:
            dependencies = strict_split(
                row.get('explicit_issue_dependencies'),
                (
                    f'Phase B dependency {issue_id or "<missing>"} '
                    f'explicit_issue_dependencies'
                ),
                allow_empty=True,
            )
        except ValidationError as exc:
            reject(f'{exc} at line {line_number}')
            dependencies = []
            row_is_valid = False

        for predecessor in dependencies:
            if predecessor not in issue_ids:
                reject(
                    f'Phase B dependency {issue_id}->{predecessor} references '
                    f'unknown issue at line {line_number}'
                )
                row_is_valid = False
            if predecessor == issue_id:
                reject(
                    f'Phase B self dependency {issue_id} at line {line_number}'
                )
                row_is_valid = False

        count_text = row.get('explicit_dependency_count') or ''
        if (
            not count_text.isdecimal()
            or str(int(count_text)) != count_text
            or int(count_text) != len(dependencies)
        ):
            reject(
                f'Phase B dependency count mismatch for '
                f'{issue_id or "<missing>"} at line {line_number}: '
                f'{count_text!r} != {len(dependencies)}'
            )
            row_is_valid = False

        expected_basis = (
            'EXPLICIT_AND_SPRINT_GATE' if dependencies else 'SPRINT_GATE'
        )
        if row.get('dependency_basis') != expected_basis:
            reject(
                f'Phase B dependency basis invalid for '
                f'{issue_id or "<missing>"} at line {line_number}: '
                f"{row.get('dependency_basis')!r} != {expected_basis!r}"
            )
            row_is_valid = False
        if row.get('unknown_dependency') != 'NO':
            reject(
                f'Phase B unknown_dependency invalid for '
                f'{issue_id or "<missing>"} at line {line_number}: '
                f"{row.get('unknown_dependency')!r}"
            )
            row_is_valid = False
        if row.get('cycle_status') != 'NO':
            reject(
                f'Phase B cycle_status invalid for '
                f'{issue_id or "<missing>"} at line {line_number}: '
                f"{row.get('cycle_status')!r}"
            )
            row_is_valid = False

        signature = tuple(
            row.get(field) or '' for field in PHASE_B_DEPENDENCY_FIELDS
        )
        rows_by_issue[issue_id].append(signature)
        row_dependencies.append((issue_id, tuple(dependencies), row_is_valid))

    duplicate_issues: set[str] = set()
    for issue_id, signatures in rows_by_issue.items():
        if len(signatures) <= 1:
            continue
        duplicate_issues.add(issue_id)
        kind = 'identical' if len(set(signatures)) == 1 else 'conflicting'
        reject(
            f'duplicate Phase B dependency row {kind} for issue '
            f'{issue_id!r}'
        )

    actual_issue_ids = set(rows_by_issue)
    if actual_issue_ids != issue_ids or len(phase_b_rows) != len(issue_ids):
        missing = sorted(issue_ids - actual_issue_ids)
        extra = sorted(actual_issue_ids - issue_ids)
        reject(
            f'Phase B dependency source issue coverage mismatch '
            f'rows={len(phase_b_rows)} expected={len(issue_ids)} '
            f'missing={missing[:3]} extra={extra[:3]}'
        )

    projection: PhaseBDependencyProjection = {}
    normative_edges: dict[tuple[str, str], DependencySpecification] = {}
    for issue_id, dependencies, row_is_valid in row_dependencies:
        if (
            not row_is_valid
            or issue_id in duplicate_issues
            or issue_id in projection
        ):
            continue
        projection[issue_id] = dependencies
        for predecessor in dependencies:
            normative_edges[(issue_id, predecessor)] = (
                PHASE_B_NORMATIVE_TYPE,
                PHASE_B_NORMATIVE_BASIS,
                BLOCKING_DEPENDENCY,
            )
    return projection, normative_edges, valid_source


def validate_phase_f_dependency_projections(
    phase_b_projection: PhaseBDependencyProjection,
    normative_edges: dict[tuple[str, str], DependencySpecification],
    issue_rows: list[dict[str, str]],
    occurrence_rows: list[dict[str, str]],
    issue_ids: set[str],
    report_error: ErrorReporter,
) -> tuple[dict[tuple[str, str], DependencySpecification], bool]:
    valid_projection = True

    def reject(message: str) -> None:
        nonlocal valid_projection
        valid_projection = False
        report_error(message)

    issue_rows_by_id: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in issue_rows:
        issue_rows_by_id[row.get('issue_id') or ''].append(row)

    for issue_id, grouped_rows in issue_rows_by_id.items():
        if issue_id not in issue_ids:
            reject(
                f'Phase F issue dependency projection references unknown issue '
                f'{issue_id!r}'
            )
        if len(grouped_rows) > 1:
            signatures = {tuple(sorted(row.items())) for row in grouped_rows}
            kind = 'identical' if len(signatures) == 1 else 'conflicting'
            reject(
                f'duplicate Phase F issue dependency projection {kind} for '
                f'{issue_id!r}'
            )

    expected_issue_ids = set(phase_b_projection)
    actual_issue_ids = set(issue_rows_by_id)
    if actual_issue_ids != expected_issue_ids:
        reject(
            f'Phase F issue dependency projection coverage mismatch '
            f'missing={sorted(expected_issue_ids - actual_issue_ids)[:3]} '
            f'extra={sorted(actual_issue_ids - expected_issue_ids)[:3]}'
        )

    issue_dependencies: dict[
        str, tuple[tuple[str, ...], tuple[str, ...]]
    ] = {}
    expected_edges = dict(normative_edges)
    for issue_id in sorted(expected_issue_ids):
        grouped_rows = issue_rows_by_id.get(issue_id, [])
        if len(grouped_rows) != 1:
            continue
        row = grouped_rows[0]
        parsed: dict[str, tuple[str, ...]] = {}
        for field in (
            'phase_b_explicit_dependencies',
            'phase_f_derived_dependencies',
        ):
            try:
                dependencies = tuple(
                    strict_split(
                        row.get(field),
                        f'Phase F issue {issue_id} {field}',
                        allow_empty=True,
                    )
                )
            except ValidationError as exc:
                reject(str(exc))
                dependencies = ()
            for predecessor in dependencies:
                if predecessor not in issue_ids:
                    reject(
                        f'Phase F issue dependency {issue_id}->{predecessor} '
                        f'references unknown issue'
                    )
                if predecessor == issue_id:
                    reject(f'Phase F issue self dependency {issue_id}')
            parsed[field] = dependencies

        phase_b_dependencies = parsed['phase_b_explicit_dependencies']
        derived_dependencies = parsed['phase_f_derived_dependencies']
        canonical_dependencies = phase_b_projection.get(issue_id, ())
        if phase_b_dependencies != canonical_dependencies:
            for predecessor in canonical_dependencies:
                if predecessor not in phase_b_dependencies:
                    reject(
                        f'Phase F issue projection diverges from Phase B '
                        f'normative dependency {issue_id}->{predecessor}: missing'
                    )
            for predecessor in phase_b_dependencies:
                if predecessor not in canonical_dependencies:
                    reject(
                        f'Phase F issue projection adds non-canonical normative '
                        f'dependency {issue_id}->{predecessor}'
                    )
            if set(phase_b_dependencies) == set(canonical_dependencies):
                reject(
                    f'Phase F issue projection changes canonical dependency '
                    f'ordering for {issue_id}'
                )

        for predecessor in derived_dependencies:
            if (issue_id, predecessor) in normative_edges:
                reject(
                    f'Phase F derived dependency {issue_id}->{predecessor} '
                    f'reclassifies or masks a Phase B normative dependency'
                )
            if (predecessor, issue_id) in normative_edges:
                reject(
                    f'Phase F derived dependency {issue_id}->{predecessor} '
                    f'inverts Phase B normative dependency '
                    f'{predecessor}->{issue_id}'
                )
            edge = (issue_id, predecessor)
            previous = expected_edges.get(edge)
            if previous is not None:
                reject(
                    f'Phase F derived dependency {issue_id}->{predecessor} '
                    f'conflicts with dependency type {previous[0]}'
                )
                continue
            expected_edges[edge] = (
                'PHASE_F_DERIVED_EXECUTION',
                '',
                BLOCKING_DEPENDENCY,
            )
        issue_dependencies[issue_id] = (
            phase_b_dependencies,
            derived_dependencies,
        )

    occurrence_counts: Counter[str] = Counter()
    for row in occurrence_rows:
        issue_id = row.get('issue_id') or ''
        occurrence_id = row.get('occurrence_id') or '<missing>'
        occurrence_counts[issue_id] += 1
        if issue_id not in issue_ids:
            reject(
                f'Phase F occurrence {occurrence_id} dependency projection '
                f'references unknown issue {issue_id!r}'
            )
        expected_lists = issue_dependencies.get(issue_id)
        if expected_lists is None:
            reject(
                f'Phase F occurrence {occurrence_id} has no unique issue '
                f'dependency projection'
            )
            continue
        # Applicability is explicit in the canonical B/F binding sources.
        source_row = next((item for item in issue_rows if item.get('issue_id') == issue_id), {})
        scoped_lists = []
        for binding_field, aggregate in zip(
            ('dependency_requirements', 'derived_dependency_requirements'), expected_lists
        ):
            binding_errors = []
            bindings = decode(source_row.get(binding_field), occurrence_id, binding_errors)
            for message in binding_errors:
                reject(message)
            applicable = {item.get('depends_on') for item in bindings
                          if item.get('blocked_occurrence') == occurrence_id}
            scoped_lists.append(tuple(dep for dep in aggregate if dep in applicable))
        expected_lists = tuple(scoped_lists)
        for field, expected_dependencies in zip(
            (
                'phase_b_explicit_dependencies',
                'phase_f_derived_dependencies',
            ),
            expected_lists,
        ):
            try:
                actual_dependencies = tuple(
                    strict_split(
                        row.get(field),
                        f'Phase F occurrence {occurrence_id} {field}',
                        allow_empty=True,
                    )
                )
            except ValidationError as exc:
                reject(str(exc))
                actual_dependencies = ()
            if actual_dependencies == expected_dependencies:
                continue
            if field == 'phase_b_explicit_dependencies':
                for predecessor in phase_b_projection.get(issue_id, ()):
                    if predecessor not in actual_dependencies:
                        reject(
                            f'Phase F occurrence projection diverges from '
                            f'Phase B normative dependency '
                            f'{issue_id}->{predecessor}: occurrence '
                            f'{occurrence_id} is missing it'
                        )
                for predecessor in actual_dependencies:
                    if predecessor not in phase_b_projection.get(issue_id, ()):
                        reject(
                            f'Phase F occurrence {occurrence_id} adds '
                            f'non-canonical normative dependency '
                            f'{issue_id}->{predecessor}'
                        )
            else:
                reject(
                    f'Phase F occurrence {occurrence_id} derived dependency '
                    f'projection differs from issue projection '
                    f'expected={list(expected_dependencies)!r} '
                    f'actual={list(actual_dependencies)!r}'
                )

    for issue_id in expected_issue_ids:
        if occurrence_counts[issue_id] == 0:
            reject(
                f'Phase F occurrence dependency projection is missing issue '
                f'{issue_id}'
            )
    return expected_edges, valid_projection


def validate_dependencies(
    phase_b_rows: list[dict[str, str]],
    dependency_rows: list[dict[str, str]],
    issue_ids: set[str],
    issue_rows: list[dict[str, str]],
    occurrence_rows: list[dict[str, str]],
    report_error: ErrorReporter,
) -> DependencyIndex:
    """Reconcile B -> F completely before building an authorization index."""
    valid_dependencies = True

    def reject(message: str) -> None:
        nonlocal valid_dependencies
        valid_dependencies = False
        report_error(message)

    (
        phase_b_projection,
        normative_edges,
        valid_phase_b,
    ) = validate_phase_b_dependency_source(
        phase_b_rows,
        issue_ids,
        reject,
    )
    expected, valid_projection = validate_phase_f_dependency_projections(
        phase_b_projection,
        normative_edges,
        issue_rows,
        occurrence_rows,
        issue_ids,
        reject,
    )
    rows_by_key: dict[tuple[str, str], list[tuple[str, ...]]] = defaultdict(list)
    row_is_valid: list[bool] = []

    for line_number, row in enumerate(dependency_rows, start=2):
        valid = True
        if tuple(row.keys()) != DEPENDENCY_FIELDS:
            reject(
                f'dependency row field cardinality mismatch at line {line_number}: '
                f'{list(row.keys())!r}'
            )
            valid = False

        origin = row.get('issue_id') or ''
        destination = row.get('depends_on') or ''
        dependency_type = row.get('dependency_type') or ''
        basis = row.get('basis') or ''
        blocking = row.get('blocking') or ''

        if not origin:
            reject(f'dependency origin is empty at line {line_number}')
            valid = False
        elif origin != origin.strip():
            reject(
                f'dependency origin has non-canonical whitespace at line {line_number}'
            )
            valid = False
        if not destination:
            reject(f'dependency destination is empty at line {line_number}')
            valid = False
        elif destination != destination.strip():
            reject(
                f'dependency destination has non-canonical whitespace at line {line_number}'
            )
            valid = False
        if origin and origin not in issue_ids:
            reject(f'unknown dependency origin {origin!r} at line {line_number}')
            valid = False
        if destination and destination not in issue_ids:
            reject(
                f'unknown dependency destination {destination!r} at line {line_number}'
            )
            valid = False
        if origin and origin == destination:
            reject(f'self dependency {origin} at line {line_number}')
            valid = False

        if not dependency_type:
            reject(f'dependency type is empty at line {line_number}')
            valid = False
        elif dependency_type not in CANONICAL_DEPENDENCY_TYPES:
            reject(
                f'unknown dependency_type {dependency_type!r} at line {line_number}'
            )
            valid = False

        try:
            canonical_nonempty_text(basis, 'dependency basis')
        except ValidationError as exc:
            reject(f'{exc} at line {line_number}')
            valid = False

        if not blocking:
            reject(f'dependency blocking is empty at line {line_number}')
            valid = False
        elif blocking != BLOCKING_DEPENDENCY:
            reject(
                f'invalid dependency blocking {blocking!r} at line {line_number}; '
                f'only explicit YES may authorize serialization'
            )
            valid = False

        expected_specification = expected.get((origin, destination))
        expected_type = (
            expected_specification[0]
            if expected_specification is not None
            else None
        )
        if (
            origin
            and destination
            and dependency_type in CANONICAL_DEPENDENCY_TYPES
            and expected_type != dependency_type
        ):
            reject(
                f'dependency {origin}->{destination} classification '
                f'{dependency_type!r} is incompatible with normative source '
                f'{expected_type!r}'
            )
            valid = False
        if (
            expected_specification is not None
            and expected_type == PHASE_B_NORMATIVE_TYPE
            and basis != expected_specification[1]
        ):
            reject(
                f'dependency {origin}->{destination} normative basis '
                f'{basis!r} differs from Phase B approved basis '
                f'{expected_specification[1]!r}'
            )
            valid = False
        if (
            dependency_type == 'PHASE_F_DERIVED_EXECUTION'
            and (
                (origin, destination) in normative_edges
                or (destination, origin) in normative_edges
            )
        ):
            normative_direction = (
                (origin, destination)
                if (origin, destination) in normative_edges
                else (destination, origin)
            )
            reject(
                f'derived dependency {origin}->{destination} conflicts with '
                f'Phase B normative dependency '
                f'{normative_direction[0]}->{normative_direction[1]}'
            )
            valid = False

        signature = tuple(row.get(field) or '' for field in DEPENDENCY_FIELDS)
        rows_by_key[(origin, destination)].append(signature)
        row_is_valid.append(valid)

    duplicate_keys: set[tuple[str, str]] = set()
    for key, signatures in rows_by_key.items():
        if len(signatures) <= 1:
            continue
        duplicate_keys.add(key)
        kind = 'identical' if len(set(signatures)) == 1 else 'conflicting'
        reject(
            f'duplicate dependency row {kind} for {key[0]!r}->{key[1]!r}'
        )

    actual_typed_edges = {
        (row.get('issue_id') or '', row.get('depends_on') or ''): (
            row.get('dependency_type') or ''
        )
        for row in dependency_rows
        if (row.get('issue_id') or '', row.get('depends_on') or '')
        not in duplicate_keys
    }
    expected_typed_edges = {
        key: specification[0] for key, specification in expected.items()
    }
    if (
        actual_typed_edges != expected_typed_edges
        or len(dependency_rows) != len(expected_typed_edges)
    ):
        missing = sorted(
            set(expected_typed_edges.items()) - set(actual_typed_edges.items())
        )
        extra = sorted(
            set(actual_typed_edges.items()) - set(expected_typed_edges.items())
        )
        reject(
            f'dependency matrix cardinality mismatch '
            f'rows={len(dependency_rows)} expected={len(expected_typed_edges)} '
            f'missing={missing[:3]} extra={extra[:3]}'
        )

    if not valid_phase_b or not valid_projection:
        valid_dependencies = False
    if not valid_dependencies:
        return {}

    index: DependencyIndex = {}
    for row, valid in zip(dependency_rows, row_is_valid):
        key = (row.get('issue_id') or '', row.get('depends_on') or '')
        if (
            valid
            and key not in duplicate_keys
            and expected_typed_edges.get(key) == row.get('dependency_type')
            and row.get('blocking') == BLOCKING_DEPENDENCY
        ):
            index[key] = row['dependency_type']
    return index


def parse_dependency_evidence(value: object) -> list[tuple[str, str, str]]:
    tokens = strict_split(value, 'dependency_evidence', allow_empty=True)
    parsed: list[tuple[str, str, str]] = []
    for token in tokens:
        match = DEPENDENCY_EVIDENCE_PATTERN.fullmatch(token)
        if not match:
            raise ValidationError(f'malformed dependency_evidence {token!r}')
        origin, destination, dependency_type = match.groups()
        if dependency_type not in CANONICAL_DEPENDENCY_TYPES:
            raise ValidationError(
                f'unknown dependency_evidence type {dependency_type!r}'
            )
        parsed.append((origin, destination, dependency_type))
    return parsed


def parse_same_sprint_pairs(value: object) -> list[tuple[str, str, str]]:
    tokens = strict_split(value, 'same_sprint_pairs', allow_empty=True)
    parsed: list[tuple[str, str, str]] = []
    for token in tokens:
        match = SAME_SPRINT_PAIR_PATTERN.fullmatch(token)
        if not match:
            raise ValidationError(f'malformed same_sprint_pairs {token!r}')
        sprint, issue_a, issue_b = match.groups()
        if issue_a == issue_b:
            raise ValidationError(f'same_sprint_pairs contains equal issues {token!r}')
        parsed.append((sprint, *sorted((issue_a, issue_b))))
    if len(set(parsed)) != len(parsed):
        raise ValidationError('same_sprint_pairs contains duplicate pair')
    return parsed


def participant_tuples(
    path_rows: list[dict[str, str]],
    occurrence_index: dict[str, tuple[str, str]],
) -> list[tuple[str, str, str]]:
    participants: list[tuple[str, str, str]] = []
    for row in path_rows:
        occurrence_id = row.get('occurrence_id', '')
        association = occurrence_index.get(occurrence_id)
        if association is None:
            raise ValidationError(f'unknown occurrence {occurrence_id!r}')
        issue_id, sprint_id = association
        if row.get('issue_id') != issue_id:
            raise ValidationError(
                f'file plan occurrence {occurrence_id} issue mismatch '
                f"{row.get('issue_id')!r} != {issue_id!r}"
            )
        if row.get('sprint') != sprint_id:
            raise ValidationError(
                f'file plan occurrence {occurrence_id} sprint mismatch '
                f"{row.get('sprint')!r} != {sprint_id!r}"
            )
        validate_owner(row.get('owner'), f'file-plan participant {occurrence_id} owner')
        participants.append((occurrence_id, issue_id, sprint_id))
    duplicates = sorted(item for item, count in Counter(participants).items() if count > 1)
    if duplicates:
        raise ValidationError(f'duplicate file-plan participant tuples {duplicates}')
    return participants


def sprint_pairs_are_ordered(
    participants: list[tuple[str, str, str]],
    sprint_dependencies: SprintDependencyGraph,
) -> bool:
    for left, right in combinations(participants, 2):
        if left[2] == right[2]:
            continue
        if not (
            sprint_precedes(left[2], right[2], sprint_dependencies)
            or sprint_precedes(right[2], left[2], sprint_dependencies)
        ):
            return False
    return True


def collision_row_is_valid(
    collision_row: dict[str, str] | None,
    path_rows: list[dict[str, str]],
    occurrence_index: dict[str, tuple[str, str]],
    dependency_edges: DependencyIndex,
    sprint_dependencies: SprintDependencyGraph,
    *,
    report_errors: bool = False,
    report_error: ErrorReporter | None = None,
) -> bool:
    local_errors: list[str] = []

    def reject(message: str) -> None:
        local_errors.append(message)

    if collision_row is None:
        reject('missing collision row')
        return False

    collision_id = collision_row.get('collision_id', '<missing>')
    try:
        canonical_nonempty_text(collision_row.get('collision_id'), 'collision_id')
        canonical_path_key(collision_row.get('path'))
        canonical_nonempty_text(
            collision_row.get('serialization_owner'),
            'serialization_owner',
        )
        canonical_nonempty_text(collision_row.get('resolution'), 'resolution')
        participants = participant_tuples(path_rows, occurrence_index)
        occurrence_ids = strict_split(
            collision_row.get('occurrence_ids'),
            'collision occurrence_ids',
        )
        issue_ids = strict_split(
            collision_row.get('issue_ids'),
            'collision issue_ids',
        )
        sprint_ids = strict_split(
            collision_row.get('sprints'),
            'collision sprints',
        )
        evidence = parse_dependency_evidence(
            collision_row.get('dependency_evidence')
        )
        declared_same_sprint_pairs = parse_same_sprint_pairs(
            collision_row.get('same_sprint_pairs')
        )
    except ValidationError as exc:
        reject(str(exc))
        participants = []
        occurrence_ids = []
        issue_ids = []
        sprint_ids = []
        evidence = []
        declared_same_sprint_pairs = []

    if len(path_rows) < 2:
        reject('collision path has fewer than two file-plan rows')
    if path_rows and collision_row.get('path') != path_rows[0].get('path'):
        reject('collision path differs from file-plan path')
    if any(row.get('path') != collision_row.get('path') for row in path_rows):
        reject('collision path does not exactly match every file-plan row')

    status = collision_row.get('status')
    if status not in CANONICAL_COLLISION_STATUSES:
        reject(f'unknown collision status {status!r}')
    if status == 'RESOLVED' and not str(collision_row.get('resolution', '')).strip():
        reject('RESOLVED collision has empty resolution')

    expected_occurrences = [participant[0] for participant in participants]
    expected_issues = list(dict.fromkeys(participant[1] for participant in participants))
    expected_sprints = list(
        dict.fromkeys(participant[2] for participant in participants)
    )
    if (
        set(occurrence_ids) != set(expected_occurrences)
        or len(occurrence_ids) != len(expected_occurrences)
    ):
        reject('collision occurrence participants are not complete and exact')
    if (
        set(issue_ids) != set(expected_issues)
        or len(issue_ids) != len(expected_issues)
    ):
        reject('collision issue participants are not complete and exact')
    if (
        set(sprint_ids) != set(expected_sprints)
        or len(sprint_ids) != len(expected_sprints)
    ):
        reject('collision sprint participants are not complete and exact')

    classification = collision_row.get('classification')
    if classification not in CANONICAL_COLLISION_CLASSIFICATIONS:
        reject(f'unknown collision classification {classification!r}')

    expected_same_sprint_pairs: set[tuple[str, str, str]] = set()
    expected_evidence: set[tuple[str, str, str]] = set()
    has_cross_sprint_pair = False
    for left, right in combinations(participants, 2):
        if left[2] != right[2]:
            has_cross_sprint_pair = True
            continue
        if left[1] == right[1]:
            reject(
                f'same-sprint participants repeat issue {left[2]} {left[1]}'
            )
            continue
        pair = (left[2], *sorted((left[1], right[1])))
        expected_same_sprint_pairs.add(pair)
        matching_edges = [
            edge
            for edge in ((left[1], right[1]), (right[1], left[1]))
            if edge in dependency_edges
        ]
        if len(matching_edges) != 1:
            reject(
                f'unserialized or ambiguously serialized same-sprint participant '
                f'pair {left[2]} {left[1]}<->{right[1]}'
            )
            continue
        edge = matching_edges[0]
        expected_evidence.add((*edge, dependency_edges[edge]))

    participant_issue_set = set(expected_issues)
    for origin, destination, dependency_type in evidence:
        if origin not in participant_issue_set or destination not in participant_issue_set:
            reject(
                f'dependency_evidence references external participant '
                f'{origin}->{destination}'
            )
        if dependency_edges.get((origin, destination)) != dependency_type:
            reject(
                f'dependency_evidence does not match validated blocking edge '
                f'{origin}->{destination}[{dependency_type}]'
            )

    if set(declared_same_sprint_pairs) != expected_same_sprint_pairs:
        reject('same_sprint_pairs is incomplete, extra, or for another participant')
    if len(evidence) != len(set(evidence)):
        reject('dependency_evidence contains duplicate evidence')
    if set(evidence) != expected_evidence:
        reject('dependency_evidence is incomplete, extra, reversed, or non-direct')

    unique_issues = {participant[1] for participant in participants}
    unique_sprints = {participant[2] for participant in participants}
    has_same_sprint_pair = bool(expected_same_sprint_pairs)
    ordered_across_sprints = sprint_pairs_are_ordered(
        participants,
        sprint_dependencies,
    )

    if classification == 'MULTI_SPRINT_SAME_ISSUE':
        if (
            len(participants) < 2
            or len(unique_issues) != 1
            or len(unique_sprints) < 2
            or has_same_sprint_pair
            or evidence
            or not ordered_across_sprints
        ):
            reject('MULTI_SPRINT_SAME_ISSUE topology is incompatible')
    elif classification == 'SEQUENTIAL_REUSE':
        if (
            len(participants) < 2
            or len(unique_issues) != len(participants)
            or len(unique_sprints) != len(participants)
            or has_same_sprint_pair
            or not has_cross_sprint_pair
            or evidence
            or not ordered_across_sprints
        ):
            reject('SEQUENTIAL_REUSE topology is incompatible')
    elif classification == 'SERIALIZED_SAME_SPRINT':
        if (
            len(participants) < 2
            or len(unique_sprints) != 1
            or len(unique_issues) != len(participants)
            or len(unique_issues) < 2
            or not has_same_sprint_pair
            or has_cross_sprint_pair
        ):
            reject('SERIALIZED_SAME_SPRINT topology is incompatible')
    elif classification == 'MIXED_SERIALIZED_AND_SEQUENTIAL_REUSE':
        if (
            len(participants) < 3
            or not has_same_sprint_pair
            or not has_cross_sprint_pair
            or not ordered_across_sprints
        ):
            reject('MIXED_SERIALIZED_AND_SEQUENTIAL_REUSE topology is incompatible')

    if report_errors and report_error is not None:
        for message in local_errors:
            report_error(f'collision {collision_id}: {message}')
    return not local_errors


def planned_row_is_exact_participant(
    planned_row: dict[str, str],
    path_rows: list[dict[str, str]],
    collision_row: dict[str, str] | None,
    occurrence_index: dict[str, tuple[str, str]],
) -> bool:
    identity_matches = sum(row is planned_row for row in path_rows)
    value_matches = sum(row == planned_row for row in path_rows)
    if identity_matches != 1 or value_matches != 1 or collision_row is None:
        return False

    occurrence_id = planned_row.get('occurrence_id', '')
    association = occurrence_index.get(occurrence_id)
    if association is None:
        return False
    issue_id, sprint_id = association
    if (
        planned_row.get('issue_id') != issue_id
        or planned_row.get('sprint') != sprint_id
        or planned_row.get('path') != collision_row.get('path')
    ):
        return False
    try:
        declared_occurrences = strict_split(
            collision_row.get('occurrence_ids'),
            'collision occurrence_ids',
        )
        declared_issues = strict_split(
            collision_row.get('issue_ids'),
            'collision issue_ids',
        )
        declared_sprints = strict_split(
            collision_row.get('sprints'),
            'collision sprints',
        )
    except ValidationError:
        return False
    return (
        occurrence_id in declared_occurrences
        and issue_id in declared_issues
        and sprint_id in declared_sprints
    )


def is_applied_shared_modifier(
    row: dict[str, str], occurrence_statuses: dict[str, str],
) -> bool:
    return (
        row.get('existence_state') == 'EXISTS'
        and row.get('operation') == 'MODIFY_EXISTING'
        and occurrence_statuses.get(row.get('occurrence_id', ''))
        in {'IMPLEMENTED_PENDING_CI', 'DONE'}
    )


def shared_planned_path_may_exist(
    planned_row: dict[str, str],
    path_rows: list[dict[str, str]],
    collision_row: dict[str, str] | None,
    occurrence_statuses: dict[str, str],
    occurrence_index: dict[str, tuple[str, str]],
    dependency_edges: DependencyIndex,
    sprint_dependencies: SprintDependencyGraph,
) -> bool:
    if (
        planned_row.get('existence_state') != 'PLANNED_NOT_CREATED'
        or planned_row.get('plan_category') != 'DELIVERY'
        or occurrence_statuses.get(planned_row.get('occurrence_id', ''))
        != 'NOT_STARTED'
        or not planned_row_is_exact_participant(
            planned_row,
            path_rows,
            collision_row,
            occurrence_index,
        )
        or not collision_row_is_valid(
            collision_row,
            path_rows,
            occurrence_index,
            dependency_edges,
            sprint_dependencies,
        )
    ):
        return False

    materializers = [
        row
        for row in path_rows
        if row is not planned_row and row.get('existence_state') == 'EXISTS'
        and not is_applied_shared_modifier(row, occurrence_statuses)
    ]
    if len(materializers) != 1:
        return False
    materializer = materializers[0]
    if materializer.get('sprint') == planned_row.get('sprint'):
        return (
            planned_row.get('issue_id'),
            materializer.get('issue_id'),
        ) in dependency_edges
    return sprint_precedes(
        materializer.get('sprint', ''),
        planned_row.get('sprint', ''),
        sprint_dependencies,
    )


def file_existence_is_valid(
    row: dict[str, object],
    target_exists: bool,
    path_rows: list[dict[str, str]],
    collision_row: dict[str, str] | None,
    occurrence_statuses: dict[str, str],
    occurrence_index: dict[str, tuple[str, str]],
    dependency_edges: DependencyIndex,
    sprint_dependencies: SprintDependencyGraph,
) -> bool:
    state = row.get('existence_state')
    if state == 'EXISTS':
        return target_exists
    if state == 'PLANNED_NOT_CREATED':
        if not target_exists:
            return True
        return shared_planned_path_may_exist(
            row,  # type: ignore[arg-type]
            path_rows,
            collision_row,
            occurrence_statuses,
            occurrence_index,
            dependency_edges,
            sprint_dependencies,
        )
    return False


def validate_repository(root: Path) -> dict[str, object]:
    errors: list[str] = []

    def fail(message: str) -> None:
        errors.append(message)

    audit = root / AUDIT_DIRECTORY
    issue_files = sorted((root / '08-delivery/issues').glob('*.md'))
    sprint_files = sorted((root / '08-delivery/sprints').glob('*.md'))
    file_plans = sorted((root / '08-delivery/file-plans').glob('*.md'))
    test_plans = sorted((root / '08-delivery/test-plans').glob('*.md'))
    review_files = sorted((audit / 'phase-f-reviews').glob('*.md'))
    issue_matrix = rows(audit / 'PHASE_F_ISSUE_REVIEW_MATRIX.csv', root, fail)
    sprint_matrix = rows(audit / 'PHASE_F_SPRINT_REVIEW_MATRIX.csv', root, fail)
    occurrence_matrix = rows(
        audit / 'PHASE_F_OCCURRENCE_REVIEW_MATRIX.csv',
        root,
        fail,
    )
    surface = rows(audit / 'PHASE_F_TECHNICAL_SURFACE_MATRIX.csv', root, fail)
    file_matrix = rows(audit / 'PHASE_F_FILE_PLAN_MATRIX.csv', root, fail)
    criteria = rows(audit / 'PHASE_F_CRITERIA_TEST_MATRIX.csv', root, fail)
    phase_b_dependency_rows = rows(
        audit / 'PHASE_B_ISSUE_DEPENDENCY_MATRIX.csv',
        root,
        fail,
        expected_fields=PHASE_B_DEPENDENCY_FIELDS,
    )
    dependency_rows = rows(
        audit / 'PHASE_F_DEPENDENCY_MATRIX.csv',
        root,
        fail,
        expected_fields=DEPENDENCY_FIELDS,
    )
    phase_b_criteria = rows(
        audit / 'PHASE_B_ACCEPTANCE_CRITERIA_MATRIX.csv',
        root,
        fail,
    )
    collision_path = audit / 'PHASE_F_FILE_COLLISION_REGISTER.csv'
    collision_register = (
        rows(collision_path, root, fail) if collision_path.exists() else []
    )

    if len(issue_files) != EXPECTED_COUNTS['issues']:
        fail(f'issue files={len(issue_files)}')
    identity = plan_identity(
        {path.name: path.read_text(encoding='utf-8') for path in file_plans},
        {path.stem for path in issue_files},
    )
    for message in identity['errors']:
        fail(message)
    dependency_model = repository_model(root)
    for message in dependency_model['errors']:
        fail(message)
    if len(test_plans) != EXPECTED_COUNTS['issues']:
        fail(f'test plans={len(test_plans)}')
    if len(issue_matrix) != EXPECTED_COUNTS['issues']:
        fail(f'issue matrix={len(issue_matrix)}')
    if len(surface) != EXPECTED_COUNTS['issues']:
        fail(f'surface rows={len(surface)}')
    if len(sprint_files) != EXPECTED_COUNTS['sprints']:
        fail(f'sprint files={len(sprint_files)}')
    if len(review_files) != EXPECTED_COUNTS['sprints']:
        fail(f'review files={len(review_files)}')
    if len(sprint_matrix) != EXPECTED_COUNTS['sprints']:
        fail(f'sprint matrix={len(sprint_matrix)}')
    if len(occurrence_matrix) != EXPECTED_COUNTS['occurrences']:
        fail(f'occurrences={len(occurrence_matrix)}')
    if len(criteria) != EXPECTED_COUNTS['criteria']:
        fail(f'criteria rows={len(criteria)}')

    issue_ids = {path.stem for path in issue_files}
    if {row['issue_id'] for row in issue_matrix} != issue_ids:
        fail('issue matrix set mismatch')
    if {row['issue_id'] for row in surface} != issue_ids:
        fail('surface set mismatch')
    if {row['issue_id'] for row in occurrence_matrix} != issue_ids:
        fail('occurrence issue set mismatch')
    if len({row['occurrence_id'] for row in occurrence_matrix}) != len(
        occurrence_matrix
    ):
        fail('duplicate occurrence_id')

    occurrence_index: dict[str, tuple[str, str]] = {}
    for row in occurrence_matrix:
        occurrence_id = row.get('occurrence_id', '')
        issue_id = row.get('issue_id', '')
        sprint_id = row.get('sprint', '')
        if not occurrence_id or not issue_id or not sprint_id:
            fail(f'malformed occurrence association {row}')
            continue
        if occurrence_id not in occurrence_index:
            occurrence_index[occurrence_id] = (issue_id, sprint_id)

    occurrences_by_issue: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in occurrence_matrix:
        occurrences_by_issue[row['issue_id']].append(row)
    for row in issue_matrix:
        issue_id = row['issue_id']
        expected_count = len([value for value in row['sprints'].split(';') if value])
        if len(occurrences_by_issue[issue_id]) != expected_count:
            fail(f'{issue_id} occurrence count mismatch')
        if (
            sum(
                item['closure_authority'] == 'YES'
                for item in occurrences_by_issue[issue_id]
            )
            != 1
        ):
            fail(f'{issue_id} must have exactly one closure authority')
        if int(row['occurrence_count']) != expected_count:
            fail(f'{issue_id} matrix occurrence_count mismatch')

    multi = {
        issue_id
        for issue_id, issue_occurrences in occurrences_by_issue.items()
        if len(issue_occurrences) > 1
    }
    if len(multi) != 13:
        fail(f'multi-sprint issues={len(multi)}')
    for issue_id in multi:
        closers = [
            item
            for item in occurrences_by_issue[issue_id]
            if item['closure_authority'] == 'YES'
        ]
        if len(closers) != 1:
            fail(f'{issue_id} closer invalid')

    allowed_modes = {'DIRECT', 'CONTRACT', 'TEST_ONLY', 'CONSUMER', 'N/A'}
    for row in surface:
        for surface_name in ('api', 'database', 'frontend', 'geo', 'ai'):
            if row[f'{surface_name}_mode'] not in allowed_modes:
                fail(f"{row['issue_id']} invalid {surface_name} mode")
            if not row[f'{surface_name}_rationale'].strip():
                fail(f"{row['issue_id']} empty {surface_name} rationale")
    for row in occurrence_matrix:
        for surface_name in ('api', 'database', 'frontend', 'geo', 'ai'):
            if row[f'{surface_name}_mode'] not in allowed_modes:
                fail(f"{row['occurrence_id']} invalid {surface_name} mode")
        if row['implementation_status'] not in {'NOT_STARTED', 'IMPLEMENTED_PENDING_CI', 'DONE'}:
            fail(f"{row['occurrence_id']} runtime status not preserved")

    if {
        (row['criterion_id'], row['criterion_text'], row['canonical_oracle'])
        for row in criteria
    } != {
        (row['criterion_id'], row['criterion_text'], row['oracle'])
        for row in phase_b_criteria
    }:
        fail('criteria/oracle set differs from Phase B canonical matrix')
    levels = Counter(row['level'] for row in criteria)
    kinds = Counter(row['kind'] for row in criteria)
    if levels != Counter({'ISSUE': 1432, 'SPRINT': 179}):
        fail(f'criterion levels={levels}')
    if kinds != Counter(
        {'ISSUE_GATE': 1206, 'FUNCTIONAL_REQUIREMENT': 222, 'NON_FUNCTIONAL_REQUIREMENT': 4, 'SPRINT_GATE': 179}
    ):
        fail(f'criterion kinds={kinds}')
    if any(row['execution_status'] != 'NOT_EXECUTED' for row in criteria):
        fail('criteria execution status incorrectly claims execution')
    if any(not row['planned_evidence'].strip() for row in criteria):
        fail('criterion without evidence path')

    delivery_paths: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in file_matrix:
        if row.get('plan_category') == 'DELIVERY':
            delivery_paths[row.get('path', '')].append(row)

    invalid_file_path_rows = validate_paths(file_matrix, collision_register, fail)
    sprint_dependencies = validate_sprint_dag(sprint_matrix, fail)
    dependency_edges = validate_dependencies(
        phase_b_dependency_rows,
        dependency_rows,
        issue_ids,
        issue_matrix,
        occurrence_matrix,
        fail,
    )

    collision_ids = [row.get('collision_id', '') for row in collision_register]
    for collision_id, count in Counter(collision_ids).items():
        if not collision_id:
            fail('collision row with empty collision_id')
        elif count > 1:
            fail(f'duplicate collision_id {collision_id}')
    collision_rows_by_path: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in collision_register:
        collision_rows_by_path[row.get('path', '')].append(row)
    for path, path_collision_rows in collision_rows_by_path.items():
        if len(path_collision_rows) <= 1:
            continue
        row_signatures = {
            tuple(sorted(row.items())) for row in path_collision_rows
        }
        duplicate_kind = 'identical' if len(row_signatures) == 1 else 'conflicting'
        fail(f'duplicate collision path {path!r}: {duplicate_kind} rows')
    collision_by_path = {
        path: path_collision_rows[0]
        for path, path_collision_rows in collision_rows_by_path.items()
    }

    occurrence_statuses = {
        row['occurrence_id']: row['implementation_status']
        for row in occurrence_matrix
    }
    for path, path_rows in delivery_paths.items():
        if len(path_rows) < 2:
            continue
        modifiers = [row for row in path_rows if is_applied_shared_modifier(row, occurrence_statuses)]
        materializers = [row for row in path_rows if row.get('existence_state') == 'EXISTS'
                         and row not in modifiers]
        if len(materializers) > 1:
            fail(
                f'shared path has multiple materializers: '
                f'{path} count={len(materializers)}'
            )
        for modifier in modifiers:
            if not any(
                (modifier['issue_id'], materializer['issue_id']) in dependency_edges
                if modifier['sprint'] == materializer['sprint']
                else sprint_precedes(materializer['sprint'], modifier['sprint'], sprint_dependencies)
                for materializer in materializers
            ):
                fail(f'shared path modifier lacks an ordered materializer: {path}')
    for collision_row in collision_register:
        collision_row_is_valid(
            collision_row,
            delivery_paths.get(collision_row.get('path', ''), []),
            occurrence_index,
            dependency_edges,
            sprint_dependencies,
            report_errors=True,
            report_error=fail,
        )

    file_by_occurrence: dict[str, list[dict[str, str]]] = defaultdict(list)
    delivery_by_occurrence: Counter[str] = Counter()
    allowed_categories = {'PHASE_F_ADMIN', 'EVIDENCE', 'DELIVERY'}
    allowed_existence = {'EXISTS', 'PLANNED_NOT_CREATED'}
    for row_index, row in enumerate(file_matrix):
        occurrence_id = row.get('occurrence_id', '')
        file_by_occurrence[occurrence_id].append(row)
        path = row.get('path', '')
        association = occurrence_index.get(occurrence_id)
        if association is None:
            fail(f'file plan references unknown occurrence {occurrence_id!r}')
        else:
            expected_issue, expected_sprint = association
            if row.get('issue_id') != expected_issue:
                fail(
                    f'file plan occurrence {occurrence_id} issue mismatch '
                    f"{row.get('issue_id')!r} != {expected_issue!r}"
                )
            if row.get('sprint') != expected_sprint:
                fail(
                    f'file plan occurrence {occurrence_id} sprint mismatch '
                    f"{row.get('sprint')!r} != {expected_sprint!r}"
                )
        try:
            validate_owner(row.get('owner'), f'file plan {occurrence_id} owner')
        except ValidationError as exc:
            fail(str(exc))
        if row.get('plan_category') not in allowed_categories:
            fail(
                f"invalid plan_category {occurrence_id} "
                f"{row.get('plan_category', '')}"
            )
        if row.get('existence_state') not in allowed_existence:
            fail(
                f"invalid existence_state {occurrence_id} "
                f"{row.get('existence_state', '')}"
            )
        if row_index not in invalid_file_path_rows:
            target = root / path[1:]
            if not file_existence_is_valid(
                row,
                target.exists(),
                delivery_paths.get(path, []),
                collision_by_path.get(path),
                occurrence_statuses,
                occurrence_index,
                dependency_edges,
                sprint_dependencies,
            ):
                if row.get('existence_state') == 'EXISTS':
                    fail(f'file marked EXISTS is absent: {path}')
                elif row.get('existence_state') == 'PLANNED_NOT_CREATED':
                    fail(f'file marked PLANNED_NOT_CREATED already exists: {path}')
        if row.get('existence_state') != 'EXISTS' and row.get('runtime_claim') != 'NO':
            fail(f'future/predecessor file claims runtime {path}')
        if row.get('plan_category') == 'DELIVERY':
            delivery_by_occurrence[occurrence_id] += 1

    for row in occurrence_matrix:
        occurrence_id = row['occurrence_id']
        if len(file_by_occurrence[occurrence_id]) < 5:
            fail(f'{occurrence_id} insufficient file plan')
        if delivery_by_occurrence[occurrence_id] < 1:
            fail(f'{occurrence_id} has no issue-specific delivery artifact')

    graph: dict[str, set[str]] = defaultdict(set)
    for (origin, destination), _dependency_type in dependency_edges.items():
        graph[origin].add(destination)
    state: dict[str, int] = {}

    def visit(issue_id: str) -> None:
        if state.get(issue_id) == 1:
            fail(f'dependency cycle at {issue_id}')
            return
        if state.get(issue_id) == 2:
            return
        state[issue_id] = 1
        for dependency in graph[issue_id]:
            visit(dependency)
        state[issue_id] = 2

    for issue_id in issue_ids:
        visit(issue_id)

    actual_collision_paths = {
        path for path, path_rows in delivery_paths.items() if len(path_rows) > 1
    }
    registered_collision_paths = {
        row.get('path', '') for row in collision_register
    }
    if actual_collision_paths != registered_collision_paths:
        missing = sorted(actual_collision_paths - registered_collision_paths)
        extra = sorted(registered_collision_paths - actual_collision_paths)
        fail(f'collision register mismatch missing={missing[:5]} extra={extra[:5]}')
    if any(
        row.get('status') not in CANONICAL_COLLISION_STATUSES
        for row in collision_register
    ):
        fail('collision register contains non-canonical status')

    for path, path_rows in delivery_paths.items():
        if len(path_rows) < 2:
            continue
        by_sprint: dict[str, set[str]] = defaultdict(set)
        for row in path_rows:
            by_sprint[row['sprint']].add(row['issue_id'])
        for sprint, colliding_issues in by_sprint.items():
            for issue_a, issue_b in combinations(sorted(colliding_issues), 2):
                if (
                    (issue_a, issue_b) not in dependency_edges
                    and (issue_b, issue_a) not in dependency_edges
                ):
                    fail(
                        f'unserialized same-sprint file collision '
                        f'{path} {sprint} {issue_a}<->{issue_b}'
                    )

    surface_by_issue = {row['issue_id']: row for row in surface}

    def assert_mode(issue_id: str, **expected_modes: str) -> None:
        for surface_name, value in expected_modes.items():
            if surface_by_issue[issue_id][f'{surface_name}_mode'] != value:
                fail(f'{issue_id} expected {surface_name}={value}')

    assert_mode('GEO-0201', api='DIRECT', database='N/A')
    assert_mode('GEO-0203', database='DIRECT', frontend='N/A')
    assert_mode(
        'GEO-0304',
        api='DIRECT',
        database='CONSUMER',
        frontend='DIRECT',
        geo='DIRECT',
    )
    assert_mode('GEO-0901', api='DIRECT', database='N/A')
    assert_mode('GEO-0904', api='DIRECT', frontend='DIRECT')
    assert_mode('GEO-1801', geo='DIRECT', ai='DIRECT')
    assert_mode(
        'FOUND-0047',
        api='CONSUMER',
        database='CONSUMER',
        frontend='CONSUMER',
        geo='CONSUMER',
        ai='CONSUMER',
    )
    assert_mode('GEO-2502', api='DIRECT', database='DIRECT', frontend='DIRECT')
    assert_mode('GEO-2503', api='DIRECT', database='DIRECT', frontend='DIRECT')
    assert_mode('GEO-2602', ai='CONSUMER')
    assert_mode('GEO-2603', database='N/A')
    assert_mode('GEO-3304', database='CONSUMER', frontend='N/A', ai='N/A')
    assert_mode(
        'GEO-3305',
        api='CONTRACT',
        database='N/A',
        frontend='N/A',
        geo='TEST_ONLY',
        ai='N/A',
    )

    for path in issue_files:
        text = path.read_text(encoding='utf-8')
        for token in (
            '<!-- PHASE_F_REVIEW_START -->',
            'Fase F revalidada',
            '### Sprint e ocorrências',
            '### Dependências',
            '### Arquivos',
            '### API, Banco, Frontend, Geo e IA',
            '### Testes',
            '### Artefatos',
            '### Critérios',
            '### Review',
            '<!-- PHASE_F_REVIEW_END -->',
        ):
            if token not in text:
                fail(f'{path.name} missing {token}')
        if text.count('<!-- PHASE_F_REVIEW_START -->') != 1:
            fail(f'{path.name} duplicate phase F block')
    for path in sprint_files:
        text = path.read_text(encoding='utf-8')
        if 'Fase F revalidada' not in text or 'closure_authority' not in text:
            fail(f'{path.name} old sprint block')
    for path in review_files:
        text = path.read_text(encoding='utf-8')
        for token in (
            '## Gate de entrada',
            '## Cobertura técnica do sprint',
            '## Issues revisadas por ocorrência',
            '## Critérios canônicos do sprint',
            '## Review de encerramento',
            '## Parecer da Fase F',
        ):
            if token not in text:
                fail(f'{path.name} missing {token}')

    for required in (
        root / '06-quality/SPRINT_REVIEW_STANDARD.md',
        root / '07-templates/SPRINT_REVIEW.md',
        root / '07-templates/ISSUE_REVIEW.md',
        audit / 'PHASE_F_REVALIDATION_REPORT_V2.md',
        audit / 'PHASE_F_REVALIDATION_FINDINGS.csv',
        audit / 'PHASE_F_LEGACY_VALIDATION_ATTESTATION.json',
        audit / 'PHASE_F_FILE_COLLISION_REGISTER.csv',
    ):
        if not required.exists():
            fail(f'missing {required.relative_to(root)}')

    attestation_path = audit / 'PHASE_F_LEGACY_VALIDATION_ATTESTATION.json'
    legacy: dict[str, str] = {}
    if not attestation_path.exists():
        fail('missing legacy validation attestation')
    else:
        attestation = json.loads(attestation_path.read_text(encoding='utf-8'))
        validators = attestation.get('validators', {})
        expected_legacy = {f'validate_phase_{letter}.py' for letter in 'abcde'}
        if set(validators) != expected_legacy:
            fail(
                f'legacy attestation validators={sorted(validators)}, '
                f'expected={sorted(expected_legacy)}'
            )
        for script_name in sorted(expected_legacy):
            item = validators.get(script_name, {})
            script_path = root / item.get('script', '')
            result_path = root / item.get('result', '')
            status = item.get('status', 'FAIL')
            legacy[script_name] = status
            if status != 'PASS':
                fail(f'{script_name} attested status={status}')
            if not script_path.exists() or not result_path.exists():
                fail(f'{script_name} attestation target missing')
                continue
            if sha256_portable_text(script_path) != item.get('script_sha256'):
                fail(f'{script_name} changed after legacy validation')
            if sha256_portable_text(result_path) != item.get('result_sha256'):
                fail(f'{script_name} result changed after legacy validation')
            if script_name == 'validate_phase_b.py':
                dependencies = item.get('dependency_scripts', {})
                if set(dependencies) != {'10-audit/occurrence_dependencies.py'}:
                    fail('Phase B occurrence checker attestation is missing')
                for dependency, expected_hash in dependencies.items():
                    if dependency != '10-audit/occurrence_dependencies.py':
                        continue
                    if sha256_portable_text(root / dependency) != expected_hash:
                        fail('Phase B occurrence checker changed after validation')
            result_payload = json.loads(result_path.read_text(encoding='utf-8'))
            if result_payload.get('status') != 'PASS' or result_payload.get('errors'):
                fail(f'{script_name} result payload is not PASS')

    return {
        'phase': 'F',
        'review': 'SPRINT_BY_SPRINT_REVALIDATION_V2',
        'status': 'PASS' if not errors else 'FAIL',
        'sprints': len(sprint_files),
        'unique_issues': len(issue_files),
        'issue_occurrences': len(occurrence_matrix),
        'multi_sprint_issues': len(multi),
        'file_plans': identity['canonical_file_plans'],
        **{key: value for key, value in identity.items() if key != 'errors'},
        'dependency_model': {key: value for key, value in dependency_model.items() if key != 'errors'},
        'test_plans': len(test_plans),
        'file_plan_rows': len(file_matrix),
        'delivery_items': sum(
            row['plan_category'] == 'DELIVERY' for row in file_matrix
        ),
        'empty_delivery_occurrences': sum(
            delivery_by_occurrence[row['occurrence_id']] == 0
            for row in occurrence_matrix
        ),
        'criteria_total': len(criteria),
        'issue_criteria': levels['ISSUE'],
        'sprint_criteria': levels['SPRINT'],
        'functional_requirements': kinds['FUNCTIONAL_REQUIREMENT'],
        'nonfunctional_requirements': kinds['NON_FUNCTIONAL_REQUIREMENT'],
        'issue_gates': kinds['ISSUE_GATE'],
        'dependency_edges': len(dependency_rows),
        'derived_dependency_edges': sum(
            row['dependency_type'] == 'PHASE_F_DERIVED_EXECUTION'
            for row in dependency_rows
        ),
        'surface_rows': len(surface),
        'file_collision_paths': len(actual_collision_paths),
        'resolved_file_collisions': sum(
            row.get('status') == 'RESOLVED' for row in collision_register
        ),
        'legacy_validators': legacy,
        'errors': errors,
    }


def main() -> int:
    result = validate_repository(ROOT)
    projection = ROOT / AUDIT_DIRECTORY / 'phase-f-validation.json'
    with projection.open('w', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if not result['errors'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
