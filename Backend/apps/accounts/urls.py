from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views
r = DefaultRouter(); r.register("users", views.UserViewSet, basename="user")
urlpatterns = [
 path("auth/me/", views.Me.as_view()), path("auth/change-password/", views.ChangePassword.as_view()),
 path("auth/forgot-password/", views.ForgotPassword.as_view()), path("auth/reset-password/", views.ResetPassword.as_view()),
 path("roles/", views.RolesView.as_view()), path("permissions/", views.PermissionsMatrixView.as_view()),
] + r.urls
