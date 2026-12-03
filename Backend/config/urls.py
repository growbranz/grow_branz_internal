from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from apps.accounts.views import LoginView
urlpatterns = [
 path("admin/", admin.site.urls),
 path("api/auth/login/", LoginView.as_view()),
 path("api/auth/refresh/", TokenRefreshView.as_view()),
 path("api/", include("apps.accounts.urls")),
 path("api/", include("apps.core.urls")),
 path("api/", include("apps.reports.urls")),
 path("api/crm/", include("apps.crm.urls")),
 path("api/personal/", include("apps.personal.urls")),
 path("api/marketing/", include("apps.digital_marketing.urls")),
 path("api/schema/", SpectacularSwaggerView.as_view(url_name="schema") if False else SpectacularAPIView.as_view(), name="schema"),
 path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema")),
]
