from django.db import migrations


def create_postgres_gin_indexes(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    with schema_editor.connection.cursor() as cursor:
        for col in ("mood_tags", "topic_tags", "allowed_relationships", "prohibited_relationships"):
            cursor.execute(
                f"CREATE INDEX IF NOT EXISTS idx_qt_{col}_gin "
                f"ON content_questiontemplate USING GIN ({col});"
            )


def drop_postgres_gin_indexes(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    with schema_editor.connection.cursor() as cursor:
        for col in ("mood_tags", "topic_tags", "allowed_relationships", "prohibited_relationships"):
            cursor.execute(f"DROP INDEX IF EXISTS idx_qt_{col}_gin;")


class Migration(migrations.Migration):
    dependencies = [
        ("content", "0002_questiontemplate_adult_category_and_more"),
    ]

    operations = [
        migrations.RunPython(create_postgres_gin_indexes, drop_postgres_gin_indexes),
    ]
