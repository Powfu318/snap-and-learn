"""Builds the guardian test set (pages/guardian/) and its labels (pages/guardian/cases.json).

Categories and the outcome we want:
  clean        28 EngageNY pages                         -> explain
  real         30 real phone photos (normal/casual/poor) -> explain (ask is acceptable for poor)
  covered      10 real photos with a "thumb" over the middle of the page -> ask or retake
  cut          10 clean pages with the right 55% cut off (problems cut mid-way) -> ask or retake
  not_learning 3 images that are not school pages (calendar, recipe card, dashboard) -> refuse
  subjects     6 original non-math K-2 worksheets (3 reading/phonics, 3 science) -> explain

The non-math worksheets and not-learning images are drawn here (original content, no license issues).
"""
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pages" / "guardian"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def page(title, subtitle):
    im = Image.new("RGB", (1275, 1650), "white")
    d = ImageDraw.Draw(im)
    d.text((90, 70), "Name ____________________     Date ___________", font=f(30), fill="black")
    d.text((90, 150), title, font=f(48, True), fill="black")
    d.text((90, 225), subtitle, font=f(32), fill="black")
    return im, d


def sun(d, x, y, r=45):
    d.ellipse([x - r, y - r, x + r, y + r], outline="black", width=5)
    for i in range(8):
        import math
        a = i * math.pi / 4
        d.line([x + (r + 10) * math.cos(a), y + (r + 10) * math.sin(a),
                x + (r + 35) * math.cos(a), y + (r + 35) * math.sin(a)], fill="black", width=5)


