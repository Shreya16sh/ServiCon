from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "service", "customer", "status", "scheduled_for", "price")
    list_filter = ("status",)
    search_fields = ("customer__username", "service__title", "address")
