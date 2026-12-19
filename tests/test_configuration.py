from streamlit.errors import StreamlitSecretNotFoundError

import modules.configuration as configuration
from modules.configuration import get_config_value


def test_environment_variables_override_streamlit_secrets(monkeypatch):
    monkeypatch.setenv("INTERNALIGN_TEST_VALUE", "from-env")

    value = get_config_value(
        "INTERNALIGN_TEST_VALUE",
        default="default",
        secrets={"INTERNALIGN_TEST_VALUE": "from-secrets"},
    )

    assert value == "from-env"


def test_blank_environment_variable_does_not_mask_streamlit_secret(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "  ")

    value = get_config_value(
        "SUPABASE_URL",
        secrets={"SUPABASE_URL": " https://project.example.test "},
    )

    assert value == "https://project.example.test"


def test_supabase_credentials_are_read_from_top_level_streamlit_secrets():
    secrets = {
        "SUPABASE_URL": "https://project.example.test",
        "SUPABASE_KEY": "test-publishable-key",
    }

    assert get_config_value("SUPABASE_URL", secrets=secrets) == (
        "https://project.example.test"
    )
    assert get_config_value("SUPABASE_KEY", secrets=secrets) == (
        "test-publishable-key"
    )


def test_missing_streamlit_secrets_are_treated_as_empty(monkeypatch):
    class MissingSecrets:
        @property
        def secrets(self):
            return self

        def get(self, key, default=None):
            raise StreamlitSecretNotFoundError("No secrets configured.")

    monkeypatch.setattr(configuration, "st", MissingSecrets())

    assert get_config_value(
        "INTERNALIGN_MISSING_VALUE",
        default="fallback",
        secrets=configuration.get_streamlit_secrets(),
    ) == "fallback"


def test_environment_variables_are_used_without_streamlit_secrets(monkeypatch):
    class MissingSecrets:
        @property
        def secrets(self):
            return self

        def get(self, key, default=None):
            raise StreamlitSecretNotFoundError("No secrets configured.")

    monkeypatch.setattr(configuration, "st", MissingSecrets())
    monkeypatch.setenv("INTERNALIGN_CONFIG_VALUE", "from-env")

    assert get_config_value(
        "INTERNALIGN_CONFIG_VALUE",
        secrets=configuration.get_streamlit_secrets(),
    ) == "from-env"


def test_streamlit_secrets_and_default_are_supported():
    assert get_config_value(
        "configured", secrets={"configured": "from-secrets"}
    ) == "from-secrets"
    assert get_config_value("missing", default="fallback", secrets={}) == "fallback"