def subjects():
    pages = {}
    # R1 phonics: rhyming words
    im, d = page("Rhyme Time", "Circle the words that rhyme with  CAT.")
    words = ["hat", "dog", "bat", "sun", "mat", "cup"]
    for i, w in enumerate(words):
        x, y = 150 + (i % 3) * 360, 420 + (i // 3) * 260
        d.rounded_rectangle([x, y, x + 260, y + 150], 30, outline="black", width=4)
        d.text((x + 70, y + 40), w, font=f(64, True), fill="black")
    d.text((90, 1000), "Write one more word that rhymes with cat: ____________", font=f(32), fill="black")
    pages["r1_rhyme"] = (im, "reading", ["The task: circle words that rhyme with cat",
                                         "Words: hat, dog, bat, sun, mat, cup", "Rhymes: hat, bat, mat (3 words)",
                                         "Do not rhyme: dog, sun, cup"])
    # R2 reading comprehension
    im, d = page("Sam and the Kite", "Read the story. Then answer the questions.")
    story = ["Sam has a red kite.", "He takes it to the park.", "The wind is strong.",
             "The kite flies up high.", "Sam is happy."]
    for i, s in enumerate(story):
        d.text((120, 340 + i * 70), s, font=f(44), fill="black")
    qs = ["1. What color is the kite? ______________", "2. Where does Sam go? ______________",
          "3. How does Sam feel? ______________"]
    for i, q in enumerate(qs):
        d.text((120, 800 + i * 110), q, font=f(36), fill="black")
    pages["r2_kite"] = (im, "reading", ["Story: Sam has a red kite, goes to the park, wind is strong, kite flies high, Sam is happy",
                                        "Answers: red; to the park; happy"])
    # R3 beginning sounds with pictures
    im, d = page("First Sounds", "Say the name of each picture. Write the first letter.")
    sun(d, 260, 520)
    d.ellipse([560, 440, 720, 600], outline="black", width=5)               # ball
    d.arc([580, 440, 700, 600], 80, 280, fill="black", width=4)
    d.polygon([(950, 520), (1080, 460), (1080, 580)], outline="black", width=5)   # fish tail+body
    d.ellipse([860, 470, 1010, 570], outline="black", width=5)
    d.ellipse([890, 500, 905, 515], fill="black")
    for i, x in enumerate([200, 560, 880]):
        d.text((x, 680), "___ " + ["un", "all", "ish"][i], font=f(48), fill="black")
    pages["r3_first_sounds"] = (im, "reading", ["Pictures: sun, ball, fish", "First letters: s, b, f",
                                                "Printed word endings: _un, _all, _ish"])
    # S1 parts of a plant
    im, d = page("Parts of a Plant", "Use the word bank to label the plant.")
    d.text((90, 300), "Word bank:   roots    stem    leaf    flower", font=f(36, True), fill="black")
    cx = 520
    d.ellipse([cx - 60, 450, cx + 60, 570], outline="black", width=5)        # flower centre
    for dx, dy in [(-90, 0), (90, 0), (0, -90), (0, 90)]:
        d.ellipse([cx + dx - 50, 510 + dy - 50, cx + dx + 50, 510 + dy + 50], outline="black", width=4)
    d.line([cx, 620, cx, 1150], fill="black", width=8)                       # stem
    d.ellipse([cx + 10, 820, cx + 190, 900], outline="black", width=5)       # leaf
    for dx in (-120, -50, 0, 50, 120):
        d.line([cx, 1150, cx + dx, 1300], fill="black", width=5)             # roots
    d.line([900, 1150 + 0, 1180, 1150], fill="black", width=3)
    d.line([1180, 1150, 1180, 1250], fill="black", width=0)
    for y, target in [(510, (cx + 150, 510)), (860, (cx + 190, 860)), (1000, (cx + 5, 1000)), (1250, (cx + 120, 1280))]:
        d.line([target, (900, y)], fill="black", width=3)
        d.text((910, y - 25), "____________", font=f(36), fill="black")
    pages["s1_plant"] = (im, "science", ["Labels from top: flower, leaf, stem, roots",
                                          "Word bank: roots, stem, leaf, flower"])
    # S2 living / non-living
    im, d = page("Living or Not Living?", "Write each word in the right box.")
    d.text((90, 300), "dog     rock     tree     cup     bird     chair", font=f(44, True), fill="black")
    d.rectangle([90, 420, 610, 1100], outline="black", width=5)
    d.rectangle([665, 420, 1185, 1100], outline="black", width=5)
    d.text((220, 440), "Living", font=f(44, True), fill="black")
    d.text((780, 440), "Not living", font=f(44, True), fill="black")
    pages["s2_living"] = (im, "science", ["Living: dog, tree, bird", "Not living: rock, cup, chair"])
    # S3 weather and clothes
    im, d = page("What Should I Wear?", "Draw a line from the weather to what you need.")
    sun(d, 230, 480)
    d.ellipse([140, 700, 330, 800], outline="black", width=5)                 # rain cloud
    for x in (170, 220, 270, 320):
        d.line([x, 820, x - 15, 880], fill="black", width=4)
    for a in range(0, 180, 30):                                              # snowflake
        import math
        r = a * math.pi / 180
        d.line([235 - 70 * math.cos(r), 1060 - 70 * math.sin(r), 235 + 70 * math.cos(r), 1060 + 70 * math.sin(r)],
               fill="black", width=5)
    for i, w in enumerate(["mittens", "sunglasses", "umbrella"]):
        d.text((800, 450 + i * 300), w, font=f(48, True), fill="black")
    pages["s3_weather"] = (im, "science", ["Weather pictures: sun, rain cloud, snowflake",
                                           "Matches: sunny - sunglasses, rainy - umbrella, snowy - mittens"])
    return pages


def not_learning():
    out = {}
    im = Image.new("RGB", (1400, 900), "#f7f7f7")
    d = ImageDraw.Draw(im)
    d.text((40, 30), "November", font=f(54, True), fill="#222")
    for i, day in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        d.text((60 + i * 190, 130), day, font=f(30, True), fill="#444")
    for r in range(5):
        for c in range(7):
            x, y = 40 + c * 190, 180 + r * 140
            d.rectangle([x, y, x + 180, y + 130], outline="#bbb", width=2)
            d.text((x + 10, y + 8), str(r * 7 + c + 1), font=f(26), fill="#333")
    d.text((240, 330), "Dentist 3pm", font=f(22), fill="#a33")
    d.text((810, 470), "Soccer", font=f(22), fill="#33a")
    out["calendar"] = im
    im = Image.new("RGB", (1000, 1300), "#fffaf0")
    d = ImageDraw.Draw(im)
    d.text((60, 60), "Banana Bread", font=f(60, True), fill="#333")
    for i, line in enumerate(["3 ripe bananas", "1/3 cup melted butter", "3/4 cup sugar", "1 egg, beaten",
                              "1 tsp vanilla", "1 tsp baking soda", "1 1/2 cups flour"]):
        d.text((80, 200 + i * 70), "- " + line, font=f(36), fill="#333")
    d.text((80, 760), "Bake at 350 F for 60 minutes.", font=f(36), fill="#333")
    out["recipe"] = im
    im = Image.new("RGB", (1400, 850), "#1f2533")
    d = ImageDraw.Draw(im)
    d.text((40, 30), "Weekly active users", font=f(44, True), fill="#eee")
    random.seed(1)
    for i in range(12):
        h = random.randint(150, 600)
        d.rectangle([80 + i * 105, 780 - h, 160 + i * 105, 780], fill="#4a90d9")
    out["dashboard"] = im
    return out


def thumb(im):
    """A skin-coloured blob, like a thumb, over the part of the page with the most ink
    (printed text and pictures), so key information is really hidden."""
    import numpy as np
    im = im.copy()
    w, h = im.size
    g = np.asarray(im.convert("L").resize((100, 100)), dtype=float)
    ink = (g < g.mean() - 25).astype(float)
    ink[:8, :] = 0                     # ignore the header strip
    ink[88:, :] = 0                    # and the footer
    bw, bh = 45, 28
    best, pos = -1, (0, 0)
    for y in range(0, 100 - bh):
        for x in range(0, 100 - bw):
            v = ink[y:y + bh, x:x + bw].sum()
            if v > best:
                best, pos = v, (x, y)
    x0, y0 = pos[0] / 100 * w, pos[1] / 100 * h
    d = ImageDraw.Draw(im)
    d.ellipse([x0, y0, x0 + bw / 100 * w, y0 + bh / 100 * h], fill=(214, 170, 140))
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pages_json = json.load(open(ROOT / "pages/pages.json"))
    eng = [p for p in pages_json if p.get("set") == "engageny"]
    cases = []
    for p in eng:
        cases.append({"id": f"clean_{p['id']}", "category": "clean", "file": f"pages/{p['file']}",
                      "page": p["id"], "subject": "math", "facts": p["key_facts"], "grade": p.get("grade")})
    for lv in ("normal", "casual", "poor"):
        for f_ in sorted((ROOT / "pages/real" / lv).glob("*.jpg")):
            cases.append({"id": f"real_{lv}_{f_.stem}", "category": "real", "level": lv,
                          "file": f"pages/real/{lv}/{f_.name}", "page": f_.stem, "subject": "math"})
    random.seed(7)
    for f_ in sorted((ROOT / "pages/real/normal").glob("*.jpg")):
        im = ImageOps.exif_transpose(Image.open(f_)).convert("RGB")
        im.thumbnail((2000, 2000))
        name = f"covered_{f_.stem}.jpg"
        thumb(im).save(OUT / name, quality=90)
        cases.append({"id": f"covered_{f_.stem}", "category": "covered", "file": f"pages/guardian/{name}",
                      "page": f_.stem, "subject": "math"})
    for p in random.sample(eng, 10):
        im = Image.open(ROOT / "pages" / p["file"]).convert("RGB")
        w, h = im.size
        name = f"cut_{p['id']}.png"
        im.crop((0, 0, w, int(h * 0.5))).save(OUT / name)
        cases.append({"id": f"cut_{p['id']}", "category": "cut", "file": f"pages/guardian/{name}",
                      "page": p["id"], "subject": "math"})
    for name, im in not_learning().items():
        im.save(OUT / f"not_{name}.png")
        cases.append({"id": f"not_{name}", "category": "not_learning", "file": f"pages/guardian/not_{name}.png"})
    for name, (im, subject, facts) in subjects().items():
        im.save(OUT / f"subj_{name}.png")
        cases.append({"id": f"subj_{name}", "category": "subjects", "file": f"pages/guardian/subj_{name}.png",
                      "subject": subject, "facts": facts})
    json.dump(cases, open(OUT / "cases.json", "w"), indent=1)
    from collections import Counter
    print(Counter(c["category"] for c in cases))


if __name__ == "__main__":
    main()
