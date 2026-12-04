"""Errors raised by the temporary mask export."""

from contexts.editing.domain.errors import EditingError


class MaskExportError(EditingError):
    """Base error for mask exports."""


class InvalidExportRequestError(MaskExportError):
    """The requested mask, grid or export port is invalid."""


class ExportTooLargeError(MaskExportError):
    """The mask exceeds the inherited patch dimensions."""


class ExportWriteError(MaskExportError):
    """Temporary output could not be created, verified or removed."""
