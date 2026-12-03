"""Report definitions. Each fn(user, params) -> {title, headers, rows, footer}. Personal reports are scoped to the requesting user."""
from datetime import date
from decimal import Decimal
from django.db.models import Sum
from apps.personal import models as pm
from apps.crm.models import Lead, Customer, Quotation, Invoice, Payment
from apps.digital_marketing.models import ContentItem, Campaign, MarketingClient
from apps.digital_marketing.services import monthly_report
f = float
def _ym(p):
    m = p.get("month")
    if not m: return None
    y, mo = m.split("-"); return int(y), int(mo)
def _bymonth(qs, field, p):
    ym = _ym(p)
    if ym: return qs.filter(**{f"{field}__year": ym[0], f"{field}__month": ym[1]})
    if p.get("year"): return qs.filter(**{f"{field}__year": int(p["year"])})
    return qs
def _eq(qs, p, *keys):
    for k in keys:
        if p.get(k): qs = qs.filter(**{k: p[k]})
    return qs
def R(title, headers, rows, footer=None): return {"title": title, "headers": headers, "rows": rows, "footer": footer or []}

def personal_expenses(u, p):
    qs = _eq(_bymonth(pm.Transaction.objects.filter(owner=u), "date", p), p, "kind", "category").order_by("date")
    inc = sum((t.amount for t in qs if t.kind == "income"), Decimal(0)); exp = sum((t.amount for t in qs if t.kind == "expense"), Decimal(0))
    return R("Income & Expense Report", ["Date","Type","Category","Amount","Description"], [[str(t.date), t.kind, t.category, f(t.amount), t.description] for t in qs],
             [["","","Total income", f(inc), ""], ["","","Total expense", f(exp), ""], ["","","Net", f(inc - exp), ""]])
def personal_goals(u, p):
    rows = [["Goal", g.title, f"{g.start_date or ''} - {g.target_date or ''}", g.progress, g.status] for g in pm.Goal.objects.filter(owner=u)]
    rows += [["Yearly", g.title, str(g.year), g.progress, g.status] for g in pm.YearlyGoal.objects.filter(owner=u)]
    rows += [["Monthly", g.title, f"{g.year}-{g.month:02d}", g.progress, g.status] for g in pm.MonthlyGoal.objects.filter(owner=u)]
    return R("Goals Report", ["Type","Title","Period","Progress %","Status"], rows)
def personal_tasks(u, p):
    qs = _eq(_bymonth(pm.WeeklyTask.objects.filter(owner=u), "date", p), p, "status").order_by("date")
    return R("Weekly Tasks Report", ["Date","Title","Priority","Status"], [[str(t.date), t.title, t.priority, t.status] for t in qs],
             [["","","Completed", qs.filter(status="Completed").count()], ["","","Total", qs.count()]])
def personal_jobs(u, p):
    qs = _eq(pm.JobApplication.objects.filter(owner=u), p, "status")
    return R("Job Applications Report", ["Company","Title","Status","Applied","Follow-up","Interview"],
             [[j.company, j.title, j.status, str(j.applied_date or ""), str(j.follow_up_date or ""), str(j.interview_date or "")] for j in qs])
def crm_leads(u, p):
    qs = _eq(Lead.objects.all(), p, "status")
    return R("Lead Report", ["Name","Company","Email","Status","Source","Budget","Follow-up"], [[l.name, l.company, l.email, l.status, l.source, f(l.estimated_budget or 0), str(l.follow_up_date or "")] for l in qs], [["","","","","Total", qs.count(), ""]])
def crm_customers(u, p):
    qs = _eq(Customer.objects.all(), p, "status")
    return R("Customer Report", ["Name","Company","Email","Phone","Status"], [[c.name, c.company, c.email, c.phone, c.status] for c in qs])
def crm_quotations(u, p):
    qs = _eq(_bymonth(Quotation.objects.select_related("customer").prefetch_related("items"), "created_at", p), p, "status")
    tot = sum((q.grand_total for q in qs), Decimal(0))
    return R("Quotation Report", ["Number","Customer","Status","Valid until","Total"], [[q.number, q.customer.name, q.status, str(q.valid_until or ""), f(q.grand_total)] for q in qs], [["","","","Total", f(tot)]])
def crm_invoices(u, p):
    qs = _eq(_bymonth(Invoice.objects.select_related("customer").prefetch_related("items","payments"), "created_at", p), p, "status")
    rows = [[i.number, i.customer.name, i.status, str(i.due_date or ""), f(i.grand_total), f(i.amount_paid), f(i.balance)] for i in qs]
    return R("Invoice Report", ["Number","Customer","Status","Due","Total","Paid","Balance"], rows, [["","","","Totals", sum(r[4] for r in rows), sum(r[5] for r in rows), sum(r[6] for r in rows)]])
