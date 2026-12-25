
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Owner


class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('EMS Information', {
            'fields': ('role', 'phone_number')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('EMS Information', {
            'fields': ('role', 'phone_number')
        }),
    )

    list_display = ('username', 'email', 'role', 'phone_number', 'is_staff')


admin.site.register(User, CustomUserAdmin)
admin.site.register(Owner)
