from io import BytesIO
from xml.sax.saxutils import escape
from django.conf import settings
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
def render_document(kind, obj):
    """Quotation / invoice PDF with branding, customer, items, discount, tax, total, terms and signature block."""
    b = BytesIO(); doc = SimpleDocTemplate(b, pagesize=A4, title=f"{kind} {obj.number}"); st = getSampleStyleSheet(); c = obj.customer
    P = lambda s, style="Normal": Paragraph(escape(str(s)).replace("\n", "<br/>"), st[style])
    el = [Paragraph(f"<b>{escape(settings.COMPANY_NAME)}</b>", st["Title"]), P(settings.COMPANY_ADDRESS), Spacer(1, 8),
          P(f"{kind.upper()} {obj.number}", "Heading2"), P(f"Date: {obj.created_at:%Y-%m-%d}   Status: {obj.status}")]
    due = getattr(obj, "valid_until", None) or getattr(obj, "due_date", None)
    if due: el.append(P(f"{'Valid until' if kind == 'quotation' else 'Due date'}: {due}"))
    el += [Spacer(1, 8), P("Bill to", "Heading4"), P(f"{c.name}\n{c.company}\n{c.email}  {c.phone}\n{c.address}" + (f"\nGST: {c.gst_number}" if c.gst_number else ""))]
    rows = [["Description", "Qty", "Unit price", "Amount"]] + [[i.description, str(i.quantity), f"{i.unit_price:.2f}", f"{i.quantity * i.unit_price:.2f}"] for i in obj.items.all()]
    rows += [["", "", "Subtotal", f"{obj.subtotal:.2f}"], ["", "", "Discount", f"-{obj.discount:.2f}"], ["", "", f"Tax ({obj.tax_percent}%)", f"{obj.tax_amount:.2f}"], ["", "", "Grand total", f"{obj.grand_total:.2f}"]]
    if kind == "invoice": rows += [["", "", "Paid", f"{obj.amount_paid:.2f}"], ["", "", "Balance due", f"{obj.balance:.2f}"]]
    t = Table(rows, colWidths=[260, 50, 90, 90]); t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#4f46e5")), ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.25, colors.grey), ("FONTNAME", (2, len(rows) - (6 if kind == "invoice" else 4)), (-1,-1), "Helvetica-Bold"), ("ALIGN", (1,0), (-1,-1), "RIGHT")]))
    el += [Spacer(1, 12), t]
    if kind == "quotation" and obj.terms: el += [Spacer(1, 12), P("Terms and conditions", "Heading4"), P(obj.terms)]
    el += [Spacer(1, 40), P("Authorized signature: ______________________")]
    doc.build(el); return b.getvalue()
