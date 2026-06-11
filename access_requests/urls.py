from django.urls import path

from . import views

app_name = "access_requests"

urlpatterns = [
    path("", views.request_list, name="list"),
    path("<int:pk>/approve/", views.approve_request, name="approve"),
    path("<int:pk>/reject/", views.reject_request, name="reject"),
    path("portal/document/<int:document_id>/request/", views.employee_request_access, name="employee_request"),
    path("portal/my-requests/", views.my_requests, name="my_requests"),
]
