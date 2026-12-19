from pathlib import Path

from streamlit.testing.v1 import AppTest

import modules.configuration as configuration
import supabase


APP_PATH = Path(__file__).resolve().parents[1] / "app" / "main.py"


def _run_app():
    return AppTest.from_file(str(APP_PATH)).run(timeout=30)


def test_authentication_ui_and_guest_mode_work_without_supabase(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "")
    monkeypatch.setenv("SUPABASE_KEY", "")
    monkeypatch.setattr(configuration, "get_streamlit_secrets", lambda: {})

    app = _run_app()

    assert not app.exception
    assert [tab.label for tab in app.tabs] == ["Login", "Register"]
    assert any("Supabase authentication is not configured" in item.value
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


def test_authentication_buttons_enable_from_streamlit_secrets(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.setattr(
        configuration,
        "get_streamlit_secrets",
        lambda: {
            "SUPABASE_URL": "https://project.example.test",
            "SUPABASE_KEY": "test-publishable-key",
        },
    )
    monkeypatch.setattr(supabase, "create_client", lambda *_args: object())

    app = _run_app()

    assert not app.exception
    buttons = {button.label: button for button in app.button}
    assert not buttons["Login"].disabled
    assert not buttons["Send Password Reset Link"].disabled
    assert not buttons["Create Account"].disabled


def test_invalid_supabase_configuration_is_sanitized_and_disables_auth(
    monkeypatch,
):
    private_marker = "must-not-appear-in-ui"
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.setattr(
        configuration,
        "get_streamlit_secrets",
        lambda: {
            "SUPABASE_URL": "not-a-valid-url",
            "SUPABASE_KEY": private_marker,
        },
    )

    def reject_client_creation(*_args):
        raise ValueError(f"Invalid Supabase URL: {private_marker}")

    monkeypatch.setattr(supabase, "create_client", reject_client_creation)

    app = _run_app()

    assert not app.exception
    assert any("Supabase settings are present but invalid" in item.value
               for item in app.error)
    assert all(
        private_marker not in item.value
        for item in [*app.error, *app.warning]
    )
    buttons = {button.label: button for button in app.button}
    assert buttons["Login"].disabled
    assert buttons["Create Account"].disabled
