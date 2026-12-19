from django.urls import path
from . import views

app_name = "dashboard"
urlpatterns = [
    path("customer/", views.customer_dashboard, name="customer"),
    path("provider/", views.provider_dashboard, name="provider"),
    path("admin/", views.admin_dashboard, name="admin"),
    path("reports/", views.reports, name="reports"),
    path("users/", views.users, name="users"),
    path("users/<int:pk>/toggle/", views.user_toggle, name="user_toggle"),
    path("providers/", views.providers, name="providers"),
    path("providers/<int:pk>/verify/", views.provider_verify, name="provider_verify"),
    path("categories/", views.categories, name="categories"),
    path("categories/new/", views.category_form, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_form, name="category_update"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),
    path("bookings/", views.all_bookings, name="bookings"),
    path("reviews/", views.all_reviews, name="reviews"),
    path("reviews/<int:pk>/toggle/", views.review_toggle, name="review_toggle"),
]
