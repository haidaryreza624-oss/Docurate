from django.conf import settings
from django.db import models
from django.db.models import Avg
from django.core.validators import MinValueValidator, MaxValueValidator


def cover_image_upload_to(instance, filename):
    return f'covers/user_{instance.owner.id}/{filename}'


def pdf_file_upload_to(instance, filename):
    return f'documents/user_{instance.owner.id}/{filename}'


class PDFDocument(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=255)
    description = models.TextField()
    cover_image = models.ImageField(upload_to=cover_image_upload_to)
    pdf_file = models.FileField(upload_to=pdf_file_upload_to)
    created_at = models.DateTimeField(auto_now_add=True)
    downloads_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def average_rating(self):
        agg = self.ratings.aggregate(Avg('stars'))
        return agg['stars__avg'] or 0

    def rating_count(self):
        return self.ratings.count()

    @property
    def pdf_size_mb(self):
        """Return the PDF file size in megabytes (float)."""
        try:
            size = self.pdf_file.size
        except Exception:
            size = None
        if not size:
            return 0
        return round(size / (1024.0 * 1024.0), 2)


class Rating(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    document = models.ForeignKey(PDFDocument, on_delete=models.CASCADE, related_name='ratings')
    stars = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])

    class Meta:
        unique_together = ('user', 'document')

    def __str__(self):
        return f'{self.document.title} - {self.stars} by {self.user.username}'
