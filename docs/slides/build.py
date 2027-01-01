"""Build the slides. Needs pymupdf. The fonts come from fonts.pdf.

    python docs/slides/build.py

Slides appear in the order they are written below.
"""
import csv
from datetime import datetime
import math
from pathlib import Path

import pymupdf

from kit import (
    BLUSH,
    BOLD,
    CARD,
    GRAY,
    INK,
    LAVENDER,
    LILAC,
    LINE,
    MONO,
    NAVY,
    RED,
    REGULAR,
    TITLE,
    WHITE,
    Slide,
    find_faces,
)

HERE = Path(__file__).resolve().parent
DECK = HERE.parent / "tabpfn_intro_slides.pdf"

deck = pymupdf.open(HERE / "fonts.pdf")
faces = find_faces(deck)

story = []  # (page, section) in the order shown
drawn = []


def new(section, title):
    slide = Slide(deck, faces)
    if title:
        slide.head(section, title)
    drawn.append(slide)
    story.append((slide.number, section))
    return slide


P1, P2, P3 = "Part 1: how it works", "Part 2: using it", "Part 3: history and what is next"
APPENDIX = "Appendix"

# the running examples, and the columns for three and four cards
LOAN = [("$30k", "$22k", "Yes"), ("$80k", "$10k", "No"), ("$45k", "$30k", "Yes"), ("$60k", "$12k", "No")]
PEOPLE = [
    ("C-1041", "48", "$42", "0", "No"),
    ("C-1042", "3", "$89", "5", "Yes"),
    ("C-1043", "27", "$61", "1", "No"),
    ("C-1044", "5", "$95", "4", "Yes"),
    ("C-1045", "60", "$38", "0", "No"),
    ("C-1046", "4", "$92", "3", "?"),
]
C3 = [(96, 495.8), (519.8, 920.2), (944.2, 1344)]
C4 = [(96 + 318 * i, 96 + 318 * i + 294) for i in range(4)]

# TabPFN from scratch
slide = new("", "")
slide.text(96, 330, "TabPFN from scratch", 84, TITLE)
slide.rect(96, 400, 1344, 403, RED)
slide.text(
    96, 452, "How can one model read any table? And when should you use it?", 24, color=GRAY
)
slide.code("README.md")

# TabPFN in one minute
slide = new("Summary", "TabPFN in one minute")
slide.code("README.md")
for (x0, x1), title, lines in zip(
    C3,
    ["What it is", "How it learned", "Why use it"],
    [
        [
            "One model that fills in missing",
            "answers in a table: who will leave,",
            "who is sick, what a house is worth.",
        ],
        ["It practiced on millions of made-up", "tables. Some answers were hidden,", "and it had to guess them."],
        ["Give it your table and it answers.", "There is nothing to train or tune,", "and it says how sure it is."],
    ],
):
    slide.card(x0, 186, x1, 372)
    slide.text(x0 + 18, 230, title, 28.5, TITLE)
    slide.lines(x0 + 18, 272, lines, 22.5, 31)
slide.text(96, 424, "This lesson has three parts", 26, TITLE)
for (x0, x1), part, title, lines in zip(
    C3,
    ["Part 1", "Part 2", "Part 3"],
    ["How it works", "Using it", "History and what is next"],
    [
        ["How it practices, what it shares", "with BERT, and what the cache is."],
        ["Patients, houses and a forecast.", "Then, when should you use it?"],
        ["How six versions compare, and what", "is still hard, like cause and effect."],
    ],
):
    slide.rect(x0, 446, x1, 690, WHITE, NAVY, 1.5)
    slide.rect(x0, 446, x1, 494, NAVY)
    slide.text(x0 + 18, 478, part, 23, BOLD, WHITE)
    slide.text(x0 + 18, 540, title, 27, TITLE)
    slide.lines(x0 + 18, 584, lines, 21.5, 30)
slide.foot("TabPFN stands for Tabular Prior-data Fitted Network. It is made by Prior Labs.")

# Will this customer leave?
slide = new("Summary", "Will this customer leave?")
slide.code("Predict, section 1", label="Related")
slide.table(
    96,
    190,
    [("Customer", 170), ("Months", 130), ("Fee", 120), ("Calls", 120), ("Left?", 120)],
    PEOPLE,
    row_height=58,
    head_height=50,
    size=24,
    mark=(5,),
)
slide.card(804, 190, 1344, 408)
slide.text(822, 232, "What stands out?", 28.5, TITLE)
slide.lines(822, 272, ["C-1042 and C-1044 were new, paid", "a lot and called often. Both left."])
slide.text(822, 352, "The others rarely called, and they", 22.5)
slide.text(822, 381, "stayed for years.")
slide.card(804, 432, 1344, 588)
slide.text(822, 474, "Now look at C-1046", 28.5, TITLE)
slide.lines(822, 514, ["4 months, $92, 3 calls. That looks like the", "two who left, so our guess is **yes.**"])
slide.strip(
    612,
    696,
    "TabPFN does the same: it uses rows with answers to fill in the missing one.",
    "Remember C-1046. We will come back to this customer.",
)
slide.foot("Example values are illustrative.")

# Practice first, then read your table
slide = new(P1, "Practice first, then read your table")
slide.code("Build a tiny TabPFN")
slide.rect(96, 180, 1344, 232, CARD)
slide.text(
    114,
    214,
    "Think of a student before an exam. The questions will be new, but they have practiced many like them.",
    24,
)
for x0, x1, c, bg, h, sub, a, b, ls, end in [
    (
        96,
        708,
        RED,
        BLUSH,
        "1. Practice",
        "Once, by the people who build the model",
        "Made-up tables",
        "TabPFN improves",
        ["It fills in missing answers in table after", "table, and gets a little better each time."],
        "Slow, but done only once",
    ),
    (
        732,
        1344,
        NAVY,
        tuple((int(h, 16) / 255 for h in ("EB", "EA", REGULAR))),
        "2. Use",
        "Every time, by you",
        "Your table",
        "Answers",
        ["It reads your rows, finds the pattern and", "fills in the blank, as you did."],
        "Fast: one read, no training",
    ),
]:
    slide.rect(x0, 256, x1, 690, bg)
    slide.rect(x0, 256, x1, 336, c)
    slide.text(x0 + 18, 292, h, 28.5, TITLE, WHITE)
    slide.text(x0 + 18, 322, sub, 21, color=WHITE)
    slide.rect(x0 + 36, 372, x0 + 270, 462, WHITE, INK, 1)
    slide.text(x0 + 153, 425, a, 25, BOLD, align="c")
    slide.rect(x1 - 270, 372, x1 - 36, 462, WHITE, INK, 1)
    slide.text(x1 - 153, 425, b, 25, BOLD, align="c")
    slide.arrow(x0 + 274, x1 - 274, 417, c)
    slide.lines(x0 + 36, 520, ls, 25, 34)
    slide.text(x0 + 36, 654, end, 24, BOLD, c)
slide.foot(
    "The “prior data” in TabPFN’s full name means these made-up practice tables."
)

# Where do the practice tables come from?
slide = new(P1, "Where do the practice tables come from?")
slide.code("Build a tiny TabPFN, section 1")
slide.rect(96, 180, 1344, 232, CARD)
slide.text(114, 214, "A computer makes them up, like the flights in a flight simulator.", 24)
for i, (h, b) in enumerate(
    [
        ("1. Invent a rule", ["Pick a random rule that links", "the columns."]),
        ("2. Fill in a table", ["Make up random rows. The rule", "fills in the last column."]),
        ("3. Hide some answers", ["The model guesses them, sees the", "real answers, and improves."]),
    ]
):
    (x0, x1) = C3[i]
    slide.card(x0, 256, x1, 600)
    slide.text(x0 + 18, 294, h, 28.5, TITLE)
    slide.lines(x0 + 18, 329, b)
    if i:
        slide.table(
            x0 + 18,
            384,
            [("Income", 120), ("Debt", 114), ("Missed?", 130)],
            LOAN if i == 1 else LOAN[:2] + [(a, b, "?") for (a, b, _) in LOAN[2:]],
            row_height=40.5,
            head_height=36,
            size=20,
            mark=(2, 3) if i == 2 else (),
        )
(x0, x1) = C3[0]
slide.rect(114, 384, x1 - 18, 582, WHITE, LINE)
m = (x0 + x1) / 2
slide.text(m, 428, "If debt is more than", align="c")
slide.text(m, 458, "half of income", align="c")
slide.text(m, 500, "then", 20, color=GRAY, align="c")
slide.text(m, 542, "the person misses a payment", 22.5, BOLD, RED, "c")
slide.arrow(497, 518, 428)
slide.arrow(921.5, 942.5, 428)
slide.strip(
    620,
    704,
    "Then we start again with a new rule: 80,000 times for the small nanoTabPFN, over 100 million for TabPFN.",
    "**Why not real tables?** They are often private and hard to collect. Here we never run out, and we know every answer.",
)
slide.foot("The rule and values are illustrative. Table counts: arxiv.org/abs/2511.03634 and Nature 637, 319–326.")

# The recipe for a practice table
slide = new(P1, "The recipe for a practice table")
slide.code("Build a tiny TabPFN, section 1")
slide.rect(96, 180, 520, 560, WHITE, LINE)
slide.text(114, 216, "1. Draw a random web of causes", 25, TITLE)


def node(x, y, t, c=NAVY, tc=WHITE):
    slide.circle(x, y, 27, c)
    slide.text(x, y + 8, t, 24, BOLD, tc, "c")


def edge(a, b, c=INK):
    ((x0, y0), (x1, y1)) = (a, b)
    L = math.hypot(x1 - x0, y1 - y0)
    (ux, uy) = ((x1 - x0) / L, (y1 - y0) / L)
    p0 = (x0 + 30 * ux, y0 + 30 * uy)
    p1 = (x1 - 33 * ux, y1 - 33 * uy)
    m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    slide.curve(*p0, *m, *m, *p1, c)


