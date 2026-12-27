import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any


def get_taxonomy_path() -> Path:
    """Return the path to the skill taxonomy file."""
    project_root = Path(__file__).resolve().parents[3]
    return project_root / "data" / "taxonomy" / "taxonomy.json"


def validate_taxonomy(taxonomy: Any) -> None:
    """Validate the structure of the skill taxonomy."""
    # Step 1: Validate the root structure.
    if not isinstance(taxonomy, dict):
        raise ValueError(
            "Invalid taxonomy: root must be a dictionary."
        )
    # Step 2: Validate the categories field.
    categories = taxonomy.get("categories")
    if not isinstance(categories, dict):
        raise ValueError(
            "Invalid taxonomy: 'categories' must be a dictionary."
        )

    # Step 3: Validate individual categories.
    for category_name, skills in categories.items():

        if not isinstance(skills, list):
            raise ValueError(
                f"Invalid taxonomy: category '{category_name}' must contain a list."
            )

        # Step 4: Validate individual skill records.
        for skill in skills:
            if not isinstance(skill, dict):
                raise ValueError(
                    f"Invalid taxonomy: skills in category '{category_name}' "
                    "must be dictionaries."
                )

            # Step 5: Validate canonical skill names.
            canonical_name = skill.get("canonical_name")

            if not isinstance(canonical_name, str) or not canonical_name.strip():
                raise ValueError(
                    f"Invalid taxonomy: skill in category '{category_name}' "
                    "must have a non-empty canonical_name."
                )

            # Step 6: Validate aliases.
            aliases = skill.get("aliases")

            if not isinstance(aliases, list):
                raise ValueError(
                    f"Invalid taxonomy: aliases for '{canonical_name}' "
                    "must be a list."
                )

            if not all(
                isinstance(alias, str) and alias.strip()
                for alias in aliases
            ):
                raise ValueError(
                    f"Invalid taxonomy: aliases for '{canonical_name}' "
                    "must contain non-empty strings."
                )

@lru_cache(maxsize=1)
def load_taxonomy() -> dict[str, Any]:
    """Load and validate the skill taxonomy."""
    taxonomy_path = get_taxonomy_path()
    with taxonomy_path.open("r", encoding="utf-8") as file:
        taxonomy = json.load(file)
    validate_taxonomy(taxonomy)
    return taxonomy


def build_skill_lookup(
    taxonomy: dict[str, Any],
) -> dict[str, str]:
    """Build a case-insensitive lookup of skill names and aliases."""
    lookup: dict[str, str] = {}
    for skills in taxonomy["categories"].values():
        for skill in skills:
            canonical_name = skill["canonical_name"]
            lookup[canonical_name.casefold()] = canonical_name
            for alias in skill["aliases"]:
                lookup[alias.casefold()] = canonical_name
    return lookup


@lru_cache(maxsize=1)
def get_skill_lookup() -> dict[str, str]:
    """Return a cached lookup of canonical skills and aliases."""
    return build_skill_lookup(load_taxonomy())


def build_skill_pattern(skill_name: str) -> re.Pattern[str]:
    """Build a regex pattern with strict technical-skill boundaries."""
    escaped_name = re.escape(skill_name.strip())

    pattern = (
        r"(?<![A-Za-z0-9_+#.])"
        + escaped_name
        + r"(?![A-Za-z0-9_+#]|\.[A-Za-z0-9_+#])"
    )

    return re.compile(pattern, re.IGNORECASE)


@lru_cache(maxsize=1)
def get_skill_patterns() -> tuple[tuple[re.Pattern[str], str], ...]:
    """Return cached regex patterns for all canonical skills and aliases."""
    lookup = get_skill_lookup()

    return tuple(
        (build_skill_pattern(name), canonical_name)
        for name, canonical_name in lookup.items()
    )


def clear_taxonomy_cache() -> None:
    """Clear all cached taxonomy resources."""
    get_skill_patterns.cache_clear()
    get_skill_lookup.cache_clear()
    load_taxonomy.cache_clear()


def find_skill_matches(
    text: str,
) -> list[tuple[int, int, str, str]]:
    """Find all skill matches before resolving overlaps."""
    matches: list[tuple[int, int, str, str]] = []

    for pattern, canonical_name in get_skill_patterns():
        for match in pattern.finditer(text):
            matches.append(
                (
                    match.start(),
                    match.end(),
                    canonical_name,
                    match.group(),
                )
            )

    return matches


def resolve_overlaps(
    matches: list[tuple[int, int, str, str]],
) -> list[tuple[int, int, str, str]]:
    """Resolve overlaps by prioritizing the longest matching phrase."""
    sorted_matches = sorted(
        matches,
        key=lambda item: (-(item[1] - item[0]), item[0]),
    )

    resolved: list[tuple[int, int, str, str]] = []

    for match in sorted_matches:
        start, end, _, _ = match

        has_overlap = any(
            start < existing_end and end > existing_start
            for existing_start, existing_end, _, _ in resolved
        )

        if not has_overlap:
            resolved.append(match)

    return sorted(resolved, key=lambda item: item[0])


def extract_skills(text: str) -> dict[str, list[str]]:
    """Extract canonical skills and original matched phrases."""
    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    if not text.strip():
        return {
            "canonical_skills": [],
            "raw_matched_aliases": [],
        }

    matches = find_skill_matches(text)
    resolved_matches = resolve_overlaps(matches)

    canonical_skills = sorted({
        match[2] for match in resolved_matches
    })

    raw_matched_aliases = [
        match[3] for match in resolved_matches
    ]

    return {
        "canonical_skills": canonical_skills,
        "raw_matched_aliases": raw_matched_aliases,
    }