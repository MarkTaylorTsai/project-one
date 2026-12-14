from django.contrib import admin

from .models import Category, Quest


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["title"]
    search_fields = ["title"]


@admin.register(Quest)
class QuestAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "completed", "due_date", "created_at"]
    list_filter = ["completed", "category"]
    search_fields = ["title", "description"]
    list_editable = ["completed"]
