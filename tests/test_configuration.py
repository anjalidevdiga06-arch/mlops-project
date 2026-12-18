from modules.configuration import get_config_value


def test_environment_variables_override_streamlit_secrets(monkeypatch):
    monkeypatch.setenv("INTERNALIGN_TEST_VALUE", "from-env")

    value = get_config_value(
        "INTERNALIGN_TEST_VALUE",
        default="default",
        secrets={"INTERNALIGN_TEST_VALUE": "from-secrets"},
    )

    assert value == "from-env"


def test_streamlit_secrets_and_default_are_supported():
    assert get_config_value(
        "configured", secrets={"configured": "from-secrets"}
    ) == "from-secrets"
    assert get_config_value("missing", default="fallback", secrets={}) == "fallback"
