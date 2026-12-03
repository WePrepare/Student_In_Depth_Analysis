"""The PDF (spec §6.5, AC-24.6): exact page counts, the words on it, the links in it."""

import io

from pypdf import PdfReader

from backend_M24_Student_In_Depth_Analysis import render_pdf
from backend_M24_Student_In_Depth_Analysis.tests.test_analysis import meera, varun


def _read(doc: dict) -> PdfReader:
    doc.setdefault("issue_id", "test")
    return PdfReader(io.BytesIO(render_pdf.render(doc)))


def test_page_counts_are_exact_3_fortnight_6_monthly_2_light():
    assert len(_read(meera()).pages) == 3
    assert len(_read(meera("monthly")).pages) == 6
    assert len(_read(varun()).pages) == 2


def test_a_quiet_fortnight_has_no_pdf():
    doc = varun()
    doc["edition"] = "quiet"
    assert render_pdf.render(doc) is None


def test_the_headline_the_note_and_the_visibility_line_are_in_the_pdf_as_text():
    doc = meera()
    text = " ".join(p.extract_text() for p in _read(doc).pages)
    flat = " ".join(text.split())
    assert " ".join(doc["text"]["headline"].split()[:4]) in flat
    assert "— WePrepare" in flat
    assert "admins can see your reports" in flat


def test_quotes_actions_and_roles_are_links_into_the_platform():
    reader = _read(meera())
    uris = []
    for page in reader.pages:
        for annot in page.get("/Annots") or []:
            a = annot.get_object().get("/A")
            if a and a.get("/URI"):
                uris.append(a["/URI"])
    assert any("/mock/" in u and u.endswith("/report") for u in uris)
    assert any("/goals/" in u for u in uris)
    assert any("/coach/drill/" in u for u in uris)
    assert any("/reports/test" in u for u in uris)  # the QR code and the commit hint


def test_the_outline_has_a_bookmark_per_page():
    reader = _read(meera("monthly"))
    titles = [o.title for o in reader.outline]
    assert titles == [
        "Your month in numbers",
        "How am I going",
        "Your month",
        "What is behind it",
        "Your direction",
        "Where to next",
    ]
