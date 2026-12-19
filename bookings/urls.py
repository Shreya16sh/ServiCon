from django.urls import path
from . import views

app_name = "bookings"
urlpatterns = [
    path("new/<int:service_id>/", views.booking_create, name="create"),
    path("mine/", views.my_bookings, name="mine"),
    path("requests/", views.provider_requests, name="requests"),
    path("<int:pk>/", views.booking_detail, name="detail"),
    path("<int:pk>/cancel/", views.booking_cancel, name="cancel"),
    path("<int:pk>/action/", views.provider_action, name="action"),
]
