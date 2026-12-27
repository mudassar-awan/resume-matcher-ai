import json
import pytest
from src.matcher.taxonomy.normalizer import (
    clear_taxonomy_cache,
    extract_skills,
    get_skill_lookup,
    get_skill_patterns,
    load_taxonomy,
    resolve_overlaps,
    validate_taxonomy,
)

def test_extract_basic_skills():
    """Test extraction of common technical skills."""
    text = "I know Python, JavaScript, and Docker."
    result = extract_skills(text)
    assert result["canonical_skills"] == [
        "Docker",
        "JavaScript",
        "Python",
    ]

def test_extract_skill_aliases():
    """Test that aliases map to their canonical skill names."""
    text = "I have experience in ML, Golang, and K8s."
    result = extract_skills(text)
    assert result["canonical_skills"] == [
        "Go",
        "Kubernetes",
        "Machine Learning",
    ]
    assert result["raw_matched_aliases"] == [
        "ML",
        "Golang",
        "K8s",
    ]
def test_extract_punctuation_heavy_skills():
    """Test extraction of skills containing special characters."""
    text = "I work with C++, C#, .NET, and Node.js."
    result = extract_skills(text)
    assert result["canonical_skills"] == [
        ".NET",
        "C#",
        "C++",
        "Node.js",
    ]

def test_avoid_short_skill_false_positives():
    """Ensure short skill names are not extracted inside unrelated words."""
    text = "I use Google Sheets and React for frontend development."
    result = extract_skills(text)
    assert result["canonical_skills"] == [
        "React",
    ]

    assert result["raw_matched_aliases"] == [
        "React",
    ]

def test_resolve_overlapping_skills():
    """Ensure longer skill phrases take priority over shorter matches."""
    text = "I use Python Backend Development for building APIs."
    result = extract_skills(text)
    assert result["canonical_skills"] == [
        "Python Backend Development",
    ]

    assert result["raw_matched_aliases"] == [
        "Python Backend Development",
    ]

def test_empty_and_whitespace_input():
    """Return empty results for empty or whitespace-only input."""
    assert extract_skills("") == {
        "canonical_skills": [],
        "raw_matched_aliases": [],
    }
    assert extract_skills("   ") == {
        "canonical_skills": [],
        "raw_matched_aliases": [],
    }

def test_case_insensitive_matching_preserves_original_text():
    """Match skills regardless of case while preserving original text."""
    text = "PYTHON, python, PyThOn, and GOLANG."

    result = extract_skills(text)

    assert result["canonical_skills"] == [
        "Go",
        "Python",
    ]

    assert result["raw_matched_aliases"] == [
        "PYTHON",
        "python",
        "PyThOn",
        "GOLANG",
    ]

def test_canonical_skills_are_unique():
    """Ensure multiple matches map to one unique canonical skill."""
    text = "ML, Machine Learning, and machine learning."

    result = extract_skills(text)

    assert result["canonical_skills"] == [
        "Machine Learning",
    ]

    assert result["raw_matched_aliases"] == [
        "ML",
        "Machine Learning",
        "machine learning",
    ]

def test_no_matching_skills():
    """Return empty results when no known skills are present."""
    text = "I enjoy reading books and playing outdoor games."

    result = extract_skills(text)

    assert result == {
        "canonical_skills": [],
        "raw_matched_aliases": [],
    }

@pytest.mark.parametrize(
    "invalid_text",
    [123, None, ["Python"], {"skill": "Python"}],
)
def test_reject_non_string_input(invalid_text):
    """Reject inputs that are not strings."""
    with pytest.raises(
        TypeError,
        match="Input text must be a string.",
    ):
        extract_skills(invalid_text)

def test_resolve_overlaps_prioritizes_longest_match():
    """Ensure the longest overlapping match is selected."""
    matches = [
        (0, 4, "Short Skill", "ABCD"),
        (2, 10, "Long Skill", "CDEFGHIJ"),
    ]

    result = resolve_overlaps(matches)

    assert result == [
        (2, 10, "Long Skill", "CDEFGHIJ"),
    ]

def test_clear_taxonomy_cache():
    # Populate all three caches.
    load_taxonomy()
    get_skill_lookup()
    get_skill_patterns()

    # Verify that all caches contain data.
    assert load_taxonomy.cache_info().currsize == 1
    assert get_skill_lookup.cache_info().currsize == 1
    assert get_skill_patterns.cache_info().currsize == 1

    # Clear all cached taxonomy resources.
    clear_taxonomy_cache()

    # Verify that all caches are empty.
    assert load_taxonomy.cache_info().currsize == 0
    assert get_skill_lookup.cache_info().currsize == 0
    assert get_skill_patterns.cache_info().currsize == 0

def test_extract_boosting_framework_aliases():
    """Test aliases for popular gradient boosting frameworks."""
    text = (
        "I have experience with Extreme Gradient Boosting "
        "and Light Gradient Boosting Machine."
    )

    result = extract_skills(text)

    assert result["canonical_skills"] == [
        "LightGBM",
        "XGBoost",
    ]

    assert result["raw_matched_aliases"] == [
        "Extreme Gradient Boosting",
        "Light Gradient Boosting Machine",
    ]

