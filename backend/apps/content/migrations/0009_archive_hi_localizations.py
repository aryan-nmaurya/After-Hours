from django.db import migrations


def archive_hindi_localizations(apps, schema_editor):
    QuestionLocalization = apps.get_model("content", "QuestionLocalization")
    QuestionLocalization.objects.filter(locale="hi").update(
        is_archived=True,
        review_status="retired",
    )


class Migration(migrations.Migration):
    dependencies = [
        ("content", "0008_questionlocalization_is_archived"),
    ]

    operations = [
        migrations.RunPython(archive_hindi_localizations, migrations.RunPython.noop),
    ]
