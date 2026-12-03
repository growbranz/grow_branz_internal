from django.db import transaction
from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import MethodNotAllowed, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.core.audit import audit
from apps.core.mixins import AuditMixin
from apps.core.permissions import ModulePermissionRequired, can_export
from .models import Customer, Lead, Quotation, Invoice, Payment, Contact
from .serializers import CustomerSerializer, LeadSerializer, QuotationSerializer, InvoiceSerializer, PaymentSerializer, ContactSerializer
from .services import crm_stats
class Base(AuditMixin, viewsets.ModelViewSet):
    module = "crm"; permission_classes = [ModulePermissionRequired]
    def extra_create_kwargs(self): return {"created_by": self.request.user}
class PdfMixin:
    doc_kind = ""
    @action(detail=True, methods=["get"], url_path="pdf")
    def pdf(self, request, pk=None):
        if not can_export(request.user, "crm"): return Response({"detail": "Export permission required."}, status=403)
        from apps.reports.documents import render_document
        obj = self.get_object()
        r = HttpResponse(render_document(self.doc_kind, obj), content_type="application/pdf")
        r["Content-Disposition"] = f'attachment; filename="{obj.number}.pdf"'; return r
class CustomerViewSet(Base):
    queryset = Customer.objects.all().order_by("-id"); serializer_class = CustomerSerializer
    search_fields = ["name","company","email"]; filterset_fields = ["status"]
    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        from apps.digital_marketing.models import MarketingClient
        c = self.get_object()
        invs = c.invoices.prefetch_related("items","payments")
        return Response({"quotations": list(c.quotations.values("id","number","status")),
          "invoices": [{"id": i.id, "number": i.number, "status": i.status, "grand_total": str(i.grand_total), "balance": str(i.balance)} for i in invs],
          "payments": list(Payment.objects.filter(invoice__customer=c).values("id","invoice__number","amount","date")),
          "marketing": list(MarketingClient.objects.filter(customer=c).values("id","package","status"))})
class ContactViewSet(Base):
    queryset = Contact.objects.all().order_by("-id"); serializer_class = ContactSerializer
    search_fields = ["name","company","email"]; filterset_fields = ["customer","lead"]
class LeadViewSet(Base):
    queryset = Lead.objects.all().order_by("-id"); serializer_class = LeadSerializer
    search_fields = ["name","company","email"]; filterset_fields = ["status","source"]
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def convert(self, request, pk=None):
        lead = Lead.objects.select_for_update().get(pk=pk)
        if lead.customer_id: raise ValidationError("Lead already converted.")
        if not lead.email: raise ValidationError("Lead needs an email to be converted.")
        cust = Customer.objects.filter(email__iexact=lead.email.strip()).first() or Customer.objects.create(
            name=lead.name, company=lead.company, email=lead.email, phone=lead.phone, created_by=request.user)
        lead.customer = cust; lead.status = "Converted"; lead.save()
        audit(request.user, "convert", "crm", "Lead", lead.pk, f"-> customer {cust.pk}")
        return Response(CustomerSerializer(cust).data, status=201)
class QuotationViewSet(PdfMixin, Base):
    doc_kind = "quotation"
    queryset = Quotation.objects.select_related("customer").prefetch_related("items").order_by("-id"); serializer_class = QuotationSerializer
    search_fields = ["number","customer__name"]; filterset_fields = ["status","customer"]
class InvoiceViewSet(PdfMixin, Base):
    doc_kind = "invoice"
    queryset = Invoice.objects.select_related("customer").prefetch_related("items","payments").order_by("-id"); serializer_class = InvoiceSerializer
    search_fields = ["number","customer__name"]; filterset_fields = ["status","customer"]
    def destroy(self, request, *a, **k):  # financial documents are cancelled, not deleted
        raise MethodNotAllowed("DELETE", detail="Cancel the invoice instead (PATCH status=Cancelled).")
class PaymentViewSet(Base):
    queryset = Payment.objects.select_related("invoice").order_by("-id"); serializer_class = PaymentSerializer
    filterset_fields = ["invoice"]; http_method_names = ["get","post","head","options"]
    @transaction.atomic
    def perform_create(self, s):
        inv = Invoice.objects.select_for_update().get(pk=s.validated_data["invoice"].pk)
        if s.validated_data["amount"] > inv.balance: raise ValidationError("Payment exceeds outstanding balance.")
        super().perform_create(s); inv.refresh_status()
class CrmDashboard(APIView):
    module = "crm"; permission_classes = [ModulePermissionRequired]
    def get(self, request): return Response(crm_stats())
