from rest_framework import serializers

from apps.accounts.models import UserAccount


class UserAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAccount
        fields = [
            "id",
            "username",
            "email",
            "display_name",
            "is_guest_account",
            "is_reviewer",
            "created_at",
        ]
        read_only_fields = ["id", "username", "is_guest_account", "is_reviewer", "created_at"]


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    display_name = serializers.CharField(max_length=80, required=False, allow_blank=False)

    def validate_email(self, value: str) -> str:
        normalized = UserAccount.objects.normalize_email(value)
        qs = UserAccount.objects.filter(email__iexact=normalized)
        user = self.context.get("current_user")
        if user and user.is_authenticated:
            qs = qs.exclude(pk=user.pk)
        if qs.exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
