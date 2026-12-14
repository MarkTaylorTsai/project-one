from django.db import models
from django.utils import timezone


class Category(models.Model):
    title = models.CharField(max_length=150)

    class Meta:
        ordering = ["title"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.title


class Quest(models.Model):
    """A task or goal to plan and track, grouped by category."""

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, related_name="quests", on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateField(default=timezone.localdate, editable=False)

    class Meta:
        ordering = ["completed", "due_date", "-created_at", "title"]

    def __str__(self):
        return self.title
