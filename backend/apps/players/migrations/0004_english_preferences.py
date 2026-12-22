from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0003_migrate_hi_preferences_to_hinglish"),
        ("content", "0011_english_only"),
    ]

    operations = [
        migrations.AlterField(
            model_name="playerprofile",
            name="preferred_locale",
            field=models.CharField(choices=[("en", "English")], default="en", max_length=16),
        ),
    ]
