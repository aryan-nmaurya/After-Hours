import secrets

from django.db import migrations, models


def populate_display_tokens(apps, schema_editor):
    Room = apps.get_model("multiplayer", "Room")
    for room in Room.objects.all():
        if not room.display_token:
            room.display_token = secrets.token_urlsafe(32)
            room.save(update_fields=["display_token"])


class Migration(migrations.Migration):
    dependencies = [
        ("multiplayer", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="room",
            name="display_token",
            field=models.CharField(max_length=96, null=True),
        ),
        migrations.RunPython(populate_display_tokens, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="room",
            name="display_token",
            field=models.CharField(
                default=secrets.token_urlsafe,
                max_length=96,
                unique=True,
            ),
        ),
    ]
