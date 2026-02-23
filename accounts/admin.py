from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib import messages
from django.utils.crypto import get_random_string
from .models import User


def reset_user_password(modeladmin, request, queryset):
    """Admin action to reset user passwords to a temporary password."""
    for user in queryset:
        # Generate a random temporary password
        temp_password = get_random_string(12, allowed_chars='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%')
        user.set_password(temp_password)
        user.save()
        
        # Display the temporary password in the admin message
        messages.success(
            request,
            f'✓ Password reset for user "{user.username}". Temporary password: {temp_password}'
        )


reset_user_password.short_description = "Reset selected users' passwords to temporary password"


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    actions = [reset_user_password]
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'profile_picture')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login',), 'classes': ('collapse',)}),
    )
