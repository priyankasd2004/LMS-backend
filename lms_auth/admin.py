from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import EmailVerificationToken, LMSUser, PasswordResetToken


@admin.register(LMSUser)
class LMSUserAdmin(UserAdmin):
    list_display  = ("username", "email", "full_name", "role", "is_active", "email_verified", "date_joined")
    list_filter   = ("role", "is_active", "email_verified", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name")
    ordering      = ("-date_joined",)

    fieldsets = (
        (None,               {"fields": ("username", "password")}),
        ("Personal info",    {"fields": ("first_name", "last_name", "email", "bio", "profile_pic",
                                          "phone_number", "date_of_birth", "institution")}),
        ("LMS Role",         {"fields": ("role",)}),
        ("Permissions",      {"fields": ("is_active", "is_staff", "is_superuser",
                                          "email_verified", "groups", "user_permissions")}),
        ("Important dates",  {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields":  ("username", "email", "first_name", "last_name",
                        "role", "password1", "password2"),
        }),
    )


@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "token", "created_at", "expires_at")
    search_fields = ("user__username", "user__email")


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "token", "created_at", "expires_at", "is_used")
    search_fields = ("user__username",)
    list_filter   = ("is_used",)
