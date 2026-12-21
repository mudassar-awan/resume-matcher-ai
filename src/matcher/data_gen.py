from datetime import datetime, timedelta
import random
import json
from pathlib import Path

def generate_candidates(rng, count=300):
    cities = [
        "Islamabad",
        "Lahore",
        "Karachi",
        "Rawalpindi",
        "Peshawar",
        "Faisalabad"
    ]

    skill_variations = [
        "Python",
        "python ",
        "PYTHON",
        "SQL",
        "Java",
        "JavaScript",
        "Node.js",
        "NodeJS",
        "Pandas",
        "Machine Learning",
        "machine learning",
        "TensorFlow",
        "React",
        "Django",
        "FastAPI"
    ]

    candidates = []

    for i in range(count):
        years_exp = rng.choices(
            population=[0, 1, 2, 3, 4, 5, 6, 7, 8],
            weights=[25, 15, 15, 12, 10, 8, 6, 5, 4],
            k=1
        )[0]

        raw_skills = rng.sample(
            skill_variations,
            k=rng.randint(2, 6)
        )

        candidate = {
            "candidate_id": f"CAND-{i + 1:03d}",
            "city": rng.choice(cities),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": (
                f"Candidate has {years_exp} years of experience "
                f"and knowledge of {', '.join(raw_skills)}."
            )
        }

        candidates.append(candidate)

    return candidates



def generate_jobs(rng, count=60):
    job_titles = [
        "Python Developer",
        "Data Scientist",
        "Machine Learning Engineer",
        "AI Engineer",
        "Backend Developer",
        "Data Analyst",
        "Full Stack Developer",
        "NLP Engineer",
        "Computer Vision Engineer",
        "MLOps Engineer"
    ]

    skill_pool = [
        "Python",
        "python ",
        "SQL",
        "Java",
        "JavaScript",
        "Node.js",
        "NodeJS",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "TensorFlow",
        "PyTorch",
        "FastAPI",
        "Django",
        "React",
        "Machine Learning",
        "machine learning",
        "Deep Learning",
        "Docker",
        "Git"
    ]

    jobs = []

    # Fixed reference date for reproducibility
    end_date = datetime(2026, 12, 20)

    for i in range(count):

        required_skills = rng.sample(
            skill_pool,
            k=rng.randint(3, 5)
        )

        # Avoid repeating required skills in preferred skills
        required_normalized = {
            skill.strip().casefold()
            for skill in required_skills
        }

        remaining_skills = [
            skill for skill in skill_pool
            if skill.strip().casefold() not in required_normalized
    ]

        preferred_skills = rng.sample(
            remaining_skills,
            k=rng.randint(1, 3)
        )

        created_at = end_date - timedelta(
            days=rng.randint(0, 180)
        )

        job = {
            "job_id": f"JOB-{i + 1:03d}",
            "title": rng.choice(job_titles),
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": created_at.isoformat()
        }

        jobs.append(job)

    return jobs




def generate_outcomes(rng, candidates, jobs, count=1200):
    if count < 0:
        raise ValueError("count cannot be negative.")

    max_applications = len(candidates) * len(jobs)

    if count > max_applications:
        raise ValueError(
            f"Cannot generate {count} unique applications. "
            f"Maximum possible applications: {max_applications}."
        )

    outcomes = []

    # Fixed six-month application window
    end_date = datetime(2026, 12, 20)
    start_date = end_date - timedelta(days=180)

    # Track candidate-job combinations
    applied_pairs = set()

    while len(outcomes) < count:

        candidate = rng.choice(candidates)
        job = rng.choice(jobs)

        pair = (candidate["candidate_id"], job["job_id"])

        # Prevent duplicate applications
        if pair in applied_pairs:
            continue

        applied_pairs.add(pair)

        if len(outcomes) == 0:
            applied_at = start_date

        elif len(outcomes) == 1:
            applied_at = end_date

        else:
            applied_at = start_date + timedelta(
                seconds=rng.randint(
                    0,
                    int((end_date - start_date).total_seconds())
                )
            )

        outcome = {
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": applied_at.isoformat(),
            "shortlisted": rng.choices(
                population=[0, 1],
                weights=[75, 25],
                k=1
            )[0]
        }

        outcomes.append(outcome)

    return outcomes

def generate_dataset(seed=42):
    rng = random.Random(seed)

    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)
    outcomes = generate_outcomes(rng, candidates, jobs)

    return {
        "candidates": candidates,
        "jobs": jobs,
        "outcomes": outcomes
    }


def save_dataset(dataset, output_dir=None):

    if output_dir is None:
        output_dir = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "synthetic"
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for dataset_name, records in dataset.items():

        file_path = output_dir / f"{dataset_name}.jsonl"

        with file_path.open("w", encoding="utf-8") as file:
            for record in records:
                file.write(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )

    return output_dir
