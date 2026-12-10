import sys
from pathlib import Path

import pytest

# Locate the checker folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "checker"))

from checker import normalize_text
from checker import check_constitution
from checker import load_requirements
from document_reader import extract_text


def get_status(report, requirement_id):
    for result in report["results"]:
        if result["id"] == requirement_id:
            return result["status"]

    raise ValueError("Requirement not found.")


def test_whitespace_normalization():
    text = "Hello   world.\n\nNew line."

    assert normalize_text(text) == "Hello world. New line."


def test_unicode_normalization():
    text = "Berkeley\u2019s rules\u037e"

    assert normalize_text(text) == "Berkeley's rules;"


def test_membership_pass():
    requirements = load_requirements()

    membership = next(
        r for r in requirements["requirements"]
        if r["id"] == "membership"
    )

    report = check_constitution(
        membership["exact_text"], False
    )

    assert get_status(report, "membership") == "PASS"


def test_membership_fail():
    report = check_constitution(
        "Our organization meets every Thursday.", False
    )

    assert get_status(report, "membership") == "FAIL"


def test_incomplete_anti_hazing():
    constitution = (
        "We will not haze according to California State Law."
    )

    report = check_constitution(constitution, False)

    assert get_status(report, "anti_hazing") == "REVIEW"


def test_asuc_not_applicable():
    report = check_constitution(
        "Sample constitution.", False
    )

    assert get_status(report, "asuc_sponsorship") == "N/A"


def test_asuc_required():
    report = check_constitution(
        "Sample constitution.", True
    )

    assert get_status(report, "asuc_sponsorship") == "FAIL"


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        extract_text(PROJECT_ROOT / "nonexistent.pdf")


def test_sample_constitution():
    path = (
        PROJECT_ROOT / "samples"
        / "sample_rso_constitution.pdf"
    )

    constitution = extract_text(path)
    report = check_constitution(constitution, False)

    assert report["summary"]["passed"] == 2
    assert report["summary"]["failed"] == 3
    assert report["summary"]["needs_review"] == 0
    assert report["summary"]["not_applicable"] == 1


def test_codebase_constitution():
    path = PROJECT_ROOT / "samples" / "Constitution.pdf"

    if not path.is_file():
        pytest.skip(
            "Private CodeBase constitution is not available."
        )

    constitution = extract_text(path)
    report = check_constitution(constitution, False)

    assert report["summary"]["passed"] == 2
    assert report["summary"]["failed"] == 0
    assert report["summary"]["needs_review"] == 3
    assert report["summary"]["not_applicable"] == 1