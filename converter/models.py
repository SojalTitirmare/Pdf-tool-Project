from django.db import models

class ProcessedFile(models.Model):
    ACTION_CHOICES = [
        ('convert', 'Convert to DOCX'),
        ('compress', 'Compress PDF'),
        ('rotate', 'Rotate PDF'),
    
    ]
    original_filename = models.CharField(max_length=255)
    result_filename = models.CharField(max_length=255)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    original_size = models.BigIntegerField(null=True, blank=True)  # bytes
    result_size = models.BigIntegerField(null=True, blank=True)    # bytes
    timestamp = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.original_filename} → {self.action} @ {self.timestamp}"