def test_taxonomy_cache_refresh_after_file_update(tmp_path, monkeypatch):
    """Verify that updated taxonomy data is loaded after cache invalidation."""

    taxonomy_path = tmp_path / "taxonomy.json"

    initial_taxonomy = {
        "categories": {
            "backend": [
                {
                    "canonical_name": "Python",
                    "aliases": [],
                }
            ]
        }
    }

    updated_taxonomy = {
        "categories": {
            "backend": [
                {
                    "canonical_name": "Python",
                    "aliases": [],
                },
                {
                    "canonical_name": "FastAPI",
                    "aliases": [],
                },
            ]
        }
    }

    taxonomy_path.write_text(
        json.dumps(initial_taxonomy),
        encoding="utf-8",
    )

    # Redirect the normalizer to our temporary taxonomy file.
    monkeypatch.setattr(
        "src.matcher.taxonomy.normalizer.get_taxonomy_path",
        lambda: taxonomy_path,
    )

    clear_taxonomy_cache()
    try:
        initial_lookup = get_skill_lookup()

        assert "python" in initial_lookup
        assert "fastapi" not in initial_lookup

        # Update the temporary taxonomy file.
        taxonomy_path.write_text(
            json.dumps(updated_taxonomy),
            encoding="utf-8",
        )

        # Invalidate cached data and reload.
        clear_taxonomy_cache()

        updated_lookup = get_skill_lookup()

        assert "python" in updated_lookup
        assert "fastapi" in updated_lookup
        assert updated_lookup["fastapi"] == "FastAPI"

    finally:
        clear_taxonomy_cache()

def test_validate_taxonomy_accepts_valid_structure():
    """Accept a taxonomy with the expected structure."""

    taxonomy = {
        "categories": {
            "backend": [
                {
                    "canonical_name": "Python",
                    "aliases": ["python3", "py"],
                }
            ]
        }
    }

    assert validate_taxonomy(taxonomy) is None

def test_validate_taxonomy_rejects_invalid_root():
    """Reject taxonomy data when the root is not a dictionary."""

    invalid_taxonomy = [
        {"canonical_name": "Python", "aliases": []}
    ]

    with pytest.raises(
        ValueError,
        match="root must be a dictionary",
    ):
        validate_taxonomy(invalid_taxonomy)

def test_validate_taxonomy_rejects_missing_categories():
    """Reject taxonomy data when the categories key is missing."""

    invalid_taxonomy = {
        "skills": []
    }

    with pytest.raises(
        ValueError,
        match="'categories' must be a dictionary",
    ):
        validate_taxonomy(invalid_taxonomy)

def test_validate_taxonomy_rejects_invalid_categories_type():
    """Reject taxonomy when categories is not a dictionary."""

    invalid_taxonomy = {
        "categories": ["backend", "frontend"]
    }

    with pytest.raises(
        ValueError,
        match="'categories' must be a dictionary",
    ):
        validate_taxonomy(invalid_taxonomy)

def test_validate_taxonomy_rejects_invalid_skill_record():
    """Reject skill records that are not dictionaries."""

    invalid_taxonomy = {
        "categories": {
            "backend": ["Python"]
        }
    }

    with pytest.raises(
        ValueError,
        match="must be dictionaries",
    ):
        validate_taxonomy(invalid_taxonomy)

@pytest.mark.parametrize(
    "invalid_skill",
    [
        {"aliases": []},  # Missing canonical_name
        {"canonical_name": "", "aliases": []},  # Empty name
        {"canonical_name": "   ", "aliases": []},  # Whitespace-only name
        {"canonical_name": 123, "aliases": []},  # Incorrect data type
    ],
)
def test_validate_taxonomy_rejects_invalid_canonical_name(invalid_skill):
    """Reject missing, empty, whitespace-only, or non-string canonical names."""

    invalid_taxonomy = {
        "categories": {
            "backend": [invalid_skill]
        }
    }

    with pytest.raises(
        ValueError,
        match="non-empty canonical_name",
    ):
        validate_taxonomy(invalid_taxonomy)

@pytest.mark.parametrize(
    "invalid_aliases",
    [
        None,           # Missing aliases
        "py",           # String instead of list
        [123],          # Non-string alias
        [""],           # Empty alias
        ["   "],        # Whitespace-only alias
    ],
)
def test_validate_taxonomy_rejects_invalid_aliases(invalid_aliases):
    """Reject missing, incorrectly typed, or invalid aliases."""

    invalid_taxonomy = {
        "categories": {
            "backend": [
                {
                    "canonical_name": "Python",
                    "aliases": invalid_aliases,
                }
            ]
        }
    }

    with pytest.raises(ValueError):
        validate_taxonomy(invalid_taxonomy)