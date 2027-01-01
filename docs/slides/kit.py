"""Draw slides with the fonts embedded in fonts.pdf.

Positions are in points from the top left of a 1440 x 810 page. For text, y is the baseline.
The embedded fonts only hold some letters. Text with a missing one raises an error, so reword it.
"""
import ast
import json
import math
import random
import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
GITHUB = "https://github.com/vibhuverma17/intro-to-TabPFN/blob/main/"
NOTEBOOKS = {
    "Predict": "notebooks/1_predict.ipynb",
    "Explain": "notebooks/2_explain.ipynb",
    "Cache": "notebooks/3_cache.ipynb",
    "Build a tiny TabPFN": "notebooks/4_build_tiny_tabpfn.ipynb",
}


def rgb(code):
    return tuple(int(code[i : i + 2], 16) / 255 for i in (0, 2, 4))


PAPER, CARD, LINE, WHITE = rgb("FDFCF8"), rgb("F6F4EE"), rgb("DDD9CF"), (1, 1, 1)
RED, NAVY, INK, GRAY = rgb("99605C"), rgb("51607F"), rgb("2B2B2B"), rgb("66635C")      # text, lines and small marks
ROSE, SKY, BLUSH, LAVENDER = rgb("F3E0DC"), rgb("DFE6F0"), rgb("FBF3F1"), rgb("EFF2F8")      # large areas
ROSE_MARK, SKY_MARK, LILAC = rgb("E2BDB7"), rgb("B9C6DB"), rgb("C6CCDB")      # bars and blocks


def pale(color):
    """The pastel used to fill an area that goes with a line color."""
    return {RED: ROSE, NAVY: SKY, INK: LINE}.get(color, color)

REGULAR, BOLD, TITLE, MONO = "F5", "F8", "F4", "F12"      # the names of the fonts inside fonts.pdf


def find_faces(deck):
    stored = {font[4]: font[0] for page in range(len(deck)) for font in deck.get_page_fonts(page)}
    return {name: Face(deck, stored[name]) for name in (REGULAR, BOLD, TITLE, MONO)}


def address(target):
    """Where a link goes: "README.md", "Cache, section 2" or "speed.py: benchmark". Fails if it no longer exists."""
    if target == "README.md":
        return GITHUB + target
    if ".py: " in target:
        file, name = target.split(": ")
        path = f"notebooks/helpers/{file}"
        functions = [node for node in ast.parse((ROOT / path).read_text()).body if isinstance(node, ast.FunctionDef)]
        return f"{GITHUB}{path}#L{next(node.lineno for node in functions if node.name == name)}"
    notebook, _, section = target.partition(", section ")
    cells = json.loads((ROOT / NOTEBOOKS[notebook]).read_text())["cells"]
    prose = "\n".join("".join(cell["source"]) for cell in cells if cell["cell_type"] == "markdown")
    if section and not re.search(rf"^## {section}\. ", prose, re.M):
        raise ValueError(f"{notebook} has no section {section}")
    return GITHUB + NOTEBOOKS[notebook]


class Face:
    def __init__(self, deck, xref):
        def ref(owner, key):
            return int(re.search(r"(\d+) 0 R", deck.xref_get_key(owner, key)[1]).group(1))

        self.xref, self.glyphs, self.widths = xref, {}, {}
        cmap = deck.xref_stream(ref(xref, "ToUnicode")).decode()
        for block in re.findall(r"beginbfchar(.*?)endbfchar", cmap, re.S):
            for glyph, char in re.findall(r"<(\w+)>\s*<(\w{4})>", block):
                self.glyphs.setdefault(chr(int(char, 16)), int(glyph, 16))
        for block in re.findall(r"beginbfrange(.*?)endbfrange", cmap, re.S):
            for first, last, char in re.findall(r"<(\w+)>\s*<(\w+)>\s*<(\w+)>", block):
                for i in range(int(last, 16) - int(first, 16) + 1):
                    self.glyphs.setdefault(chr(int(char, 16) + i), int(first, 16) + i)

        details = ref(xref, "DescendantFonts")
        self.default = float(deck.xref_get_key(details, "DW")[1])
        table = deck.xref_get_key(details, "W")[1]
        for first, listed, start, last, width in re.findall(
                r"(\d+)\s*\[([^\[\]]*)\]|(\d+)\s+(\d+)\s+([\d.]+)", table):
            if listed:
                self.widths.update({int(first) + i: float(w) for i, w in enumerate(listed.split())})
            else:
                self.widths.update(dict.fromkeys(range(int(start), int(last) + 1), float(width)))

    def width(self, text, size):
        return sum(self.widths.get(self.glyphs[char], self.default) for char in text) * size / 1000


