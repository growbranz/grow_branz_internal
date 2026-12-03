from datetime import date, timedelta
from apps.core.testutils import Base
from apps.core.models import Notification
from apps.core.tasks import generate_all_notifications
from apps.personal.models import WeeklyTask
from apps.crm.models import Lead, Customer, Invoice, InvoiceItem
class CoreTests(Base):
    def test_audit_log_create_update_delete_and_access(self):
        self.login("owner"); i = self.client.post("/api/crm/customers/", {"name": "A", "email": "a@x.com"}).data["id"]
        self.client.patch(f"/api/crm/customers/{i}/", {"name": "B"}); self.client.delete(f"/api/crm/customers/{i}/")
        acts = [r["action"] for r in self.client.get("/api/audit-logs/?module=crm").data["results"]]
        self.assertEqual(sorted(acts), ["create", "delete", "update"])
        self.login("emp"); self.assertEqual(self.client.get("/api/audit-logs/").status_code, 403)
    def test_notifications_generate_idempotent_read(self):
        WeeklyTask.objects.create(owner=self.owner, title="old", date=date.today() - timedelta(days=2))
        Lead.objects.create(name="L", follow_up_date=date.today())
        c = Customer.objects.create(name="C", email="c@x.com"); inv = Invoice.objects.create(customer=c, status="Sent", due_date=date.today() + timedelta(days=1))
        InvoiceItem.objects.create(invoice=inv, description="x", quantity=1, unit_price=100)
        self.login("owner")
        self.assertEqual(self.client.get("/api/notifications/unread-count/").data["count"], 3)
        self.assertEqual(self.client.post("/api/notifications/generate/").data["created"], 0)
        n = self.client.get("/api/notifications/").data["results"]; kinds = {x["kind"] for x in n}
        self.assertEqual(kinds, {"task_overdue", "follow_up", "invoice_due"})
        self.client.post(f"/api/notifications/{n[0]['id']}/read/"); self.assertEqual(self.client.get("/api/notifications/unread-count/").data["count"], 2)
        self.assertEqual(self.client.post("/api/notifications/read-all/").data["updated"], 2)
    def test_notifications_are_per_user_and_respect_module_access(self):
        WeeklyTask.objects.create(owner=self.owner, title="old", date=date.today() - timedelta(days=2))
        self.login("emp"); self.assertEqual(self.client.get("/api/notifications/unread-count/").data["count"], 0)
        self.assertEqual(Notification.objects.filter(user=self.emp).count(), 0)
    def test_notification_preference_off(self):
        WeeklyTask.objects.create(owner=self.owner, title="old", date=date.today() - timedelta(days=2))
        self.owner.notifications_enabled = False; self.owner.save(); self.login("owner")
        self.assertEqual(self.client.get("/api/notifications/unread-count/").data["count"], 0)
    def test_celery_task_function(self):
        WeeklyTask.objects.create(owner=self.owner, title="old", date=date.today() - timedelta(days=2))
        self.assertGreaterEqual(generate_all_notifications(), 1)
    def test_common_dashboard_is_dynamic_and_scoped(self):
        self.login("owner"); self.assertEqual(self.client.get("/api/dashboard/").data["total_customers"], 0)
        Customer.objects.create(name="C", email="c@x.com"); d = self.client.get("/api/dashboard/").data
        self.assertEqual(d["total_customers"], 1); self.assertIn("goal_progress", d); self.assertIn("recent_activities", d); self.assertIn("revenue_by_month", d)
        self.login("emp"); e = self.client.get("/api/dashboard/").data; self.assertNotIn("total_customers", e); self.assertNotIn("goal_progress", e)
