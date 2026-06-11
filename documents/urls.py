from django.urls import path

from . import views

app_name = "documents"

urlpatterns = [
    path("", views.document_list, name="list"),
    path("upload/", views.document_create, name="upload"),
    path("<int:pk>/view/", views.admin_document_detail, name="admin_document_detail"),
    path("<int:pk>/inline/", views.admin_secure_inline_view, name="admin_secure_inline"),
    path("<int:pk>/download/", views.admin_secure_download, name="admin_secure_download"),
    path("<int:pk>/edit-text/", views.admin_edit_text_document, name="admin_edit_text_document"),
    path("<int:pk>/office/", views.admin_onlyoffice_editor, name="admin_onlyoffice_editor"),
    path("<int:pk>/edit/", views.document_update, name="edit"),
    path("<int:pk>/delete/", views.document_delete, name="delete"),
    path("portal/", views.employee_dashboard, name="employee_dashboard"),
    path("portal/documents/", views.employee_documents, name="employee_documents"),
    path("portal/settings/", views.employee_settings, name="employee_settings"),
    path("portal/documents/<int:pk>/", views.employee_document_detail, name="employee_document_detail"),
    path("portal/documents/<int:pk>/inline/", views.secure_inline_view, name="secure_inline"),
    path("portal/documents/<int:pk>/edit-text/", views.edit_text_document, name="edit_text_document"),
    path("portal/documents/<int:pk>/office/", views.onlyoffice_editor, name="onlyoffice_editor"),
    path("portal/documents/<int:pk>/download/", views.secure_download, name="secure_download"),
    path("onlyoffice/file/<path:token>/", views.onlyoffice_file, name="onlyoffice_file"),
    path("onlyoffice/callback/<path:token>/", views.onlyoffice_callback, name="onlyoffice_callback"),
]
