from io import BytesIO
from docx import Document
from fpdf import FPDF


def make_pdf(text, title="Document"):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, title, ln=True)
    pdf.set_font("Helvetica", "", 11)
    for line in (text or "").splitlines():
        pdf.multi_cell(0, 6, line or " ", new_x="LMARGIN", wrapmode="CHAR")
    return bytes(pdf.output())


def make_docx(cv_text):
    document = Document()
    for line in (cv_text or "").splitlines():
        document.add_paragraph(line)
    output = BytesIO()
    document.save(output)
    return output.getvalue()
