from django.urls import path

from . import views

app_name = "access_logs"

urlpatterns = [path("", views.log_list, name="list")]