(PA, PB, PC, PD, PH, PE) = ((170, 290), (300, 290), (300, 400), (440, 345), (170, 400), (440, 262))
for a, b in ((PA, PB), (PB, PD), (PC, PD), (PH, PC), (PH, PB)):
    edge(a, b)
node(*PA, "A")
node(*PB, "B")
node(*PC, "C")
node(*PD, "D", RED)
node(*PH, "?", LINE, INK)
node(*PE, "E", LINE, INK)
slide.lines(
    114,
    492,
    ["**D** is the answer. **?** is a cause nobody recorded.", "**E** is a useless column: it affects nothing."],
    19.5,
    27,
)
slide.arrow(524, 552, 370)
slide.rect(556, 180, 884, 560, WHITE, LINE)
slide.text(574, 216, "2. Run numbers through", 25, TITLE)
slide.table(
    574,
    244,
    [("A", 58), ("B", 58), ("C", 58), ("E", 52), ("D", 66)],
    [
        ("0.4", "1.1", "0.2", "7", "No"),
        ("2.1", "3.0", "–", "3", "Yes"),
        ("1.3", "2.2", "9.8", "5", "Yes"),
        ("0.9", "1.6", "0.5", "1", "No"),
    ],
    row_height=42,
    head_height=38,
    size=20,
    head_color=NAVY,
)
slide.lines(
    574, 486, ["Then we spoil it: add noise,", "a gap and an odd value. The", "columns mean nothing yet."], 20, 27
)
slide.arrow(888, 916, 370)
slide.rect(920, 180, 1344, 560, WHITE, LINE)
slide.text(938, 216, "3. Read it as a real story", 25, TITLE)
for y, h, a, b, c in (
    (244, "A bank", "income", "debt", "missed payment"),
    (344, "A hospital", "age", "blood pressure", "disease"),
    (444, "A shop", "season", "visitors", "sales"),
):
    slide.rect(938, y, 1326, y + 88, CARD)
    slide.text(952, y + 30, h, 20, BOLD, RED)
    x = 952
    for i, t in enumerate((a, b, c)):
        w = slide.text(x, y + 66, t, 20.5)
        x += w + 6
        if i < 2:
            slide.arrow(x, x + 24, y + 60)
            x += 30
slide.strip(
    580,
    704,
    "The numbers are random, but they are connected the way real data is.",
    "Each table has its own rule, so remembering old tables does not help. The model has to learn **how to find a rule.**",
    "The recipe also uses curves, thresholds and columns that do not matter, like E.",
)
slide.foot(
    "The web and values are illustrative. Design: TabPFN v2, Nature 637, 319–326, which used about 130 million such tables."
)

# Practice: guess, check, improve
slide = new(P1, "Practice: guess, check, improve")
slide.code("Build a tiny TabPFN, section 3", "tiny.py: mean_accuracy")
for i, (h, b) in enumerate(
    [
        ("1. Read", ["The rows that", "have answers"]),
        ("2. Guess", ["The answers that", "are hidden"]),
        ("3. Check", ["Compare each guess", "with the truth"]),
        ("4. Improve", ["Change a little, so the", "next guess is better"]),
    ]
):
    (x0, x1) = C4[i]
    slide.card(x0, 186, x1, 312)
    slide.text(x0 + 18, 226, h, 28.5, TITLE)
    slide.lines(x0 + 18, 260, b, step=28)
    if i < 3:
        slide.arrow(x1 + 1, x1 + 23, 249)
curve = [
    (0, 0.5433),
    (800, 0.64),
    (1600, 0.6883),
    (3200, 0.81),
    (4800, 0.845),
    (8000, 0.86),
    (16000, 0.8883),
    (24000, 0.9083),
    (32000, 0.8983),
    (40000, 0.91),
    (48000, 0.9133),
    (56000, 0.8983),
    (64000, 0.905),
    (72000, 0.915),
    (80000, 0.9083),
]
(X0, X1, Y0, Y1) = (190, 1000, 660, 400)
(lo, hi) = (0.5, 1.0)
px = lambda n: X0 + (X1 - X0) * n / 80000
py = lambda a: Y0 - (Y0 - Y1) * (a - lo) / (hi - lo)
slide.text(96, 362, "Does it work? Our tiny model’s correct answers on tables it never practiced on", 24, BOLD)
for a in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
    slide.rect(X0, py(a), X1, py(a) + 0.75, LINE)
    slide.text(X0 - 14, py(a) + 7, f"{a:.0%}", 19.5, color=GRAY, align="r")
for n in (0, 20000, 40000, 60000, 80000):
    slide.text(px(n), Y0 + 28, f"{n:,}", 19.5, color=GRAY, align="c")
slide.text((X0 + X1) / 2, Y0 + 52, "made-up tables seen so far", 19.5, color=GRAY, align="c")
pts = [(px(n), py(a)) for (n, a) in curve]
slide.polyline(pts, RED, 3)
for x, y in pts:
    slide.rect(x - 4, y - 4, x + 4, y + 4, RED)
slide.card(1040, 400, 1344, 690)
slide.text(1058, 440, "It starts by guessing", 26, TITLE)
slide.lines(1058, 474, ["50% is a coin flip."])
slide.text(1058, 530, "Then it learns", 26, TITLE)
slide.lines(
    1058,
    564,
    [
        f"After {curve[-1][0]:,} tables it gets",
        "about %d in 100 right. Most" % round(curve[-1][1] * 100),
        "of the gain comes early.",
    ],
)
slide.foot("Our own run of the larger model in notebook 4_build_tiny_tabpfn. Three test tables, 200 rows each.")

# First, what is an encoder?
slide = new(P1, "First, what is an encoder?")
slide.code("Build a tiny TabPFN, section 2", label="Related")
TK = ["The", "capital", "of", "France", "is", "[MASK]"]
yr = lambda i: 246 + 52 * i
for x0, x1, h in (
    (96, 262, "1. Words in"),
    (296, 482, "2. To numbers"),
    (946, 1132, "4. Same size out"),
    (1166, 1344, "5. The answer"),
):
    slide.card(x0, 180, x1, 584)
    slide.text(x0 + 12, 220, h, 24, TITLE)
slide.rect(516, 180, 912, 584, WHITE, NAVY, 2)
slide.rect(516, 180, 912, 232, NAVY)
slide.text(530, 215, "3. The encoder", 24, TITLE, WHITE)
slide.text(900, 214, "repeated 12 times", 19, color=WHITE, align="r")
for i, t in enumerate(TK):
    y = yr(i)
    last = i == 5
    slide.rect(110, y, 248, y + 40, BLUSH if last else WHITE, RED if last else LINE, 1.5 if last else 0.75)
    slide.text(179, y + 27, t, 21.5, color=RED if last else INK, align="c")
    slide.chip(324, y + 10, 20 + i, pale=last, count=6, width=19, height=20)
    slide.chip(974, y + 10, 60 + i, count=6, width=19, height=20)
for a in (264, 484, 914, 1134):
    slide.arrow(a + 1, a + 30, 402, INK)
slide.rect(532, 248, 896, 458, CARD)
slide.text(546, 277, "Self-attention", 22, BOLD, NAVY)
slide.text(546, 304, "every word looks at every word", 20)
dx = [566 + 59 * i for i in range(6)]
for i, x in enumerate(dx):
    slide.rect(x - 16, 396, x + 16, 414, RED if i == 5 else NAVY)
    slide.text(x, 440, TK[i] if i < 5 else "[M]", 17, color=RED if i == 5 else GRAY, align="c")
for a, b in ((0, 2), (1, 3), (2, 4), (0, 4)):
    slide.curve(
        dx[a], 393, dx[a] + 6, 393 - 17 * (b - a), dx[b] - 6, 393 - 17 * (b - a), dx[b], 393, LILAC, 1.4, both=True
    )
for a in range(5):
    slide.curve(
        dx[a],
        393,
        dx[a] + 6,
        393 - 16 * (5 - a),
        dx[5] - 6 - 3 * a,
        393 - 16 * (5 - a),
        dx[5] - 9 + 4 * a,
        392,
        RED if a in (1, 3) else LILAC,
        2.2 if a in (1, 3) else 1.4,
    )
slide.rect(532, 486, 896, 568, CARD)
slide.text(546, 516, "Small network", 22, BOLD, NAVY)
slide.text(546, 546, "updates each word’s numbers", 20)
slide.arrow_down(714, 461, 484, NAVY)
yb = yr(5)
slide.rect(1178, yb - 40, 1332, yb + 50, WHITE, INK, 1.5)
slide.text(1190, yb - 8, "Paris", 21.5)
slide.text(1320, yb - 8, "92%", 21, BOLD, RED, "r")
slide.text(1190, yb + 30, "Lyon", 21.5)
slide.text(1320, yb + 30, "3%", 21, BOLD, align="r")
slide.lines(1178, 262, ["Only the", "[MASK] row goes", "to a last layer,", "which picks", "a word."], 20.5, 29)
slide.strip(
    600,
    710,
    "This is BERT, a language model. It reads all the words at once, then returns a list for each.",
    "The list for [MASK] now also holds clues from the other words, such as capital and France.",
    "To look, a word asks (query), the others say what they have (key) and hand it over (value).",
)
slide.foot(
    "Shown for BERT base, arxiv.org/abs/1810.04805. Lists are drawn with 6 numbers, the real ones have 768. Values are illustrative."
)

# nanoTabPFN: the same picture, for a table
slide = new(P1, "nanoTabPFN: the same picture, for a table")
slide.code("Build a tiny TabPFN, section 2")
GRID = [("48", "0", "No"), ("3", "5", "Yes"), ("5", "4", "Yes"), ("4", "3", "?")]
for x0, x1, title in (
    (96, 276, "1. Cells in"),
    (310, 490, "2. To numbers"),
    (938, 1118, "4. Same size out"),
    (1152, 1344, "5. The answer"),
):
    slide.card(x0, 180, x1, 584)
    slide.text(x0 + 12, 220, title, 24, TITLE)
