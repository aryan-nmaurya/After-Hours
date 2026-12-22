from django.db import migrations, models


def migrate_to_english(apps, schema_editor):
    db = schema_editor.connection.alias
    Localizations = apps.get_model("content", "QuestionLocalization")
    Players = apps.get_model("players", "PlayerProfile")
    Groups = apps.get_model("groups", "SavedGroup")
    Sessions = apps.get_model("game_sessions", "GameSession")
    Rounds = apps.get_model("game_sessions", "GameRound")

    Localizations.objects.using(db).exclude(locale="en").update(is_archived=True)
    Players.objects.using(db).exclude(preferred_locale="en").update(preferred_locale="en")
    for group in Groups.objects.using(db).all().iterator():
        config = group.default_config
        if isinstance(config, dict) and "locale" in config and config["locale"] != "en":
            config["locale"] = "en"
            group.save(using=db, update_fields=["default_config"])

    legacy = Sessions.objects.using(db).exclude(locale="en")
    for round_obj in Rounds.objects.using(db).filter(session__in=legacy).iterator():
        if round_obj.rendered_payload or round_obj.public_state.get("prompt"):
            round_obj.rendered_payload = {
                "prompt_text": "This card was retired. Skip to continue in English.",
                "retired_language": True,
            }
            round_obj.public_state = {"prompt": round_obj.rendered_payload}
            round_obj.private_state = {}
            round_obj.deadline_at = None
            round_obj.save(using=db, update_fields=[
                "rendered_payload", "public_state", "private_state", "deadline_at",
            ])

    for session in Sessions.objects.using(db).all().iterator():
        changed = session.locale != "en" or "locale" in session.configuration
        if changed:
            session.locale = "en"
            session.configuration.pop("locale", None)
            session.state_revision += 1
            session.save(using=db, update_fields=["locale", "configuration", "state_revision"])


class Migration(migrations.Migration):
    dependencies = [
        ("content", "0010_alter_questiontemplate_provenance"),
        ("players", "0003_migrate_hi_preferences_to_hinglish"),
        ("groups", "0001_initial"),
        ("game_sessions", "0004_gamesession_mood_exposure_counts_and_more"),
    ]

    operations = [
        migrations.RunPython(migrate_to_english),
        migrations.AddConstraint(
            model_name="questionlocalization",
            constraint=models.CheckConstraint(
                condition=models.Q(locale="en") | models.Q(is_archived=True),
                name="only_english_localizations_may_be_active",
            ),
        ),
    ]
