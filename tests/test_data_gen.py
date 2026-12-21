
from src.matcher.data_gen import generate_dataset
from datetime import datetime


def test_reproducibility():
    """Two runs with the same seed should produce identical datasets."""

    run_1 = generate_dataset(seed=42)
    run_2 = generate_dataset(seed=42)

    assert run_1 == run_2


def test_dataset_counts():
    """Verify that all datasets contain the required number of records."""

    dataset = generate_dataset(seed=42)

    assert len(dataset["candidates"]) == 300
    assert len(dataset["jobs"]) == 60
    assert len(dataset["outcomes"]) == 1200


def test_candidate_schema():
    """Verify the required candidate fields."""

    dataset = generate_dataset(seed=42)

    candidate = dataset["candidates"][0]

    required_fields = {
        "candidate_id",
        "city",
        "years_exp",
        "raw_skills",
        "resume_text"
    }

    assert set(candidate.keys()) == required_fields

def test_job_schema():
    """Verify that job records contain all required fields."""

    dataset = generate_dataset(seed=42)

    job = dataset["jobs"][0]

    required_fields = {
        "job_id",
        "title",
        "required_skills",
        "preferred_skills",
        "created_at"
    }

    assert set(job.keys()) == required_fields

def test_outcome_schema_and_integrity():
    """Verify application fields, references, uniqueness and timestamps."""

    dataset = generate_dataset(seed=42)

    outcomes = dataset["outcomes"]

    required_fields = {
        "candidate_id",
        "job_id",
        "applied_at",
        "shortlisted"
    }

    candidate_ids = {
        candidate["candidate_id"]
        for candidate in dataset["candidates"]
    }

    job_ids = {
        job["job_id"]
        for job in dataset["jobs"]
    }

    application_pairs = set()

    start_date = datetime(2026, 6, 23)
    end_date = datetime(2026, 12, 20)

    for outcome in outcomes:

        assert set(outcome.keys()) == required_fields

        assert outcome["candidate_id"] in candidate_ids
        assert outcome["job_id"] in job_ids

        assert outcome["shortlisted"] in (0, 1)

        pair = (outcome["candidate_id"], outcome["job_id"])

        assert pair not in application_pairs
        application_pairs.add(pair)

        applied_at = datetime.fromisoformat(outcome["applied_at"])

        assert start_date <= applied_at <= end_date

def test_outcomes_cover_full_six_month_window():
    """Ensure applications cover the complete date window."""

    dataset = generate_dataset(seed=42)

    dates = [
        datetime.fromisoformat(outcome["applied_at"])
        for outcome in dataset["outcomes"]
    ]

    assert min(dates) == datetime(2026, 6, 23)
    assert max(dates) == datetime(2026, 12, 20)