slide.rect(524, 180, 904, 584, WHITE, NAVY, 2)
slide.rect(524, 180, 904, 232, NAVY)
slide.text(538, 215, "3. The encoder", 24, TITLE, WHITE)
slide.text(892, 214, "repeated 3 times", 19, color=WHITE, align="r")
for a in (278, 492, 906, 1120):
    slide.arrow(a, a + 30, 402, INK)
for c, name in enumerate(("Months", "Calls", "Left?")):
    for x in (104, 318, 946):
        slide.text(x + 27 + 55 * c, 268, name, 16.5, color=GRAY, align="c")
for r, row in enumerate(GRID):
    y = 282 + 64 * r
    for c, value in enumerate(row):
        asked = value == "?"
        slide.rect(
            106 + 55 * c,
            y,
            156 + 55 * c,
            y + 42,
            BLUSH if r == 3 else WHITE,
            RED if asked else LINE,
            1.5 if asked else 0.75,
        )
        slide.text(131 + 55 * c, y + 28, value, 21, BOLD if asked else REGULAR, RED if asked else INK, "c")
        slide.chip(322 + 55 * c, y + 12, 40 + 3 * r + c, pale=asked, count=3, width=13, height=18)
        slide.chip(950 + 55 * c, y + 12, 80 + 3 * r + c, count=3, width=13, height=18)

# inside the encoder: across, down, and a small network
slide.rect(536, 246, 708, 470, CARD)
slide.rect(720, 246, 892, 470, CARD)
slide.text(548, 274, "Look across", 21, BOLD, NAVY)
slide.text(732, 274, "Look down", 21, BOLD, NAVY)
for i, (x, name) in enumerate(((566, "Months"), (620, "Calls"), (676, "?"))):
    slide.rect(x - 17, 376, x + 17, 396, RED if i == 2 else NAVY)
    slide.text(x, 422, name, 16.5, color=RED if i == 2 else GRAY, align="c")
slide.curve(566, 373, 572, 318, 668, 318, 680, 371, RED)
slide.curve(620, 373, 626, 346, 662, 346, 671, 371, RED)
slide.text(622, 454, "along the row", 18.5, color=GRAY, align="c")
for r in range(4):
    slide.rect(752, 296 + 38 * r, 786, 316 + 38 * r, RED if r == 3 else NAVY)
for r, reach in ((0, 62), (1, 46), (2, 28)):
    y = 306 + 38 * r
    slide.curve(789, y, 789 + reach, y + 4, 789 + reach, 412, 792, 420, RED)
slide.text(806, 454, "down the column", 18.5, color=GRAY, align="c")
slide.rect(536, 490, 892, 570, CARD)
slide.text(548, 519, "Small network", 21, BOLD, NAVY)
slide.text(548, 549, "updates each cell’s numbers", 20)
slide.arrow_down(714, 472, 488, NAVY)

slide.lines(
    1164, 262, ["Only the ? cell", "goes to a last", "layer, which", "gives a chance", "for each answer."], 20.5, 28
)
slide.rect(1164, 440, 1332, 540, WHITE, INK, 1.5)
slide.text(1178, 478, "Yes", 21.5)
slide.text(1318, 478, "84%", 21, BOLD, RED, "r")
slide.text(1178, 518, "No", 21.5)
slide.text(1318, 518, "16%", 21, BOLD, align="r")
slide.strip(
    600,
    710,
    "As in BERT, everything is read at once, and every cell gets back a list of the same size.",
    "But a table has two directions, so each cell looks twice: across its row, then down its column.",
    "**No other row may look at a new row.** New rows learn only from the rows with answers.",
)
slide.foot(
    "nanoTabPFN, arxiv.org/abs/2511.03634: 96 numbers per cell, drawn here as 3. Example values are illustrative."
)

# Like BERT, but for tables
slide = new(P1, "Like BERT, but for tables")
slide.code("Build a tiny TabPFN, section 2", "tiny.py: predict")
for x, c, h in ((96, RED, "BERT fills in a missing word"), (732, NAVY, "TabPFN fills in a missing answer")):
    slide.rect(x, 180, x + 612, 496, WHITE, c, 1.5)
    slide.rect(x, 180, x + 612, 226, c)
    slide.text(x + 18, 212, h, 25, TITLE, WHITE)
x = 112
toks = [("The", 54), ("capital", 82), ("of", 42), ("France", 80), ("is", 40), ("[MASK]", 98)]
cs = []
for i, (t, w) in enumerate(toks):
    last = i == 5
    slide.rect(x, 330, x + w, 370, BLUSH if last else CARD, RED if last else LINE, 1.5 if last else 0.75)
    slide.text(x + w / 2, 357, t, 21, color=RED if last else INK, align="c")
    slide.chip(x + w / 2 - 16, 380, 20 + i, pale=last, count=3, width=9, height=14)
    cs.append(x + w / 2)
    x += w + 7
for i in range(5):
    slide.curve(
        cs[i],
        326,
        cs[i] + 12,
        290 - (4 - i) * 13,
        cs[5] - 12 - 4 * (4 - i),
        290 - (4 - i) * 13,
        cs[5] - 3 * (4 - i) + 4,
        325,
        NAVY,
        1.8,
    )
slide.arrow(553, 580, 350, INK)
slide.rect(584, 306, 696, 394, WHITE, INK, 1.5)
slide.text(594, 342, "Paris", 21)
slide.text(686, 342, "92%", 20, BOLD, RED, "r")
slide.text(594, 376, "Lyon", 21)
slide.text(686, 376, "3%", 20, BOLD, align="r")
slide.lines(112, 440, ["The missing word gathers clues from", "every other word in the sentence."], 21, 28)
slide.table(
    752,
    244,
    [("Months", 86), ("Calls", 70), ("Left?", 80)],
    [("48", "0", "No"), ("3", "5", "Yes"), ("5", "4", "Yes"), ("4", "3", "?")],
    row_height=40,
    head_height=36,
    size=20,
    mark=(3,),
    head_color=NAVY,
)
ym = lambda r: 244 + 36 + 40 * r + 20
for r, k in ((0, 46), (1, 34), (2, 20)):
    slide.curve(962, ym(r), 988 + k, ym(r), 988 + k, ym(3) - 8, 970, ym(3) - 5 + 0 * r, RED, 1.8)
for a, k in ((790, 34), (868, 22)):
    slide.curve(a, 442, a + 8, 442 + k, 930, 442 + k, 936, 443, NAVY, 1.8)
slide.arrow(1040, 1070, ym(3), INK)
slide.rect(1074, ym(3) - 44, 1210, ym(3) + 44, WHITE, INK, 1.5)
slide.bars(1084, ym(3) - 34, [("Yes", 0.84), ("No", 0.16)], width=40, size=20, step=38)
slide.lines(
    1060,
    266,
    ["The missing answer gathers clues", "from **its own row** and from", "**the rows with answers.**"],
    20,
    27,
)
slide.rect(96, 512, 1344, 546, CARD)
slide.text(400, 536, "BERT", 21, BOLD, RED)
slide.text(872, 536, "TabPFN", 21, BOLD, NAVY)
for i, (a, b, c) in enumerate(
    [
        ("What is hidden in practice", "Random words in a sentence", "The answers of the new rows"),
        ("Where the meaning comes from", "Learned once, from a lot of text", "Your rows with answers, every time"),
        ("For a new task", "Usually train it a little more", "No training: one read of your table"),
        ("The last step", "A small network picks a word", "A small network picks Yes or No"),
        (
            "How much it can read",
            "512 words, one slot for each position",
            "No slots. Time and memory set the limit",
        ),
    ]
):
    y = 546 + 33 * i
    slide.text(108, y + 23, a, 20, BOLD)
    slide.text(400, y + 23, b, 20)
    slide.text(872, y + 23, c, 20)
    slide.rect(96, y + 32.25, 1344, y + 33, LINE)
slide.foot(
    "Both are encoders. BERT is a well-known language model from 2018, arxiv.org/abs/1810.04805. Example values are illustrative."
)

# Step 1: turn each cell into numbers
slide = new(P1, "Step 1: turn each cell into numbers")
slide.code("Build a tiny TabPFN, section 2")


def lane(y, color, name, token, steps, seed, size_note, pale=False):
    """One row of the picture: a token, what happens to it, and the list of numbers it becomes."""
    slide.rect(96, y, 1344, y + 112, WHITE, LINE)
    slide.rect(96, y, 100, y + 112, color)
    slide.text(118, y + 64, name, 22, BOLD, color)
    slide.rect(300, y + 34, 430, y + 78, BLUSH if pale else CARD, RED if pale else LINE, 1.5 if pale else 0.75)
    slide.text(365, y + 63, token, 21.5, color=RED if pale else INK, align="c")
    x = 430
    for top, bottom in steps:
        width = 560 / len(steps) - 40
        slide.arrow(x + 6, x + 34, y + 56, INK)
        slide.rect(x + 40, y + 20, x + 40 + width, y + 92, CARD)
        slide.text(x + 40 + width / 2, y + 50, top, 20.5, BOLD, align="c")
        slide.text(x + 40 + width / 2, y + 78, bottom, 19.5, color=GRAY, align="c")
        x += 40 + width
    slide.arrow(x + 6, x + 34, y + 56, INK)
    slide.chip(1042, y + 34, seed, pale=pale, count=8, width=20, height=24)
    slide.text(1129, y + 88, size_note, 19.5, color=GRAY, align="c")


