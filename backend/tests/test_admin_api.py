import pytest
from rest_framework.test import APIClient

from apps.accounts.models import UserAccount


@pytest.mark.django_db
def test_admin_coverage_matrix_and_reviewer_approval_permissions():
    regular = APIClient()
    regular.get("/api/v1/auth/me/")
    assert regular.get("/api/v1/admin/coverage-matrix/").status_code == 403

    reviewer_user = UserAccount.objects.create_user(
        username="reviewer@afterhours.test",
        email="reviewer@afterhours.test",
        password="ReviewerPassword123!",
        is_guest_account=False,
        is_reviewer=True,
    )
    rev_client = APIClient()
    rev_client.force_authenticate(user=reviewer_user)

    matrix = rev_client.get("/api/v1/admin/coverage-matrix/")
    assert matrix.status_code == 200
    assert matrix.json()["targets"]["total"] == 12000
    assert matrix.json()["targets"]["localized_total"] == 12000
    assert matrix.json()["targets"]["expansion_5k"]["total"] == 3000
    assert matrix.json()["targets"]["combined"]["total"] == 15000
    assert matrix.json()["targets"]["combined"]["localized_total"] == 15000

    intel = rev_client.get("/api/v1/admin/retrieval-metrics/")
    assert intel.status_code == 200
    assert "retrieval_metrics" in intel.json()
    assert regular.get("/api/v1/admin/retrieval-metrics/").status_code == 403
