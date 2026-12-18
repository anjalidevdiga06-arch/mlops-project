import os


def get_config_value(key, default=None, secrets=None):
    if key in os.environ:
        return os.environ[key]

    if secrets is not None:
        return secrets.get(key, default)

    return default