lane(180, RED, "BERT: a word", "France", [("Look it up", "in a list of about 30,000 words")], 23, "768 numbers")
lane(
    304,
    NAVY,
    "nano: a number",
    "$92",
    [("Scale it: 1.0", "average $65, spread $26"), ("One small layer", "the same for every cell")],
    31,
    "96 numbers",
)
lane(
    428,
    NAVY,
    "nano: an answer",
    "Yes",
    [("Write it as 1", "and No as 0"), ("One small layer", "only for answers")],
    32,
    "96 numbers",
)
lane(
    552,
    NAVY,
    "nano: no answer",
    "?",
    [("Use the average: 0.4", "2 of the 5 known left"), ("One small layer", "only for answers")],
    33,
    "96 numbers",
    pale=True,
)
slide.text(
    96,
    692,
    "BERT can look a word up because words come from a fixed list. Numbers do not, so nano has to calculate.",
    21,
)
slide.text(
    96,
    717,
    "Word order matters in a sentence, so BERT also stores positions. Row and column order means nothing.",
    21,
)
slide.rect(96, 732, 1344, 732.75, LINE)
slide.text(
    96,
    760,
    "Averages are from the five known customers. nanoTabPFN, arxiv.org/abs/2511.03634. Our notebook uses 0 in place of the average.",
    18,
    color=GRAY,
)

# Step 2: look across, then look down
slide = new(P1, "Step 2: look across, then look down")
slide.code("Build a tiny TabPFN, section 2")


def sentence(x, y, tokens, strong=()):
    """Tokens in a line, with arrows into the last one, like a sentence in BERT. Strong ones count most."""
    centers = []
    for i, (top, below, width) in enumerate(tokens):
        last = i == len(tokens) - 1
        slide.rect(x, y, x + width, y + 44, BLUSH if last else CARD, RED if last else LINE, 1.5 if last else 0.75)
        slide.text(x + width / 2, y + 29, top, 21.5, color=RED if last else INK, align="c")
        slide.text(x + width / 2, y + 68, below, 18, color=GRAY, align="c")
        centers.append(x + width / 2)
        x += width + 10
    end, count = centers[-1], len(tokens) - 1
    for i, start in enumerate(centers[:-1]):
        rise = 34 + 12 * (count - 1 - i)
        color, width = (RED, 3) if i in strong else (LILAC, 1.6)
        slide.curve(
            start,
            y - 4,
            start + 12,
            y - rise - 10,
            end - 10 - 5 * (count - i),
            y - rise - 10,
            end - 5 * (count - 1 - i) + 4,
            y - 5,
            color,
            width,
        )


for x, color, title in (
    (96, RED, "BERT: one sentence"),
    (96, NAVY, "1. Across: one customer is a sentence"),
    (732, NAVY, "2. Down: one column is a sentence"),
):
    top = 180 if color == RED else 372
    right = 1344 if color == RED else x + 612
    slide.rect(x, top, right, top + (176 if color == RED else 236), WHITE, color, 1.5)
    slide.rect(x, top, right, top + 40, color)
    slide.text(x + 18, top + 28, title, 22.5, TITLE, WHITE)
sentence(
    116,
    300,
    [("The", "", 70), ("capital", "", 96), ("of", "", 60), ("France", "", 92), ("is", "", 56), ("[MASK]", "", 104)],
    strong=(1, 3),
)
slide.lines(
    700,
    268,
    [
        "The missing word looks at every other word.",
        "The thick arrows show which words help most:",
        "**capital** and **France**.",
    ],
    21.5,
    30,
)
sentence(120, 500, [("4", "months", 118), ("$92", "fee", 118), ("3", "calls", 118), ("?", "left", 118)], strong=(0, 2))
slide.text(114, 596, "New here, and already calling a lot.", 21)
sentence(
    752,
    500,
    [
        ("No", "C-1041", 84),
        ("Yes", "C-1042", 84),
        ("No", "C-1043", 84),
        ("Yes", "C-1044", 84),
        ("No", "C-1045", 84),
        ("?", "C-1046", 84),
    ],
    strong=(1, 3),
)
slide.text(750, 596, "C-1042 and C-1044 are most like this customer. Both left.", 21)
slide.strip(
    622,
    712,
    "Every cell looks across, then down, and a small network follows. This round happens **3 times.**",
    "Each look works as in BERT: a cell asks (query), others say what they have (key) and hand it over (value).",
)
slide.foot("nanoTabPFN, arxiv.org/abs/2511.03634. Example values and arrow strengths are illustrative.")

# Step 3: read the answer
slide = new(P1, "Step 3: read the answer")
slide.code("Build a tiny TabPFN, section 2", "tiny.py: predict")
for y, color, title, token, size_note, layer, out, rows in (
    (
        180,
        RED,
        "BERT",
        "[MASK]",
        "768 numbers",
        "a score for each of",
        "about 30,000 words",
        (("Paris", "8.1", "92%"), ("Lyon", "4.7", "3%")),
    ),
    (
        390,
        NAVY,
        "nanoTabPFN",
        "?",
        "96 numbers",
        "a score for each of",
        "2 answers",
        (("Yes", "1.20", "84%"), ("No", "–0.46", "16%")),
    ),
):
    slide.rect(96, y, 1344, y + 194, WHITE, color, 1.5)
    slide.rect(96, y, 1344, y + 40, color)
    slide.text(114, y + 28, title, 22.5, TITLE, WHITE)
    slide.rect(120, y + 86, 226, y + 130, BLUSH, RED, 1.5)
    slide.text(173, y + 115, token, 21.5, color=RED, align="c")
    slide.arrow(234, 264, y + 108, INK)
    slide.chip(276, y + 94, 60 if color == RED else 61, count=8, width=20, height=26)
    slide.text(363, y + 150, size_note, 19.5, color=GRAY, align="c")
    slide.arrow(460, 490, y + 108, INK)
    slide.rect(498, y + 66, 752, y + 152, NAVY)
    slide.text(625, y + 97, "last layer", 22, BOLD, WHITE, "c")
    slide.text(625, y + 120, layer, 18.5, color=WHITE, align="c")
    slide.text(625, y + 142, out, 18.5, color=WHITE, align="c")
    slide.arrow(760, 790, y + 108, INK)
    slide.text(905, y + 66, "scores", 19, color=GRAY, align="c")
    slide.text(1210, y + 66, "chances", 19, color=GRAY, align="c")
    slide.arrow(1010, 1090, y + 116, INK)
    for i, (word, score, chance) in enumerate(rows):
        top = y + 76 + 46 * i
        slide.rect(806, top, 1000, top + 40, CARD)
        slide.text(820, top + 27, word, 21)
        slide.text(986, top + 27, score, 21, align="r")
        slide.rect(1104, top, 1316, top + 40, BLUSH if i == 0 else CARD)
        slide.text(1118, top + 27, word, 21)
        slide.text(1302, top + 27, chance, 21, BOLD, RED if i == 0 else INK, "r")
slide.strip(
    600,
    710,
    "The last step turns scores into chances that add up to 100%. It is called softmax.",
    "BERT has learned what Paris means. For nano, the answers are only 0 and 1.",
    "Your rows say what those stand for: stayed or left here, healthy or sick for a patient.",
)
slide.foot("Scores and chances are illustrative. nanoTabPFN, arxiv.org/abs/2511.03634. BERT, arxiv.org/abs/1810.04805.")

# The cache: same keys and values, new query
slide = new(P1, "The cache: same keys and values, new query")
slide.code("Cache, section 2", "speed.py: benchmark")
slide.rect(96, 180, 760, 452, WHITE, NAVY, 1.5)
slide.rect(96, 180, 760, 222, NAVY)
slide.text(114, 209, "Saved once: the known customers", 22.5, TITLE, WHITE)
for i, answer in enumerate(("No", "Yes", "No", "Yes", "No")):
    x = 116 + 126 * i
    slide.rect(x, 242, x + 110, 284, CARD, LINE)
    slide.text(x + 55, 270, answer, 21.5, align="c")
    slide.text(x + 55, 306, f"C-104{i + 1}", 17.5, color=GRAY, align="c")
    slide.pill(x, 322, 110, "key", NAVY)
    slide.pill(x, 370, 110, "value", LAVENDER, NAVY)
slide.text(428, 438, "These rows never look at a new one, so nothing here changes.", 20, color=GRAY, align="c")
slide.rect(820, 180, 1344, 452, WHITE, RED, 1.5)
slide.rect(820, 180, 1344, 222, RED)
slide.text(838, 209, "New each time: one query", 22.5, TITLE, WHITE)
for i, (customer, chance) in enumerate((("C-1046", "84%"), ("C-1047", "6%"), ("C-1048", "51%"))):
    y = 244 + 66 * i
    slide.fill_shape([(766, y + 20), (778, y + 14), (778, y + 26)], RED)
    slide.rect(776, y + 19, 838, y + 21, RED)
    slide.pill(842, y, 100, "query", RED)
    slide.rect(954, y, 1064, y + 40, BLUSH, RED)
    slide.text(1009, y + 27, customer, 20, align="c")
    slide.arrow(1072, 1106, y + 20, INK)
    slide.text(1120, y + 28, f"leaves: **{chance}**", 22)
slide.text(1082, 438, "Compare with the saved keys, then mix values.", 20, color=GRAY, align="c")
for (x0, x1), title, lines in zip(
    C3,
    ["In BERT", "In TabPFN", "When it helps"],
    [
        ["Every word looks at every word.", "Change one, and all the keys and", "values change, so we save none."],
        ["Known rows look only at each", "other. Their keys and values stay", "the same when C-1047 arrives."],
        ["Many requests about one table.", "With 10,000 rows, 50 requests take", "34 times fewer comparisons."],
    ],
):
    slide.card(x0, 472, x1, 602)
    slide.text(x0 + 18, 508, title, 25, TITLE)
    slide.lines(x0 + 18, 536, lines, 20.5, 26)
slide.strip(
    618,
    710,
    "Do not mix up the cache and the weights. Weights come from practice and are the same for everyone.",
    "The cache holds your own rows, as keys and values. If you change a known row, it has to be made again.",
)
slide.foot(
    'In TabPFN: fit_mode="fit_with_cache". Our tiny model has no cache. 34 times: 100 new rows per request. Chances are illustrative.'
)

