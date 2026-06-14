import os
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import letter


def create_pdf(filename, resume_text, photo_path=None):

    folder = os.path.dirname(filename)

    if folder:
        os.makedirs(folder, exist_ok=True)

    pdf = canvas.Canvas(filename, pagesize=letter)

    lines = [line.strip() for line in resume_text.split("\n") if line.strip()]

    if not lines:
        return

    # Name
    name = lines[0]

    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawCentredString(300, 760, name)

    # Optional Photo
    if photo_path:
        try:
            pdf.drawImage(
                ImageReader(photo_path),
                430,
                650,
                width=90,
                height=90,
                preserveAspectRatio=True
            )
        except Exception as e:
            print("PHOTO ERROR:", e)

    pdf.line(50, 745, 550, 745)

    y = 720

    pdf.setFont("Helvetica", 11)

    # Skip first line because name already printed
    for line in lines[1:]:

        if line in [
            "PROFESSIONAL SUMMARY",
            "TECHNICAL SKILLS",
            "EDUCATION",
            "PROJECTS",
            "CERTIFICATIONS",
            "INTERNSHIP / EXPERIENCE"
        ]:

            pdf.setFont("Helvetica-Bold", 13)

            pdf.drawString(50, y, line)

            y -= 5
            pdf.line(50, y, 250, y)

            y -= 20

            pdf.setFont("Helvetica", 11)

        else:

            pdf.drawString(50, y, line)

            y -= 18

        if y < 60:
            pdf.showPage()
            y = 750
            pdf.setFont("Helvetica", 11)

    pdf.save()


def create_cover_letter_pdf(filepath, content):

    folder = os.path.dirname(filepath)

    if folder:
        os.makedirs(folder, exist_ok=True)

    c = canvas.Canvas(filepath, pagesize=letter)

    text = c.beginText(50, 750)

    for line in content.split("\n"):
        text.textLine(line)

    c.drawText(text)

    c.save()