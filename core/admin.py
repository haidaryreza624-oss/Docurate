from django.contrib import admin
from .models import PDFDocument, Rating


@admin.register(PDFDocument)
class PDFDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'created_at')
    search_fields = ('title', 'description', 'owner__username')


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('document', 'user', 'stars')
    list_filter = ('stars',)
