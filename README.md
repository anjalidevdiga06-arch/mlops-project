# InternAlign AI — MLOps Edition

[![Python CI and Docker Validation](https://github.com/anjalidevdiga06-arch/mlops-project/actions/workflows/ci.yml/badge.svg)](https://github.com/anjalidevdiga06-arch/mlops-project/actions/workflows/ci.yml)

This repository is a separately versioned, MLOps-integrated copy of the
InternAlign AI mini project. The original project repository is not used as
the development target. The Streamlit interface and application modules are
preserved; MLOps additions focus only on environment/configuration
reproducibility, version provenance, automated CI testing, and container
build validation.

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
4. **Dashboard visibility**
   - The `MLOps & Model Monitoring` page shows repository/model provenance,
     dependency and workflow configuration, and runs the existing local
     holdout evaluation on demand. It does not claim production monitoring,
     experiment tracking, deployment, or artifact registry capabilities.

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
packages.txt                 Linux runtime package for Community Cloud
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

Use the Supabase project's publishable/anon key for `SUPABASE_KEY`; never use
the `service_role` key. In Supabase Authentication settings, enable the Email
provider and set the allowed site/redirect URLs to include `APP_URL` so
confirmation and password-recovery links return to the app. Keep Row Level
Security enabled on the existing `profiles` table and retain policies that
restrict profile reads and writes to `auth.uid() = user_id`. This app does not
create or alter Supabase tables or RLS policies.

## Launch the application

From the repository root:

```powershell
python -m streamlit run main.py
```

Configure a Supabase project to enable authentication and cloud profile
storage. Without Supabase credentials, the Login/Register screen remains
available with authentication submissions disabled; choose Continue as Guest
to use the other pages. Guest profile edits last for the current session.
The interview-question generator uses an Ollama service;
install/run Ollama locally or set `OLLAMA_HOST` to a reachable hosted Ollama
service. These are runtime integrations, not CI test dependencies.

## Docker Deployment

The Docker image is named `internalign-ai` and runs the existing Streamlit
launcher `main.py`, which loads `app/main.py`. It exposes Streamlit on
container port `8501`. The image installs the pinned runtime dependencies from
`requirements.txt` and the small `libgomp1` runtime library needed by the
scikit-learn wheel. It includes the existing model metadata and
`data/ml_training_data.csv`; the current Logistic Regression model is trained
and cached by the application as before.

Build the image:

```powershell
docker build -t internalign-ai .
```

Run the container:

```powershell
docker run --rm -p 8501:8501 internalign-ai
```

Open [http://localhost:8501](http://localhost:8501). The image includes a
health check against Streamlit's `/_stcore/health` endpoint.

Docker Compose:

```powershell
docker compose up --build
```

Stop:

```powershell
docker compose down
```

### Pull the image published to GitHub Container Registry

On each push to `main`, after both Python CI and Docker validation pass, GitHub
Actions publishes the image as `ghcr.io/anjalidevdiga06-arch/mlops-project`
with `latest` and the short commit SHA tags. The publisher uses the workflow's
built-in `GITHUB_TOKEN`; pull requests do not publish images.

Pull and run the latest image:

```powershell
docker pull ghcr.io/anjalidevdiga06-arch/mlops-project:latest
docker run --rm -p 8501:8501 ghcr.io/anjalidevdiga06-arch/mlops-project:latest
```

Open [http://localhost:8501](http://localhost:8501). The commit-specific image
tag is `ghcr.io/anjalidevdiga06-arch/mlops-project:<short-commit-sha>`.
Published versions are listed under the repository's
[GitHub Packages](https://github.com/anjalidevdiga06-arch/mlops-project/pkgs/container/mlops-project).
If an unauthenticated pull is denied, the package is private; an owner can
change its visibility in the package settings or sign in to GHCR with an
account that has package read access. The workflow does not change package
visibility automatically.

To enable Supabase authentication or optional integrations, provide
`SUPABASE_URL`, `SUPABASE_KEY`, `APP_URL`, `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`,
and/or `OLLAMA_HOST` through the host environment before starting the
container. Compose forwards these variables; a local, untracked `.env` file
can also be used for Compose interpolation. Keep real values out of source
control and do not put them in the image. `.dockerignore` excludes `.env` and
Streamlit secrets, and the container runs as a non-root user. Without
Supabase settings, guest mode remains available. Environment variables are
visible to users with access to the Docker daemon, so use an appropriately
protected host and avoid sharing its Docker access.

Containerizing the pinned dependencies, application code, and required model
inputs makes the runtime more consistent across machines. The image does not
include credentials, a persistent volume, or external services. Supabase,
Adzuna, and Ollama still need to be configured and reachable when used; local
session state is not persisted after a container is removed. Docker must be
installed and running to build or launch this image.

## Streamlit Community Cloud Deployment

The app is prepared for Streamlit Community Cloud using the repository-root
`main.py` entry point. It launches `app/main.py` while keeping the repository
root as the working directory. Community Cloud installs the pinned Python
runtime dependencies from the root `requirements.txt`; the root `packages.txt`
installs `libgomp1`, the GNU OpenMP runtime used by scikit-learn's compiled
Linux components. Community Cloud deploys the Python app directly and does not
use the Dockerfile or `docker-compose.yml`.

### Create the app

1. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) and
   choose **Create app**.
2. Select repository `anjalidevdiga06-arch/mlops-project`, branch `main`, and
   entry point `main.py`.
3. In **Advanced settings**, select Python `3.14` to match `.python-version`
   and CI.
4. Choose a Streamlit app URL and deploy.

### Configure secrets and Supabase

Set these values in the app's Streamlit Cloud **Settings → Secrets**. Do not
put them in GitHub Actions secrets or commit them to the repository.

Enter the values as top-level TOML keys (not under a section):

```toml
SUPABASE_URL = "https://<your-project>.supabase.co"
SUPABASE_KEY = "<your-publishable-or-anon-key>"
APP_URL = "https://<your-app>.streamlit.app"
```

- `SUPABASE_URL`: the Supabase project URL.
- `SUPABASE_KEY`: the project's publishable/anon key only; never use the
  `service_role` key.
- `APP_URL`: the complete deployed Streamlit app URL, such as
  `https://<your-app>.streamlit.app`.
- Optional: `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` to enable Adzuna.
- Optional: `OLLAMA_HOST` only when the interview generator can reach an
  Ollama service from the hosted app. A service running only on your computer
  is not reachable from Community Cloud.

In Supabase Authentication URL Configuration, set the Site URL to the
deployed app URL and add that exact URL to the allowed Redirect URLs. Enable
the Email provider if using email registration, confirmation, and password
recovery. Keep Row Level Security enabled and retain the existing per-user
policies. Saving Cloud Secrets triggers the app to restart. The local
`.streamlit/secrets.toml` file is not deployed with the repository; configure
Cloud Secrets separately for every Community Cloud app.

### Automatic deployment and CI gate

After the app is connected to `main`, Community Cloud automatically updates
the app when that branch receives a push. To ensure changes reach `main` only
after CI passes, configure GitHub branch protection for `main`: require pull
requests, require both CI checks (`Python tests and whitespace checks` and
`Docker image and Compose validation`), and disallow direct pushes or
bypasses. The checks run from `.github/workflows/ci.yml`; no separate
deployment workflow or GitHub deployment secret is required.

To diagnose a deployment, open the app in your Community Cloud workspace,
open **Manage app**, and review its **Logs**. The app logs are available to
users with write access to the connected repository. Check the latest build
and runtime logs after the first deployment and after dependency changes.
Without Supabase settings, the app still starts and users can continue as
guests; cloud authentication and optional integrations require their
respective settings.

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

The single workflow in `.github/workflows/ci.yml` runs on pushes to `main` and
pull requests targeting `main`, using GitHub-hosted Ubuntu runners. Its Python
job selects the version from `.python-version`, installs
`requirements-dev.txt`, runs `python -m pytest -q`, and checks changed commits
with `git diff --check`. A separate Docker job validates the Compose file with
`docker compose config --quiet` and builds `internalign-ai:ci`. On pushes to
`main`, a third job waits for both checks and publishes the image to GHCR with
`latest` and short-SHA tags.

The workflow does not deploy the application. The publish job uses only the
built-in `GITHUB_TOKEN` with `contents: read` and `packages: write`; it does
not require manually configured GitHub secrets. Tests use local data/mocks,
and the Docker build excludes `.env` and Streamlit secrets through
`.dockerignore`. Failures in tests, whitespace checks, Compose validation, or
image building prevent publication.

## Versioning

Increment `VERSION` for project releases. For model changes, update
`modules/model_metadata.json` deliberately and add/adjust tests. Each model
prediction returns the metadata model version and training dataset hash, and
the recommendation UI reports the version used. Git history records changes
to source, datasets, dependency pins, configuration templates, and metadata.
