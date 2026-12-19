import os

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def get_streamlit_secrets():
    try:
        return st.secrets
    except StreamlitSecretNotFoundError:
        return {}


def get_config_value(key, default=None, secrets=None):
    environment_value = os.environ.get(key)
    if environment_value and environment_value.strip():
        return environment_value.strip()

    if secrets is not None:
        try:
            secret_value = secrets.get(key)
        except StreamlitSecretNotFoundError:
            return default

        if isinstance(secret_value, str):
            secret_value = secret_value.strip()
        if secret_value:
            return secret_value

    return default
