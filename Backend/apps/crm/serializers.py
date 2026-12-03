from rest_framework import serializers
from .models import Customer, Lead, Quotation, QuotationItem
class CustomerSerializer(serializers.ModelSerializer):
    class Meta: model = Customer; fields = "__all__"; read_only_fields = ["created_by"]
    def validate_email(self, v):
        qs = Customer.objects.filter(email__iexact=v.strip())
        if self.instance: qs = qs.exclude(pk=self.instance.pk)
        if qs.exists(): raise serializers.ValidationError("A customer with this email already exists.")
        return v
class LeadSerializer(serializers.ModelSerializer):
    class Meta: model = Lead; fields = "__all__"; read_only_fields = ["created_by","customer"]
class ItemSerializer(serializers.ModelSerializer):
    class Meta: model = QuotationItem; fields = ["id","description","quantity","unit_price"]
class QuotationSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    items = ItemSerializer(many=True)
    subtotal = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    tax_amount = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    grand_total = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    class Meta:
        model = Quotation
        fields = ["id","number","customer","customer_name","discount","tax_percent","valid_until","terms","status","items","subtotal","tax_amount","grand_total"]
        read_only_fields = ["number"]
    def create(self, data):
        items = data.pop("items"); q = Quotation.objects.create(**data)
        QuotationItem.objects.bulk_create([QuotationItem(quotation=q, **i) for i in items]); return q
    def update(self, inst, data):
        items = data.pop("items", None)
        for k, v in data.items(): setattr(inst, k, v)
        inst.save()
        if items is not None:
            inst.items.all().delete()
            QuotationItem.objects.bulk_create([QuotationItem(quotation=inst, **i) for i in items])
        return inst

from django.db import transaction
from .models import Invoice, InvoiceItem, Payment
class InvoiceSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    items = ItemSerializer(many=True)
    for _f in ("subtotal","tax_amount","grand_total","amount_paid","balance"):
        locals()[_f] = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    class Meta:
        model = Invoice
        fields = ["id","number","customer","customer_name","quotation","discount","tax_percent","due_date","status","items","subtotal","tax_amount","grand_total","amount_paid","balance"]
        read_only_fields = ["number"]
    @transaction.atomic
    def create(self, data):
        items = data.pop("items"); inv = Invoice.objects.create(**data)
        InvoiceItem.objects.bulk_create([InvoiceItem(invoice=inv, **i) for i in items]); return inv
    @transaction.atomic
    def update(self, inst, data):
        if inst.payments.exists() and "items" in data:
            raise serializers.ValidationError("Items cannot be changed after payments are recorded.")
        items = data.pop("items", None)
        for k, v in data.items(): setattr(inst, k, v)
        inst.save()
        if items is not None:
            inst.items.all().delete()
            InvoiceItem.objects.bulk_create([InvoiceItem(invoice=inst, **i) for i in items])
        return inst
class PaymentSerializer(serializers.ModelSerializer):
    invoice_number = serializers.CharField(source="invoice.number", read_only=True)
    class Meta: model = Payment; fields = "__all__"; read_only_fields = ["created_by"]
    def validate(self, d):
        inv = d["invoice"]
        if inv.status in ("Cancelled", "Draft"): raise serializers.ValidationError("Payments cannot be recorded on a Draft or Cancelled invoice.")
        if d["amount"] <= 0: raise serializers.ValidationError("Amount must be positive.")
        if d["amount"] > inv.balance: raise serializers.ValidationError("Payment exceeds outstanding balance.")
        return d

from .models import Contact
class ContactSerializer(serializers.ModelSerializer):
    class Meta: model = Contact; fields = "__all__"; read_only_fields = ["created_by"]
