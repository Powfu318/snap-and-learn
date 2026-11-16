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
BOOKS = {  # Core Knowledge Language Arts (1st ed.) workbooks, CC BY-NC-SA 3.0: (url, grade)
    "ckla_gk_u7": ("https://rachel.core2learn.org/modules/en-coreknowledge/Content/GK_U7_WB_web.pdf", "K"),
    "ckla_g1u1": ("https://www.coreknowledge.org/wp-content/uploads/2017/01/CKLA_G1_U1_WB_web2.pdf", "1"),
    "ckla_g2u2": ("https://rachel.core2learn.org/modules/en-coreknowledge/Content/G2_U2_WB_web.pdf", "2"),
}
# Not used: Amplify CKLA 2nd edition activity books say "All Rights Reserved ... any other distribution
# or reproduction ... is forbidden", so they are not openly licensed.
PER_BOOK = 6


def main():
    import fitz  # pymupdf
    OUT.mkdir(parents=True, exist_ok=True)
    random.seed(11)
    cases, licenses = [], {}
    for name, (url, grade) in BOOKS.items():
        pdf = OUT / f"{name}.pdf"
        if not pdf.exists():
            subprocess.run(["curl", "-sSL", "-m", "120", "-o", str(pdf), url], check=True)
        doc = fitz.open(pdf)
        text_all = " ".join(doc[i].get_text() for i in list(range(min(8, len(doc)))) + list(range(max(0, len(doc) - 8), len(doc))))
        lic = re.search(r"Creative Commons[^.]*\.", " ".join(text_all.split()))
        licenses[name] = (lic.group(0)[:200] if lic else "NOT FOUND", len(doc))
        if not lic:
            print(f"skipping {name}: no Creative Commons license text found")
            continue
        # child worksheets only: a name line, a task (numbered questions or directions), and not a
        # parent letter, template, teacher form or assessment record
        skip = re.compile(r"Dear Family|Template|Teacher|Assessment|Summary|Record|Benchmark|cut out|Answer Key", re.I)
        task = re.compile(r"(^|\s)1\.\s.*\?|Directions:|Circle|Write|Read the|Draw", re.S)
        cand, seen = [], set()
        for i in range(4, len(doc) - 4):
            t = " ".join(doc[i].get_text().split())
            key = re.sub(r"[^A-Za-z]", "", t)[30:110]   # skip repeated layouts
            if re.search(r"\bName\b", t, re.I) and task.search(t) and not skip.search(t) and len(t) > 60 and key not in seen:
                cand.append(i)
                seen.add(key)
        for i in sorted(random.sample(cand, min(PER_BOOK, len(cand)))):
            png = OUT / f"{name}_p{i + 1}.png"
            doc[i].get_pixmap(dpi=110).save(png)
            cases.append({"id": f"ela_{name}_p{i + 1}", "category": "ela_real", "file": f"pages/ela/{png.name}",
                          "subject": "reading", "grade": grade, "source": url, "pdf_page": i + 1,
                          "page_text": " ".join(doc[i].get_text().split())[:300]})
    json.dump(cases, open(OUT / "cases.json", "w"), indent=1)
    json.dump(licenses, open(OUT / "licenses.json", "w"), indent=1)
    for k, (lic, n) in licenses.items():
        print(f"{k}: {n} pages | license: {lic}")
    for c in cases:
        print(c["id"], "|", c["page_text"][:110])


if __name__ == "__main__":
    sys.exit(main())
