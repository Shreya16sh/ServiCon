from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("bookings/", include("bookings.urls")),
    path("reviews/", include("reviews.urls")),
    path("ai/", include("ai.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("", include("services.urls")),
]
