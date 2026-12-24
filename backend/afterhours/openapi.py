"""How the API docs describe our authentication. Web server only: the Android app has no API docs."""

from drf_spectacular.extensions import OpenApiAuthenticationExtension


class JWTBearerAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "apps.accounts.auth.JWTBearerAuthentication"
    name = "BearerJWT"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
