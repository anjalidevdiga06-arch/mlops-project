import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app" / "main.py"


def _run_app():
    return AppTest.from_file(str(APP_PATH)).run(timeout=30)


def test_authentication_ui_and_guest_mode_work_without_supabase(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "")
    monkeypatch.setenv("SUPABASE_KEY", "")

    app = _run_app()

    assert not app.exception
    assert [tab.label for tab in app.tabs] == ["Login", "Register"]
    assert any("Authentication requires configuration" in item.value
               for item in app.warning)

    buttons = {button.label: button for button in app.button}
    for label in (
        "Login",
        "Send Password Reset Link",
        "Resend Confirmation Email",
        "Create Account",
    ):
        assert buttons[label].disabled

    buttons["Continue as Guest"].click().run(timeout=30)

    assert not app.exception
    assert app.session_state["guest_mode"] is True
    assert any(button.label == "Get Started 🚀" for button in app.button)


def test_authentication_buttons_enable_when_supabase_environment_is_configured():
    if not (
        os.environ.get("SUPABASE_URL")
        and os.environ.get("SUPABASE_KEY")
    ):
        pytest.skip("Supabase environment credentials are not configured.")

    app = _run_app()

    assert not app.exception
    buttons = {button.label: button for button in app.button}
    assert not buttons["Login"].disabled
    assert not buttons["Send Password Reset Link"].disabled
    assert not buttons["Create Account"].disabled
