from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    # UserAdmin hashes passwords and shows the password-change form; a plain
    # ModelAdmin would save whatever is typed into the password field as-is.
    list_display = ["username", "email", "first_name", "last_name", "is_staff"]
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("username", "email", "password1", "password2"),
            },
        ),
    )
