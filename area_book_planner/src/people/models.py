from django.core.validators import MaxValueValidator
from django.db import models
from django.urls import reverse


class Person(models.Model):
    """Someone recorded in the area book."""

    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"

    name = models.CharField(max_length=100)
    gender = models.CharField(max_length=20, choices=Gender.choices, blank=True)
    age = models.PositiveSmallIntegerField(validators=[MaxValueValidator(150)])
    email = models.EmailField(unique=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "people"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("people:edit", args=[self.pk])