# A few lines of code
slide = new(P2, "A few lines of code")
slide.code("Predict")
slide.rect(96, 186, 1344, 462, CARD, LINE)
slide.lines(
    118,
    228,
    [
        "model = TabPFNClassifier().fit(X_train, y_train)",
        "chances = model.predict_proba(X_test)          # 16% stay, 84% go",
        "",
        "model = TabPFNRegressor().fit(X_train, y_train)",
        'low, mid, high = model.predict(X_test, output_type="quantiles",',
        "                               quantiles=[0.1, 0.5, 0.9])",
        "                                               # $178k, $202k, $231k",
    ],
    21,
    35,
    face=MONO,
)
for (x0, x1), title, lines, example in zip(
    C3,
    ["fit does not train", "No cleaning up first", "Nothing to tune"],
    [
        ["It only uploads your known rows.", "The model itself does not change."],
        ["Gaps, text and categories can go", "in as they are."],
        ["You choose the rows and the", "columns. Better ones help most."],
    ],
    ["700 rows in, 0 weights changed", "plan = Monthly, calls = empty, fee = 92", "add support calls, drop old rows"],
):
    slide.card(x0, 486, x1, 700)
    slide.text(x0 + 18, 526, title, 27, TITLE)
    slide.lines(x0 + 18, 564, lines, 22, 30)
    slide.rect(x0 + 18, 634, x1 - 18, 678, WHITE, LINE)
    slide.text(x0 + 30, 663, example, 20, color=GRAY)
slide.foot("The first model picks a group, the second predicts an amount. Example values are illustrative.")

# Example 1: is this patient at risk?
slide = new(P2, "Example 1: is this patient at risk?")
slide.code("Predict, section 1", "data.py: load_heart")
slide.table(
    96,
    186,
    [("Age", 150), ("Sex", 180), ("Chest pain", 270), ("Cholesterol", 220), ("Thallium scan", 268), ("Disease?", 160)],
    [
        ("63", "Male", "Typical angina", "233", "Fixed defect", "No"),
        ("67", "Male", "No pain", "286", "Normal", "Yes"),
        ("37", "Male", "Non-anginal", "250", "Normal", "No"),
        ("47", "Male", "No pain", "–", "Reversible defect", "Yes"),
        ("58", "Male", "No pain", "458", "–", "?"),
    ],
    row_height=52,
    head_height=46,
    size=22.5,
    mark=(4,),
)
slide.strip(
    516, 576, "The known rows are now past patients. Missing values (–) can stay missing."
)
for (x0, x1), title, lines in zip(
    C3,
    ["Ask for an answer", "Ask for a chance", "Then decide"],
    [
        ["“Yes” or “No”, whichever is", "more likely."],
        ["For example, 81% for “Yes”.", "This shows how sure it is."],
        ["Missing a sick patient is costly,", "so you might act from 30% up."],
    ],
):
    slide.card(x0, 596, x1, 710)
    slide.text(x0 + 18, 632, title, 24, TITLE)
    slide.lines(x0 + 18, 662, lines, 21.5, 28)
slide.foot(
    "Rows from the public UCI Heart Disease data. 920 patients, two in three with a missing value. The 81% is illustrative."
)

# How good is it? Count the mistakes
slide = new(P2, "How good is it? Count the mistakes")
slide.code("Predict, section 1", "xgb.py: xgboost")
slide.text(390, 206, "predicted sick", 22.5, BOLD, GRAY, "c")
slide.text(730, 206, "predicted healthy", 22.5, BOLD, GRAY, "c")
slide.text(96, 330, "really sick", 22.5, BOLD, GRAY)
slide.text(96, 560, "really healthy", 22.5, BOLD, GRAY)
for x, y, fill, edge, number, title, note, ink in (
    (224, 222, NAVY, NAVY, "45", "Caught", "the alarm was right", WHITE),
    (564, 222, BLUSH, RED, "5", "Missed", "the costly mistake", RED),
    (224, 462, WHITE, GRAY, "8", "False alarm", "one extra test", INK),
    (564, 462, NAVY, NAVY, "42", "Correct", "nothing to worry about", WHITE),
):
    slide.rect(x, y, x + 332, y + 232, fill, edge, 1.5)
    slide.text(x + 166, y + 108, number, 66, TITLE, ink, "c")
    slide.text(x + 166, y + 152, title, 26, TITLE, ink, "c")
    slide.text(x + 166, y + 184, note, 21, color=ink, align="c")
for y, title, question, sum_ in (
    (186, "Precision", "Of those flagged, how many are sick?", "45 of 53 = 85%"),
    (360, "Recall", "Of the truly sick, how many did we catch?", "45 of 50 = 90%"),
    (534, "Accuracy", "How many were right overall?", "87 of 100 = 87%"),
):
    slide.card(924, y, 1344, y + 160)
    slide.text(942, y + 40, title, 27, TITLE)
    slide.text(942, y + 74, question, 21.5)
    slide.rect(942, y + 96, 1326, y + 140, WHITE, LINE)
    slide.text(954, y + 125, sum_, 21, color=GRAY)
slide.foot("100 made-up patients, to show the idea. Notebook 1 counts the real ones, for TabPFN and for XGBoost.")

# Example 2: what will this house sell for?
slide = new(P2, "Example 2: what will this house sell for?")
slide.code("Predict, section 2", "plots.py: quantile_bands")


def bell(x):
    """A hill that is a little wider on the right."""
    return 440 - 230 * math.exp(-(((x - 700) / (190 if x < 700 else 235)) ** 2) / 2)


LOW, MIDDLE, HIGH = 456, 712, 1000
slide.fill_shape([(x, bell(x)) for x in range(150, 1321, 6)] + [(1320, 440), (150, 440)], LINE)
slide.fill_shape([(x, bell(x)) for x in range(LOW, HIGH + 1, 4)] + [(HIGH, 440), (LOW, 440)], NAVY)
slide.rect(96, 439, 1344, 441, INK)
slide.polyline([(MIDDLE, 438), (MIDDLE, 214)], WHITE, 2, dash="6 5")
slide.text(600, 404, "80% chance", 21, color=WHITE, align="c")
for x, name, price in (
    (LOW, "low end", "$150,000"),
    (MIDDLE, "best guess", "$180,000"),
    (HIGH, "high end", "$215,000"),
):
    slide.text(x, 468, name, 21, color=GRAY, align="c")
    slide.text(x, 497, price, 25, TITLE, align="c")
slide.lines(96, 210, ["We get a chance for **every** price.", "The best guess is in the middle."], 23, 31)
for (x0, x1), title, line, example in zip(
    C3,
    ["Narrow range", "Wide range", "Check the range"],
    [
        "The model is sure about this house.",
        "Look closer, it is not sure here.",
        "About 8 in 10 real prices should fit.",
    ],
    ["$172,000 to $188,000", "$120,000 to $290,000", "160 test houses: expect about 128 inside"],
):
    slide.card(x0, 530, x1, 700)
    slide.text(x0 + 18, 570, title, 27, TITLE)
    slide.text(x0 + 18, 608, line, 22)
    slide.rect(x0 + 18, 636, x1 - 18, 680, WHITE, LINE)
    slide.text(x0 + 30, 665, example, 20.5, color=GRAY)
slide.foot("The prices on this slide are illustrative. Notebook 1 uses 1,460 real house sales.")

# Example 3: what will electricity cost?
slide = new(P2, "Example 3: what will electricity cost?")
slide.code("Predict, section 3", "data.py: load_electricity")
with open(HERE.parents[1] / "data" / "electricity_prices.csv") as file:
    hours = [(datetime.fromisoformat(row["hour"]), float(row["price_eur"])) for row in csv.DictReader(file)][-168:]
known = hours[:-48]


def place(i, price):
    return 170 + 1150 * i / len(hours), 452 - 220 * price / 130


slide.rect(place(120, 0)[0], 196, 1344, 452, LAVENDER)
for price in (0, 50, 100):
    y = place(0, price)[1]
    slide.rect(160, y, 1344, y + 0.75, LINE)
    slide.text(150, y + 7, f"€{price}", 19, color=GRAY, align="r")
slide.polyline([place(i, price) for i, (_, price) in enumerate(known)], INK, 2.5)
for day in range(7):
    slide.text(place(24 * day + 12, 0)[0], 478, f"{hours[24 * day][0]:%a} {hours[24 * day][0].day}", 19, color=GRAY, align="c")
slide.text(170, 216, "Price of electricity in Germany, hour by hour", 21, BOLD)
slide.text(place(144, 0)[0], 345, "?", 90, TITLE, NAVY, "c")
slide.text(place(144, 0)[0], 392, "the next 48 hours", 21, color=NAVY, align="c")
for (x0, x1), title, line, example in zip(
    C3,
    ["1. Make it a table", "2. Leave the future empty", "3. Add helpful columns"],
    ["Each hour becomes one row.", "The next 48 rows have no price yet.", "TabPFN knows only what we tell it."],
    [
        f"{known[-1][0]:%a} {known[-1][0].day}, hour {known[-1][0].hour}: €{known[-1][1]:.2f}",
        f"{hours[120][0]:%a} {hours[120][0].day}, hour {hours[120][0].hour}: ?",
        "hour, weekday, expected demand",
    ],
):
    slide.card(x0, 504, x1, 704)
    slide.text(x0 + 18, 546, title, 27, TITLE)
    slide.text(x0 + 18, 586, line, 22)
    slide.rect(x0 + 18, 630, x1 - 18, 676, WHITE, LINE)
    slide.text(x0 + 30, 660, example, 20.5, color=GRAY)
slide.foot("Real prices per MWh, November 2017, from Nixtla’s public data. Notebook 1 forecasts the two missing days.")

