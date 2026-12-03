from datetime import date
from decimal import Decimal
from django.db.models import Sum, Count, Q
from rest_framework import serializers, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.core.mixins import AuditMixin
from apps.core.permissions import ModulePermissionRequired
from . import models as m
class OwnedViewSet(AuditMixin, viewsets.ModelViewSet):
    """Every query is scoped to request.user: personal data is isolated even from the Owner role."""
    module = "personal"; permission_classes = [ModulePermissionRequired]
    def get_queryset(self): return self.queryset.model.objects.filter(owner=self.request.user).order_by("-id")
    def extra_create_kwargs(self): return {"owner": self.request.user}
def make(model, search=(), filters=()):
    class S(serializers.ModelSerializer):
        class Meta: pass
    S.Meta.model = model; S.Meta.exclude = ["owner"]
    def v_validate(self, d):
        for f in ("yearly_goal","goal"):
            o = d.get(f)
            if o is not None and o.owner_id != self.context["request"].user.id: raise serializers.ValidationError({f: "Not found."})
        return d
    S.validate = v_validate
    class V(OwnedViewSet):
        queryset = model.objects.all(); serializer_class = S; search_fields = list(search); filterset_fields = filters if isinstance(filters, dict) else list(filters)
    V.__name__ = model.__name__ + "ViewSet"; return V
VIEWS = {
 "goals": make(m.Goal, ["title"], ["status","priority"]),
 "yearly-goals": make(m.YearlyGoal, ["title"], ["year","status"]),
 "monthly-goals": make(m.MonthlyGoal, ["title"], ["year","month","status","yearly_goal"]),
 "weekly-tasks": make(m.WeeklyTask, ["title"], {"status":["exact"],"priority":["exact"],"date":["exact","gte","lte"]}),
 "job-applications": make(m.JobApplication, ["company","title"], ["status"]),
 "dream-companies": make(m.DreamCompany, ["name"], []),
 "expenses": make(m.Transaction, ["category","description"], ["kind","category"]),
 "assets": make(m.AssetRecord, ["name"], ["kind"]),
}
class Dashboard(APIView):
    module = "personal"; permission_classes = [ModulePermissionRequired]
    def get(self, request):
        from .services import personal_stats
        return Response(personal_stats(request.user))
