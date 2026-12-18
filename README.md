# InternAlign AI — MLOps Edition

This repository is a separately versioned, MLOps-integrated copy of the
InternAlign AI mini project. The original project repository is not used as
the development target. The Streamlit interface and application modules are
preserved; MLOps additions focus only on environment/configuration
reproducibility, version provenance, and automated CI testing.

## What the application does

InternAlign AI helps students explore internship opportunities and compare
them with their profile. The existing Streamlit app includes the dashboard,
profile, resume analysis, internship search, recommendations, skill-gap and
what-if tools, career digital twin, project matching, learning roadmap,
interview preparation, application tracker, and analytics.

The recommendation engine matches and ranks opportunities using skills,
domain, work mode, and eligibility. A deterministic scikit-learn Logistic
Regression model estimates suitability using the existing illustrative
training data. Its probability is not a real hiring probability.

## MLOps operations

1. **Reproducibility and environment control**
   - `.python-version` records the Python runtime; `requirements.txt` pins
     runtime dependencies and `requirements-dev.txt` adds test dependencies.
   - `.env.example` documents configuration keys without containing real
     credentials. Local `.env` files and Streamlit secrets are ignored by Git.
   - Configuration reads environment variables first and then Streamlit
     secrets, so local and hosted deployment settings can be managed separately.

2. **Versioning and provenance**
   - Git commits and the `VERSION` file track project releases.
   - `modules/model_metadata.json` records the model version, algorithm,
     feature/target columns, training split, and random seed.
   - Suitability predictions include the model version and SHA-256 fingerprint
     of the training dataset. Recommendation cards record and display the
     model version used.
   - The existing Logistic Regression algorithm and training data were
     retained; no retraining artifacts or model behavior changes were added.

3. **Automated testing and CI**
   - Pytest covers recommendation ranking, model predictions, training data
     validation/preprocessing, and the existing internship-source adapter tests.
   - `.github/workflows/ci.yml` installs the pinned dependencies and runs the
     offline test suite on pushes and pull requests to `main`.
   - Tests use local data and mocked provider responses; they do not need API
     credentials, Supabase, or external services.

## Architecture

```text
Streamlit entry point (main.py)
  └── app/main.py
       ├── modules/recommendation_engine.py
       ├── modules/ml_model.py
       │    ├── modules/model_metadata.json
       │    └── data/ml_training_data.csv
       ├── modules/internship_sources.py
       └── modules/career_digital_twin.py

tests/ ── pytest ── GitHub Actions
```

`main.py` is a small compatibility launcher for the preserved full app in
`app/main.py`. Run commands from the repository root so the existing relative
paths and module imports resolve as expected.

## Repository structure

```text
app/                         Streamlit application and app dependencies
data/                        Internship and ML training datasets
modules/                     Recommendation, model, source, and config modules
modules/model_metadata.json  Versioned model configuration and metadata
tests/                       Pytest and existing provider-adapter tests
scripts/                     Optional manual smoke-check scripts
.github/workflows/ci.yml     Automated test workflow
.env.example                 Safe configuration template
requirements.txt             Pinned runtime dependencies
requirements-dev.txt         Runtime plus pinned test dependency
VERSION                      Project release version
```

The copy excludes `.git`, virtual environments, Python bytecode/cache files,
Google OAuth credentials/tokens, and local Streamlit secrets. Report
screenshots included in the repository are the already-redacted versions.

## Installation and configuration

Use Python 3.14 (also recorded in `.python-version`). From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Edit `.env` locally and provide your own `SUPABASE_URL` and `SUPABASE_KEY`.
`APP_URL` should be the local app URL or your deployment URL. Adzuna keys are
optional; without them, the app continues using its other internship sources.
Keep real values in `.env` or Streamlit Cloud's Secrets settings—never commit
them. The app also supports the existing `app/.streamlit/secrets.toml` setup
for local Streamlit development; that file is excluded from Git.

For Streamlit Cloud, configure `SUPABASE_URL`, `SUPABASE_KEY`, and `APP_URL`
in the app's Settings → Secrets. Add `ADZUNA_APP_ID` and `ADZUNA_APP_KEY`
only if you want to enable Adzuna.

## Launch the application

From the repository root:

```powershell
python -m streamlit run main.py
```

The full app requires a configured Supabase project for authentication and
application data. The interview-question generator uses an Ollama service;
install/run Ollama locally or set `OLLAMA_HOST` to a reachable hosted Ollama
service. These are runtime integrations, not CI test dependencies.

## Run automated tests

```powershell
python -m pytest -q
```

The Adzuna API smoke check is intentionally separate from pytest and requires
`ADZUNA_APP_ID` and `ADZUNA_APP_KEY` in the environment:

```powershell
python scripts/adzuna_api_smoke.py
```

## GitHub Actions

The workflow in `.github/workflows/ci.yml` runs for pushes and pull requests
targeting `main`. It selects the Python version from `.python-version`, installs
`requirements-dev.txt`, and runs `python -m pytest -q`. A failed test causes
the workflow check to fail; no credentials or external API calls are needed.

## Versioning

Increment `VERSION` for project releases. For model changes, update
`modules/model_metadata.json` deliberately and add/adjust tests. Each model
prediction returns the metadata model version and training dataset hash, and
the recommendation UI reports the version used. Git history records changes
to source, datasets, dependency pins, configuration templates, and metadata.
