import calendar
from datetime import date
from decimal import Decimal
from django.db.models import Count, Q, Sum
from .models import MarketingClient, ContentItem, Campaign
q2 = lambda v: Decimal(v or 0).quantize(Decimal("0.01"))
OPEN_EXCL = ["Published", "Cancelled", "Scheduled"]
def marketing_stats():
    c = ContentItem.objects
    return {"marketing_clients": MarketingClient.objects.count(), "active_marketing_clients": MarketingClient.objects.filter(status="Active").count(),
      "total_posts": c.filter(content_type="Post").count(), "total_reels": c.filter(content_type="Reel").count(), "total_stories": c.filter(content_type="Story").count(),
      "published_content": c.filter(status="Published").count(), "pending_content": c.exclude(status__in=OPEN_EXCL).count(),
      "scheduled_content": c.filter(status="Scheduled").count(), "active_campaigns": Campaign.objects.filter(status="Active").count(),
      "advertising_expenses": q2(Campaign.objects.aggregate(t=Sum("actual_spend"))["t"]),
      "content_by_status": [{"label": s, "value": c.filter(status=s).count()} for s in ContentItem.STATUSES]}
def monthly_report(client, year, month=None):
    items = ContentItem.objects.filter(client=client, planned_date__year=year)
    camps = Campaign.objects.filter(client=client)
    if month:
        items = items.filter(planned_date__month=month)
        first, last = date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])
    else: first, last = date(year, 1, 1), date(year, 12, 31)
    camps = camps.filter(Q(start_date__lte=last) | Q(start_date__isnull=True)).filter(Q(end_date__gte=first) | Q(end_date__isnull=True))
    t = lambda x: items.filter(content_type=x).count()
    perf = items.aggregate(reach=Sum("reach"), impressions=Sum("impressions"), likes=Sum("likes"), comments=Sum("comments"), shares=Sum("shares"), saves=Sum("saves"), video_views=Sum("video_views"))
    perf = {k: v or 0 for k, v in perf.items()}; perf["engagement"] = perf["likes"] + perf["comments"] + perf["shares"] + perf["saves"]
    return {"client": client.customer.name, "year": year, "month": month,
      "summary": {"total": items.count(), "posts": t("Post"), "reels": t("Reel"), "stories": t("Story"), "carousels": t("Carousel"), "videos": t("Video"),
        "published": items.filter(status="Published").count(), "pending": items.exclude(status__in=OPEN_EXCL).count(), "scheduled": items.filter(status="Scheduled").count()},
      "platforms": [{"platform": r["platform"], "count": r["n"]} for r in items.values("platform").annotate(n=Count("id"))],
      "campaigns": [{"name": c.name, "platform": c.platform, "status": c.status, "budget": str(c.budget), "actual_spend": str(c.actual_spend), "leads": c.leads_generated} for c in camps],
      "advertising_expense": str(q2(camps.aggregate(t=Sum("actual_spend"))["t"])), "performance": perf}
