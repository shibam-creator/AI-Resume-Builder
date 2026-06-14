from flask import Flask, render_template, request, send_file, redirect
import sqlite3
import os

from database import create_database
from pdf_generator import create_pdf, create_cover_letter_pdf

app = Flask(__name__)

# Create folders automatically
os.makedirs("generated", exist_ok=True)
os.makedirs("generated/pdfs", exist_ok=True)
os.makedirs("static/uploads", exist_ok=True)

create_database()


@app.route("/")
def landing():
    return render_template("landing.html")
@app.route("/cover-letter", methods=["GET", "POST"])
def cover_letter():

    letter = ""

    if request.method == "POST":

        name = request.form.get("name").strip().upper()
        company = request.form.get("company")
        position = request.form.get("position")
        skills = request.form.get("skills")

        letter = f"""
Dear Hiring Manager,

I am writing to express my interest in the {position} position at {company}.

As a Computer Science student with skills in {skills}, I am eager to contribute my knowledge and enthusiasm to your organization.

I have developed strong problem-solving abilities through academic projects and hands-on learning experiences. I am excited about the opportunity to grow professionally while contributing to your team.

Thank you for your time and consideration. I look forward to discussing how my skills and dedication can benefit {company}.

Sincerely,

{name}
"""
        create_cover_letter_pdf(
            "generated/pdfs/cover_letter.pdf",
            letter
        )

    return render_template(
        "cover_letter.html",
        letter=letter
    )

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    resume = ""
    photo_filename = ""

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        linkedin = request.form.get("linkedin")
        github = request.form.get("github")
        summary = request.form.get("summary")
        certifications = request.form.get("certifications")
        experience = request.form.get("experience")
        skills = request.form.get("skills")
        education = request.form.get("education")
        projects = request.form.get("projects")

        template = request.form.get("template")
        print("SELECTED TEMPLATE =", template)
        photo = request.files.get("photo")

        if photo and photo.filename:

            os.makedirs("static/uploads", exist_ok=True)

            photo_filename = photo.filename

            photo.save(
                os.path.join(
                    "static/uploads",
                    photo_filename
                )
            )

        if template == "modern":

            resume = f"""
    {name.upper()}

Email: {email}
Phone: {phone}
LinkedIn: {linkedin}
GitHub: {github}

PROFESSIONAL SUMMARY

{summary}

TECHNICAL SKILLS

{skills}

EDUCATION

{education}

PROJECTS

{projects}

CERTIFICATIONS

{certifications}

INTERNSHIP / EXPERIENCE

{experience}
"""

        elif template == "ats":

            resume = f"""
ATS TEMPLATE

{name}

CONTACT INFORMATION

Email: {email}
Phone: {phone}

SKILLS

{skills}

EDUCATION

{education}

PROJECTS

{projects}
"""

        elif template == "google":

            resume = f"""
GOOGLE STYLE TEMPLATE

{name}

CONTACT

{email}
{phone}

TECHNICAL SKILLS

{skills}

PROJECTS

{projects}

EDUCATION

{education}
"""

        elif template == "microsoft":

            resume = f"""
MICROSOFT TEMPLATE

{name}

Email: {email}
Phone: {phone}
LinkedIn: {linkedin}

SUMMARY

Computer Science Student

SKILLS

{skills}

EDUCATION

{education}

PROJECTS

{projects}
"""

        else:

            resume = f"""
DEFAULT TEMPLATE

{name}

Email: {email}

Skills:
{skills}

Education:
{education}

Projects:
{projects}
"""

        photo_path = None

        if photo_filename:
            photo_path = os.path.join(
                "static/uploads",
                photo_filename
            )

        try:
            create_pdf(
        "generated/pdfs/resume.pdf",
        resume,
        photo_path
    )
        except Exception as e:
            print("PDF ERROR:", e)
            raise

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO resumes
(name, email, phone, linkedin, skills, education, projects)
VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                phone,
                linkedin,
                skills,
                education,
                projects
            )
        )

        conn.commit()
        conn.close()

    return render_template(
        "dashboard.html",
        resume=resume,
        photo_filename=photo_filename
    )
@app.route("/portfolio", methods=["GET", "POST"])
def portfolio():

    portfolio_data = {}

    if request.method == "POST":

        name = request.form.get("name")
        about = request.form.get("about")
        skills = request.form.get("skills")
        projects = request.form.get("projects")
        github = request.form.get("github")
        linkedin = request.form.get("linkedin")

        slug = name.lower().replace(" ", "-")

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT OR REPLACE INTO portfolios
        (slug, name, about, skills, projects, github, linkedin)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            slug,
            name,
            about,
            skills,
            projects,
            github,
            linkedin
        ))

        conn.commit()
        conn.close()

        portfolio_data = {
            "name": name,
            "about": about,
            "skills": skills,
            "projects": projects,
            "github": github,
            "linkedin": linkedin,
            "slug": slug
        }

    return render_template(
        "portfolio.html",
        portfolio=portfolio_data
    )
@app.route("/portfolio/<slug>")
def portfolio_page(slug):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT name, about, skills, projects, github, linkedin
        FROM portfolios
        WHERE slug = ?
        """,
        (slug,)
    )

    portfolio = cursor.fetchone()

    conn.close()

    if not portfolio:
        return "Portfolio Not Found"

    return render_template(
        "portfolio_view.html",
        portfolio={
            "name": portfolio[0],
            "about": portfolio[1],
            "skills": portfolio[2],
            "projects": portfolio[3],
            "github": portfolio[4],
            "linkedin": portfolio[5]
        }
    )
@app.route("/download")
def download():

    return send_file(
        "generated/pdfs/resume.pdf",
        as_attachment=True
    )
@app.route("/download-cover-letter")
def download_cover_letter():

    return send_file(
        "generated/pdfs/cover_letter.pdf",
        as_attachment=True
    )

@app.route("/history")
def history():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM resumes ORDER BY id DESC"
    )

    resumes = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        resumes=resumes
    )


@app.route("/delete/<int:id>")
def delete_resume(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM resumes WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/history")


if __name__ == "__main__":
    import os

    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)



