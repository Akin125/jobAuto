from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenRefreshView
from apps.applications.views import (
    application_detail, application_list, change_status, dashboard, download_document, login, profile,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.urls")),
    path("api/auth/login/", login),
    path("api/auth/refresh/", TokenRefreshView.as_view()),
    path("api/applications/", application_list),
    path("api/applications/dashboard/", dashboard),
    path("api/applications/<int:pk>/", application_detail),
    path("api/applications/<int:pk>/status/", change_status),
    path("api/profile/", profile),
    path("api/applications/<int:pk>/download/<str:document_type>/", download_document),
]
