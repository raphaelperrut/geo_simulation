"""Outbound Editing command contracts for Analysis and Segmentation."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True, slots=True)
class EditJobCommand:
    edit_job_id: UUID
    tenant_id: UUID
    organization_id: UUID
    project_id: UUID


class AnalysisCommands(Protocol):
    def analyze(self, command: EditJobCommand) -> None: ...


class SegmentationCommands(Protocol):
    def segment(self, command: EditJobCommand) -> None: ...

    def vectorize(self, command: EditJobCommand) -> None: ...
