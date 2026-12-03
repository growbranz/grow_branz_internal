from decimal import Decimal
from django.db import models
from django.utils import timezone
from apps.core.models import TimeStamped
class Customer(TimeStamped):
    name = models.CharField(max_length=200); company = models.CharField(max_length=200, blank=True)
    email = models.EmailField(unique=True); phone = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True); address = models.TextField(blank=True)
    gst_number = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=10, default="active")
    def save(self, *a, **k):
        self.email = self.email.strip().lower(); super().save(*a, **k)
class Lead(TimeStamped):
    STATUSES = ["New","Contacted","Qualified","Proposal Sent","Negotiation","Converted","Lost"]
    name = models.CharField(max_length=200); company = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True); phone = models.CharField(max_length=30, blank=True)
    service = models.CharField(max_length=100, blank=True); source = models.CharField(max_length=100, blank=True)
    estimated_budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[(s,s) for s in STATUSES], default="New", db_index=True)
    notes = models.TextField(blank=True)
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name="source_leads")
class Quotation(TimeStamped):
    STATUSES = ["Draft","Sent","Approved","Rejected","Expired"]
    number = models.CharField(max_length=30, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="quotations")
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_percent = models.DecimalField(max_digits=5, decimal_places=2, default=18)
    valid_until = models.DateField(null=True, blank=True); terms = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=[(s,s) for s in STATUSES], default="Draft", db_index=True)
    def save(self, *a, **k):
        if not self.number:
            y = timezone.now().year
            n = Quotation.objects.filter(number__startswith=f"GB-Q-{y}-").count() + 1
            self.number = f"GB-Q-{y}-{n:04d}"
        super().save(*a, **k)
    @property
    def subtotal(self): return sum((i.quantity*i.unit_price for i in self.items.all()), Decimal("0"))
    @property
    def tax_amount(self): return ((self.subtotal-self.discount)*self.tax_percent/100).quantize(Decimal("0.01"))
    @property
    def grand_total(self): return (self.subtotal-self.discount+self.tax_amount).quantize(Decimal("0.01"))
class QuotationItem(models.Model):
    quotation = models.ForeignKey(Quotation, on_delete=models.CASCADE, related_name="items")
    description = models.CharField(max_length=300)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

class Invoice(TimeStamped):
    STATUSES = ["Draft","Sent","Partially Paid","Paid","Overdue","Cancelled"]
    number = models.CharField(max_length=30, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="invoices")
    quotation = models.ForeignKey(Quotation, null=True, blank=True, on_delete=models.SET_NULL, related_name="invoices")
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_percent = models.DecimalField(max_digits=5, decimal_places=2, default=18)
    due_date = models.DateField(null=True, blank=True, db_index=True)
    status = models.CharField(max_length=15, choices=[(s,s) for s in STATUSES], default="Draft", db_index=True)
    def save(self, *a, **k):
        if not self.number:
            y = timezone.now().year
            self.number = f"GB-I-{y}-{Invoice.objects.filter(number__startswith=f'GB-I-{y}-').count()+1:04d}"
        super().save(*a, **k)
    @property
    def subtotal(self): return sum((i.quantity*i.unit_price for i in self.items.all()), Decimal("0"))
    @property
    def tax_amount(self): return ((self.subtotal-self.discount)*self.tax_percent/100).quantize(Decimal("0.01"))
    @property
    def grand_total(self): return (self.subtotal-self.discount+self.tax_amount).quantize(Decimal("0.01"))
    @property
    def amount_paid(self): return sum((p.amount for p in self.payments.all()), Decimal("0"))
    @property
    def balance(self): return self.grand_total - self.amount_paid
    def refresh_status(self):
        if self.status == "Cancelled": return
        paid = self.amount_paid
        if paid >= self.grand_total and self.grand_total > 0: self.status = "Paid"
        elif paid > 0: self.status = "Partially Paid"
        elif self.due_date and self.due_date < timezone.now().date() and self.status != "Draft": self.status = "Overdue"
        self.save(update_fields=["status","updated_at"])
class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    description = models.CharField(max_length=300)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
class Payment(TimeStamped):
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.localdate)
    method = models.CharField(max_length=30, default="bank_transfer")
    reference = models.CharField(max_length=100, blank=True)

class Contact(TimeStamped):
    name = models.CharField(max_length=200); company = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True); phone = models.CharField(max_length=30, blank=True)
    designation = models.CharField(max_length=100, blank=True); address = models.TextField(blank=True); notes = models.TextField(blank=True)
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name="contacts")
    lead = models.ForeignKey("Lead", null=True, blank=True, on_delete=models.SET_NULL, related_name="contacts")
