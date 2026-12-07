"""Builds public/cv/riccardo-bedogni-cv.pdf (A4, two pages).

    python scripts/cv/build_cv.py --fonts <dir with Carlito-{Regular,Bold,Italic}.ttf>

Needs reportlab. Carlito (OFL) is at https://github.com/google/fonts/tree/main/ofl/carlito.
Layout and sizes reproduce the CV published on 2026-09-30; the content lives in CV below.
"""

import argparse
from pathlib import Path

from reportlab.lib.colors import Color
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import HRFlowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer

INK = Color(0.101961, 0.101961, 0.101961)
BLUE = Color(0.121569, 0.305882, 0.54902)
GREY = Color(0.333333, 0.333333, 0.333333)

CV = {
    "name": "Riccardo Bedogni",
    "headline": "Software Developer | AI Engineer | Python Backend Developer",
    "contact": [
        "Reggio Emilia, Italy | Email: riccardobedogni03@gmail.com",
        "LinkedIn: https://www.linkedin.com/in/riccardo-bedogni-73a757257 | GitHub: https://github.com/bigbrisla",
    ],
    "summary": (
        "Software Developer and AI Engineer with hands-on experience in Python backend development, REST API design, "
        "full-stack web development (Vue.js, MySQL) and integration of Machine Learning and Large Language Model (LLM) "
        "solutions, including Retrieval-Augmented Generation (RAG). Currently working full-time at OT Consulting as "
        "Software Developer and AI Engineer on enterprise projects. BSc in Computer Science and MSc in Computer "
        "Engineering (Data Engineering & Analytics) from the University of Modena and Reggio Emilia (UNIMORE), "
        "with the MSc completed eight months ahead of schedule alongside this role. Focused on AI-driven architectures, "
        "cloud deployment, process automation and data engineering."
    ),
    "work": [
        (
            "Software Developer and AI Engineer",
            "OT Consulting, Reggio Emilia, Italy (Hybrid) | 06/2025 - Present",
            [
                "Develop and maintain Python backend services exposed via REST API for enterprise clients, integrated with existing business systems.",
                "Design and integrate Machine Learning and AI solutions within enterprise projects, alongside backend and full-stack development.",
                "Build full-stack features for a promotion management web application using Vue.js (frontend), Python and SQLAlchemy (backend) and MySQL, including database migrations.",
                "Implemented promotion duplication across campaign groups and an analytics tracking system shared across frontend components.",
                "Migrated a legacy Python WSGI application to Google Cloud Platform (Cloud Run, Cloud SQL, VPC Connector).",
                "Collaborate cross-team in an Agile environment for the continuous delivery of features on consulting projects.",
            ],
        ),
        (
            "AI Engineer Intern",
            "OT Consulting, Reggio Emilia, Italy (Hybrid) | 03/2025 - 04/2025",
            [
                "Built a Machine Learning and LLM predictive system to assess the success potential of new business projects.",
                "Developed the end-to-end pipeline: feature engineering, model training and validation (scikit-learn, pandas) and an LLM layer (LangChain, OpenAI API) generating human-readable reports.",
                "Deployed the model as a FastAPI service, reducing project analysis time from hours to minutes.",
            ],
        ),
        (
            "Software Developer Intern",
            "Max Mara Fashion Group, Reggio Emilia, Italy (On-site) | 05/2021 - 06/2021",
            [
                "Developed a Python Flask web application to optimize and monitor time allocation across business projects.",
                "Designed the relational database schema and business logic for calculating time-efficiency KPIs.",
            ],
        ),
    ],
    "projects": [
        (
            "RAG System for a Culinary Knowledge Base",
            "Personal project | Python, LangChain, ChromaDB, Google Gemini 2.5 Flash | 2026",
            [
                "Designed a metadata-first Retrieval-Augmented Generation (RAG) pipeline with a ChromaDB vector database and LLM-based answer generation over a recipe knowledge base.",
            ],
        ),
        (
            "Smart Parking Premium - IoT and Computer Vision",
            "University project | Python, YOLOv11, Digital Twin, Telegram Bot API | 2026",
            [
                "Designed a Digital Twin architecture for smart parking with YOLOv11 computer vision for vehicle detection, a Telegram bot interface, GPS-based barrier simulation (Haversine) and B2B federation.",
            ],
        ),
        (
            "Tactical Football - Computer Vision",
            "Personal project | Python, Computer Vision | https://github.com/bigbrisla/tactical_football | 2026",
            ["Computer vision system for tactical analysis of football matches."],
        ),
    ],
    "education": [
        (
            "Master of Science (MSc) in Computer Engineering - Data Engineering & Analytics",
            "University of Modena and Reggio Emilia (UNIMORE), Italy | 09/2025 - 12/2026",
            [
                "Completed eight months ahead of schedule while working full-time at OT Consulting.",
                "Thesis: <i>Explainable Deep Learning for Predictive Process Monitoring of Loan Applications</i> "
                "(supervisor Prof. Franco Francia). LSTM and Transformer compared on next activity, remaining time "
                "and outcome over the BPI Challenge 2012 and 2017 event logs, explained with attention and SHAP; "
                "the explanations exposed two data leaks in widely used public benchmarks.",
            ],
        ),
        (
            "Bachelor of Science (BSc) in Computer Science - Scienze e Tecnologie Informatiche",
            "University of Modena and Reggio Emilia (UNIMORE), Italy | 09/2022 - 07/2025",
            [],
        ),
        (
            "High School Diploma in Computer Science and Telecommunications",
            "I.I.S. Blaise Pascal, Reggio Emilia, Italy | 09/2017 - 07/2022",
            [],
        ),
    ],
    "skills": [
        ("Programming Languages", "Python, JavaScript, SQL, Java, C++, HTML, CSS"),
        ("Backend and Frontend", "FastAPI, Flask, REST API, SQLAlchemy, Vue.js, Node.js"),
        (
            "AI and Machine Learning",
            "Machine Learning, Large Language Models (LLM), Generative AI, Retrieval-Augmented Generation (RAG), "
            "LangChain, OpenAI API, Google Gemini, scikit-learn, pandas, Computer Vision, YOLO",
        ),
        ("Data and Databases", "MySQL, SQLite, ChromaDB (vector database), Data Integration, Data Warehousing, OLAP"),
        ("Cloud and DevOps", "Google Cloud Platform (GCP), Cloud Run, Cloud SQL, Git, GitHub, Linux, Bash"),
        ("Methodologies and Tools", "Agile, Scrum, VS Code, Claude Code, LaTeX"),
    ],
    "languages": "Italian: Native | English: Upper-Intermediate (B2)",
    "consent": (
        "I consent to the processing of my personal data pursuant to Art. 13 of Legislative Decree 196/2003 "
        "and EU Regulation 2016/679 (GDPR)."
    ),
}


