from django.db import migrations, models


def purge_inactive_languages(apps, schema_editor):
    localizations = apps.get_model("content", "QuestionLocalization").objects.using(
        schema_editor.connection.alias
    )
    localizations.exclude(locale="en").delete()


class Migration(migrations.Migration):
    dependencies = [("content", "0011_english_only")]

    operations = [
        migrations.RunPython(purge_inactive_languages),
        migrations.RemoveConstraint(
            model_name="questionlocalization", name="only_english_localizations_may_be_active",
        ),
        migrations.AddConstraint(
            model_name="questionlocalization",
            constraint=models.CheckConstraint(
                condition=models.Q(locale="en"), name="only_english_localizations",
            ),
        ),
    ]
