from __future__ import annotations

import hashlib
import uuid
from datetime import timedelta

import jwt
from django.conf import settings
from django.utils import timezone
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import authentication, exceptions

from apps.accounts.models import RefreshTokenRecord, UserAccount

ACCESS_TTL = timedelta(minutes=30)
REFRESH_TTL = timedelta(days=30)


def _hash_jti(jti: str) -> str:
    return hashlib.sha256(jti.encode("utf-8")).hexdigest()


def issue_token_pair(user: UserAccount) -> dict:
    now = timezone.now()
    access_payload = {
        "sub": str(user.id),
        "type": "access",
        "is_guest": user.is_guest_account,
        "iat": int(now.timestamp()),
        "exp": int((now + ACCESS_TTL).timestamp()),
        "jti": uuid.uuid4().hex,
    }
    refresh_jti = uuid.uuid4().hex
    refresh_exp = now + REFRESH_TTL
    refresh_payload = {
        "sub": str(user.id),
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int(refresh_exp.timestamp()),
        "jti": refresh_jti,
    }
    RefreshTokenRecord.objects.create(
        user=user,
        jti_hash=_hash_jti(refresh_jti),
        expires_at=refresh_exp,
    )
    return {
        "access_token": jwt.encode(access_payload, settings.SECRET_KEY, algorithm="HS256"),
        "refresh_token": jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm="HS256"),
        "token_type": "Bearer",
        "expires_in": int(ACCESS_TTL.total_seconds()),
    }


def rotate_refresh_token(raw_refresh: str) -> dict:
    try:
        payload = jwt.decode(raw_refresh, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise exceptions.AuthenticationFailed("Invalid or expired refresh token.") from exc

    if payload.get("type") != "refresh" or not payload.get("jti"):
        raise exceptions.AuthenticationFailed("Invalid refresh token type.")

    jti_hash = _hash_jti(payload["jti"])
    record = RefreshTokenRecord.objects.filter(
        jti_hash=jti_hash,
        is_revoked=False,
        expires_at__gt=timezone.now(),
    ).select_related("user").first()
    if not record or not record.user.is_active:
        raise exceptions.AuthenticationFailed("Refresh token revoked or expired.")

    record.is_revoked = True
    record.save(update_fields=["is_revoked"])
    return issue_token_pair(record.user)


def revoke_refresh_token(raw_refresh: str) -> None:
    try:
        payload = jwt.decode(raw_refresh, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError:
        return
    if payload.get("jti"):
        RefreshTokenRecord.objects.filter(jti_hash=_hash_jti(payload["jti"])).update(
            is_revoked=True
        )


class JWTBearerAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate_header(self, request):
        return f'{self.keyword} realm="afterhours"'

    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request).decode("utf-8")
        if not auth_header or not auth_header.startswith(f"{self.keyword} "):
            return None
        raw_token = auth_header[len(self.keyword) + 1 :].strip()
        if not raw_token:
            return None
        try:
            payload = jwt.decode(raw_token, settings.SECRET_KEY, algorithms=["HS256"])
        except jwt.PyJWTError as exc:
            raise exceptions.AuthenticationFailed("Invalid or expired access token.") from exc
        if payload.get("type") != "access" or not payload.get("sub"):
            raise exceptions.AuthenticationFailed("Invalid access token.")
        user = UserAccount.objects.filter(id=payload["sub"], is_active=True).first()
        if not user:
            raise exceptions.AuthenticationFailed("User not found or inactive.")
        return (user, raw_token)


class JWTBearerAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "apps.accounts.auth.JWTBearerAuthentication"
    name = "BearerJWT"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
