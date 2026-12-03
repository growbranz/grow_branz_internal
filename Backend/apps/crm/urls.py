from rest_framework.routers import DefaultRouter
from . import views
r = DefaultRouter()
r.register("customers", views.CustomerViewSet); r.register("leads", views.LeadViewSet); r.register("quotations", views.QuotationViewSet)
r.register('invoices', views.InvoiceViewSet); r.register('payments', views.PaymentViewSet)
r.register('contacts', views.ContactViewSet)
from django.urls import path
urlpatterns = [path('dashboard/', views.CrmDashboard.as_view())] + r.urls
