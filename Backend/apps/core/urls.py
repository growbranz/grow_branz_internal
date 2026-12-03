from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import NotificationViewSet, AuditLogViewSet, CommonDashboard
r = DefaultRouter(); r.register("notifications", NotificationViewSet, basename="notification"); r.register("audit-logs", AuditLogViewSet, basename="auditlog")
urlpatterns = [path("dashboard/", CommonDashboard.as_view())] + r.urls
