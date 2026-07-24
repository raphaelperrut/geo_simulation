"""Valid Python target used to prove toolchain execution is non-empty."""


def format_coordinate(value: float) -> str:
    """Render a coordinate with deterministic precision."""
    return f"{value:.2f}"
