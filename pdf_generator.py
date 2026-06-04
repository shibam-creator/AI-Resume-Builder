import os
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import letter


def create_pdf(filename, resume_text, photo_path=None):

    # Create folder if filename contains a folder path
    folder = os.path.dirname(filename)
    if folder:
        os.makedirs(folder, exist_ok=True)

    pdf = canvas.Canvas(filename)

    # Draw photo
    if photo_path:
        try:
            pdf.drawImage(
                ImageReader(photo_path),
                420,
                680,
                width=120,
                height=120
            )
        except Exception as e:
            print("PHOTO ERROR:", e)

    y = 800

    for line in resume_text.split("\n"):
        pdf.drawString(50, y, line)
        y -= 20

    pdf.save()


def create_cover_letter_pdf(filepath, content):

    # Create folder if filepath contains a folder path
    folder = os.path.dirname(filepath)
    if folder:
        os.makedirs(folder, exist_ok=True)

    c = canvas.Canvas(filepath, pagesize=letter)

    text = c.beginText(50, 750)

    for line in content.split("\n"):
        text.textLine(line)

    c.drawText(text)

    c.save()