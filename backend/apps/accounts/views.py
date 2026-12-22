from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.db import transaction
from django.middleware.csrf import get_token
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.auth import issue_token_pair, revoke_refresh_token, rotate_refresh_token
from apps.accounts.models import UserAccount
from apps.accounts.serializers import LoginSerializer, RegisterSerializer, UserAccountSerializer


class MeView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        if not request.user.is_authenticated:
            guest = UserAccount.objects.create_user(
                display_name="Party Host",
                is_guest_account=True,
            )
            login(request, guest)
        get_token(request)
        return Response(UserAccountSerializer(request.user).data)


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(
            data=request.data,
            context={"current_user": request.user},
        )
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]
        display_name = serializer.validated_data.get("display_name")

        if request.user.is_authenticated and request.user.is_guest_account:
            user = request.user
            user.email = email
            user.username = email
            if display_name:
                user.display_name = display_name
            user.is_guest_account = False
            user.set_password(password)
            user.save()
            update_session_auth_hash(request, user)
        else:
            user = UserAccount.objects.create_user(
                username=email,
                email=email,
                password=password,
                display_name=display_name or email.split("@")[0],
                is_guest_account=False,
            )
            login(request, user)

        get_token(request)
        return Response(UserAccountSerializer(user).data)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = UserAccount.objects.normalize_email(serializer.validated_data["email"])
        password = serializer.validated_data["password"]

        target = UserAccount.objects.filter(email__iexact=email, is_active=True).first()
        if not target:
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        user = authenticate(request, username=target.username, password=password)
        if not user:
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        login(request, user)
        get_token(request)
        return Response(UserAccountSerializer(user).data)


class LogoutView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        logout(request)
        return Response({"ok": True})


class ExportWorkspaceView(APIView):
    def get(self, request):
        from apps.groups.serializers import SavedGroupSerializer
        from apps.players.serializers import PlayerProfileSerializer
        from apps.relationships.serializers import PlayerRelationshipSerializer

        players = request.user.player_profiles.filter(is_archived=False)
        relationships = request.user.relationships.all()
        groups = request.user.saved_groups.filter(is_archived=False)

        sessions = []
        if hasattr(request.user, "game_sessions"):
            sessions = [
                {
                    "id": str(s.id),
                    "status": s.status,
                    "maturity_mode": s.maturity_mode,
                    "locale": s.locale,
                    "rotation_mode": s.rotation_mode,
                    "current_round_number": s.current_round_number,
                    "started_at": s.started_at.isoformat() if s.started_at else None,
                    "completed_at": s.completed_at.isoformat() if s.completed_at else None,
                }
                for s in request.user.game_sessions.all()
            ]

        return Response(
            {
                "account": UserAccountSerializer(request.user).data,
                "players": PlayerProfileSerializer(players, many=True).data,
                "relationships": PlayerRelationshipSerializer(relationships, many=True).data,
                "groups": SavedGroupSerializer(groups, many=True).data,
                "sessions": sessions,
            }
        )


class DeleteAccountView(APIView):
    def delete(self, request):
        user = request.user
        with transaction.atomic():
            logout(request)
            user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TokenIssueView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        if request.data.get("guest"):
            display_name = str(request.data.get("display_name", "Mobile Guest")).strip()[:80]
            user = UserAccount.objects.create_user(
                display_name=display_name or "Mobile Guest",
                is_guest_account=True,
            )
            return Response({**issue_token_pair(user), "user": UserAccountSerializer(user).data})

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = UserAccount.objects.normalize_email(serializer.validated_data["email"])
        password = serializer.validated_data["password"]
        target = UserAccount.objects.filter(email__iexact=email, is_active=True).first()
        if not target:
            return Response({"detail": "Invalid email or password."}, status=status.HTTP_401_UNAUTHORIZED)
        user = authenticate(request, username=target.username, password=password)
        if not user:
            return Response({"detail": "Invalid email or password."}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({**issue_token_pair(user), "user": UserAccountSerializer(user).data})


class TokenRefreshView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        raw_refresh = str(request.data.get("refresh_token", "")).strip()
        if not raw_refresh:
            return Response({"detail": "refresh_token is required."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(rotate_refresh_token(raw_refresh))


class TokenRevokeView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        raw_refresh = str(request.data.get("refresh_token", "")).strip()
        if raw_refresh:
            revoke_refresh_token(raw_refresh)
        return Response({"ok": True})
