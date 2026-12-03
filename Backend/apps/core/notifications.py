from datetime import date, timedelta
from .models import Notification
from .permissions import has_module
def generate(user):
    """Idempotent: creates each reminder once (unique per user+key). Returns number created."""
    if not user.notifications_enabled: return 0
    from apps.personal.models import WeeklyTask, JobApplication
    from apps.crm.models import Lead, Invoice
    from apps.digital_marketing.models import ContentItem
    today = date.today(); soon = today + timedelta(days=3); n = 0
    def add(kind, msg, key):
        nonlocal n
        n += Notification.objects.get_or_create(user=user, key=key, defaults={"kind": kind, "message": msg[:300]})[1]
    if has_module(user, "personal"):
        for t in WeeklyTask.objects.filter(owner=user, status__in=["To Do","In Progress"], date__lte=soon):
            od = t.date < today
            add("task_overdue" if od else "task_upcoming", f"{'Overdue' if od else 'Upcoming'} task: {t.title} (due {t.date})", f"task-{t.id}-{'o' if od else 'u'}")
        for j in JobApplication.objects.filter(owner=user, follow_up_date__lte=today).exclude(status__in=["Rejected","Selected"]):
            add("follow_up", f"Follow up with {j.company} for {j.title}", f"job-fu-{j.id}")
        for j in JobApplication.objects.filter(owner=user, interview_date__date__gte=today, interview_date__date__lte=soon):
            add("interview", f"Interview at {j.company} on {j.interview_date:%Y-%m-%d %H:%M}", f"job-iv-{j.id}")
    if has_module(user, "crm"):
        for l in Lead.objects.filter(follow_up_date__lte=today).exclude(status__in=["Converted","Lost"]):
            add("follow_up", f"Lead follow-up due: {l.name}", f"lead-fu-{l.id}")
        for i in Invoice.objects.filter(due_date__lte=soon, status__in=["Sent","Partially Paid","Overdue"]).prefetch_related("items","payments"):
            add("invoice_due", f"Invoice {i.number} due {i.due_date}; balance {i.balance}", f"inv-due-{i.id}")
    if has_module(user, "marketing"):
        for c in ContentItem.objects.filter(planned_date__lte=today + timedelta(days=2)).exclude(status__in=["Published","Cancelled"]):
            add("content_due", f"Content due: {c.title} ({c.planned_date})", f"content-{c.id}")
    return n