# When to use it, and when not to
slide = new(P2, "When to use it, and when not to")
slide.code("Predict", "Cache")
for x0, x1, c, h, items in [
    (
        96,
        708,
        NAVY,
        "A good fit",
        [
            ("Small and medium tables", "Hundreds to many thousands of rows"),
            ("You need an answer today", "No building or tuning first"),
            ("You want to know how sure it is", "You can ask for a chance or a range"),
        ],
    ),
    (
        732,
        1344,
        RED,
        "Look elsewhere",
        [
            ("Very large tables", "Tens of millions of rows"),
            ("Answers in under a millisecond", "Scoring every ad click"),
            ("Data that cannot leave your building", "The hosted version uploads your table"),
        ],
    ),
]:
    slide.rect(x0, 186, x1, 600, WHITE, c, 1.5)
    slide.rect(x0, 186, x1, 248, c)
    slide.text(x0 + 18, 227, h, 30, TITLE, WHITE)
    for i, (a, b) in enumerate(items):
        y = 300 + 108 * i
        slide.text(x0 + 18, y, a, 26, BOLD)
        slide.text(x0 + 18, y + 34, b, 23, color=GRAY)
        if i < 2:
            slide.rect(x0 + 18, y + 62, x1 - 18, y + 62.75, LINE)
slide.strip(
    620,
    704,
    "Still not sure? Run TabPFN and XGBoost on the same rows, and compare.",
    "XGBoost is the usual choice for tables. It builds hundreds of small decision trees, each fixing the last one’s mistakes.",
)
slide.foot("Limits and licenses depend on the version. Part 3 compares them.")

# A short history: six versions
slide = new(P3, "A short history: six versions")
slide.code("Predict", label="Related")
V = ["v1", "v2", "2.5", "3", "3.5", "4"]
L0 = 96
LW = 132
CW = 186
slide.rect(96, 180, 1344, 228, RED)
for i, v in enumerate(V):
    slide.text(L0 + LW + CW * i + 10, 212, "TabPFN " + v if v[0] == "v" else "TabPFN-" + v, 22, BOLD, WHITE)
TAB = [
    ("Released", ["July 2022", "January 2025", "November 2025", "May 2026", "September 2026", "December 2026"]),
    ("Rows", ["1,000", "10,000", "100,000", "1 million", "1 million", "10 million"]),
    ("Columns", ["100", "500", "2,000", "2,000", "6,000", "2,048"]),
    (
        "What is new",
        [
            "The first one.|Reads numbers,|picks a group",
            "Also predicts|amounts. Handles|categories, gaps",
            "A deeper model|for larger and|wider tables",
            "Sums up each|row first. Up to|20 times faster",
            "Text, and columns|with very many|categories",
            "Time grows more|slowly as rows|are added",
        ],
    ),
    (
        "Compared",
        [
            "Beat boosted trees|on 18 small tables",
            "2.8 seconds beat|methods tuned for|4 hours",
            "Won every small test|against XGBoost with|default settings",
            "Beat trees tuned for|8 hours, up to|1 million rows",
            "First overall on|BeyondArena, a|public test",
            "First on very large|tables, by its own|makers’ test",
        ],
    ),
    (
        "Download",
        [
            "Yes",
            "Yes, if you|give credit",
            "Yes, to research|and test",
            "Yes, to research|and test",
            "Yes, to research|and test",
            "Not yet: online|only, open in 2027",
        ],
    ),
]
y = 228
for name, cells in TAB:
    n = max((c.count("|") + 1 for c in cells))
    h = 18 + 25 * n
    if name == "Rows":
        h = 52
        slide.rect(96, y, 1344, y + h, BLUSH)
    slide.text(108, y + (34 if name == "Rows" else 29), name, 20, BOLD)
    for i, c in enumerate(cells):
        for k, l in enumerate(c.split("|")):
            slide.text(
                L0 + LW + CW * i + 10,
                y + (35 if name == "Rows" else 29) + 25 * k,
                l,
                27 if name == "Rows" else 19.5,
                TITLE if name == "Rows" else REGULAR,
                RED if name == "Rows" else INK,
            )
    y += h
    slide.rect(96, y - 0.75, 1344, y, LINE)
slide.strip(
    y + 14,
    y + 14 + 66,
    "All six do what we saw in part 1: read the whole table, then answer, with no training on it.",
    "The tables it can read grew 10,000 times in under five years. Version 2 was published in Nature.",
)
slide.foot(
    "Results are as reported by the makers. arXiv 2207.01848, 2511.08667, 2605.13986, 2609.17895; Nature 637; docs.priorlabs.ai."
)

# How did the tables get so big?
slide = new(P3, "How did the tables get so big?")
slide.code("Cache, section 1", label="Related")
slide.text(96, 206, "The most rows TabPFN can read, by release", 22, BOLD)
X = lambda m: 230 + m * (770 - 230) / 23
Yv = lambda v: 650 - (650 - 250) * (math.log10(v) - 3) / 4
for v in (1000.0, 10000.0, 100000.0, 1000000.0, 10000000.0):
    slide.rect(216, Yv(v), 800, Yv(v) + 0.75, LINE)
    slide.text(206, Yv(v) + 7, f"{int(v):,}", 19, color=GRAY, align="r")
PT = [
    (0, 10000.0, "v2", "Jan 2025"),
    (10, 100000.0, "2.5", "Nov 2025"),
    (16, 1000000.0, "3", "May 2026"),
    (20, 1000000.0, "3.5", "Sep 2026"),
    (23, 10000000.0, "4", "Dec 2026"),
]
slide.polyline([(X(m), Yv(v)) for (m, v, *_) in PT], NAVY, 3)
for m, v, n_, dt in PT:
    (x, y) = (X(m), Yv(v))
    slide.rect(x - 5, y - 5, x + 5, y + 5, RED if n_ == "4" else NAVY)
    t = ("TabPFN " if n_ == "v2" else "TabPFN-") + n_
    if n_ == "v2":
        slide.text(x + 4, y + 32, t, 20.5, BOLD, NAVY)
    elif n_ == "2.5":
        slide.text(x + 4, y + 32, t, 20.5, BOLD, NAVY)
    elif n_ == "3":
        slide.text(x - 12, y - 14, t, 20.5, BOLD, NAVY, "r")
    elif n_ == "3.5":
        slide.text(x - 4, y + 32, t, 20.5, BOLD, NAVY)
    else:
        slide.text(x - 10, y - 12, t, 20.5, BOLD, RED, "r")
    slide.text(
        x, 678 if n_ != "3.5" else 678, dt if n_ not in ("3.5",) else "Sep", 18, color=GRAY, align="c"
    ) if n_ not in ("4", "3.5") else None
slide.text(X(21.6), 678, "Sep, Dec 2026", 18, color=GRAY, align="c")
for y0, h, ls in (
    (
        180,
        "Why it was hard",
        ["Every row with an answer looks at every other one.", "Twice the rows is about four times the work."],
    ),
    (
        322,
        "How it grew",
        [
            "TabPFN-3 sums up each row first, then compares rows.",
            "TabPFN-4 has a new design: with more rows,",
            "the time grows more slowly than before.",
        ],
    ),
    (
        492,
        "What it takes today",
        ["10 million rows took TabPFN-4 about 38 minutes.", "TabPFN-3.5 would need about 65 hours (estimated)."],
    ),
):
    y1 = y0 + (122 if len(ls) == 2 else 150)
    slide.card(830, y0, 1344, y1)
    slide.text(848, y0 + 38, h, 26, TITLE)
    slide.lines(848, y0 + 70, ls, 21.5, 28)
slide.card(830, 634, 1344, 710)
slide.text(848, 664, "On very large tables, tree models such as", 21)
slide.text(848, 692, "XGBoost have long been the ones to beat.", 21)
slide.foot(
    "Each line on the chart is 10 times more rows. Times are as reported by Prior Labs. Sources: docs.priorlabs.ai, priorlabs.ai/blog-posts/tabpfn-4."
)

# What about messy data?
slide = new(P3, "What about messy data?")
slide.code("Predict, section 3", label="Related")
CO = [(96, 182), (278, 262), (540, 392), (932, 412)]
slide.rect(96, 180, 1344, 216, RED)
for (x, w), h in zip(CO, ("Kind of data", "For example", "Why it is hard", "Where TabPFN stands")):
    slide.text(x + 12, 205, h, 21, BOLD, WHITE)
ROWS = [
    (
        "Grouped",
        "Patients from several|hospitals",
        "A new hospital can behave differently|from the ones it has seen",
        "Version 3.5 matches the best other|methods, up to 100,000 rows",
    ),
    (
        "Over time",
        "Sales with dates",
        "The future can differ from the past|it learns from",
        "Version 4 reports first place|on time-based tests",
    ),
    (
        "Very wide",
        "Thousands of genes,|few patients",
        "The few useful columns hide among|many useless ones",
        "Version 3.5 is recommended|for up to 6,000 columns",
    ),
    (
        "Several tables",
        "Customers, orders|and products",
        "The best clue may sit|in another table",
        "An add-on, TabPFN-Rel, works|across linked tables",
    ),
    (
        "Rare cases",
        "Fraud in card|payments",
        "Always saying no looks accurate,|and catches nothing",
        "Version 4 lets you give|important rows more weight",
    ),
    (
        "Text",
        "Notes, reviews,|addresses",
        "Words must become numbers without|losing their meaning",
        "Version 3.5 reads text|columns directly",
    ),
    (
        "Images and more",
        "House photos next|to price and size",
        "Each kind of data|needs its own reader",
        "Images first go through a separate|image model",
    ),
]
for i, r in enumerate(ROWS):
    y = 216 + 70.5 * i
    if i % 2:
        slide.rect(96, y, 1344, y + 70.5, CARD)
    for (x, w), c, k in zip(CO, r, range(4)):
        L = c.split("|")
        slide.lines(
            x + 12, y + (30 if len(L) == 2 else 43), L, 21 if k == 0 else 20.5, 26, face=BOLD if k == 0 else REGULAR
        )
    slide.rect(96, y + 69.75, 1344, y + 70.5, LINE)
