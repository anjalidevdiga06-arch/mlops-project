from pathlib import Path

from streamlit.testing.v1 import AppTest

from modules.ml_model import (
    MODEL_METADATA,
    MODEL_VERSION,
    get_training_data_sha256,
    train_model,
)


APP_PATH = Path(__file__).resolve().parents[1] / "app" / "main.py"
PROJECT_ROOT = APP_PATH.parents[1]
PAGE_NAME = "MLOps & Model Monitoring"


def _open_mlops_page(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "")
    monkeypatch.setenv("SUPABASE_KEY", "")

    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    assert not app.exception

    continue_as_guest = next(
        button for button in app.button if button.label == "Continue as Guest"
    )
    continue_as_guest.click().run(timeout=30)

    get_started = next(
        button for button in app.button if button.label == "Get Started 🚀"
    )
    get_started.click().run(timeout=30)

    navigation = next(
        radio for radio in app.radio if radio.label == "Navigation"
    )
    navigation.set_value(PAGE_NAME).run(timeout=30)
    assert not app.exception
    return app


def test_mlops_page_shows_real_project_and_model_provenance(monkeypatch):
    app = _open_mlops_page(monkeypatch)
    metrics = {metric.label: metric.value for metric in app.metric}

    assert metrics["Project version"] == (
        PROJECT_ROOT / "VERSION"
    ).read_text(encoding="utf-8").strip()
    assert metrics["Model version"] == MODEL_VERSION
    assert metrics["Train / test split"] == "75% / 25%"
    assert metrics["Random seed"] == str(MODEL_METADATA["random_state"])
    assert any(
        get_training_data_sha256() in block.value
        for block in app.code
    )
    assert metrics["GitHub Actions"] == "Workflow configured"
    assert any(
        link.label == "View GitHub Actions workflow"
        for link in app.get("link_button")
    )
    assert any(
        "Not implemented" in item.value
        for item in app.caption
    )


def test_mlops_page_evaluation_button_displays_real_metrics(monkeypatch):
    _, expected_accuracy, expected_report = train_model()
    app = _open_mlops_page(monkeypatch)

    evaluation_button = next(
        button
        for button in app.button
        if button.label == "Run local model evaluation"
    )
    evaluation_button.click().run(timeout=30)

    metrics = {metric.label: metric.value for metric in app.metric}
    assert metrics["Holdout accuracy"] == (
        f"{expected_accuracy * 100:.2f}%"
    )
    assert any(expected_report.strip() in block.value for block in app.code)
