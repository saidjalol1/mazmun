from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils import timezone
import os


class Document(models.Model):
    """
    Model to store PDF document metadata
    Matches front-end expected structure: {id, name, pages, status}
    """
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),  # PDF yuklandi, AI ga o'qitilishi kutilmoqda
        ('training', 'O\'qitilmoqda'),  # AI ga o'qitilmoqda
        ('ready', 'Tayyor'),  # Qidiruvga tayyor
        ('error', 'Xatolik'),  # Xatolik yuz berdi
    ]
    
    # File storage
    file = models.FileField(
        upload_to='documents/%Y/%m/%d/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        verbose_name='Fayl'
    )
    
    name = models.CharField(
        max_length=255,
        verbose_name='Fayl nomi',
        db_index=True
    )
    pages = models.IntegerField(
        default=0,
        verbose_name='Sahifalar soni'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',  # Default: AI ga o'qitilishi kutilmoqda
        verbose_name='Holat',
        db_index=True
    )
    
    # Additional metadata
    file_size = models.BigIntegerField(
        default=0,
        verbose_name='Fayl hajmi (bayt)'
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Yuklangan vaqt'
    )
    processed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Qayta ishlangan vaqt'
    )
    error_message = models.TextField(
        blank=True,
        null=True,
        verbose_name='Xatolik xabari'
    )
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Hujjat'
        verbose_name_plural = 'Hujjatlar'
    
    def __str__(self):
        return self.name
    
    def delete(self, *args, **kwargs):
        """Delete file from filesystem when model is deleted"""
        if self.file and os.path.isfile(self.file.path):
            os.remove(self.file.path)
        super().delete(*args, **kwargs)
    
    def to_dict(self):
        """
        Convert to dictionary matching front-end API format
        Returns: {id, name, pages, status}
        """
        return {
            'id': self.id,
            'name': self.name,
            'pages': self.pages,
            'status': self.status,
        }
    
    def mark_ready(self):
        """Mark document as ready for search (after AI training)"""
        self.status = 'ready'
        self.processed_at = timezone.now()
        self.save(update_fields=['status', 'processed_at'])
    
    def mark_training(self):
        """Mark document as being trained by AI"""
        self.status = 'training'
        self.save(update_fields=['status'])
    
    def mark_pending(self):
        """Mark document as pending (uploaded, waiting for AI training)"""
        self.status = 'pending'
        self.save(update_fields=['status'])
    
    def mark_error(self, error_msg):
        """Mark document as error with message"""
        self.status = 'error'
        self.error_message = error_msg
        self.processed_at = timezone.now()
        self.save(update_fields=['status', 'error_message', 'processed_at'])
    
    def index_for_search(self):
        """
        Index document for semantic search
        This will be called in background after upload
        """
        from .tasks import start_indexing
        return start_indexing(self.id)
