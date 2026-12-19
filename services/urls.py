from django.urls import path
from . import views

app_name = "services"
urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.service_list, name="list"),
    path("services/<int:pk>/", views.service_detail, name="detail"),
    path("provider/services/", views.my_services, name="my_services"),
    path("provider/services/new/", views.service_create, name="create"),
    path("provider/services/<int:pk>/edit/", views.service_update, name="update"),
    path("provider/services/<int:pk>/delete/", views.service_delete, name="delete"),
    path("provider/profile/", views.provider_profile_edit, name="profile_edit"),
]