slide.foot("Sources: TabPFN-3.5 report, arxiv.org/abs/2609.17895; priorlabs.ai/blog-posts/tabpfn-4 (self-reported).")

# Can it tell us what causes what?
slide = new(P3, "Can it tell us what causes what?")
slide.code("Explain", label="Related")
for x, c, h, f, ls in (
    (
        96,
        RED,
        "Seeing: we only watch",
        "P( left | discount )",
        [
            "Unhappy customers get more",
            "discounts, and they also",
            "leave more. So the two go",
            "together, even if **the**",
            "**discount is not the cause.**",
        ],
    ),
    (
        732,
        NAVY,
        "Doing: we step in",
        "P( left | do( discount ) )",
        [
            "We decide who gets the",
            "discount, happy or not. That",
            "**cuts the arrow** into it. What",
            "remains is the discount’s",
            "**own effect** on leaving.",
        ],
    ),
):
    slide.rect(x, 180, x + 612, 440, WHITE, c, 1.5)
    slide.rect(x, 180, x + 612, 226, c)
    slide.text(x + 18, 212, h, 24, TITLE, WHITE)
    slide.text(x + 594, 212, f, 20.5, color=WHITE, align="r")
    slide.pill(x + 18, 310, 116, "Unhappy", LINE, INK)
    slide.text(x + 76, 374, "hidden cause", 18.5, color=GRAY, align="c")
    slide.pill(x + 204, 250, 116, "Discount", NAVY)
    slide.pill(x + 204, 376, 116, "Leaves", RED)
    slide.curve(x + 138, 340, x + 160, 352, x + 180, 378, x + 200, 392, INK)
    slide.curve(
        x + 262, 294, x + 262, 310, x + 262, 350, x + 262, 371, NAVY if c == NAVY else GRAY, 2.5 if c == NAVY else 1.5
    )
    slide.text(x + 272, 340, "effect?", 19, color=NAVY if c == NAVY else GRAY)
    if c == RED:
        slide.curve(x + 138, 320, x + 160, 308, x + 180, 284, x + 200, 272, INK)
    else:
        slide.polyline([(x + 138, 320), (x + 198, 274)], LINE, 2, dash="6 5")
        slide.polyline([(x + 158, 286), (x + 178, 308)], RED, 3.5)
        slide.polyline([(x + 178, 286), (x + 158, 308)], RED, 3.5)
    slide.lines(x + 350, 270, ls, 20.5, 31)
for (x0, x1), h, ls in zip(
    C3,
    ("Way 1: run a test", "Way 2: ask what if", "Way 3: find the web of causes"),
    (
        ["Give it to a random half and compare.", "Reliable, but slow and costly (RCT, A/B)."],
        ["Would this one customer stay", "if we gave a discount?"],
        ["Which column affects which?", "Learn the arrows from the data."],
    ),
):
    slide.card(x0, 456, x1, 566)
    slide.text(x0 + 16, 488, h, 22, BOLD)
    slide.lines(x0 + 16, 518, ls, 20, 26)
slide.card(96, 582, 1344, 710)
slide.text(114, 614, "Why TabPFN could help: causal PFNs", 24, TITLE)
slide.text(
    114,
    643,
    "We know every cause in a practice table (slide 6), so a model can also practice predicting the effect of a change.",
    20.5,
)
w = slide.text(114, 670, "**Early research:** effects of an action, ", 20.5)
x = 114 + w
for t, u, aft in (
    ("Do-PFN", "https://arxiv.org/abs/2506.06039", " and "),
    ("CausalPFN", "https://arxiv.org/abs/2506.07918", ". Finding the web, "),
    ("Lorch et al., NeurIPS 2022", "https://arxiv.org/abs/2205.12934", "."),
):
    w = slide.text(x, 670, t, 20.5, color=RED)
    slide.rect(x, 673, x + w, 674, RED)
    slide.links.append((pymupdf.Rect(x, 652, x + w, 678), u))
    x += w
    x += slide.text(x, 670, aft, 20.5)
slide.text(114, 697, "For now, the usual TabPFN says what is likely. It cannot say why.", 20.5)
slide.foot(
    "P( left | discount ): the chance of leaving among those we see with one. do( ): we make it happen, as in Judea Pearl’s work. Illustrative example."
)

# What to remember, and what to try
slide = new("Recap", "What to remember, and what to try")
slide.code("Predict", "Explain", "Cache", "Build a tiny TabPFN")
for (x0, x1), title, lines in zip(
    C3,
    ["How it works", "Using it", "What is next"],
    [
        [
            "It practiced on made-up tables, so",
            "it can read yours. Inside is an",
            "encoder like BERT that looks across",
            "rows and down columns.",
        ],
        [
            "It reads your known rows once and",
            "answers. Look at the range, count",
            "the mistakes, and run XGBoost on",
            "the same rows before you trust it.",
        ],
        [
            "Tables grew from 1,000 rows to",
            "10 million. Version 3.5 reads",
            "text too. Cause and effect is still",
            "open research.",
        ],
    ],
):
    slide.card(x0, 186, x1, 388)
    slide.text(x0 + 18, 228, title, 27, TITLE)
    slide.lines(x0 + 18, 268, lines, 22, 31)
slide.text(96, 438, "Four notebooks to try, in this order", 26, TITLE)
for (x0, x1), title, lines in zip(
    C4,
    ["1. Predict", "2. Explain", "3. Cache", "4. Build your own"],
    [
        ["Patients, houses and", "electricity, next to", "XGBoost."],
        ["Why did it say that?", "See what pushed each", "answer up or down."],
        ["Ask many questions", "about one table, and", "get answers faster."],
        ["Make tables, practice,", "and watch a tiny", "TabPFN learn."],
    ],
):
    slide.rect(x0, 460, x1, 630, WHITE, NAVY, 1.5)
    slide.text(x0 + 18, 500, title, 26, TITLE, NAVY)
    slide.lines(x0 + 18, 538, lines, 21.5, 30)
slide.strip(646, 704, "Want to see the code for a slide? Follow the red link in its top right corner.")
slide.foot("Notebooks 1 to 3 send their tables to Prior Labs and need an account. Number 4 does not.")

# How big a table can it read?
slide = new(APPENDIX, "How big a table can it read?")
slide.code("Build a tiny TabPFN, section 2")
for x, c, h in ((96, RED, "BERT stops at 512 words"), (732, NAVY, "TabPFN has no slots to fill")):
    slide.rect(x, 180, x + 612, 394, WHITE, c, 1.5)
    slide.rect(x, 180, x + 612, 224, c)
    slide.text(x + 18, 211, h, 24, TITLE, WHITE)
x = 114
for t, w, c in (
    ("1", 50, CARD),
    ("2", 50, CARD),
    ("3", 50, CARD),
    ("…", 50, WHITE),
    ("511", 62, CARD),
    ("512", 62, CARD),
):
    slide.rect(x, 246, x + w, 290, c, LINE if c != WHITE else None) if c != WHITE else None
    slide.text(x + w / 2, 275, t, 21, align="c")
    x += w + 8
slide.rect(x + 6, 246, x + 86, 290, BLUSH, RED, 1.5)
slide.text(x + 46, 275, "513", 21, BOLD, RED, "c")
slide.text(x + 100, 275, "no slot", 21, BOLD, RED)
slide.lines(
    114,
    328,
    ["Word order matters, so it learned one slot for each", "position, 512 in all. A longer text has to be cut up."],
    21,
    29,
)
x = 750
for t, w in (("Months", 84), ("Fee", 60), ("Calls", 66), ("…", 36), ("column 1,000", 130)):
    slide.rect(x, 246, x + w, 290, CARD, LINE) if t != "…" else None
    slide.text(x + w / 2, 275, t, 21, align="c")
    x += w + 8
slide.arrow(x, x + 28, 268, NAVY)
slide.rect(x + 34, 246, 1326, 290, NAVY)
slide.text((x + 34 + 1326) / 2, 275, "one layer", 20, BOLD, WHITE, "c")
slide.lines(
    750,
    328,
    [
        "Column order means nothing, so there are no slots to run",
        "out of. Every cell goes through the same small layer.",
    ],
    21,
    29,
)
NC = [2, 5, 10, 50, 100, 500, 1000]
SER = [
    ("Practiced on 2 columns", [0.955, 0.773, 0.622, 0.522, 0.527, 0.512, 0.507], NAVY, ""),
    ("Practiced on 2 to 10 columns", [0.946, 0.842, 0.827, 0.795, 0.766, 0.543, 0.511], RED, ""),
    ("Random forest", [0.883, 0.831, 0.8, 0.723, 0.716, 0.586, 0.565], GRAY, "7 5"),
]
slide.text(96, 430, "Our tiny model on wider and wider tables: share correct", 22, BOLD)
X = lambda i: 170 + i * 100
Yv = lambda a: 664 - (664 - 474) * (a - 0.5) / 0.5
for a in (0.5, 0.75, 1.0):
    slide.rect(150, Yv(a), 790, Yv(a) + 0.75, LINE)
    slide.text(140, Yv(a) + 7, f"{a:.0%}", 19, color=GRAY, align="r")
for i, c in enumerate(NC):
    slide.text(X(i), 688, f"{c:,}", 19, color=GRAY, align="c")
slide.text(470, 710, "columns in the table", 18, color=GRAY, align="c")
for h, v, c, dash in SER:
    slide.polyline([(X(i), Yv(a)) for (i, a) in enumerate(v)], c, 2 if dash else 3, dash=dash)
    for i, a in enumerate(v):
        slide.rect(X(i) - 4, Yv(a) - 4, X(i) + 4, Yv(a) + 4, c)
for k, (h, v, c, dash) in enumerate(SER):
    slide.rect(508, 458 + 25 * k, 532, 461 + 25 * k, c)
    slide.text(540, 466 + 25 * k, h, 19.5, BOLD if not dash else REGULAR, c)
