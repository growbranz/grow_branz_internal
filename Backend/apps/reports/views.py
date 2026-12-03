from datetime import date
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.core.audit import audit
from apps.core.permissions import can_export
from .registry import REGISTRY
from .render import to_pdf, to_xlsx
class ReportList(APIView):
    def get(self, request):
        return Response([{"name": n, "module": m} for n, (m, _) in REGISTRY.items() if can_export(request.user, m)])
class ReportView(APIView):
    """GET /api/reports/<name>/?file=xlsx|pdf&month=YYYY-MM&year=&status=... ('file', not 'format', to avoid DRF content negotiation)."""
    def get(self, request, name):
        if name not in REGISTRY: return Response({"detail": "Unknown report."}, status=404)
        module, fn = REGISTRY[name]
        if not can_export(request.user, module): return Response({"detail": "Export permission required."}, status=403)
        kind = request.query_params.get("file", "xlsx")
        if kind not in ("xlsx", "pdf"): return Response({"file": "Use xlsx or pdf."}, status=400)
        try: data = fn(request.user, request.query_params)
        except (ValueError, KeyError, TypeError) as e: return Response({"detail": f"Invalid parameters: {e}"}, status=400)
        except Exception as e:
            if e.__class__.__name__ == "DoesNotExist": return Response({"detail": "Record not found."}, status=404)
            raise
        audit(request.user, "export", module, "Report", name, kind)
        body, ctype = (to_xlsx(data), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet") if kind == "xlsx" else (to_pdf(data), "application/pdf")
        r = HttpResponse(body, content_type=ctype); r["Content-Disposition"] = f'attachment; filename="{name}-{date.today()}.{kind}"'; return r