def crm_payments(u, p):
    qs = _bymonth(Payment.objects.select_related("invoice__customer"), "date", p).order_by("date")
    return R("Payment Report", ["Date","Invoice","Customer","Method","Reference","Amount"], [[str(x.date), x.invoice.number, x.invoice.customer.name, x.method, x.reference, f(x.amount)] for x in qs],
             [["","","","","Total", f(sum((x.amount for x in qs), Decimal(0)))]])
def crm_revenue(u, p):
    y = int(p.get("year") or date.today().year); rows = []
    for m in range(1, 13): rows.append([f"{y}-{m:02d}", f(Payment.objects.filter(date__year=y, date__month=m).aggregate(t=Sum("amount"))["t"] or 0)])
    return R(f"Revenue Report {y}", ["Month","Revenue (payments received)"], rows, [["Total", sum(r[1] for r in rows)]])
def mkt_content(u, p):
    qs = _eq(_bymonth(ContentItem.objects.select_related("client__customer"), "planned_date", p), p, "status", "platform", "client")
    return R("Content Report", ["Planned","Client","Platform","Type","Title","Status"], [[str(c.planned_date), c.client.customer.name, c.platform, c.content_type, c.title, c.status] for c in qs])
def mkt_campaigns(u, p):
    qs = _eq(Campaign.objects.select_related("client__customer"), p, "status", "client")
    rows = [[c.name, c.client.customer.name, c.platform, c.status, f(c.budget), f(c.actual_spend), c.leads_generated] for c in qs]
    return R("Campaign Report", ["Campaign","Client","Platform","Status","Budget","Spend","Leads"], rows, [["","","","Totals", sum(r[4] for r in rows), sum(r[5] for r in rows), sum(r[6] for r in rows)]])
def mkt_ad_expenses(u, p):
    rows = []
    for c in MarketingClient.objects.select_related("customer"):
        a = Campaign.objects.filter(client=c).aggregate(b=Sum("budget"), s=Sum("actual_spend")); rows.append([c.customer.name, f(a["b"] or 0), f(a["s"] or 0)])
    return R("Advertising Expense Report", ["Client","Budget","Actual spend"], rows, [["Total", sum(r[1] for r in rows), sum(r[2] for r in rows)]])
def mkt_performance(u, p):
    qs = _eq(_bymonth(ContentItem.objects.select_related("client__customer"), "planned_date", p), p, "client", "platform")
    rows = [[c.title, c.client.customer.name, c.platform, c.reach, c.impressions, c.likes, c.comments, c.shares, c.saves, c.video_views] for c in qs]
    return R("Content Performance Report", ["Title","Client","Platform","Reach","Impressions","Likes","Comments","Shares","Saves","Video views"], rows,
             [["Totals","",""] + [sum(r[i] for r in rows) for i in range(3, 10)]])
def mkt_client_monthly(u, p):
    c = MarketingClient.objects.select_related("customer").get(pk=p["client"])
    ym = _ym(p); d = monthly_report(c, ym[0] if ym else int(p.get("year") or date.today().year), ym[1] if ym else None)
    rows = [[k.capitalize(), v] for k, v in d["summary"].items()] + [[f"Platform: {x['platform']}", x["count"]] for x in d["platforms"]]
    rows += [[f"Campaign: {x['name']} ({x['platform']}, {x['status']})", f"spend {x['actual_spend']} / budget {x['budget']} / leads {x['leads']}"] for x in d["campaigns"]]
    rows += [["Advertising expense", d["advertising_expense"]]] + [[f"Performance: {k}", v] for k, v in d["performance"].items()]
    return R(f"Marketing Report - {d['client']} - {p.get('month') or d['year']}", ["Metric", "Value"], rows)
REGISTRY = {
 "personal-expenses": ("personal", personal_expenses), "personal-goals": ("personal", personal_goals), "personal-tasks": ("personal", personal_tasks), "personal-jobs": ("personal", personal_jobs),
 "crm-leads": ("crm", crm_leads), "crm-customers": ("crm", crm_customers), "crm-quotations": ("crm", crm_quotations), "crm-invoices": ("crm", crm_invoices),
 "crm-payments": ("crm", crm_payments), "crm-revenue": ("crm", crm_revenue),
 "mkt-content": ("marketing", mkt_content), "mkt-campaigns": ("marketing", mkt_campaigns), "mkt-ad-expenses": ("marketing", mkt_ad_expenses),
 "mkt-performance": ("marketing", mkt_performance), "mkt-client-monthly": ("marketing", mkt_client_monthly),
}