slide.card(820, 414, 1344, 710)
slide.text(838, 450, "It runs at any width", 25, TITLE)
slide.lines(838, 480, ["The same 85,538 weights, at 2 columns or 1,000."], 21)
slide.text(838, 528, "Practice sets how well it does", 25, TITLE)
slide.lines(
    838,
    558,
    [
        "At 100 columns: 53%, or 77% if it practiced with",
        "some extra columns. At 1,000, with only 40 rows",
        "to learn from, even a random forest gets 57%.",
    ],
    21,
    28,
)
slide.text(838, 662, "The real limit is time and memory", 25, TITLE)
slide.text(838, 692, "Twice the columns: about 4 times the comparisons.", 21)
slide.foot(
    "Our own test: 30 tables, 40 rows with answers, 2 useful columns, the rest random. BERT: arxiv.org/abs/1810.04805."
)

# The math of one look
slide = new(APPENDIX, "The math of one look")
slide.code("Build a tiny TabPFN, section 2")
QUERY, KEYS, VALUES = (0.1, 1.0), [(1.1, -0.7), (-0.2, 1.4)], [(-1.0, 0.2), (1.0, 0.3)]
scores = [QUERY[0] * key[0] + QUERY[1] * key[1] for key in KEYS]
grown = [math.exp(score / math.sqrt(2)) for score in scores]
weights = [each / sum(grown) for each in grown]
mixed = [sum(weight * value[i] for weight, value in zip(weights, VALUES)) for i in (0, 1)]


def pair(numbers):
    return "( " + ", ".join(f"{number:.1f}".replace("-", "–") for number in numbers) + " )"


slide.rect(96, 180, 1344, 232, CARD)
slide.text(
    114,
    214,
    "Here the ? cell looks at two known customers. We use 2 numbers per cell, and nanoTabPFN uses 96.",
    23,
)
slide.table(
    96,
    252,
    [("", 250), ("My query: what I look for", 300), ("My key: what I have", 330), ("My value: what I hand over", 368)],
    [
        ("New customer: ?", pair(QUERY), "", ""),
        ("C-1041, stayed", "", pair(KEYS[0]), pair(VALUES[0])),
        ("C-1042, left", "", pair(KEYS[1]), pair(VALUES[1])),
    ],
    row_height=48,
    head_height=44,
    size=22,
    mark=(0,),
    head_color=NAVY,
)
for (x0, x1), title, lines in zip(
    C3,
    ["1. Score", "2. Weight", "3. Mix"],
    [
        [
            "Multiply query and key, and add up.",
            f"C-1041:  {scores[0]:.2f}".replace("-0", "–0"),
            f"C-1042:  {scores[1]:.2f}",
        ],
        ["Turn scores into shares of 100%.", f"C-1041:  {weights[0]:.0%}", f"C-1042:  {weights[1]:.0%}"],
        ["Add the values, by weight.", f"The ? cell now holds {pair(mixed)},", "close to what C-1042 had."],
    ],
):
    slide.card(x0, 462, x1, 600)
    slide.text(x0 + 18, 500, title, 26, TITLE)
    slide.lines(x0 + 18, 532, lines, 21.5, 28)
for a in (497, 921.5):
    slide.arrow(a, a + 21, 530)
slide.strip(
    618,
    708,
    "BERT uses the same math to mix words. Here we mix customers, and the ? ends up close to C-1042, who left.",
    "The cache saves the key and value columns above. Each new customer only needs a new query.",
)
slide.foot(
    "Made-up numbers, one of 4 parallel looks (heads) in one of 3 rounds. Scores are divided by 1.41, the square root of 2, before step 2."
)

# Why does random practice work on real data?
slide = new(APPENDIX, "Why does random practice work on real data?")
slide.code("Build a tiny TabPFN, section 4")
slide.rect(96, 180, 1344, 232, CARD)
slide.text(
    114,
    214,
    "Think of a card game. After thousands of random hands, you can play one you have never seen.",
    24,
)
for (x0, x1), h, ls, ex in zip(
    C3,
    ["1. Memory does not help", "2. So it learns the skill", "3. Yours is one more table"],
    [
        ["Every practice table has a", "new rule. Remembering the", "last one is no use."],
        ["The only way to improve is", "to get good at reading", "examples and finding the rule."],
        ["Real tables have the same kinds", "of patterns, so yours looks like", "another practice table."],
    ],
    ["One rule: big debt, missed payment", "New, calls a lot: leaves", "Will C-1046 leave?"],
):
    slide.card(x0, 256, x1, 500)
    slide.text(x0 + 18, 296, h, 28.5, TITLE)
    slide.lines(x0 + 18, 336, ls, 23, 31)
    slide.rect(x0 + 18, 440, x1 - 18, 482, WHITE, LINE)
    slide.text(x0 + 30, 468, ex, 20, color=GRAY)
for a in (497, 921.5):
    slide.arrow(a, a + 21, 378)
slide.card(96, 524, 708, 700)
slide.text(114, 564, "When it works", 28.5, TITLE)
slide.lines(
    114,
    602,
    [
        "The practice tables are varied and realistic enough.",
        "That is checked on real data, which the model was",
        "not trained on.",
    ],
    23,
    31,
)
slide.card(732, 524, 1344, 700)
slide.text(750, 564, "When it fails", 28.5, TITLE, RED)
slide.lines(
    750,
    602,
    [
        "Your data follows a pattern it never practiced.",
        "Our tiny model scored 74% on waves after practicing",
        "only on lines, and 89% once waves were added.",
    ],
    23,
    31,
)
slide.foot("Scores are from our own runs, on 100 new tables. Real data as the test: TabPFN v2, Nature 637, 319–326.")

# Can Claude use TabPFN for you?
slide = new(APPENDIX, "Can Claude use TabPFN for you?")
slide.code("Predict, section 1", label="Related")
slide.rect(96, 180, 1344, 232, CARD)
slide.text(114, 214, "Language models are good with words and weaker with tables of numbers, so Claude asks TabPFN.", 23)
steps = [
    ("You", INK, ["“Will customer", "C-1046 leave?”"]),
    ("Claude", RED, ["sees that this", "is a prediction,", "and calls TabPFN"]),
    ("TabPFN", NAVY, ["reads the known", "customers and", "the new one"]),
    ("TabPFN", NAVY, ["answers:", "84% yes,", "16% no"]),
    ("Claude", RED, ["“C-1046 is likely", "to leave, with a", "chance of 84%.”"]),
]
for i, (who, color, lines) in enumerate(steps):
    x = 96 + 256 * i
    slide.rect(x, 262, x + 224, 452, WHITE, color, 1.5)
    slide.rect(x, 262, x + 224, 306, color)
    slide.text(x + 112, 292, who, 22, BOLD, WHITE, "c")
    slide.lines(x + 112, 346, lines, 21.5, 31, align="c")
    if i < 4:
        slide.arrow(x + 227, x + 253, 357, INK)
slide.card(96, 482, 708, 700)
slide.text(114, 524, "MCP connects them", 27, TITLE)
slide.lines(
    114,
    562,
    [
        "MCP (Model Context Protocol) is a standard way for",
        "an assistant to use outside tools. Prior Labs runs an",
        "MCP server, so Claude can call TabPFN by itself.",
    ],
    22,
    31,
)
slide.card(732, 482, 1344, 700)
slide.text(750, 524, "Two things to watch", 27, TITLE)
slide.lines(
    750,
    562,
    [
        "“Did C-1042 leave?” needs no prediction. The answer",
        "is already in the table.",
        "Your table goes to Prior Labs. Check that you may",
        "share it.",
    ],
    22,
    31,
)
slide.foot("Example values are illustrative. MCP setup: docs.priorlabs.ai.")

# Words to know: BERT and nanoTabPFN
slide = new(APPENDIX, "Words to know: BERT and nanoTabPFN")
slide.code("Build a tiny TabPFN")
slide.rect(96, 176, 1344, 214, RED)
for x, title in ((108, "Word"), (350, "In BERT"), (832, "In nanoTabPFN")):
    slide.text(x, 202, title, 21, BOLD, WHITE)
for i, (word, bert, nano) in enumerate(
    [
        ("Token", "A word, or a piece of one", "A cell of the table"),
        ("Embedding", "The list of numbers for a word: 768", "The list of numbers for a cell: 96"),
        ("Attention", "Words look at each other", "Cells look across their row, then down their column"),
        ("Key, value, query", "What a word has, hands over and asks", "The same, for a cell"),
        ("Mask", "A hidden word to fill in", "The answer of a new row"),
        ("Encoder", "12 rounds of attention and a small network", "3 rounds"),
        ("Last layer", "Picks a word", "Picks an answer, such as Yes or No"),
        ("Training data", "Books and Wikipedia", "Made-up tables. The recipe is called the prior"),
        ("A new task", "Usually needs more training", "Reads your known rows: in-context learning"),
    ]
):
    y = 214 + 55 * i
    if i % 2:
        slide.rect(96, y, 1344, y + 55, CARD)
    slide.text(108, y + 35, word, 21.5, BOLD)
    slide.text(350, y + 35, bert, 21.5)
    slide.text(832, y + 35, nano, 21.5)
    slide.rect(96, y + 54.25, 1344, y + 55, LINE)
slide.foot("BERT base, arxiv.org/abs/1810.04805. nanoTabPFN, arxiv.org/abs/2511.03634.")

# Put it together
for slide in drawn:
    slide.finish()
deck.select([page for page, _ in story])

outline = []
for number, (_, section) in enumerate(story, 1):
    if section and (not outline or outline[-1][1] != section):
        outline.append([1, section, number])
deck.set_toc(outline)
deck.set_metadata({"title": "TabPFN from scratch"})

DECK.write_bytes(deck.tobytes(garbage=4, deflate=True))
print(f"{len(story)} slides")
