# api_core/admin.py
from django.contrib import admin
from .models import HCTIUser, Course, OTPToken

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # What columns show up on the summary dashboard list view
    list_display = ('title', 'id', 'total_weeks', 'is_active', 'created_at')
    # Search bar targets
    search_fields = ('title', 'slug')
    # Right-sidebar filtering panels
    list_filter = ('is_active',)
    prepopulated_fields = {'slug': ('title',)} # Auto-builds slugs as you type names

@admin.register(HCTIUser)
class HCTIUserAdmin(admin.ModelAdmin):
    list_display = ('surname', 'firstname', 'email', 'id', 'user_type', 'is_verified', 'created_at')
    search_fields = ('surname', 'firstname', 'email', 'id')
    list_filter = ('user_type', 'is_verified', 'gender', 'country', 'state')
    # Organize fields cleanly when editing a specific user record row
    fieldsets = (
        ('Core Personal Identity', {'fields': ('surname', 'firstname', 'lastname', 'email', 'age', 'gender', 'marital_status')}),
        ('Geographic Demographics Location Matrix', {'fields': ('country', 'state', 'town')}),
        ('System Access Authorizations', {'fields': ('user_type', 'is_verified', 'password_hash', 'profile_picture')}),
    )
    readonly_fields = ('id', 'created_at')

@admin.register(OTPToken)
class OTPTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'token_code', 'id', 'is_used', 'created_at', 'expires_at')
    search_fields = ('user__email', 'token_code')
    list_filter = ('is_used', 'created_at')