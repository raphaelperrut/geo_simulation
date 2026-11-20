"""COG creation/validation/publication pipeline: frozen stage values (FOUND-0031, ADR-022).

Stages: STAGING -> STRUCTURAL_VALIDATION -> WINDOW_READ -> INDEPENDENT_CHECK ->
COMPARE_AND_SET_PUBLISH. A COG is a derived Artifact (DERIVED_FROM) and never
overwrites its source raster. A missing rule is a blocker. No runtime I/O.
"""

from dataclasses import dataclass

COG_MEDIA_TYPE = "image/tiff; application=geotiff; profile=cloud-optimized"
STAGES = (
    "STAGING",
    "STRUCTURAL_VALIDATION",
    "WINDOW_READ",
    "INDEPENDENT_CHECK",
    "COMPARE_AND_SET_PUBLISH",
)
STRUCTURAL_CHECKS = (
    "VALID_GEOTIFF",
    "TILED",
    "INTERNAL_OVERVIEWS",
    "BYTE_RANGE_LAYOUT",
    "GEOREFERENCE_MATCHES_ENVELOPE",
)
APPROVED_COMPRESSION = ("DEFLATE", "ZSTD", "LZW")
STAGED_VALIDATED = "STAGED_VALIDATED"
AVAILABLE = "AVAILABLE"
PASSED = "PASSED"


@dataclass(frozen=True)
class CogProfile:
    """Approved COG layout: tiled, internal overviews, approved compression."""

    block_size: tuple[int, int]
    compression: str
    overview_levels: tuple[int, ...]

    def __post_init__(self) -> None:
        if any(b < 16 or b % 16 for b in self.block_size):
            raise ValueError("tile block size must be a positive multiple of 16")
        if self.compression not in APPROVED_COMPRESSION:
            raise ValueError("compression profile not approved")
        if not self.overview_levels or any(v < 2 for v in self.overview_levels):
            raise ValueError("COG requires internal overviews with factor >= 2")


@dataclass(frozen=True)
class StagingStage:
    """Object written outside the published location; invisible to consumers."""

    staging_key: str
    content_sha256: str
    visible_to_consumers: bool

    def __post_init__(self) -> None:
        if not self.staging_key or len(self.content_sha256) != 64:
            raise ValueError("staging requires a key and a sha256 content hash")
        if self.visible_to_consumers:
            raise ValueError("staged object must not be visible to consumers")


@dataclass(frozen=True)
class StructuralValidation:
    """Structural COG validation result; every mandatory check must pass."""

    status: str
    checks: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.status != PASSED or set(self.checks) != set(STRUCTURAL_CHECKS):
            raise ValueError("structural validation must pass every mandatory check")


@dataclass(frozen=True)
class WindowRead:
    """Windowed read through an overview level, inside the grid."""

    col_off: int
    row_off: int
    width: int
    height: int
    overview_level: int
    status: str

    def __post_init__(self) -> None:
        if self.col_off < 0 or self.row_off < 0 or self.width < 1 or self.height < 1:
            raise ValueError("window must be a positive in-grid window")
        if self.status != PASSED:
            raise ValueError("window read must pass")

    def within(self, width: int, height: int) -> bool:
        return self.col_off + self.width <= width and self.row_off + self.height <= height


@dataclass(frozen=True)
class CompareAndSetPublication:
    """Publication is a compare-and-set from STAGED_VALIDATED to AVAILABLE."""

    expected_state: str
    new_state: str
    expected_version: int
    overwrites_source: bool

    def __post_init__(self) -> None:
        if (self.expected_state, self.new_state) != (STAGED_VALIDATED, AVAILABLE):
            raise ValueError("publication is compare-and-set STAGED_VALIDATED -> AVAILABLE")
        if self.expected_version < 1:
            raise ValueError("compare-and-set requires an expected version")
        if self.overwrites_source:
            raise ValueError("COG conversion never overwrites the source raster")


@dataclass(frozen=True)
class CogPipeline:
    """Whole pipeline for one derived COG artifact."""

    profile: CogProfile
    staging: StagingStage
    structural: StructuralValidation
    window: WindowRead
    independent_status: str
    publication: CompareAndSetPublication
    source_artifact_id: str
    source_content_sha256: str

    def __post_init__(self) -> None:
        if self.independent_status != PASSED:
            raise ValueError("independent reader / COG check must pass before publication")
        if not self.source_artifact_id or self.source_content_sha256 == self.staging.content_sha256:
            raise ValueError("derived COG needs a distinct source (DERIVED_FROM lineage)")
        if self.window.overview_level not in (1, *self.profile.overview_levels):
            raise ValueError("window overview level must exist in the COG profile")
