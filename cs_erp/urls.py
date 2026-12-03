"""Root URL configuration for cs_erp."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("", include("accounts.urls")),
    path("api/auth/", include("accounts.api_urls")),
    path("academics/", include("academics.urls")),
    path("attendance/", include("attendance.urls")),
    path("results/", include("results.urls")),
    path("portal/", include("leave_feedback.urls")),
    path("library/", include("library.urls")),
    path("auth/", include("django.contrib.auth.urls")),
    path(settings.ADMIN_URL, admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
