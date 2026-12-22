"""Cards must be quick to read for players who use English as a second language."""

import json

import pytest

from apps.content.readability import reading_report
from apps.intelligence.agent_authoring import validate_and_import_authored_files

PLAIN = "Who is most likely to eat your fries and say sorry later?"
ORNATE = (
    "Which decadent, unhurried candlelit ritual would you spontaneously orchestrate if absolutely nobody "
    "could possibly interrupt your extraordinarily elaborate evening sanctuary this particular weekend?"
)


def test_short_everyday_question_is_plain():
    report = reading_report(PLAIN)
    assert report.level == "plain"
    assert report.words == 12
    assert report.hard_words == []


def test_long_ornate_question_needs_a_rewrite():
    report = reading_report(ORNATE)
    assert report.level == "rewrite"
    assert {"decadent", "unhurried", "candlelit"} <= set(report.hard_words)


def test_player_placeholders_count_as_one_easy_word():
    report = reading_report("{couple_1_player_1} and {couple_1_player_2}, who cooks?")
    assert report.words == 5
    assert report.level == "plain"


def test_hard_words_in_options_are_reported():
    report = reading_report("Pick one:", ["A clandestine rendezvous", "A nap"])
    assert {"clandestine", "rendezvous"} <= set(report.hard_words)


@pytest.mark.django_db
def test_importer_rejects_a_new_card_that_is_hard_to_read(tmp_path):
    card = {
        "canonical_key": "read_test_1", "game_id": "would_you_rather", "prompt_kind": "dilemma",
        "maturity_bucket": "teen", "targeting_type": "ALL_PLAYERS", "primary_mood": "funny",
        "mood_tags": ["funny"], "intensity": 2, "concept_family": "reading_test",
        "localizations": {"en": "Would you rather " + ORNATE[6:]},
        "options": {"en": ["Yes", "No"]},
    }
    path = tmp_path / "cards.jsonl"
    path.write_text(json.dumps(card), encoding="utf-8")
    summary = validate_and_import_authored_files([path], dry_run=True)
    assert summary["valid_ready_or_imported"] == 0
    assert any("plain English" in reason for f in summary["failures"] for reason in f["reasons"])
