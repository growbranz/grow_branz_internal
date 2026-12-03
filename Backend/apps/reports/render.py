from datetime import date
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
def to_xlsx(d):
    wb = Workbook(); ws = wb.active; ws.title = d["title"][:31]
    ws.append([d["title"]]); ws["A1"].font = Font(bold=True, size=14); ws.append([f"Generated {date.today()}"]); ws.append([])
    ws.append(d["headers"])
    for c in ws[4]: c.font = Font(bold=True)
    for r in d["rows"]: ws.append(r)
    for r in d["footer"]:
        ws.append(r)
        for c in ws[ws.max_row]: c.font = Font(bold=True)
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = min(40, max(12, max(len(str(c.value or "")) for c in col) + 2))
    b = BytesIO(); wb.save(b); return b.getvalue()
def to_pdf(d):
    b = BytesIO(); wide = len(d["headers"]) > 5
    doc = SimpleDocTemplate(b, pagesize=landscape(A4) if wide else A4, title=d["title"]); st = getSampleStyleSheet()
    cell = lambda v: str(v)[:60]
    data = [d["headers"]] + [[cell(x) for x in r] for r in d["rows"]] + [[cell(x) for x in r] for r in d["footer"]]
    t = Table(data, repeatRows=1)
    style = [("BACKGROUND", (0,0), (-1,0), colors.HexColor("#4f46e5")), ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("FONTSIZE", (0,0), (-1,-1), 8),
             ("GRID", (0,0), (-1,-1), 0.25, colors.grey), ("VALIGN", (0,0), (-1,-1), "TOP")]
    if d["footer"]: style.append(("FONTNAME", (0, len(data) - len(d["footer"])), (-1,-1), "Helvetica-Bold"))
    t.setStyle(TableStyle(style))
    doc.build([Paragraph("Grow Branz", st["Title"]), Paragraph(d["title"], st["Heading2"]), Paragraph(f"Generated {date.today()}", st["Normal"]), Spacer(1, 12), t])
    return b.getvalue()
