def clear_authenticated_session(session_state):
    session_state["authenticated"] = False
    session_state["profile_loaded"] = False
    session_state["user_id"] = None
    session_state["user_email"] = None
    session_state["student_profile"] = {}
    session_state["applications"] = []
    session_state["resume_text"] = ""
    session_state["resume_skills"] = []
    session_state["guest_mode"] = False
    session_state["pending_confirmation_email"] = None
    session_state["pending_confirmation_expires_at"] = None
    session_state["password_recovery_active"] = False
    session_state["password_recovery_error"] = None
    session_state.pop("email_confirmation_notice", None)
    session_state.pop("email_confirmation_error", None)
    session_state.pop("supabase_client", None)


def authentication_error_message(error, action):
    message = str(error).casefold()

    if "invalid api key" in message or "invalid api_key" in message:
        return (
            f"{action} failed because Supabase rejected the configured API "
            "key. Verify SUPABASE_KEY is the publishable/anon key for this "
            "project; never use a service-role or secret key in the app."
        )
    if any(
        marker in message
        for marker in (
            "getaddrinfo failed",
            "name resolution",
            "nameresolutionerror",
            "failed to resolve",
        )
    ):
        return (
            f"{action} failed because Supabase's hostname could not be "
            "resolved. Verify SUPABASE_URL, project status, and your "
            "network/DNS settings, then try again."
        )
    if "invalid login credentials" in message:
        return "Email or password was rejected. Check your details and try again."
    if "email not confirmed" in message:
        return "Please verify your email using the confirmation link before continuing."
    if "user already registered" in message or "already registered" in message:
        return "An account already exists for this email. Please log in instead."
    if "invalid email" in message:
        return "Enter a valid email address and try again."
    if "rate limit" in message or "too many requests" in message:
        return "Too many attempts. Wait a few minutes before trying again."

    return (
        f"{action} failed. Check your connection and Supabase "
        "Authentication settings, then try again."
    )
