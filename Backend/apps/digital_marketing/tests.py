from datetime import date
from apps.core.testutils import Base
from apps.crm.models import Customer
from apps.core.models import AuditLog
class MarketingTests(Base):
    def setUp(self):
        super().setUp(); self.login("owner")
        self.cust = Customer.objects.create(name="Acme", email="acme@x.com")
        self.client_id = self.client.post("/api/marketing/clients/", {"customer": self.cust.id, "package": "Gold", "monthly_amount": "5000"}).data["id"]
    def mk(self, **kw):
        d = {"client": self.client_id, "platform": "Instagram", "content_type": "Reel", "title": "t", "planned_date": "2026-11-05"}; d.update(kw)
        r = self.client.post("/api/marketing/content/", d); self.assertEqual(r.status_code, 201, r.data); return r.data
    def test_no_duplicate_marketing_client(self):
        self.assertEqual(self.client.post("/api/marketing/clients/", {"customer": self.cust.id}).status_code, 400)
    def test_client_date_validation(self):
        c2 = Customer.objects.create(name="B", email="b@x.com")
        self.assertEqual(self.client.post("/api/marketing/clients/", {"customer": c2.id, "start_date": "2026-05-01", "end_date": "2026-04-01"}).status_code, 400)
    def test_content_crud_filters_and_calendar(self):
        a = self.mk(); self.mk(platform="Facebook", content_type="Post", status="Published", planned_date="2026-12-01")
        self.assertEqual(self.client.get("/api/marketing/content/?platform=Facebook").data["count"], 1)
        self.assertEqual(self.client.get("/api/marketing/content/?planned_date__gte=2026-12-01").data["count"], 1)
        self.assertEqual(self.client.get("/api/marketing/content/?search=t").data["count"], 2)
        self.assertEqual(len(self.client.get("/api/marketing/calendar/?month=2026-11").data), 1)
        self.assertEqual(self.client.get("/api/marketing/calendar/?month=bad").status_code, 400)
        self.assertEqual(self.client.patch(f"/api/marketing/content/{a['id']}/", {"status": "Scheduled", "likes": 10}).data["likes"], 10)
        self.assertEqual(self.client.delete(f"/api/marketing/content/{a['id']}/").status_code, 204)
        self.assertTrue(AuditLog.objects.filter(action="delete", model="ContentItem").exists())
    def test_dashboard_and_monthly_report(self):
        self.mk(); self.mk(content_type="Post", status="Published", likes=5, comments=2, reach=100); self.mk(content_type="Story", status="Scheduled")
        self.client.post("/api/marketing/campaigns/", {"name": "C", "client": self.client_id, "platform": "Facebook", "budget": "1000", "actual_spend": "400.50", "status": "Active", "leads_generated": 7, "start_date": "2026-11-01", "end_date": "2026-11-30"})
        d = self.client.get("/api/marketing/dashboard/").data
        self.assertEqual((d["total_reels"], d["total_posts"], d["total_stories"], d["published_content"], d["scheduled_content"], d["pending_content"], d["active_campaigns"]), (1, 1, 1, 1, 1, 1, 1))
        self.assertEqual(str(d["advertising_expenses"]), "400.50")
        r = self.client.get(f"/api/marketing/reports/?client={self.client_id}&month=2026-11").data
        self.assertEqual((r["summary"]["total"], r["performance"]["reach"], r["performance"]["engagement"], r["advertising_expense"]), (3, 100, 7, "400.50"))
        self.assertEqual(len(r["campaigns"]), 1)
        self.assertEqual(self.client.get("/api/marketing/reports/?client=999&month=2026-11").status_code, 400)
    def test_rbac(self):
        self.login("emp"); self.assertEqual(self.client.get("/api/marketing/clients/").status_code, 403)
        self.grant(self.emp, "marketing", can_view=True)
        self.assertEqual(self.client.get("/api/marketing/clients/").status_code, 200)
        self.assertEqual(self.client.post("/api/marketing/campaigns/", {}).status_code, 403)
    def test_customer_history_links_marketing(self):
        h = self.client.get(f"/api/crm/customers/{self.cust.id}/history/").data
        self.assertEqual(len(h["marketing"]), 1)
