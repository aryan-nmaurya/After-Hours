"""The app has exactly one workspace: whoever is holding the phone."""

from rest_framework.authentication import BaseAuthentication

from apps.accounts.models import UserAccount


class DeviceOwnerAuthentication(BaseAuthentication):
    def authenticate(self, request):
        owner = UserAccount.objects.filter(is_guest_account=True).order_by("created_at").first()
        if owner is None:
            owner = UserAccount.objects.create_user(display_name="Host", is_guest_account=True)
        return owner, None
