import django.core.validators
import django.utils.timezone
from django.db import migrations, models

GENDER_CHOICES = {"male", "female", "other"}


def clean_existing_rows(apps, schema_editor):
    """Make old rows fit the new field rules before the columns change.

    The old gender field was free text with the placeholder default
    "Your gender"; values that match a choice in any letter case are kept
    (in lower case) and anything that is not one of the new choices is cleared.
    Ages are clamped to the new 0-150 range.
    """
    Person = apps.get_model("people", "Person")
    for value in GENDER_CHOICES:
        Person.objects.filter(gender__iexact=value).update(gender=value)
    Person.objects.exclude(gender__in=GENDER_CHOICES).update(gender="")
    Person.objects.filter(age__lt=0).update(age=0)
    Person.objects.filter(age__gt=150).update(age=150)


class Migration(migrations.Migration):

    dependencies = [
        ("people", "0002_alter_myuser_gender"),
    ]

    operations = [
        migrations.RenameModel(old_name="MyUser", new_name="Person"),
        migrations.RunPython(clean_existing_rows, migrations.RunPython.noop),
        migrations.AlterModelOptions(
            name="person",
            options={"ordering": ["name"], "verbose_name_plural": "people"},
        ),
        migrations.AlterField(
            model_name="person",
            name="name",
            field=models.CharField(max_length=100),
        ),
        migrations.AlterField(
            model_name="person",
            name="gender",
            field=models.CharField(
                blank=True,
                choices=[("male", "Male"), ("female", "Female"), ("other", "Other")],
                max_length=20,
            ),
        ),
        migrations.AlterField(
            model_name="person",
            name="age",
            field=models.PositiveSmallIntegerField(
                validators=[django.core.validators.MaxValueValidator(150)]
            ),
        ),
        migrations.AddField(
            model_name="person",
            name="notes",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="person",
            name="created_at",
            field=models.DateTimeField(auto_now_add=True, default=django.utils.timezone.now),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="person",
            name="updated_at",
            field=models.DateTimeField(auto_now=True),
        ),
    ]
