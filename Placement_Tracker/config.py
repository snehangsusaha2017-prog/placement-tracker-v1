"""Application settings. Set SECRET_KEY in the environment before deployment."""

import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-development-key-change-before-deploying")
    DEBUG = os.getenv("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"}
    JSON_SORT_KEYS = False
