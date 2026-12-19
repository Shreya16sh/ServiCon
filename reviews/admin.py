from django.contrib import admin
from .models import Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("booking", "rating", "sentiment", "is_hidden", "created_at")
    list_filter = ("rating", "sentiment", "is_hidden")
    list_editable = ("is_hidden",)
    search_fields = ("comment",)
