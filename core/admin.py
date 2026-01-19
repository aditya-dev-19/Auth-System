from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """
    Admin interface for User model
    Shows encrypted data as-is
    """
    list_display = ['id', 'get_username_preview', 'get_email_preview', 'date_joined', 'last_login', 'is_active']
    list_filter = ['is_active', 'date_joined']
    search_fields = ['username_encrypted', 'email_encrypted']
    readonly_fields = [
        'id', 'username_encrypted', 'email_encrypted', 
        'password_encrypted', 'substitution_key_encrypted', 'transposition_key_encrypted', 'password_aes_key_encrypted',
        'date_joined', 'last_login'
    ]
    
    fieldsets = (
        ('User Info', {
            'fields': ('id', 'is_active')
        }),
        ('Encrypted Data', {
            'fields': ('username_encrypted', 'email_encrypted', 'password_encrypted', 'substitution_key_encrypted', 'transposition_key_encrypted', 'password_aes_key_encrypted'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('date_joined', 'last_login')
        }),
    )
    
    def get_username_preview(self, obj):
        """Show first 40 chars of encrypted username"""
        return f"{obj.username_encrypted[:40]}..." if len(obj.username_encrypted) > 40 else obj.username_encrypted
    get_username_preview.short_description = 'Encrypted Username'
    
    def get_email_preview(self, obj):
        """Show first 40 chars of encrypted email"""
        return f"{obj.email_encrypted[:40]}..." if len(obj.email_encrypted) > 40 else obj.email_encrypted
    get_email_preview.short_description = 'Encrypted Email'
    
    def has_add_permission(self, request):
        """Disable adding users through admin - use registration form instead"""
        return False
