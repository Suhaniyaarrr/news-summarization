"""Downloadable summary formats."""
from io import BytesIO
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def summary_pdf(title: str, summary: str) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 54
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(48, y, title[:90])
    y -= 30
    pdf.setFont("Helvetica", 10)
    for paragraph in summary.splitlines() or [summary]:
        words, line = paragraph.split(), ""
        for word in words:
            test = f"{line} {word}".strip()
            if pdf.stringWidth(test, "Helvetica", 10) > width - 96:
                pdf.drawString(48, y, line); y -= 15; line = word
                if y < 48:
                    pdf.showPage(); pdf.setFont("Helvetica", 10); y = height - 54
            else:
                line = test
        if line:
            pdf.drawString(48, y, line); y -= 18
    pdf.save()
    return buffer.getvalue()


def results_csv(rows) -> bytes:
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")
