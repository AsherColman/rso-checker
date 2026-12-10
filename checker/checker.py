
from pathlib import Path
import json
import re
import unicodedata
from document_reader import extract_text
from difflib import SequenceMatcher


SIMILARITY_THRESHOLD = 0.60


def normalize_text(text):
    text = unicodedata.normalize("NFKC", text)

    # Remove invisible formatting characters
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Cf"
        and char != "\u00ad"
    )

    # Standardize quotation marks
    text = text.replace("\u2018", "'")
    text = text.replace("\u2019", "'")
    text = text.replace("\u201c", '"')
    text = text.replace("\u201d", '"')

    # Standardize semicolons
    text = text.replace("\u037e", ";")

    # Standardize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def find_best_match(required_text, constitution):
    required_words = normalize_text(required_text).split()
    constitution_words = normalize_text(constitution).split()

    if not required_words or not constitution_words:
        return 0.0, ""

    required_lower = [
        word.lower() for word in required_words
    ]

    constitution_lower = [
        word.lower() for word in constitution_words
    ]

    window_size = len(required_words)
    best_score = 0.0
    best_match = ""

    matcher = SequenceMatcher(
        None,
        [],
        required_lower
    )

    for i in range(len(constitution_words)):
        window = constitution_lower[i:i + window_size]

        matcher.set_seq1(window)

        # Skip windows that cannot improve the best score
        if matcher.quick_ratio() <= best_score:
            continue

        score = matcher.ratio()

        if score > best_score:
            best_score = score

            best_match = " ".join(
                constitution_words[i:i + window_size]
            )

        if best_score == 1.0:
            break

    return best_score, best_match


def find_similarity(required_text, constitution):
    score, _ = find_best_match(
        required_text, constitution
    )

    return score


def find_partial_clause(required_text, constitution):
    required_text = normalize_text(required_text)

    opening_words = required_text.split()[:6]
    opening = " ".join(opening_words)

    if not opening:
        return None

    if opening.lower() in constitution.lower():
        start = constitution.lower().index(
            opening.lower()
        )

        remaining_text = constitution[start:]
        end = remaining_text.find(".")

        if end != -1:
            return remaining_text[:end + 1]

        return remaining_text[:200]

    return None


def check_standard_clause(required_text, constitution):
    required_text = normalize_text(required_text)

    if required_text in constitution:
        return (
            "PASS",
            "Exact required wording found.",
            required_text,
            None
        )

    similarity, matched_text = find_best_match(
        required_text, constitution
    )

    partial_clause = find_partial_clause(
        required_text, constitution
    )

    if similarity >= SIMILARITY_THRESHOLD:
        return (
            "REVIEW",
            "Similar wording found, but it is not exact.",
            matched_text,
            similarity
        )

    if partial_clause:
        return (
            "REVIEW",
            "Incomplete or outdated clause detected.",
            partial_clause,
            None
        )

    return (
        "FAIL",
        "Required wording not found.",
        "",
        None
    )


def check_asuc_sponsorship(requirement, constitution):
    required_text = normalize_text(
        requirement["exact_text"]
    )

    placeholder = "[constitution, charter, articles, etc]"

    # A template placeholder should receive manual review
    if required_text in constitution:
        return (
            "REVIEW",
            "ASUC sponsorship wording found, but the "
            "document-type placeholder remains unfilled.",
            required_text,
            None
        )

    prefix, suffix = required_text.split(
        placeholder, 1
    )

    # Recognize completed document-type alternatives
    allowed_types = [
        "constitution",
        "charter",
        "articles",
        "articles of association",
        "articles of incorporation",
        "bylaws"
    ]

    alternatives = "|".join(
        re.escape(value) for value in allowed_types
    )

    pattern = (
        re.escape(prefix)
        + r"(?:" + alternatives + r")"
        + re.escape(suffix)
    )

    match = re.search(pattern, constitution)

    if match:
        return (
            "PASS",
            "ASUC sponsorship wording found with "
            "a completed document type.",
            match.group(),
            None
        )

    return check_standard_clause(
        required_text, constitution
    )


def check_dissolution(requirement, constitution):
    common_text = normalize_text(
        requirement["exact_text"]
    )

    version_a = normalize_text(
        requirement["options"][0]["exact_text"]
    )

    version_b = normalize_text(
        requirement["options"][1]["exact_text"]
    )

    # Check shared required wording
    if common_text not in constitution:
        if find_similarity(
            common_text, constitution
        ) >= SIMILARITY_THRESHOLD:
            return (
                "REVIEW",
                "Common dissolution wording is incorrect."
            )

        return (
            "FAIL",
            "Required dissolution wording is missing."
        )

    # Multiple copies require manual review
    if constitution.count(common_text) > 1:
        return (
            "REVIEW",
            "Multiple dissolution clauses were found. "
            "Verify that only one approved version is used."
        )

    start = (
        constitution.index(common_text)
        + len(common_text)
    )

    remaining_text = constitution[start:].strip()

    placeholder = normalize_text(
        "[Insert your group’s designated non-profit here]"
    )

    prefix, suffix = version_b.split(placeholder, 1)

    # Check Version A
    if remaining_text.startswith(version_a):
        extra_text = remaining_text[
            len(version_a):
        ].strip()

        fallback_text = suffix.lstrip(". ")

        if (
            fallback_text.lower() in extra_text.lower()
            or prefix.strip().lower() in extra_text.lower()
        ):
            return (
                "REVIEW",
                "Version A includes additional "
                "Version B language."
            )

        return (
            "PASS",
            "Valid Version A wording found."
        )

    # Check Version B, allowing detection of empty names
    pattern = (
        "^"
        + re.escape(prefix.rstrip())
        + r"\s*(.*?)"
        + re.escape(suffix)
    )

    match = re.search(pattern, remaining_text)

    if match:
        nonprofit = match.group(1).strip()

        invalid_names = {
            "",
            "none",
            "n/a",
            "tbd",
            "to be determined",
            "nonprofit",
            "nonprofit organization",
            "insert name here",
            "insert nonprofit here"
        }

        if (
            nonprofit.lower() in invalid_names
            or "[" in nonprofit
            or "]" in nonprofit
            or not any(
                char.isalpha() for char in nonprofit
            )
        ):
            return (
                "FAIL",
                "Nonprofit name has not been filled in."
            )

        return (
            "REVIEW",
            "Version B wording found. "
            "Verify designated nonprofit: " + nonprofit
        )

    return (
        "REVIEW",
        "Dissolution ending does not match "
        "Version A or B."
    )


