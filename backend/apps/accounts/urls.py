from django.urls import path

from apps.accounts.views import (
    DeleteAccountView,
    ExportWorkspaceView,
    LoginView,
    LogoutView,
    MeView,
    RegisterView,
    TokenIssueView,
    TokenRefreshView,
    TokenRevokeView,
)

urlpatterns = [
    path("me/", MeView.as_view(), name="auth-me"),
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("token/", TokenIssueView.as_view(), name="auth-token"),
    path("token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("token/revoke/", TokenRevokeView.as_view(), name="auth-token-revoke"),
    path("export/", ExportWorkspaceView.as_view(), name="auth-export"),
    path("account/", DeleteAccountView.as_view(), name="auth-delete"),
]
