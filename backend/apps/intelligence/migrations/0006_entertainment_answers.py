from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("intelligence", "0005_contentqualityevaluation_playtestfeedback")]

    operations = [
        migrations.AddField(
            model_name="playtestfeedback",
            name="entertainment_answers",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
