from datetime import date
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.core.mixins import AuditMixin
from apps.core.permissions import ModulePermissionRequired
from .models import MarketingClient, ContentItem, Campaign
from .serializers import MarketingClientSerializer, ContentItemSerializer, CampaignSerializer
from .services import marketing_stats, monthly_report
class Base(AuditMixin, viewsets.ModelViewSet):
    module = "marketing"; permission_classes = [ModulePermissionRequired]
    def extra_create_kwargs(self): return {"created_by": self.request.user}
class ClientViewSet(Base):
    queryset = MarketingClient.objects.select_related("customer").order_by("-id"); serializer_class = MarketingClientSerializer
    search_fields = ["customer__name","package"]; filterset_fields = ["status"]
class ContentViewSet(Base):
    queryset = ContentItem.objects.select_related("client__customer").order_by("planned_date", "id"); serializer_class = ContentItemSerializer
    search_fields = ["title","caption"]
    filterset_fields = {"client":["exact"],"platform":["exact"],"status":["exact"],"content_type":["exact"],"planned_date":["exact","gte","lte"]}
class CampaignViewSet(Base):
    queryset = Campaign.objects.select_related("client__customer").order_by("-id"); serializer_class = CampaignSerializer
    search_fields = ["name"]; filterset_fields = ["client","platform","status"]
class MarketingDashboard(APIView):
    module = "marketing"; permission_classes = [ModulePermissionRequired]
    def get(self, request): return Response(marketing_stats())
class CalendarView(APIView):
    """Unpaginated items for one month (?month=YYYY-MM) with optional client/platform/status filters."""
    module = "marketing"; permission_classes = [ModulePermissionRequired]
    def get(self, request):
        try:
            y, m = (request.query_params.get("month") or date.today().strftime("%Y-%m")).split("-"); y, m = int(y), int(m)
        except ValueError: return Response({"month": "Use YYYY-MM."}, status=400)
        qs = ContentItem.objects.filter(planned_date__year=y, planned_date__month=m).select_related("client__customer")
        for k in ("client", "platform", "status"):
            if request.query_params.get(k): qs = qs.filter(**{k: request.query_params[k]})
        return Response([{"id": c.id, "date": c.planned_date, "title": c.title, "platform": c.platform, "content_type": c.content_type,
                          "status": c.status, "client": c.client.customer.name} for c in qs])
class ReportView(APIView):
    module = "marketing"; permission_classes = [ModulePermissionRequired]
    def get(self, request):
        p = request.query_params
        try:
            client = MarketingClient.objects.select_related("customer").get(pk=p.get("client"))
            y, m = (int(x) for x in p["month"].split("-")) if p.get("month") else (int(p.get("year") or date.today().year), None)
        except (MarketingClient.DoesNotExist, ValueError, TypeError): return Response({"detail": "Valid client and month (YYYY-MM) or year required."}, status=400)
        return Response(monthly_report(client, y, m))
