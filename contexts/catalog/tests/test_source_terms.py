"""GEO-2804: versioned internal source terms with fail-closed license_text_hash."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from contexts.catalog.domain.source_terms import SourceTerms, compute_license_text_hash

KEY = b"k" * 32
T0 = datetime(2026, 11, 30, tzinfo=UTC)


def test_correct_hash_is_valid() -> None:
    terms = SourceTerms.create("t1", 1, "texto", T0, KEY)
    assert terms.license_text_hash == compute_license_text_hash("texto", KEY)
    assert len(terms.license_text_hash or "") == 64
    assert terms.is_valid(KEY)
    terms.require_valid(KEY)


def test_divergent_hash_fails() -> None:
    terms = replace(SourceTerms.create("t1", 1, "texto", T0, KEY), text="outro")
    assert not terms.is_valid(KEY)
    with pytest.raises(ValueError):
        terms.require_valid(KEY)


def test_wrong_key_fails() -> None:
    assert not SourceTerms.create("t1", 1, "texto", T0, KEY).is_valid(b"z" * 32)


@pytest.mark.parametrize("bad", [None, "", "A" * 64, "a" * 63])
def test_null_or_malformed_hash_fail_closed(bad: str | None) -> None:
    assert not SourceTerms("t1", 1, "texto", bad, T0).is_valid(KEY)


def test_new_version_new_hash() -> None:
    v1 = SourceTerms.create("t1", 1, "texto", T0, KEY)
    v2 = v1.new_version("texto novo", T0, KEY)
    assert v2.version == 2 and v2.terms_id == "t1"
    assert v2.license_text_hash != v1.license_text_hash and v2.is_valid(KEY)
    with pytest.raises(ValueError):
        v1.new_version("texto", T0, KEY)


def test_immutable_and_validated() -> None:
    terms = SourceTerms.create("t1", 1, "texto", T0, KEY)
    with pytest.raises(AttributeError):
        terms.text = "x"  # type: ignore[misc]
    with pytest.raises(ValueError):
        SourceTerms("t1", 0, "texto", None, T0)
    with pytest.raises(ValueError):
        SourceTerms("t1", 1, "texto", None, datetime(2026, 1, 1))
