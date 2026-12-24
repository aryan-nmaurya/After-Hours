"""Settings for the engine inside the Android app: one local owner, no server, no network."""

from afterhours.settings import *  # noqa: F403
from afterhours.settings import INSTALLED_APPS, MIDDLEWARE, REST_FRAMEWORK

DEBUG = False
ALLOWED_HOSTS = ["device"]
ROOT_URLCONF = "afterhours.mobile_urls"
# The web server, admin site and API docs are not part of the app.
INSTALLED_APPS = [a for a in INSTALLED_APPS if a not in {"daphne", "drf_spectacular", "django.contrib.admin"}]
# Calls arrive in-process from the app itself, so browser protections (CORS, CSRF) have no subject here.
MIDDLEWARE = [m for m in MIDDLEWARE if "corsheaders" not in m and "Csrf" not in m]
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    "DEFAULT_AUTHENTICATION_CLASSES": ["afterhours.mobile_auth.DeviceOwnerAuthentication"],
    "DEFAULT_THROTTLE_CLASSES": [],
    "DEFAULT_SCHEMA_CLASS": "rest_framework.schemas.openapi.AutoSchema",
}
