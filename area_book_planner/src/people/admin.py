from django.contrib import admin

from .models import Person


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ["name", "gender", "age", "email", "updated_at"]
    list_filter = ["gender"]
    search_fields = ["name", "email", "notes"]
