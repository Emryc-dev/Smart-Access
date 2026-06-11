from django.urls import path

from . import views

app_name = "face_auth"

urlpatterns = [
    path("", views.face_login, name="login"),
    path("welcome/", views.welcome, name="welcome"),
    path("scan/", views.face_scan, name="scan"),
    path("employee/logout/", views.employee_logout, name="employee_logout"),
]