def esc(s: str) -> str:
    return s.replace("&", "&amp;")


def build(fonts: Path, out: Path) -> None:
    for name, file in [("Carlito", "Regular"), ("Carlito-Bold", "Bold"), ("Carlito-Italic", "Italic")]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / f"Carlito-{file}.ttf")))
    pdfmetrics.registerFontFamily("Carlito", normal="Carlito", bold="Carlito-Bold", italic="Carlito-Italic")

    def S(**kw) -> ParagraphStyle:
        return ParagraphStyle("s", **{"textColor": INK, "fontName": "Carlito", **kw})

    name = S(fontName="Carlito-Bold", fontSize=22, leading=25)
    headline = S(fontSize=12, leading=15, textColor=BLUE)
    contact = S(fontSize=9.5, leading=12.5)
    section = S(fontName="Carlito-Bold", fontSize=11.5, leading=14, textColor=BLUE)
    body = S(fontSize=10, leading=12.8, alignment=TA_JUSTIFY)
    title = S(fontName="Carlito-Bold", fontSize=10.5, leading=13, spaceBefore=4)
    meta = S(fontSize=9.5, leading=12, textColor=GREY)
    bullet = S(fontSize=10, leading=12.6, leftIndent=11, bulletIndent=0, bulletFontSize=9)
    line = S(fontSize=10, leading=13)
    small = S(fontName="Carlito-Italic", fontSize=8, leading=10, textColor=GREY)

    story: list = [
        Paragraph(CV["name"], name),
        Spacer(0, 1),
        Paragraph(CV["headline"], headline),
        Spacer(0, 3),
        Paragraph("<br/>".join(CV["contact"]), contact),
    ]

    def head(text: str) -> list:
        return [
            Paragraph(text, section),
            HRFlowable(width="100%", thickness=0.6, color=BLUE, spaceBefore=1, spaceAfter=0),
        ]

    def section_of(text: str, first: list, rest: list = ()) -> None:
        """A heading is kept on the same page as the start of its content."""
        story.extend([Spacer(0, 7), KeepTogether(head(text) + first), *rest])

    def entry(t: str, m: str, bullets: list) -> list:
        block = [Paragraph(esc(t), title), Paragraph(esc(m), meta)]
        if bullets:
            block.append(Spacer(0, 1))
            block += [Paragraph(b if "<i>" in b else esc(b), bullet, bulletText="\u2022") for b in bullets]
        return block

    def entries(text: str, items) -> None:
        first, *rest = items
        section_of(text, entry(*first), [KeepTogether(entry(*i)) for i in rest])

    section_of("PROFESSIONAL SUMMARY", [Spacer(0, 2), Paragraph(esc(CV["summary"]), body)])
    entries("WORK EXPERIENCE", CV["work"])
    entries("PROJECTS", CV["projects"])
    entries("EDUCATION", CV["education"])
    skills = [Paragraph(f"<b>{esc(k)}:</b> {esc(v)}", line) for k, v in CV["skills"]]
    section_of("TECHNICAL SKILLS", [Spacer(0, 2), skills[0]], skills[1:])
    section_of(
        "LANGUAGES",
        [Spacer(0, 2), Paragraph(CV["languages"], line)],
        [Spacer(0, 6), Paragraph(CV["consent"], small)],
    )

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=13 * mm,
        bottomMargin=13 * mm,
        title="Riccardo Bedogni - CV - Software Developer | AI Engineer",
        author="Riccardo Bedogni",
        creator="Riccardo Bedogni",
        subject="Curriculum Vitae - Software Developer, AI Engineer, Python Backend Developer",
        keywords="Software Developer, AI Engineer, Python, FastAPI, REST API, Vue.js, MySQL, Machine Learning, "
        "LLM, RAG, LangChain, Google Cloud",
    )
    doc.build(story)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[2] / "public/cv/riccardo-bedogni-cv.pdf")
    a = ap.parse_args()
    build(a.fonts, a.out)
    print(a.out)
