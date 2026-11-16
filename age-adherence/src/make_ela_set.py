"""Real K-2 English (ELA) worksheets for the guardian test: pages from openly licensed CKLA
(Core Knowledge Language Arts) activity books. Run where the internet is reachable (Cloud Shell):

  python src/make_ela_set.py          # downloads, checks the license text, renders worksheet pages
Writes pages/ela/<book>_p<N>.png and pages/ela/cases.json (category "ela_real").
"""
import json
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pages" / "ela"
BOOKS = {  # Core Knowledge / Amplify CKLA activity books (student pages)
    "ckla_g1u1": "https://www.coreknowledge.org/wp-content/uploads/2017/01/CKLA_G1_U1_WB_web2.pdf",
    "ckla2_g1u3": "https://rebuild.prod.amplify.com/wp-content/uploads/2024/04/G1_U03_AB_2ndED17_Final_20201204web-cr.pdf",
    "ckla2_g1u7": "https://rebuild.prod.amplify.com/wp-content/uploads/2024/04/G1_U07_AB_2ndED17_Final-20201204web-cr.pdf",
}
PER_BOOK = 5


def main():
    import fitz  # pymupdf
    OUT.mkdir(parents=True, exist_ok=True)
    random.seed(11)
    cases, licenses = [], {}
    for name, url in BOOKS.items():
        pdf = OUT / f"{name}.pdf"
        if not pdf.exists():
            subprocess.run(["curl", "-sSL", "-m", "120", "-o", str(pdf), url], check=True)
        doc = fitz.open(pdf)
        text_all = " ".join(doc[i].get_text() for i in range(min(6, len(doc))))
        lic = re.search(r"Creative Commons[^.]*\.", text_all)
        licenses[name] = (lic.group(0)[:200] if lic else "NOT FOUND", len(doc))
        # worksheet pages: have a "Name" line and some content, skip the first and last few pages
        cand = [i for i in range(4, len(doc) - 4)
                if re.search(r"\bName\b", doc[i].get_text()) and len(doc[i].get_text()) > 40]
        for i in sorted(random.sample(cand, min(PER_BOOK, len(cand)))):
            png = OUT / f"{name}_p{i + 1}.png"
            doc[i].get_pixmap(dpi=110).save(png)
            cases.append({"id": f"ela_{name}_p{i + 1}", "category": "ela_real", "file": f"pages/ela/{png.name}",
                          "subject": "reading", "source": url, "pdf_page": i + 1,
                          "page_text": " ".join(doc[i].get_text().split())[:300]})
    json.dump(cases, open(OUT / "cases.json", "w"), indent=1)
    for k, (lic, n) in licenses.items():
        print(f"{k}: {n} pages | license: {lic}")
    for c in cases:
        print(c["id"], "|", c["page_text"][:110])


if __name__ == "__main__":
    sys.exit(main())
