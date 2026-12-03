from datetime import date
from io import BytesIO
from openpyxl import load_workbook
from apps.core.testutils import Base
from apps.crm.models import Customer, Invoice, InvoiceItem, Payment, Quotation, QuotationItem
from apps.digital_marketing.models import MarketingClient
class ReportTests(Base):
    def setUp(self):
        super().setUp(); self.c = Customer.objects.create(name="Acme", email="a@x.com", address="Chennai")
        self.inv = Invoice.objects.create(customer=self.c, status="Sent"); InvoiceItem.objects.create(invoice=self.inv, description="Site", quantity=1, unit_price=1000)
        Payment.objects.create(invoice=self.inv, amount=500, date=date.today())
        q = Quotation.objects.create(customer=self.c, terms="Net 15"); QuotationItem.objects.create(quotation=q, description="SEO", quantity=2, unit_price=250); self.q = q
        self.login("owner")
    def test_xlsx_and_pdf_exports_all_reports(self):
        mc = MarketingClient.objects.create(customer=self.c)
        for name in ["crm-leads","crm-customers","crm-quotations","crm-invoices","crm-payments","crm-revenue","personal-expenses","personal-goals","personal-tasks","personal-jobs",
                     "mkt-content","mkt-campaigns","mkt-ad-expenses","mkt-performance"]:
            for ft, magic in (("xlsx", b"PK"), ("pdf", b"%PDF")):
                r = self.client.get(f"/api/reports/{name}/?file={ft}"); self.assertEqual(r.status_code, 200, (name, ft)); self.assertTrue(r.content.startswith(magic), (name, ft))
        r = self.client.get(f"/api/reports/mkt-client-monthly/?client={mc.id}&month=2026-11&file=xlsx"); self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get("/api/reports/mkt-client-monthly/?file=xlsx").status_code, 400)
    def test_invoice_report_content_and_totals(self):
        ws = load_workbook(BytesIO(self.client.get("/api/reports/crm-invoices/?file=xlsx").content)).active
        vals = [[c.value for c in row] for row in ws.iter_rows()]
        self.assertIn(self.inv.number, [r[0] for r in vals]); tot = [r for r in vals if r[3] == "Totals"][0]
        self.assertEqual((tot[4], tot[5], tot[6]), (1180.0, 500.0, 680.0))
    def test_export_permission_enforced(self):
        self.grant(self.emp, "crm", can_view=True); self.login("emp")
        self.assertEqual(self.client.get("/api/reports/crm-leads/?file=pdf").status_code, 403)
        self.assertEqual(self.client.get(f"/api/crm/invoices/{self.inv.id}/pdf/").status_code, 403)
        self.assertEqual(self.client.get("/api/reports/").data, [])
        self.owner_grant = self.grant(self.emp, "marketing", can_export=True)
        self.assertEqual([r["module"] for r in self.client.get("/api/reports/").data].count("marketing"), 5)
    def test_unknown_report_bad_format(self):
        self.assertEqual(self.client.get("/api/reports/nope/").status_code, 404); self.assertEqual(self.client.get("/api/reports/crm-leads/?file=doc").status_code, 400)
    def test_personal_report_is_scoped_to_user(self):
        self.client.post("/api/personal/expenses/", {"kind": "expense", "category": "Food", "amount": "10", "date": "2026-11-01"})
        self.login("emp"); self.emp.role = "personal"; self.emp.save()
        ws = load_workbook(BytesIO(self.client.get("/api/reports/personal-expenses/?file=xlsx").content)).active
        self.assertFalse(any(c.value == "Food" for row in ws.iter_rows() for c in row))
    def test_document_pdfs(self):
        for url in (f"/api/crm/quotations/{self.q.id}/pdf/", f"/api/crm/invoices/{self.inv.id}/pdf/"):
            r = self.client.get(url); self.assertEqual(r.status_code, 200); self.assertTrue(r.content.startswith(b"%PDF"))
