import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_guest_workspace_auto_provisions_and_upgrades_on_register():
    client = APIClient()

    # Auto-provision guest workspace
    me_resp = client.get("/api/v1/auth/me/")
    assert me_resp.status_code == 200
    guest_data = me_resp.json()
    assert guest_data["is_guest_account"] is True
    guest_id = guest_data["id"]

    # Create a player in guest workspace
    p_resp = client.post(
        "/api/v1/players/",
        {"display_name": "Aarav", "age": 22, "adult_verified": True},
        format="json",
    )
    assert p_resp.status_code == 201

    # Register upgrades the same workspace without losing player profiles
    reg_resp = client.post(
        "/api/v1/auth/register/",
        {
            "email": "host@afterhours.test",
            "password": "StrongPassword123!",
            "display_name": "Aarav Host",
        },
        format="json",
    )
    assert reg_resp.status_code == 200
    reg_data = reg_resp.json()
    assert reg_data["id"] == guest_id
    assert reg_data["is_guest_account"] is False
    assert reg_data["email"] == "host@afterhours.test"

    list_resp = client.get("/api/v1/players/")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1
    assert list_resp.json()[0]["display_name"] == "Aarav"


@pytest.mark.django_db
def test_minor_or_unknown_age_cannot_be_adult_verified():
    client = APIClient()
    client.get("/api/v1/auth/me/")

    teen = client.post(
        "/api/v1/players/",
        {"display_name": "Riya", "age": 16, "adult_verified": True},
        format="json",
    )
    assert teen.status_code == 201
    assert teen.json()["age_band"] == "teen"
    assert teen.json()["adult_verified"] is False

    unknown = client.post(
        "/api/v1/players/",
        {"display_name": "Mystery Guest", "adult_verified": True},
        format="json",
    )
    assert unknown.status_code == 201
    assert unknown.json()["age_band"] == "unknown"
    assert unknown.json()["adult_verified"] is False


@pytest.mark.django_db
def test_ownership_isolation_prevents_accessing_other_users_players():
    c1 = APIClient()
    c1.get("/api/v1/auth/me/")
    p1 = c1.post("/api/v1/players/", {"display_name": "Host1 Player", "age": 24}, format="json").json()

    c2 = APIClient()
    c2.get("/api/v1/auth/me/")
    resp = c2.get(f"/api/v1/players/{p1['id']}/")
    assert resp.status_code == 404


@pytest.mark.django_db
def test_bulk_relationships_canonical_pairing_and_reciprocity():
    client = APIClient()
    client.get("/api/v1/auth/me/")

    p1 = client.post("/api/v1/players/", {"display_name": "Parent", "age": 45}, format="json").json()
    p2 = client.post("/api/v1/players/", {"display_name": "Teen", "age": 16}, format="json").json()
    p3 = client.post("/api/v1/players/", {"display_name": "PartnerA", "age": 25, "adult_verified": True}, format="json").json()
    p4 = client.post("/api/v1/players/", {"display_name": "PartnerB", "age": 26, "adult_verified": True}, format="json").json()

    bulk = client.post(
        "/api/v1/relationships/bulk/",
        {
            "relationships": [
                {
                    "player_a": p1["id"],
                    "player_b": p2["id"],
                    "label_a_to_b": "parent_child",
                    "confirmation_state": "confirmed",
                },
                {
                    "player_a": p4["id"],
                    "player_b": p3["id"],
                    "label_a_to_b": "partners",
                    "confirmation_state": "unconfirmed",
                },
            ]
        },
        format="json",
    )
    assert bulk.status_code == 200
    assert len(bulk.json()) == 2

    # Updating reverse direction updates the canonical pair instead of duplicating
    bulk_update = client.post(
        "/api/v1/relationships/bulk/",
        {
            "relationships": [
                {
                    "player_a": p3["id"],
                    "player_b": p4["id"],
                    "label_a_to_b": "partners",
                    "confirmation_state": "confirmed",
                }
            ]
        },
        format="json",
    )
    assert bulk_update.status_code == 200
    all_rels = client.get("/api/v1/relationships/").json()
    assert len(all_rels) == 2


@pytest.mark.django_db
def test_saved_group_crud_and_account_export_delete_cascade():
    client = APIClient()
    client.get("/api/v1/auth/me/")

    p1 = client.post("/api/v1/players/", {"display_name": "Dev", "age": 23}, format="json").json()
    p2 = client.post("/api/v1/players/", {"display_name": "Mira", "age": 22}, format="json").json()

    grp = client.post(
        "/api/v1/groups/",
        {
            "name": "College Crew",
            "player_ids": [p1["id"], p2["id"]],
            "default_config": {"maturity_mode": "teen", "locale": "hinglish"},
        },
        format="json",
    )
    assert grp.status_code == 201
    assert len(grp.json()["players"]) == 2

    export_resp = client.get("/api/v1/auth/export/")
    assert export_resp.status_code == 200
    exported = export_resp.json()
    assert len(exported["players"]) == 2
    assert len(exported["groups"]) == 1

    del_resp = client.delete("/api/v1/auth/account/")
    assert del_resp.status_code == 204
