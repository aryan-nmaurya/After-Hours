from django.db import migrations


def migrate_hi_prefs_to_hinglish(apps, schema_editor):
    PlayerProfile = apps.get_model("players", "PlayerProfile")
    PlayerProfile.objects.filter(preferred_locale="hi").update(preferred_locale="hinglish")

    SavedGroup = apps.get_model("groups", "SavedGroup")
    for grp in SavedGroup.objects.all():
        cfg = dict(grp.default_config or {})
        if cfg.get("locale") == "hi":
            cfg["locale"] = "hinglish"
            grp.default_config = cfg
            grp.save(update_fields=["default_config"])

    GameSession = apps.get_model("game_sessions", "GameSession")
    GameSession.objects.filter(locale="hi").update(locale="hinglish")


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0002_alter_playerprofile_preferred_locale"),
        ("groups", "0001_initial"),
        ("game_sessions", "0004_gamesession_mood_exposure_counts_and_more"),
    ]

    operations = [
        migrations.RunPython(migrate_hi_prefs_to_hinglish, migrations.RunPython.noop),
    ]