class Slide:
    def __init__(self, deck, faces):
        self.deck, self.faces, self.ops, self.links = deck, faces, [], []
        self.number = len(deck)
        deck.new_page(self.number, 1440, 810)
        self.rect(0, 0, 1440, 810, PAPER)

    def finish(self):
        page = self.deck[self.number]
        stream = self.deck.get_new_xref()
        self.deck.update_object(stream, "<<>>")
        self.deck.update_stream(stream, "\n".join(self.ops).encode())
        fonts = " ".join(f"/{name} {face.xref} 0 R" for name, face in self.faces.items())
        self.deck.xref_set_key(page.xref, "Resources", f"<</Font<<{fonts}>>>>")
        self.deck.xref_set_key(page.xref, "Contents", f"{stream} 0 R")
        for box, uri in self.links:
            page.insert_link({"kind": pymupdf.LINK_URI, "from": box, "uri": uri})

    def link(self, x, y, text, uri):
        """Red underlined text that opens an address. Returns its width."""
        width = self.text(x, y, text, 18, color=RED)
        self.rect(x, y + 2, x + width, y + 3, RED)
        self.links.append((pymupdf.Rect(x, y - 18, x + width, y + 8), uri))
        return width

    def code(self, *targets, label="Code"):
        """Links to the code behind the slide, in the top right corner."""
        face = self.faces[REGULAR]
        x = 1344 - face.width(f"{label}: " + "  ·  ".join(targets), 18)
        x += self.text(x, 86, f"{label}: ", 18, color=GRAY)
        for i, target in enumerate(targets):
            x += self.text(x, 86, "  ·  ", 18, color=GRAY) if i else 0
            x += self.link(x, 86, target, address(target))

    def rect(self, x0, y0, x1, y1, fill=None, line=None, width=0.75):
        ops = ""
        if fill:
            ops += "%.3f %.3f %.3f rg " % fill
        if line:
            ops += "%.3f %.3f %.3f RG " % line + f"{width} w "
        paint = "B" if fill and line else "f" if fill else "S"
        self.ops.append(ops + f"{x0} {810 - y1} {x1 - x0} {y1 - y0} re {paint}")

    def fill_shape(self, points, color):
        path = " ".join(f"{x:.1f} {810 - y:.1f} {'l' if i else 'm'}" for i, (x, y) in enumerate(points))
        self.ops.append("%.3f %.3f %.3f rg " % color + path + " f")

    def polyline(self, points, color, width=2.5, dash=None):
        path = " ".join(f"{x:.1f} {810 - y:.1f} {'l' if i else 'm'}" for i, (x, y) in enumerate(points))
        stroke = "%.3f %.3f %.3f RG " % color + f"{width} w {path} S"
        self.ops.append(f"q [{dash}] 0 d {stroke} Q" if dash else stroke)

    def circle(self, x, y, radius, color):
        k, r, y = 0.5523 * radius, radius, 810 - y
        self.ops.append(
            "%.3f %.3f %.3f rg " % color + f"{x + r} {y} m {x + r} {y + k} {x + k} {y + r} {x} {y + r} c "
            f"{x - k} {y + r} {x - r} {y + k} {x - r} {y} c {x - r} {y - k} {x - k} {y - r} {x} {y - r} c "
            f"{x + k} {y - r} {x + r} {y - k} {x + r} {y} c f")

    def arrow(self, x0, x1, y, color=RED):
        self.rect(x0, y - 1, x1 - 8, y + 1, color)
        self.fill_shape([(x1, y), (x1 - 10, y - 5), (x1 - 10, y + 5)], color)

    def arrow_down(self, x, y0, y1, color=RED):
        self.rect(x - 1, y0, x + 1, y1 - 8, color)
        self.fill_shape([(x, y1), (x - 5, y1 - 10), (x + 5, y1 - 10)], color)

    def curve(self, x0, y0, cx0, cy0, cx1, cy1, x1, y1, color, width=2, both=False):
        """A curved arrow from (x0, y0) to (x1, y1). `both` adds a head at the start."""
        self.ops.append("%.3f %.3f %.3f RG " % color + f"{width} w {x0} {810 - y0} m "
                        f"{cx0} {810 - cy0} {cx1} {810 - cy1} {x1} {810 - y1} c S")
        for (x, y), (from_x, from_y) in [((x1, y1), (cx1, cy1))] + [((x0, y0), (cx0, cy0))] * both:
            angle = math.atan2(y - from_y, x - from_x)
            cos, sin = math.cos(angle), math.sin(angle)
            head = [(x + 3 * cos, y + 3 * sin)]
            head += [(x - 9 * cos + side * 5 * sin, y - 9 * sin - side * 5 * cos) for side in (1, -1)]
            self.fill_shape(head, color)

    def text(self, x, y, text, size=22.5, face=REGULAR, color=INK, align="l"):
        """Draw one line and return its width. **Stars** make part of it bold."""
        runs = [(part, BOLD if i % 2 else face) for i, part in enumerate(text.split("**")) if part]
        for part, name in runs:
            missing = {char for char in part if char not in self.faces[name].glyphs}
            if missing:
                raise ValueError(f"The font has no {sorted(missing)}. Reword {part!r}.")
        width = sum(self.faces[name].width(part, size) for part, name in runs)
        x -= {"l": 0, "c": width / 2, "r": width}[align]
        for part, name in runs:
            codes = "".join(f"{self.faces[name].glyphs[char]:04X}" for char in part)
            self.ops.append("%.3f %.3f %.3f rg " % color + f"BT /{name} {size} Tf {x:.2f} {810 - y:.2f} Td <{codes}> Tj ET")
            x += self.faces[name].width(part, size)
        return width

    def lines(self, x, y, lines, size=22.5, step=29, **style):
        for i, line in enumerate(lines):
            self.text(x, y + step * i, line, size, **style)

    def head(self, label, title):
        self.text(96, 86, label, 21, BOLD, RED)
        self.text(96, 145, title, 48, TITLE)

    def foot(self, text):
        self.rect(96, 724, 1344, 724.75, LINE)
        self.text(96, 755, text, 18, color=GRAY)

    def card(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, CARD)
        self.rect(x0, y0, x1, y0 + 2.2, RED)

    def strip(self, y0, y1, *lines):
        self.rect(96, y0, 1344, y1, CARD)
        self.rect(96, y0, 99, y1, RED)
        self.lines(117, (y0 + y1) / 2 + 8 - (len(lines) - 1) * 16, lines, step=32)

    def table(self, x, y, columns, rows, row_height=42, head_height=40, size=21, mark=(), head_color=ROSE):
        """`columns` holds (title, width). `mark` lists the rows to shade."""
        full = sum(width for _, width in columns)
        self.rect(x, y, x + full, y + head_height, head_color)
        left = x
        for title, width in columns:
            self.text(left + 12, y + head_height / 2 + 7, title, size - 1, BOLD)
            left += width
        for r, row in enumerate(rows):
            top, left = y + head_height + r * row_height, x
            self.rect(x, top, x + full, top + row_height, BLUSH if r in mark else WHITE)
            for c, value in enumerate(row):
                face, color = (BOLD, RED) if value == "?" else (REGULAR, INK)
                self.text(left + 12, top + row_height / 2 + 7, value, size, face, color)
                left += columns[c][1]
            self.rect(x, top + row_height - 0.75, x + full, top + row_height, LINE)
        return y + head_height + row_height * len(rows)

    def bars(self, x, y, values, width=60, size=20, step=40):
        for i, (name, share) in enumerate(values):
            top = y + step * i
            self.text(x, top + 21, name, size)
            self.rect(x + 40, top, x + 40 + width * share, top + 28, ROSE_MARK if name == "Yes" else LINE)
            self.text(x + 46 + width * share, top + 21, f"{share:.0%}", size, BOLD)

    def chip(self, x, y, seed, pale=False, count=4, width=13, height=18):
        """A short list of numbers, drawn as shaded squares."""
        random.seed(seed)
        for k in range(count):
            shade = (0.12 + random.random() * 0.6) * (0.3 if pale else 0.8)
            left = x + k * (width + 2)
            self.rect(left, y, left + width, y + height, tuple(1 - (1 - value) * shade for value in NAVY))

    def pill(self, x, y, width, text, fill, color=INK):
        self.rect(x, y, x + width, y + 40, fill)
        self.text(x + width / 2, y + 27, text, 20.5, BOLD, color, "c")
