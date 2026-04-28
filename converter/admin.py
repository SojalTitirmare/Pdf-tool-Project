from django.contrib import admin
from .models import ProcessedFile

@admin.register(ProcessedFile)
class ProcessedFileAdmin(admin.ModelAdmin):
    list_display = ('original_filename', 'action', 'timestamp', 'original_size', 'result_size')
    readonly_fields = ('timestamp',)
