"""HTML Preview and pure-Python PDF export for Resume v1 and Resume v2."""

from __future__ import annotations

import html
from typing import Any, Dict

from fpdf import FPDF


def _pdf_safe(text: str) -> str:
    """Normalize common Unicode punctuation to latin-1 safe text for built-in PDF fonts."""
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u2713": "*",
        "\u2717": "x",
        "\u00a0": " ",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def render_resume_html(resume: Dict[str, Any]) -> str:
    """Render a clean, printable HTML preview with @media print CSS."""
    title = html.escape(str(resume.get("title", "Resume")))
    summary = html.escape(str(resume.get("summary", "")))
    skills = resume.get("skills", [])
    bullets = resume.get("experience_bullets", [])

    skills_html = (
        "".join(f'<span class="skill">{html.escape(str(s))}</span>' for s in skills)
        if skills
        else "<p class='muted'>No skills listed.</p>"
    )
    bullets_html = (
        "".join(f"<li>{html.escape(str(b))}</li>" for b in bullets)
        if bullets
        else "<li class='muted'>No experience highlights listed.</li>"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif;
    color: #141413;
    background: #FFFFFF;
    margin: 0;
    padding: 20px 24px;
    line-height: 1.5;
  }}
  h1 {{
    font-family: Georgia, serif;
    font-size: 22px;
    font-weight: 500;
    margin: 0 0 8px 0;
    border-bottom: 1px solid #E8E6DC;
    padding-bottom: 8px;
  }}
  h2 {{
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: #5E5D59;
    margin: 16px 0 6px 0;
  }}
  p {{
    font-size: 13px;
    margin: 0 0 8px 0;
  }}
  .skills {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }}
  .skill {{
    background: #F5F4ED;
    border: 1px solid #E8E6DC;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 12px;
  }}
  ul {{
    margin: 4px 0 0 0;
    padding-left: 18px;
    font-size: 13px;
  }}
  li {{
    margin-bottom: 4px;
  }}
  .muted {{
    color: #5E5D59;
    font-style: italic;
  }}
  @media print {{
    body {{ padding: 0; }}
    .skill {{ border: 1px solid #999; background: none; }}
  }}
</style>
</head>
<body>
  <h1>{title}</h1>
  <h2>Summary</h2>
  <p>{summary}</p>
  <h2>Skills</h2>
  <div class="skills">{skills_html}</div>
  <h2>Experience Highlights</h2>
  <ul>{bullets_html}</ul>
</body>
</html>"""


def render_resume_pdf(resume: Dict[str, Any]) -> bytes:
    """Render a clean downloadable PDF byte stream for the given resume dict."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(20, 20, 19)
    pdf.multi_cell(0, 10, _pdf_safe(str(resume.get("title", "Resume"))))
    pdf.ln(2)
    pdf.set_draw_color(210, 208, 198)
    pdf.line(pdf.get_x(), pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(6)

    # Summary
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(94, 93, 89)
    pdf.cell(0, 7, "SUMMARY", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(48, 48, 46)
    pdf.multi_cell(0, 6, _pdf_safe(str(resume.get("summary", ""))))
    pdf.ln(5)

    # Skills
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(94, 93, 89)
    pdf.cell(0, 7, "SKILLS", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(48, 48, 46)
    skills = resume.get("skills", [])
    skills_line = ", ".join(str(s) for s in skills) if skills else "No skills listed."
    pdf.multi_cell(0, 6, _pdf_safe(skills_line))
    pdf.ln(5)

    # Experience Highlights
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(94, 93, 89)
    pdf.cell(0, 7, "EXPERIENCE HIGHLIGHTS", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(48, 48, 46)
    bullets = resume.get("experience_bullets", [])
    if bullets:
        for bullet in bullets:
            pdf.multi_cell(0, 6, _pdf_safe(f"- {bullet}"))
            pdf.ln(1)
    else:
        pdf.multi_cell(0, 6, "No experience highlights listed.")

    return bytes(pdf.output())
