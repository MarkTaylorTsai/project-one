import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("quest", "0001_initial"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="category",
            options={"ordering": ["title"], "verbose_name_plural": "categories"},
        ),
        migrations.AlterModelOptions(
            name="quest",
            options={"ordering": ["completed", "due_date", "-created_at", "title"]},
        ),
        migrations.AddField(
            model_name="quest",
            name="completed",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="quest",
            name="due_date",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name="quest",
            name="category",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="quests",
                to="quest.category",
            ),
        ),
        migrations.AlterField(
            model_name="quest",
            name="created_at",
            field=models.DateField(default=django.utils.timezone.localdate, editable=False),
        ),
        migrations.AlterField(
            model_name="quest",
            name="description",
            field=models.TextField(blank=True),
        ),
    ]