def load_requirements():
    project_root = Path(__file__).resolve().parent.parent

    requirements_path = (
        project_root
        / "requirements"
        / "2026-27.json"
    )

    with open(
        requirements_path,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def check_constitution(constitution, asuc_sponsored):
    requirements = load_requirements()
    constitution = normalize_text(constitution)

    if not constitution or not any(
        char.isalnum() for char in constitution
    ):
        raise ValueError(
            "No usable text was found in the document."
        )

    results = []

    for requirement in requirements["requirements"]:
        result = {
            "id": requirement["id"],
            "name": requirement["name"],
            "status": None,
            "message": "",
            "required_text": requirement.get(
                "exact_text", ""
            ),
            "matched_text": "",
            "similarity": None
        }

        # Check conditional ASUC requirements
        if requirement.get("required_if") == (
            "asuc_sponsored_or_seeking_sponsorship"
        ):
            if not asuc_sponsored:
                result["status"] = "N/A"
                result["message"] = "Not required."

                results.append(result)
                continue

        # Handle dissolution separately
        if requirement["id"] == "dissolution":
            status, message = check_dissolution(
                requirement, constitution
            )

            result["status"] = status
            result["message"] = message
            result["options"] = requirement["options"]

            results.append(result)
            continue

        # Handle ASUC sponsorship separately
        if requirement["id"] == "asuc_sponsorship":
            status, message, matched_text, similarity = (
                check_asuc_sponsorship(
                    requirement, constitution
                )
            )

        # Handle ordinary required clauses
        else:
            status, message, matched_text, similarity = (
                check_standard_clause(
                    requirement["exact_text"],
                    constitution
                )
            )

        result["status"] = status
        result["message"] = message
        result["matched_text"] = matched_text
        result["similarity"] = similarity

        results.append(result)

    summary = {
        "passed": sum(
            r["status"] == "PASS" for r in results
        ),
        "failed": sum(
            r["status"] == "FAIL" for r in results
        ),
        "needs_review": sum(
            r["status"] == "REVIEW" for r in results
        ),
        "not_applicable": sum(
            r["status"] == "N/A" for r in results
        )
    }

    summary["all_requirements_satisfied"] = (
        summary["failed"] == 0
        and summary["needs_review"] == 0
    )

    return {
        "academic_year": requirements["academic_year"],
        "results": results,
        "summary": summary
    }


def print_report(report):
    print("\n--- RSO Compliance Report ---")

    for result in report["results"]:
        print(result["status"] + ":", result["name"])
        print(" ", result["message"])

        if result["status"] == "REVIEW":
            if result["similarity"] is not None:
                print(
                    f"  Text similarity: "
                    f"{result['similarity']:.1%}"
                )

            if result["matched_text"]:
                print("  Found text:")
                print(" ", result["matched_text"])

        if result["status"] in ["FAIL", "REVIEW"]:
            if result["required_text"]:
                print("  Required text:")
                print(" ", result["required_text"])

            if "options" in result:
                print("  Approved alternatives:")

                for option in result["options"]:
                    print(" ", option["exact_text"])

        print()

    summary = report["summary"]

    print("--- Summary ---")
    print("Passed:", summary["passed"])
    print("Failed:", summary["failed"])
    print("Needs review:", summary["needs_review"])
    print("Not applicable:", summary["not_applicable"])

    if summary["all_requirements_satisfied"]:
        print("Result: All checked requirements satisfied.")
    else:
        print("Result: Corrections or manual review needed.")


def main():
    while True:
        file_path = input(
            "Enter the path to the constitution file: "
        ).strip().strip('"')

        try:
            constitution = extract_text(file_path)

            if not any(
                char.isalnum()
                for char in normalize_text(constitution)
            ):
                raise ValueError(
                    "No usable text was found in the document."
                )

            break

        except (FileNotFoundError, ValueError) as error:
            print("\nError:", error)
            print("Please try again.\n")

    while True:
        answer = input(
            "Is this organization ASUC-sponsored "
            "or seeking sponsorship? (yes/no): "
        ).strip().lower()

        if answer in ["yes", "no"]:
            asuc_sponsored = answer == "yes"
            break

        print("Invalid response. Please enter yes or no.\n")

    report = check_constitution(
        constitution, asuc_sponsored
    )

    print_report(report)


if __name__ == "__main__":
    main()
