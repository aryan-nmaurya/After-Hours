"""Tests for upgrading the bundled question library inside an existing Android device database."""

from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path

from afterhours.mobile import refresh_cards


def _make_sample_db(path: Path, prompt_text: str, *, include_user_data: bool = False) -> None:
    con = sqlite3.connect(path)
    cur = con.cursor()
    cur.execute(
        """
        CREATE TABLE content_questiontemplate (
            id TEXT PRIMARY KEY,
            canonical_key TEXT UNIQUE NOT NULL,
            review_status TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE content_questionlocalization (
            id TEXT PRIMARY KEY,
            template_id TEXT NOT NULL,
            locale TEXT NOT NULL,
            prompt_text TEXT NOT NULL,
            secondary_text TEXT NOT NULL,
            options_localized TEXT NOT NULL,
            is_archived INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    cur.execute(
        "INSERT INTO content_questiontemplate (id, canonical_key, review_status) VALUES (?, ?, ?)",
        ("tpl-old-uuid" if include_user_data else "tpl-new-uuid", "card_001", "approved"),
    )
    cur.execute(
        """
        INSERT INTO content_questionlocalization
        (id, template_id, locale, prompt_text, secondary_text, options_localized, is_archived)
        VALUES (?, ?, 'en', ?, '', '[]', 0)
        """,
        ("loc-old-uuid" if include_user_data else "loc-new-uuid", "tpl-old-uuid" if include_user_data else "tpl-new-uuid", prompt_text),
    )
    if include_user_data:
        cur.execute("CREATE TABLE players_playerprofile (id TEXT PRIMARY KEY, display_name TEXT NOT NULL)")
        cur.execute("INSERT INTO players_playerprofile (id, display_name) VALUES ('p1', 'Aarav')")
        cur.execute("CREATE TABLE history_questionexposure (id TEXT PRIMARY KEY, template_id TEXT NOT NULL)")
        cur.execute("INSERT INTO history_questionexposure (id, template_id) VALUES ('ex1', 'tpl-old-uuid')")
    con.commit()
    con.close()


def test_refresh_cards_updates_wording_and_preserves_user_data_and_fks(tmp_path: Path):
    device_db = tmp_path / "afterhours.sqlite3"
    new_cards_db = tmp_path / "content.sqlite3"
    _make_sample_db(device_db, "Demonstrate the mannerisms of an unconventional admirer.", include_user_data=True)
    _make_sample_db(new_cards_db, "Act like someone trying way too hard to impress their crush.", include_user_data=False)

    updated = refresh_cards(device_db, new_cards_db)
    assert updated == 1

    # Running again is a safe idempotent no-op.
    assert refresh_cards(device_db, new_cards_db) == 0

    con = sqlite3.connect(device_db)
    cur = con.cursor()
    # User data untouched
    assert cur.execute("SELECT display_name FROM players_playerprofile WHERE id='p1'").fetchone() == ("Aarav",)
    # Template UUID preserved so QuestionExposure FK remains valid
    assert cur.execute("SELECT id FROM content_questiontemplate WHERE canonical_key='card_001'").fetchone() == ("tpl-old-uuid",)
    assert cur.execute("SELECT template_id FROM history_questionexposure WHERE id='ex1'").fetchone() == ("tpl-old-uuid",)
    # Wording refreshed cleanly
    assert cur.execute("SELECT prompt_text FROM content_questionlocalization WHERE locale='en'").fetchone() == (
        "Act like someone trying way too hard to impress their crush.",
    )
    con.close()


def test_refresh_cards_works_on_real_packaged_library_copy(tmp_path: Path):
    real_asset = Path(__file__).resolve().parent.parent.parent / "frontend" / "android" / "app" / "src" / "main" / "assets" / "content.sqlite3"
    if not real_asset.exists():
        return
    device_db = tmp_path / "device.sqlite3"
    shutil.copy2(real_asset, device_db)
    # Tamper one card to simulate old v1.0.2 wording.
    con = sqlite3.connect(device_db)
    cur = con.cursor()
    cur.execute("SELECT id, prompt_text FROM content_questionlocalization WHERE locale='en' AND is_archived=0 LIMIT 1")
    loc_id, original = cur.fetchone()
    cur.execute("UPDATE content_questionlocalization SET prompt_text = ? WHERE id = ?", ("Old complex wording test", loc_id))
    con.commit()
    con.close()

    assert refresh_cards(device_db, real_asset) == 1
    con = sqlite3.connect(device_db)
    restored = con.execute("SELECT prompt_text FROM content_questionlocalization WHERE id = ?", (loc_id,)).fetchone()[0]
    con.close()
    assert restored == original
