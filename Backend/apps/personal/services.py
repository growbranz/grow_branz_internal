from datetime import date
from decimal import Decimal
from django.db.models import Sum, Avg
from . import models as m
def personal_stats(u):
    today = date.today(); tasks = m.WeeklyTask.objects.filter(owner=u); goals = m.Goal.objects.filter(owner=u)
    tx = m.Transaction.objects.filter(owner=u, date__year=today.year, date__month=today.month)
    q = lambda v: Decimal(v or 0).quantize(Decimal("0.01"))
    s = lambda k: q(tx.filter(kind=k).aggregate(t=Sum("amount"))["t"])
    cats = tx.filter(kind="expense").values("category").annotate(t=Sum("amount")).order_by("-t")
    open_ = ["To Do", "In Progress"]
    return {"yearly_goals": m.YearlyGoal.objects.filter(owner=u).count(), "monthly_goals": m.MonthlyGoal.objects.filter(owner=u).count(),
      "goals_completed": goals.filter(status="Completed").count(), "goals_pending": goals.exclude(status="Completed").count(),
      "goal_progress": round(goals.aggregate(a=Avg("progress"))["a"] or 0),
      "tasks_total": tasks.count(), "tasks_completed": tasks.filter(status="Completed").count(), "tasks_pending": tasks.filter(status__in=open_).count(),
      "tasks_overdue": tasks.filter(date__lt=today, status__in=open_).count(), "tasks_upcoming": tasks.filter(date__gte=today, status__in=open_).count(),
      "monthly_income": s("income"), "monthly_expenses": s("expense"),
      "total_savings": q(m.AssetRecord.objects.filter(owner=u, kind="saving").aggregate(t=Sum("amount"))["t"]),
      "expense_by_category": [{"label": c["category"], "value": float(c["t"])} for c in cats]}
