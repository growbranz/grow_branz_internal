from decimal import Decimal
from rest_framework.test import APITestCase
from apps.accounts.models import User, ModulePermission
class CrmTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", password="Pass12345!", role="owner")
        self.emp = User.objects.create_user("emp", password="Pass12345!", role="employee")
    def login(self, u, p="Pass12345!"):
        t = self.client.post("/api/auth/login/", {"username": u, "password": p}).data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {t}")
    def test_login_and_me(self):
        self.login("owner"); self.assertEqual(self.client.get("/api/auth/me/").data["role"], "owner")
    def test_bad_login(self):
        self.assertEqual(self.client.post("/api/auth/login/", {"username":"owner","password":"x"}).status_code, 401)
    def test_unauthenticated_blocked(self):
        self.assertEqual(self.client.get("/api/crm/customers/").status_code, 401)
    def test_rbac_employee(self):
        self.login("emp"); self.assertEqual(self.client.get("/api/crm/customers/").status_code, 403)
        ModulePermission.objects.create(user=self.emp, module="crm", can_view=True)
        self.assertEqual(self.client.get("/api/crm/customers/").status_code, 200)
        self.assertEqual(self.client.post("/api/crm/customers/", {"name":"A","email":"a@x.com"}).status_code, 403)
    def test_duplicate_customer(self):
        self.login("owner")
        self.assertEqual(self.client.post("/api/crm/customers/", {"name":"A","email":"A@x.com"}).status_code, 201)
        self.assertEqual(self.client.post("/api/crm/customers/", {"name":"B","email":"a@X.com"}).status_code, 400)
    def test_quotation_totals_and_numbering(self):
        self.login("owner")
        c = self.client.post("/api/crm/customers/", {"name":"A","email":"a@x.com"}).data["id"]
        r = self.client.post("/api/crm/quotations/", {"customer":c,"discount":"100.00","tax_percent":"18.00",
            "items":[{"description":"Website","quantity":"1","unit_price":"1000.00"},{"description":"SEO","quantity":"2","unit_price":"250.00"}]}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Decimal(r.data["subtotal"]), Decimal("1500.00"))
        self.assertEqual(Decimal(r.data["tax_amount"]), Decimal("252.00"))
        self.assertEqual(Decimal(r.data["grand_total"]), Decimal("1652.00"))
        self.assertTrue(r.data["number"].startswith("GB-Q-"))
    def test_lead_filter_and_pagination(self):
        self.login("owner")
        for s in ["New","Lost","New"]: self.client.post("/api/crm/leads/", {"name":"L","status":s})
        r = self.client.get("/api/crm/leads/?status=New"); self.assertEqual(r.data["count"], 2)

class InvoicePaymentTests(CrmTests):
    def mk(self):
        self.login("owner")
        c = self.client.post("/api/crm/customers/", {"name":"A","email":"a@x.com"}).data["id"]
        r = self.client.post("/api/crm/invoices/", {"customer":c,"tax_percent":"18.00","status":"Sent",
            "items":[{"description":"Site","quantity":"1","unit_price":"1000.00"}]}, format="json")
        return r.data
    def test_invoice_totals(self):
        i = self.mk(); self.assertEqual(i["grand_total"], "1180.00"); self.assertTrue(i["number"].startswith("GB-I-"))
    def test_partial_then_full_payment(self):
        i = self.mk()
        r = self.client.post("/api/crm/payments/", {"invoice":i["id"],"amount":"500.00"}); self.assertEqual(r.status_code, 201)
        self.assertEqual(self.client.get(f"/api/crm/invoices/{i['id']}/").data["status"], "Partially Paid")
        self.client.post("/api/crm/payments/", {"invoice":i["id"],"amount":"680.00"})
        d = self.client.get(f"/api/crm/invoices/{i['id']}/").data
        self.assertEqual((d["status"], d["balance"]), ("Paid", "0.00"))
    def test_overpayment_rejected(self):
        i = self.mk(); self.assertEqual(self.client.post("/api/crm/payments/", {"invoice":i["id"],"amount":"2000"}).status_code, 400)
    def test_invoice_delete_blocked(self):
        i = self.mk(); self.assertEqual(self.client.delete(f"/api/crm/invoices/{i['id']}/").status_code, 405)
    def test_change_password(self):
        self.login("owner")
        self.assertEqual(self.client.post("/api/auth/change-password/", {"old_password":"bad","new_password":"NewPass12345!"}).status_code, 400)
        self.assertEqual(self.client.post("/api/auth/change-password/", {"old_password":"Pass12345!","new_password":"NewPass12345!"}).status_code, 200)

class ContactConvertTests(CrmTests):
    def test_lead_conversion(self):
        self.login("owner")
        l = self.client.post("/api/crm/leads/", {"name": "Lee", "email": "Lee@X.com", "company": "LeeCo"}).data["id"]
        r = self.client.post(f"/api/crm/leads/{l}/convert/"); self.assertEqual(r.status_code, 201)
        self.assertEqual(self.client.get(f"/api/crm/leads/{l}/").data["status"], "Converted")
        self.assertEqual(self.client.post(f"/api/crm/leads/{l}/convert/").status_code, 400)
        l2 = self.client.post("/api/crm/leads/", {"name": "NoEmail"}).data["id"]; self.assertEqual(self.client.post(f"/api/crm/leads/{l2}/convert/").status_code, 400)
        l3 = self.client.post("/api/crm/leads/", {"name": "Dup", "email": "lee@x.com"}).data["id"]
        self.assertEqual(self.client.post(f"/api/crm/leads/{l3}/convert/").data["id"], r.data["id"])  # links existing customer, no duplicate
    def test_contacts_crud_and_history(self):
        self.login("owner")
        c = self.client.post("/api/crm/customers/", {"name": "A", "email": "a@x.com"}).data["id"]
        k = self.client.post("/api/crm/contacts/", {"name": "Bob", "customer": c, "designation": "CTO"}); self.assertEqual(k.status_code, 201)
        self.assertEqual(self.client.get(f"/api/crm/contacts/?customer={c}").data["count"], 1)
        self.assertEqual(self.client.delete(f"/api/crm/contacts/{k.data['id']}/").status_code, 204)
        h = self.client.get(f"/api/crm/customers/{c}/history/").data; self.assertEqual(set(h), {"quotations","invoices","payments","marketing"})
    def test_crm_dashboard_values(self):
        self.login("owner"); self.client.post("/api/crm/leads/", {"name": "L", "status": "Qualified"})
        d = self.client.get("/api/crm/dashboard/").data; self.assertEqual((d["total_leads"], d["qualified_leads"], len(d["revenue_by_month"])), (1, 1, 6))
