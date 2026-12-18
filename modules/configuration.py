import os

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def get_streamlit_secrets():
    try:
        return st.secrets
    except StreamlitSecretNotFoundError:
        return {}


def get_config_value(key, default=None, secrets=None):
    if key in os.environ:
        return os.environ[key]

    if secrets is not None:
        try:
            return secrets.get(key, default)
        except StreamlitSecretNotFoundError:
            return default

    return default
