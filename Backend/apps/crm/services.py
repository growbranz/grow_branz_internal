from datetime import date
from decimal import Decimal
from django.db.models import Sum
from .models import Lead, Customer, Quotation, Invoice, Payment
q2 = lambda v: Decimal(v or 0).quantize(Decimal("0.01"))
def crm_stats():
    today = date.today(); L = Lead.objects
    pend = sum((i.balance for i in Invoice.objects.exclude(status__in=["Cancelled","Paid","Draft"]).prefetch_related("items","payments")), Decimal("0"))
    months = []
    y, m = today.year, today.month
    for _ in range(6):
        months.append((y, m)); m -= 1
        if m == 0: y, m = y - 1, 12
    rev = [{"label": f"{yy}-{mm:02d}", "value": float(q2(Payment.objects.filter(date__year=yy, date__month=mm).aggregate(t=Sum("amount"))["t"]))} for yy, mm in reversed(months)]
    return {"total_leads": L.count(), "new_leads": L.filter(status="New").count(), "contacted_leads": L.filter(status="Contacted").count(),
      "qualified_leads": L.filter(status="Qualified").count(), "converted_leads": L.filter(status="Converted").count(),
      "total_customers": Customer.objects.count(), "total_quotations": Quotation.objects.count(),
      "approved_quotations": Quotation.objects.filter(status="Approved").count(), "total_invoices": Invoice.objects.count(),
      "pending_payments": q2(pend), "monthly_revenue": q2(Payment.objects.filter(date__year=today.year, date__month=today.month).aggregate(t=Sum("amount"))["t"]),
      "revenue_by_month": rev, "leads_by_status": [{"label": s, "value": L.filter(status=s).count()} for s in Lead.STATUSES]}
