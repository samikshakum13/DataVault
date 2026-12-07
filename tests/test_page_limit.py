"""A huge PDF must not blow up memory: only the first MAX_PAGES pages are read."""

import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from reportlab.pdfgen import canvas
from app import ResumeExtractorApp, MAX_PAGES


def test_only_first_pages_are_read(tmp_path):
    pdf_path = tmp_path / "long.pdf"
    c = canvas.Canvas(str(pdf_path))
    for page in range(1, MAX_PAGES + 4):
        c.drawString(72, 750, "Skills: Python" if page == 1 else ("Skills: Kubernetes" if page == MAX_PAGES + 2 else "Filler text"))
        c.showPage()
    c.save()

    status, _html, result = ResumeExtractorApp().extract_from_pdf(str(pdf_path))
    data = json.loads(result)

    assert data["pages"] == MAX_PAGES + 3          # total pages are still reported
    assert "Python" in data["entities"]["skills"]  # page 1 was read
    assert "Kubernetes" not in data["entities"]["skills"]  # a page past the limit was not
