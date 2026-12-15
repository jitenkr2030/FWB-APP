"""Project URL configuration wiring all 11 INTIMLY apps together."""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("preferences/", include("preferences.urls")),
    path("discover/", include("discovery.urls")),
    path("chat/", include("messaging.urls")),
    path("safety/", include("safety.urls")),
    path("billing/", include("billing.urls")),
    path("notifications/", include("notifications.urls")),
    path("insights/", include("ai_engine.urls")),
    path("business/", include("adminpanel.urls")),
    path("referrals/", include("growth.urls")),
    path("support/", include("support.urls")),
    path("plus/", include("plus.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
