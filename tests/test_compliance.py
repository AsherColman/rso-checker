
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "checker"))

from checker import (
    check_constitution,
    load_requirements,
    normalize_text
)


def get_requirement(requirement_id):
    requirements = load_requirements()

    return next(
        requirement
        for requirement in requirements["requirements"]
        if requirement["id"] == requirement_id
    )


def get_status(report, requirement_id):
    return next(
        result["status"]
        for result in report["results"]
        if result["id"] == requirement_id
    )


def get_asuc_clause(document_type):
    requirement = get_requirement("asuc_sponsorship")

    return requirement["exact_text"].replace(
        "[constitution, charter, articles, etc]",
        document_type
    )


def get_dissolution_clause(version, nonprofit=None):
    requirement = get_requirement("dissolution")

    option = next(
        option
        for option in requirement["options"]
        if option["id"] == version
    )

    ending = option["exact_text"]

    if nonprofit is not None:
        ending = ending.replace(
            "[Insert your group’s designated non-profit here]",
            nonprofit
        )

    return requirement["exact_text"] + " " + ending


# ASUC sponsorship tests

def test_asuc_completed_constitution():
    text = get_asuc_clause("constitution")
    report = check_constitution(text, True)

    assert get_status(report, "asuc_sponsorship") == "PASS"


def test_asuc_completed_charter():
    text = get_asuc_clause("charter")
    report = check_constitution(text, True)

    assert get_status(report, "asuc_sponsorship") == "PASS"


def test_asuc_completed_bylaws():
    text = get_asuc_clause("bylaws")
    report = check_constitution(text, True)

    assert get_status(report, "asuc_sponsorship") == "PASS"


def test_asuc_unfilled_placeholder():
    requirement = get_requirement("asuc_sponsorship")

    report = check_constitution(
        requirement["exact_text"],
        True
    )

    assert get_status(report, "asuc_sponsorship") == "REVIEW"


def test_asuc_invalid_document_type():
    text = get_asuc_clause("random document")
    report = check_constitution(text, True)

    assert get_status(report, "asuc_sponsorship") == "REVIEW"


def test_asuc_not_required():
    text = get_asuc_clause("constitution")
    report = check_constitution(text, False)

    assert get_status(report, "asuc_sponsorship") == "N/A"


# Dissolution tests

def test_dissolution_version_a():
    text = get_dissolution_clause("version_a")
    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "PASS"


def test_dissolution_version_b():
    text = get_dissolution_clause(
        "version_b",
        "American Red Cross"
    )

    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "REVIEW"


def test_dissolution_unfilled_placeholder():
    text = get_dissolution_clause("version_b")
    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "FAIL"


def test_dissolution_empty_nonprofit():
    text = get_dissolution_clause("version_b", "")
    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "FAIL"


def test_dissolution_tbd_nonprofit():
    text = get_dissolution_clause("version_b", "TBD")
    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "FAIL"


def test_dissolution_numeric_nonprofit():
    text = get_dissolution_clause("version_b", "12345")
    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "FAIL"


def test_dissolution_duplicate_clauses():
    text = (
        get_dissolution_clause("version_a")
        + "\n"
        + get_dissolution_clause(
            "version_b",
            "American Red Cross"
        )
    )

    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "REVIEW"


def test_dissolution_conflicting_fallback():
    text = get_dissolution_clause("version_a")

    text += (
        " In the event that the designated nonprofit "
        "organization no longer exists or has ceased "
        "to be a nonprofit, then the unspent funds "
        "shall be donated to the ASUC."
    )

    report = check_constitution(text, False)

    assert get_status(report, "dissolution") == "REVIEW"


def test_dissolution_missing_ending():
    requirement = get_requirement("dissolution")

    report = check_constitution(
        requirement["exact_text"],
        False
    )

    assert get_status(report, "dissolution") == "REVIEW"


# Text validation tests

def test_invisible_characters():
    assert normalize_text(
        "\u200b\ufeff\u00ad\u200e"
    ) == ""


def test_invisible_document():
    with pytest.raises(ValueError, match="No usable text"):
        check_constitution(
            "\u200b\ufeff\u00ad",
            False
        )


def test_punctuation_only_document():
    with pytest.raises(ValueError, match="No usable text"):
        check_constitution("...!!!", False)


# Complete constitution tests

def build_complete_constitution(asuc_sponsored):
    requirements = load_requirements()
    clauses = []

    for requirement in requirements["requirements"]:

        if requirement["id"] == "dissolution":
            clauses.append(
                get_dissolution_clause("version_a")
            )

        elif requirement["id"] == "asuc_sponsorship":
            if asuc_sponsored:
                clauses.append(
                    get_asuc_clause("constitution")
                )

        else:
            clauses.append(requirement["exact_text"])

    return "\n\n".join(clauses)


def test_fully_compliant_non_asuc_constitution():
    text = build_complete_constitution(False)
    report = check_constitution(text, False)

    summary = report["summary"]

    assert summary["passed"] == 5
    assert summary["failed"] == 0
    assert summary["needs_review"] == 0
    assert summary["not_applicable"] == 1
    assert summary["all_requirements_satisfied"] is True


def test_fully_compliant_asuc_constitution():
    text = build_complete_constitution(True)
    report = check_constitution(text, True)

    summary = report["summary"]

    assert summary["passed"] == 6
    assert summary["failed"] == 0
    assert summary["needs_review"] == 0
    assert summary["not_applicable"] == 0
    assert summary["all_requirements_satisfied"] is True