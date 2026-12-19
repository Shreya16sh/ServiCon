from django.urls import path
from . import views

app_name = "reviews"
urlpatterns = [path("new/<int:booking_id>/", views.review_create, name="create")]
