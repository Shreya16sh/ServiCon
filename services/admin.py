from django.contrib import admin
from .models import Category, ProviderProfile, Service

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(ProviderProfile)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ("business_name", "user", "city", "is_verified")
    list_filter = ("is_verified", "city")
    search_fields = ("business_name", "user__username")

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "provider", "category", "price", "is_available")
    list_filter = ("category", "is_available")
    search_fields = ("title", "description")
