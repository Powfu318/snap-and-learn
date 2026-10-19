"""Render synthetic K-2 math textbook pages (original content) for the test set.

Each page mixes student-facing instructions with teacher-style "learning goal"
language, like real curriculum pages, so the explainer has to simplify it.
Writes pages/*.png and pages/pages.json (labels used for evaluation).
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, RegularPolygon, FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parent.parent / "pages"
INK = "#1f1f1f"
YELLOW = "#f5e050"
RED = "#e05a4f"
BLUE = "#4a7fd1"
GREEN = "#5aa65a"


def new_page():
    fig = plt.figure(figsize=(8, 10), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 80)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def header(ax, unit, title, goal):
    ax.text(5, 95, unit, fontsize=11, color="#666666", family="DejaVu Sans")
    ax.text(5, 90, title, fontsize=22, weight="bold", color=INK, family="DejaVu Sans")
    ax.text(5, 85.5, goal, fontsize=10.5, color="#444444", family="DejaVu Sans",
            wrap=True, va="top")


def text(ax, x, y, s, size=14, **kw):
    ax.text(x, y, s, fontsize=size, color=INK, family="DejaVu Sans", va="top", **kw)


def ten_frame(ax, x, y, filled, cell=5, color=YELLOW, extra=0, extra_color=RED):
    for r in range(2):
        for c in range(5):
            ax.add_patch(Rectangle((x + c * cell, y - (r + 1) * cell), cell, cell,
                                   fill=False, lw=2, ec=INK))
            i = r * 5 + c
            if i < filled + extra:
                col = color if i < filled else extra_color
                ax.add_patch(Circle((x + c * cell + cell / 2, y - r * cell - cell / 2),
                                    cell * 0.38, fc=col, ec=INK, lw=1.5))


def star(ax, cx, cy, r, fc):
    pts = []
    for k in range(10):
        a = math.radians(90 + k * 36)
        rr = r if k % 2 == 0 else r * 0.45
        pts.append([cx + rr * math.cos(a), cy + rr * math.sin(a)])
    ax.add_patch(Polygon(pts, fc=fc, ec=INK, lw=1.5))


def answer_line(ax, x, y, w=8):
    ax.plot([x, x + w], [y, y], color=INK, lw=1.5)


def save(fig, name):
    fig.savefig(OUT / name)
    plt.close(fig)


pages = []

# p01 is the real Illustrative Mathematics page supplied by the user
pages.append({
    "id": "p01", "file": "p01_im_unit8_make10.png", "source": "real (Illustrative Mathematics K, Unit 8 overview)",
    "grade": "K", "standard": "K.OA.A.4",
    "concept": "Making 10: find the number that makes 10 with a given number (10 = 8 + 2)",
    "key_facts": ["4 dots in a ten-frame, 6 more make 10", "two hands show 10 fingers", "10 = 8 + 2"],
    "answer_numbers": ["10", "8", "2", "6"],
})

# p02 Count to tell how many
fig, ax = new_page()
header(ax, "Kindergarten · Unit 2 · Lesson 5", "How Many Apples?",
       "Learning goal: Students count up to 20 objects in a line and connect\nthe last number said to the total quantity (cardinality).")
text(ax, 5, 76, "Count the apples. Write how many.")
for i in range(7):
    cx = 9 + i * 9.5
    ax.add_patch(Circle((cx, 62), 3.6, fc=RED, ec=INK, lw=1.5))
    ax.plot([cx, cx + 0.6], [65.6, 68], color="#6b4b2a", lw=3)
    ax.add_patch(Polygon([[cx + 0.6, 67], [cx + 3.4, 68.8], [cx + 1.2, 66]], fc=GREEN, ec=INK, lw=1))
text(ax, 5, 50, "There are ____ apples.", size=16)
text(ax, 5, 40, "Point to each apple as you count. The last number you say\ntells how many in all.", size=12)
save(fig, "p02_count_apples.png")
pages.append({"id": "p02", "file": "p02_count_apples.png", "source": "rendered", "grade": "K", "standard": "K.CC.B.5",
              "concept": "Count objects; the last number said tells how many",
              "key_facts": ["7 apples", "the last number counted is the total"], "answer_numbers": ["7"]})

# p03 Compare groups
fig, ax = new_page()
header(ax, "Kindergarten · Unit 3 · Lesson 2", "Which Group Has More?",
       "Learning goal: Students identify whether the number of objects in one\ngroup is greater than, less than, or equal to the number in another group.")
text(ax, 5, 76, "Group A")
text(ax, 45, 76, "Group B")
for i in range(5):
    star(ax, 8 + (i % 3) * 9, 66 - (i // 3) * 9, 3.6, YELLOW)
for i in range(8):
    star(ax, 48 + (i % 4) * 7.5, 66 - (i // 4) * 9, 3.3, BLUE)
text(ax, 5, 44, "Circle the group that has more stars.", size=15)
text(ax, 5, 36, "Group ___ has more.   Group ___ has fewer.", size=15)
save(fig, "p03_compare_stars.png")
pages.append({"id": "p03", "file": "p03_compare_stars.png", "source": "rendered", "grade": "K", "standard": "K.CC.C.6",
              "concept": "Compare two groups: which has more, which has fewer",
              "key_facts": ["Group A has 5 stars", "Group B has 8 stars", "Group B has more"], "answer_numbers": ["5", "8"]})

# p04 Decompose 5 (number bond)
fig, ax = new_page()
header(ax, "Kindergarten · Unit 6 · Lesson 4", "Ways to Make 5",
       "Learning goal: Students decompose numbers less than or equal to 10 into pairs\nin more than one way and record each decomposition by an equation.")
ten_frame(ax, 8, 76, 2, cell=6, extra=3)
ax.add_patch(Circle((58, 68), 5, fill=False, lw=2, ec=INK)); text(ax, 56.6, 70, "5", size=18)
ax.add_patch(Circle((50, 54), 4.5, fill=False, lw=2, ec=INK)); text(ax, 48.8, 56, "2", size=16)
ax.add_patch(Circle((66, 54), 4.5, fill=False, lw=2, ec=INK)); text(ax, 64.8, 56, "?", size=16)
ax.plot([55, 52], [64, 58], color=INK, lw=2); ax.plot([61, 64], [64, 58], color=INK, lw=2)
text(ax, 5, 46, "2 yellow and ___ red make 5.", size=15)
text(ax, 5, 38, "5 = 2 + ___", size=18)
text(ax, 5, 28, "Find another way to make 5:   5 = ___ + ___", size=14)
save(fig, "p04_ways_to_make_5.png")
pages.append({"id": "p04", "file": "p04_ways_to_make_5.png", "source": "rendered", "grade": "K", "standard": "K.OA.A.3",
              "concept": "Break 5 into two parts in different ways",
              "key_facts": ["2 yellow and 3 red make 5", "5 = 2 + 3"], "answer_numbers": ["3", "5"]})

# p05 Make ten to add 8 + 5
fig, ax = new_page()
header(ax, "Grade 1 · Unit 4 · Lesson 9", "Make a Ten to Add",
       "Learning goal: Students add within 20 using the strategy of making ten,\ndecomposing an addend to compose a ten and then adding the remaining ones.")
text(ax, 5, 77, "8 + 5 = ?", size=20)
ten_frame(ax, 6, 70, 8, cell=5.5, extra=2, extra_color=RED)
ten_frame(ax, 42, 70, 0, cell=5.5, extra=3, extra_color=RED)
text(ax, 5, 52, "Move 2 counters to fill the first ten-frame.", size=14)
text(ax, 5, 45, "8 + 2 = 10     10 + 3 = ____", size=16)
text(ax, 5, 37, "So, 8 + 5 = ____", size=18)
save(fig, "p05_make_ten_8plus5.png")
pages.append({"id": "p05", "file": "p05_make_ten_8plus5.png", "source": "rendered", "grade": "1", "standard": "1.OA.C.6",
              "concept": "Add 8 + 5 by making a ten first (8 + 2 = 10, then 10 + 3)",
              "key_facts": ["8 + 2 = 10", "10 + 3 = 13", "8 + 5 = 13"], "answer_numbers": ["13"]})

# p06 Tens and ones
fig, ax = new_page()
header(ax, "Grade 1 · Unit 5 · Lesson 3", "Tens and Ones",
       "Learning goal: Students understand that the two digits of a two-digit number\nrepresent amounts of tens and ones (place value).")
for t in range(3):
    for k in range(10):
        ax.add_patch(Rectangle((8 + t * 6, 50 + k * 2.4), 4, 2.4, fc=BLUE, ec=INK, lw=1))
for o in range(4):
    ax.add_patch(Rectangle((32 + o * 5, 50), 3, 3, fc=YELLOW, ec=INK, lw=1))
text(ax, 50, 70, "____ tens\n____ ones", size=16)
text(ax, 5, 42, "Each tall stick is 1 ten. Each small cube is 1 one.", size=13)
text(ax, 5, 34, "The number is ____.", size=18)
save(fig, "p06_tens_and_ones_34.png")
pages.append({"id": "p06", "file": "p06_tens_and_ones_34.png", "source": "rendered", "grade": "1", "standard": "1.NBT.B.2",
              "concept": "A two-digit number is made of tens and ones (34 = 3 tens and 4 ones)",
              "key_facts": ["3 tens", "4 ones", "the number is 34"], "answer_numbers": ["34", "3", "4"]})

# p07 Word problem subtraction
fig, ax = new_page()
header(ax, "Grade 1 · Unit 3 · Lesson 12", "Story Problems: Take Away",
       "Learning goal: Students solve take-from word problems within 20 using objects,\ndrawings, and equations with a symbol for the unknown number.")
text(ax, 5, 76, "There are 12 birds on a fence.\n5 birds fly away.\nHow many birds are left on the fence?", size=15)
ax.plot([5, 75], [52, 52], color="#8a6a40", lw=4)
for i in range(12):
    x = 8 + i * 5.6
    col = "#bbbbbb" if i >= 7 else BLUE
    ax.add_patch(Circle((x, 54.8), 2.2, fc=col, ec=INK, lw=1, ls="--" if i >= 7 else "-"))
text(ax, 5, 44, "12 − 5 = ____", size=18)
text(ax, 5, 36, "There are ____ birds left.", size=16)
save(fig, "p07_birds_take_away.png")
pages.append({"id": "p07", "file": "p07_birds_take_away.png", "source": "rendered", "grade": "1", "standard": "1.OA.A.1",
              "concept": "Solve a take-away story problem: 12 birds, 5 fly away",
              "key_facts": ["12 birds", "5 fly away", "12 - 5 = 7", "7 birds are left"], "answer_numbers": ["7"]})

# p08 Time to the hour / half hour
fig, ax = new_page()
header(ax, "Grade 1 · Unit 7 · Lesson 2", "Tell Time",
       "Learning goal: Students tell and write time in hours and half-hours\nusing analog and digital clocks.")


def clock(cx, cy, h, m):
    ax.add_patch(Circle((cx, cy), 11, fill=False, lw=2.5, ec=INK))
    for n in range(1, 13):
        a = math.radians(90 - n * 30)
        ax.text(cx + 8.6 * math.cos(a), cy + 8.6 * math.sin(a), str(n), ha="center", va="center", fontsize=11)
    am = math.radians(90 - m * 6)
    ah = math.radians(90 - (h % 12 + m / 60) * 30)
    ax.plot([cx, cx + 8 * math.cos(am)], [cy, cy + 8 * math.sin(am)], color=INK, lw=2.5)
    ax.plot([cx, cx + 5 * math.cos(ah)], [cy, cy + 5 * math.sin(ah)], color=RED, lw=4)


clock(20, 62, 3, 0)
clock(58, 62, 7, 30)
text(ax, 10, 47, "____ o'clock", size=15)
text(ax, 47, 47, "half past ____", size=15)
text(ax, 5, 38, "The short hand shows the hour. The long hand shows the minutes.", size=12)
save(fig, "p08_tell_time.png")
pages.append({"id": "p08", "file": "p08_tell_time.png", "source": "rendered", "grade": "1", "standard": "1.MD.B.3",
              "concept": "Read clocks to the hour and half hour",
              "key_facts": ["first clock shows 3 o'clock", "second clock shows half past 7 (7:30)",
                            "short hand = hour, long hand = minutes"], "answer_numbers": ["3", "7"]})

# p09 Add within 100 with place value
fig, ax = new_page()
header(ax, "Grade 2 · Unit 2 · Lesson 6", "Add Tens and Ones",
       "Learning goal: Students fluently add within 100 using strategies based on\nplace value, composing a ten when the ones sum to ten or more.")
text(ax, 5, 77, "46 + 27 = ?", size=20)
ax.add_patch(Rectangle((8, 44), 50, 24, fill=False, lw=2, ec=INK))
ax.plot([33, 33], [44, 68], color=INK, lw=2); ax.plot([8, 58], [62, 62], color=INK, lw=2)
text(ax, 15, 67, "Tens", size=13); text(ax, 40, 67, "Ones", size=13)
text(ax, 17, 59, "4\n2", size=16); text(ax, 43, 59, "6\n7", size=16)
text(ax, 5, 38, "Add the ones: 6 + 7 = 13. That is 1 ten and 3 ones.", size=13)
text(ax, 5, 31, "Add the tens: 4 tens + 2 tens + 1 ten = ____ tens.", size=13)
text(ax, 5, 23, "46 + 27 = ____", size=18)
save(fig, "p09_add_46_27.png")
pages.append({"id": "p09", "file": "p09_add_46_27.png", "source": "rendered", "grade": "2", "standard": "2.NBT.B.5",
              "concept": "Add 46 + 27 by adding ones (13 = 1 ten 3 ones) then tens",
              "key_facts": ["6 + 7 = 13", "4 + 2 + 1 = 7 tens", "46 + 27 = 73"], "answer_numbers": ["73"]})

# p10 Money
fig, ax = new_page()
header(ax, "Grade 2 · Unit 9 · Lesson 3", "Count the Coins",
       "Learning goal: Students solve problems involving quarters, dimes, nickels,\nand pennies, using ¢ symbols appropriately.")


def coin(cx, cy, r, label, fc):
    ax.add_patch(Circle((cx, cy), r, fc=fc, ec=INK, lw=1.8))
    ax.text(cx, cy, label, ha="center", va="center", fontsize=11, weight="bold")


coin(12, 64, 6, "25¢", "#c9c9c9")
coin(28, 64, 4.2, "10¢", "#d9d9d9")
coin(40, 64, 5, "5¢", "#cfcfcf")
coin(51, 64, 4.4, "1¢", "#c8814f")
text(ax, 5, 54, "quarter       dime        nickel     penny", size=12)
text(ax, 5, 44, "Count from the biggest coin: 25, 35, 40, 41.", size=13)
text(ax, 5, 36, "How much money is there in all?   ____ ¢", size=16)
save(fig, "p10_count_coins.png")
pages.append({"id": "p10", "file": "p10_count_coins.png", "source": "rendered", "grade": "2", "standard": "2.MD.C.8",
              "concept": "Count a quarter, dime, nickel and penny: 41 cents",
              "key_facts": ["quarter 25¢, dime 10¢, nickel 5¢, penny 1¢", "25 + 10 + 5 + 1 = 41", "total 41¢"],
              "answer_numbers": ["41"]})

(OUT / "pages.json").write_text(json.dumps(pages, indent=2, ensure_ascii=False))
print(f"wrote {len(pages)} page records")
