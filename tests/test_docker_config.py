from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_uses_project_entrypoint_and_non_root_runtime():
    dockerfile = (PROJECT_ROOT / "Dockerfile").read_text(encoding="utf-8")
    commands = [
        line.strip()
        for line in dockerfile.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]

    requirements_copy = commands.index("COPY requirements.txt .")
    source_copy = next(
        index
        for index, command in enumerate(commands)
        if command.startswith("COPY --chown=app:app . .")
    )
    assert requirements_copy < source_copy
    assert "USER app" in commands
    assert "EXPOSE 8501" in commands
    assert "HEALTHCHECK --interval=30s" in dockerfile
    assert "/_stcore/health" in dockerfile
    assert any(
        command.startswith("CMD ")
        and '"run", "main.py"' in command
        and '"--server.address=0.0.0.0"' in command
        for command in commands
    )
    assert not any(
        "secrets.toml" in command or "COPY .env" in command
        for command in commands
    )


def test_dockerignore_excludes_secrets_and_build_noise_not_model_inputs():
    ignored = {
        line.strip()
        for line in (PROJECT_ROOT / ".dockerignore")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    }

    assert {
        ".git/",
        ".venv/",
        "venv/",
        "__pycache__/",
        ".pytest_cache/",
        ".streamlit/secrets.toml",
        ".env",
    }.issubset(ignored)
    assert "data/" not in ignored
    assert "modules/model_metadata.json" not in ignored
    assert "VERSION" not in ignored


def test_compose_maps_port_and_passes_optional_configuration():
    compose = (PROJECT_ROOT / "docker-compose.yml").read_text(
        encoding="utf-8"
    )

    assert "image: internalign-ai" in compose
    assert '"8501:8501"' in compose
    for variable in (
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "ADZUNA_APP_ID",
        "ADZUNA_APP_KEY",
        "OLLAMA_HOST",
    ):
        assert f"{variable}: ${{{variable}:-}}" in compose
    assert "APP_URL: ${APP_URL:-http://localhost:8501}" in compose
    assert "restart: unless-stopped" in compose


def test_community_cloud_os_dependencies_match_runtime():
    packages = [
        line.strip()
        for line in (PROJECT_ROOT / "packages.txt")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]

    assert packages == ["libgomp1"]


def test_streamlit_cloud_deployment_documentation_is_present():
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")

    assert "Streamlit Community Cloud Deployment" in readme
    assert "anjalidevdiga06-arch/mlops-project" in readme
    assert "entry point `main.py`" in readme
    assert "select Python `3.14`" in readme
    assert "Settings → Secrets" in readme
    assert "automatically updates" in readme
    assert "Manage app" in readme


def test_ci_workflow_checks_tests_whitespace_compose_and_image_build():
    workflow = (
        PROJECT_ROOT / ".github" / "workflows" / "ci.yml"
    ).read_text(encoding="utf-8")

    assert "push:" in workflow
    assert "pull_request:" in workflow
    assert "branches: [main]" in workflow
    assert "python-version-file: .python-version" in workflow
    assert "python -m pip install -r requirements-dev.txt" in workflow
    assert "python -m pytest -q" in workflow
    assert "git diff --check" in workflow
    assert "docker compose config --quiet" in workflow
    assert "docker build --pull --tag internalign-ai:ci ." in workflow
    assert "secrets.GITHUB_TOKEN" in workflow
    assert "secrets.SUPABASE" not in workflow


def test_ghcr_publish_job_is_gated_and_uses_minimal_permissions():
    workflow = (
        PROJECT_ROOT / ".github" / "workflows" / "ci.yml"
    ).read_text(encoding="utf-8")
    publish_job = workflow.split("\n  publish:\n", maxsplit=1)[1]

    assert "if: github.event_name == 'push' && github.ref == 'refs/heads/main'" in publish_job
    assert "needs: [tests, docker]" in publish_job
    assert "contents: read" in publish_job
    assert "packages: write" in publish_job
    assert "uses: docker/setup-buildx-action@v4" in publish_job
    assert "uses: docker/login-action@v4" in publish_job
    assert "uses: docker/metadata-action@v6" in publish_job
    assert "uses: docker/build-push-action@v7" in publish_job
    assert "ghcr.io/anjalidevdiga06-arch/mlops-project" in publish_job
    assert "type=raw,value=latest" in publish_job
    assert "type=sha,format=short,prefix=" in publish_job
    assert "push: true" in publish_job


def test_readme_documents_published_ghcr_image():
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")

    assert "ghcr.io/anjalidevdiga06-arch/mlops-project:latest" in readme
    assert "docker pull" in readme
    assert "docker run --rm -p 8501:8501" in readme
