"""Pick settings with DJANGO_ENV = development (default) | testing | production."""
from decouple import config

_env = config("DJANGO_ENV", default="development")

if _env == "production":
    from .production import *  # noqa
elif _env == "testing":
    from .testing import *  # noqa
else:
    from .development import *  # noqa
