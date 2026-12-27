# Resume Matcher AI

A Python-based project for developing an AI-powered resume and job matching system.

## Current Milestone

Week 2 - Skill Taxonomy and Normalization.

## Technology Stack

- Python 3.12
- Conda
- NumPy
- Pandas
- Scikit-learn
- FastAPI
- Pydantic
- Pytest

## Project Structure

The repository contains source code, automated tests, synthetic datasets, and environment configuration.

## Skill Taxonomy and Normalization

The project includes a structured skill taxonomy containing:

- 5 skill categories: Machine Learning, Data, Backend, Frontend, and DevOps.
- 72 canonical skills.
- 81 skill aliases.

The taxonomy maps alternative skill names and abbreviations
to their canonical names.

The skill normalizer supports:

- Case-insensitive skill matching.
- Alias-to-canonical skill mapping.
- Technical skills containing special characters.
- Word-boundary matching to reduce false positives.
- Longest-match overlap resolution.
- Preservation of original matched phrases.
- Cached taxonomy lookups and regex patterns.

## Dataset

- 300 synthetic candidates
- 60 job postings
- 1,200 application outcomes

All datasets are generated using a fixed random seed for reproducibility.

## Testing

Run the complete test suite:

```bash
python -m pytest -c pytest.ini -v
```

## Project Status

The repository setup and synthetic dataset generation are complete.

The Week 2 skill taxonomy and normalization module has been implemented, including taxonomy validation, skill lookup, matching, and automated tests.