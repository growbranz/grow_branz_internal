from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import VIEWS, Dashboard
r = DefaultRouter()
for k, v in VIEWS.items(): r.register(k, v, basename=k)
urlpatterns = [path("dashboard/", Dashboard.as_view())] + r.urls
