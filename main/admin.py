from django.contrib import admin
from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """
    Admin interface for Document model
    """
    list_display = ['name', 'pages', 'status', 'file_size_display', 'uploaded_at']
    list_filter = ['status', 'uploaded_at']
    search_fields = ['name']
    readonly_fields = ['uploaded_at', 'processed_at', 'file_size']
    
    fieldsets = (
        ('Fayl Ma\'lumotlari', {
            'fields': ('file', 'name', 'pages', 'file_size')
        }),
        ('Holat', {
            'fields': ('status', 'error_message')
        }),
        ('Vaqt', {
            'fields': ('uploaded_at', 'processed_at')
        }),
    )
    
    def file_size_display(self, obj):
        """Display file size in human-readable format"""
        size = obj.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    file_size_display.short_description = 'Fayl hajmi'
