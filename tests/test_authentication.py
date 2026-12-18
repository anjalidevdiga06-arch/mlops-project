from modules.authentication import (
    authentication_error_message,
    clear_authenticated_session,
)


def test_logout_clears_user_specific_session_state():
    state = {
        "authenticated": True,
        "profile_loaded": True,
        "user_id": "user-id",
        "user_email": "user@example.test",
        "student_profile": {"name": "Student"},
        "applications": [{"company": "Example"}],
        "resume_text": "private resume",
        "resume_skills": ["Python"],
        "guest_mode": False,
        "pending_confirmation_email": "pending@example.test",
        "pending_confirmation_expires_at": 123,
        "password_recovery_active": True,
        "supabase_client": object(),
    }

    clear_authenticated_session(state)

    assert state["authenticated"] is False
    assert state["profile_loaded"] is False
    assert state["user_id"] is None
    assert state["user_email"] is None
    assert state["student_profile"] == {}
    assert state["applications"] == []
    assert state["resume_text"] == ""
    assert state["resume_skills"] == []
    assert state["guest_mode"] is False
    assert state["pending_confirmation_email"] is None
    assert state["pending_confirmation_expires_at"] is None
    assert state["password_recovery_active"] is False
    assert "supabase_client" not in state


def test_authentication_errors_are_actionable_and_do_not_echo_details():
    assert authentication_error_message(
        "Invalid login credentials",
        "Login",
    ) == "Email or password was rejected. Check your details and try again."

    secret_bearing_error = "request failed with private-value"
    message = authentication_error_message(secret_bearing_error, "Login")

    assert "private-value" not in message
    assert "Supabase Authentication settings" in message


def test_dns_errors_give_safe_network_guidance():
    message = authentication_error_message(
        "NameResolutionError: Failed to resolve private-project.supabase.co",
        "Login",
    )

    assert "hostname could not be resolved" in message
    assert "network/DNS settings" in message
    assert "private-project.supabase.co" not in message


def test_invalid_api_key_error_gives_safe_configuration_guidance():
    private_marker = "sb_secret_do_not_display"
    message = authentication_error_message(
        f"Invalid API key: {private_marker}",
        "Login",
    )

    assert "rejected the configured API key" in message
    assert "publishable/anon key" in message
    assert "service-role or secret key" in message
    assert private_marker not in message


def test_common_authentication_errors_have_specific_messages():
    assert "verify your email" in authentication_error_message(
        "Email not confirmed",
        "Login",
    )
    assert "already exists" in authentication_error_message(
        "User already registered",
        "Registration",
    )
    assert "Too many attempts" in authentication_error_message(
        "Too many requests",
        "Password reset",
    )
