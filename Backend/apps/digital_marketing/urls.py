from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views
r = DefaultRouter(); r.register("clients", views.ClientViewSet); r.register("content", views.ContentViewSet); r.register("campaigns", views.CampaignViewSet)
urlpatterns = [path("dashboard/", views.MarketingDashboard.as_view()), path("calendar/", views.CalendarView.as_view()),
               path("reports/", views.ReportView.as_view())] + r.urls
