"""bookkit: flat-pack style build books from a JSON spec. A4 landscape, one step per page.

Each step page has a big step number, a parts box (icon, quantity, spec, ID), one picture, a few numbered lines of
text, notes (⚠ unverified, 🚫 gate) and a check box at the foot. The book also gets a cover, a "How to read" page
and a contents page. Output is one HTML file of SVG pages; print_pdf.py turns it into a PDF.

    python make_book.py book.json                  # -> book.html next to the spec
    python make_book.py book.json --pdf book.pdf   # + the PDF (needs Chromium)

The spec format is documented in ../SKILL.md and ../assets/starter/shelf_book.json. Extensions (more icons,
picture kinds, page kinds) register into ICONS, PICTURES and PAGE_KINDS, and HOOKS.
"""
import base64, datetime, json, math, mimetypes, pathlib
from html import escape

INK, FAINT, MID, ACC = "#111", "#c4c4c4", "#777", "#d33"
PW, PH = 297, 210                  # A4 landscape, mm
TX = 168                           # text column left edge
FONT = "Helvetica, Arial, sans-serif"

F = lambda x: f"{x:.2f}".rstrip("0").rstrip(".")  # noqa: E731


# ============================================================================ SVG primitives
class Svg:
    def __init__(self):
        self.s = []

    def add(self, t):
        self.s.append(t)
        return self

    def out(self):
        return "".join(self.s)

    @staticmethod
    def _d(dash):
        return f' stroke-dasharray="{dash}"' if dash else ""

    def line(self, x0, y0, x1, y1, w=0.35, c=INK, dash=None, cap="butt"):
        return self.add(f'<line x1="{F(x0)}" y1="{F(y0)}" x2="{F(x1)}" y2="{F(y1)}" stroke="{c}" stroke-width="{F(w)}" stroke-linecap="{cap}"{self._d(dash)}/>')

    def rect(self, x, y, w, h, sw=0.35, c=INK, fill="none", dash=None, r=0):
        x, w = (x + w, -w) if w < 0 else (x, w)
        y, h = (y + h, -h) if h < 0 else (y, h)
        return self.add(f'<rect x="{F(x)}" y="{F(y)}" width="{F(w)}" height="{F(h)}" rx="{F(r)}" stroke="{c}" stroke-width="{F(sw)}" fill="{fill}"{self._d(dash)}/>')

    def circ(self, x, y, r, sw=0.35, c=INK, fill="none", dash=None):
        return self.add(f'<circle cx="{F(x)}" cy="{F(y)}" r="{F(r)}" stroke="{c}" stroke-width="{F(sw)}" fill="{fill}"{self._d(dash)}/>')

    def poly(self, pts, sw=0.35, c=INK, fill="none", close=True, dash=None):
        tag = "polygon" if close else "polyline"
        return self.add(f'<{tag} points="{" ".join(f"{F(a)},{F(b)}" for a, b in pts)}" stroke="{c}" stroke-width="{F(sw)}" fill="{fill}" stroke-linejoin="round"{self._d(dash)}/>')

    def path(self, d, sw=0.35, c=INK, fill="none", dash=None):
        return self.add(f'<path d="{d}" stroke="{c}" stroke-width="{F(sw)}" fill="{fill}" fill-rule="evenodd" stroke-linejoin="round"{self._d(dash)}/>')

    def text(self, x, y, s, size=3.2, anchor="start", weight=400, c=INK, rot=0):
        tr = f' transform="rotate({F(rot)} {F(x)} {F(y)})"' if rot else ""
        return self.add(f'<text x="{F(x)}" y="{F(y)}" font-size="{F(size)}" text-anchor="{anchor}" font-weight="{weight}" fill="{c}"{tr}>{escape(str(s))}</text>')

    def arrow(self, x0, y0, x1, y1, c=MID, w=0.45):
        a = math.atan2(y1 - y0, x1 - x0)
        h = 2.4
        self.line(x0, y0, x1, y1, w, c)
        return self.poly([(x1, y1), (x1 - h * math.cos(a - .4), y1 - h * math.sin(a - .4)),
                          (x1 - h * math.cos(a + .4), y1 - h * math.sin(a + .4))], .2, c, c)

    def g(self, tx, ty, s, inner):
        return self.add(f'<g transform="translate({F(tx)} {F(ty)}) scale({F(s)})">{inner}</g>')

    def image(self, x, y, w, h, data, mime="image/png", fit="xMidYMid meet"):
        b64 = base64.b64encode(data).decode()
        return self.add(f'<image x="{F(x)}" y="{F(y)}" width="{F(w)}" height="{F(h)}" preserveAspectRatio="{fit}" href="data:{mime};base64,{b64}"/>')


def wrap(t, n):
    out, line = [], ""
    for w in str(t).split():
        if len(line) + len(w) + 1 > n and line:
            out.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    return out + [line] if line else out


def ok_box(s, x, y, text):
    s.rect(x, y, 5.5, 5.5, .4, r=1)
    s.poly([(x + 1.1, y + 3), (x + 2.4, y + 4.3), (x + 4.5, y + 1.2)], .6, close=False)
    s.text(x + 8, y + 4.3, text, 3.1, weight=600)


def svg_page(inner, pid):
    return f'<svg class="page" id="{escape(pid)}" viewBox="0 0 {PW} {PH}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}">{inner}</svg>'


# ============================================================================ icons: (svg, w, h) at ≈ 1:1 mm, side view
def _thread(s, x0, x1, y0, L, p=.6):
    for i in range(int(L / p) - 1):
        s.line(x0, y0 + .3 + i * p, x1, y0 + .3 + i * p + p / 2, .12)


def i_screw(head="pan", L=16, d=3):
    """Machine or wood screw, side view. head: csk | pan | button | hex."""
    s = Svg()
    if head == "csk":
        hd = d * 2
        hh = (hd - d) / 2
        s.poly([(0, 0), (hd, 0), (hd - hh, hh), (hh, hh)], .3, INK, "#fff")
        s.rect(hh, hh, d, L - hh, .3, INK, "#fff")
        _thread(s, hh, hh + d, hh, L - hh, max(.4, d * .2))
        return s.out(), hd, L
    if head == "hex":
        hd, hh = d * 1.7, d * .65
        s.rect(0, 0, hd, hh, .3, INK, "#fff")
        s.line(hd / 3, 0, hd / 3, hh, .2)
        s.line(2 * hd / 3, 0, 2 * hd / 3, hh, .2)
    elif head == "button":
        hd, hh = d * 1.9, d * .55
        s.path(f"M0 {F(hh)} Q0 0 {F(hd / 2)} 0 Q{F(hd)} 0 {F(hd)} {F(hh)} Z", .3, INK, "#fff")
    else:
        hd, hh = d * 1.85, d * .65
        s.rect(0, 0, hd, hh, .3, INK, "#fff", r=.8)
    s.rect((hd - d) / 2, hh, d, L, .3, INK, "#fff")
    _thread(s, (hd - d) / 2, (hd + d) / 2, hh, L, max(.4, d * .2))
    return s.out(), hd, L + hh


def i_nut(d=3, nyloc=False):
    w, h = d * 1.85, d * .8
    s = Svg()
    y = 0
    if nyloc:
        s.rect(w * .12, 0, w * .76, h * .45, .3, INK, "#eee", r=.4)
        y = h * .45
    s.rect(0, y, w, h, .3, INK, "#fff")
    s.line(w / 3, y, w / 3, y + h, .2)
    s.line(2 * w / 3, y, 2 * w / 3, y + h, .2)
    return s.out(), w, y + h


def i_washer(d=3):
    s = Svg()
    od = d * 2.3
    s.rect(0, 0, od, .6, .3, INK, "#fff")
    return s.out(), od, .6


def i_insert(d=4.3, L=4):
    s = Svg()
    s.rect(0, 0, d, L, .3, INK, "#e9d48a")
    for i in range(int(L / 1.3)):
        s.line(0, .6 + i * 1.3, d, 1.2 + i * 1.3, .2)
    return s.out(), d, L


def i_dowel(d=8, L=30):
    s = Svg()
    s.rect(0, 0, d, L, .3, INK, "#f3e7d3", r=d * .2)
    for i in range(1, int(L / 3)):
        s.line(0, i * 3, d, i * 3 - 1.2, .15, MID)
    return s.out(), d, L


def i_board(w=30, h=12, text="", fill="#f3e7d3"):
    """A panel, board or rail seen face on: a tan rectangle with an optional size label."""
    s = Svg()
    s.rect(0, 0, w, h, .35, INK, fill, r=.4)
    if text:
        s.text(w / 2, h / 2 + 1, text, min(2.6, h * .45), "middle", 600)
    return s.out(), w, h


def i_print(text="print", w=20, h=9):
    return i_board(w, h, text, "#fbe1dc")


def i_label(text, w=None, h=8, fill="#fff", size=2.4):
    w = w or max(10, len(text) * size * .55 + 4)
    s = Svg()
    s.rect(0, 0, w, h, .3, INK, fill, r=1)
    s.text(w / 2, h / 2 + size * .35, text, size, "middle", 700)
    return s.out(), w, h


def i_round(d=10, inner=0, fill="#fff"):
    s = Svg()
    s.circ(d / 2, d / 2, d / 2, .3, INK, fill)
    if inner:
        s.circ(d / 2, d / 2, inner / 2, .3)
    return s.out(), d, d


def i_glue():
    s = Svg()
    s.path("M3 6 L9 6 L9 22 Q9 24 7 24 L5 24 Q3 24 3 22 Z", .3, INK, "#fff")
    s.poly([(4.5, 6), (6, 0), (7.5, 6)], .3, INK, "#f2f2f2")
    s.text(6, 17, "GLUE", 1.6, "middle", 700, rot=-90)
    return s.out(), 12, 24


def i_screwdriver(tip="PH2"):
    s = Svg()
    s.rect(0, 0, 7, 14, .3, INK, "#f2a33a", r=2)
    s.rect(2.7, 14, 1.6, 14, .3, INK, "#ddd")
    s.text(3.5, 9, tip, 1.6, "middle", 700)
    return s.out(), 7, 28


def i_hexkey(size="3"):
    s = Svg()
    s.path("M2 0 L2 22 Q2 25 5 25 L12 25", 1.6, INK)
    s.text(9, 21, size, 2.2, "middle", 700)
    return s.out(), 13, 26


def i_drill():
    s = Svg()
    s.path("M0 2 L20 2 L22 6 L20 10 L8 10 L8 22 L2 22 L2 10 L0 10 Z", .3, INK, "#f2a33a")
    s.line(22, 6, 30, 6, .6)
    return s.out(), 30, 22


def i_tape():
    s = Svg()
    s.rect(0, 0, 16, 16, .3, INK, "#f5d33a", r=3)
    s.circ(8, 8, 3, .3)
    s.rect(16, 13, 10, 3, .3, INK, "#fff")
    return s.out(), 26, 16


def i_square():
    s = Svg()
    s.path("M0 0 L4 0 L4 20 L24 20 L24 24 L0 24 Z", .3, INK, "#ddd")
    return s.out(), 24, 24


def i_clamp():
    s = Svg()
    s.path("M2 0 L20 0 L20 4 L6 4 L6 22 L20 22 L20 26 L2 26 Z", .3, INK, "#ddd")
    s.rect(14, 4, 2, 14, .3, INK, "#fff")
    s.rect(11, 18, 8, 2, .3, INK, "#f2a33a")
    return s.out(), 22, 26


def i_people(n=2):
    s = Svg()
    for k in range(n):
        x = k * 9
        s.circ(x + 4, 3.5, 3, .3, INK, "#fff")
        s.path(f"M{x} 18 L{x} 11 Q{x} 7.5 {x + 4} 7.5 Q{x + 8} 7.5 {x + 8} 11 L{x + 8} 18", .3, INK, "#fff")
    return s.out(), n * 9 - 1, 18


def _from_file(path, w=20):
    """An icon from an SVG file (scaled to w mm wide) or a PNG/JPG."""
    p = pathlib.Path(path)
    data = p.read_bytes()
    if p.suffix.lower() == ".svg":
        t = data.decode()
        import re
        m = re.search(r'viewBox="([\d.\-e ]+)"', t)
        vw, vh = (float(v) for v in m.group(1).split()[2:]) if m else (w, w)
        inner = re.sub(r"^[\s\S]*?<svg[^>]*>|</svg>\s*$", "", t)
        k = w / vw
        return f'<g transform="scale({F(k)})">{inner}</g>', w, vh * k
    s = Svg()
    s.image(0, 0, w, w, data, mimetypes.guess_type(str(p))[0] or "image/png")
    return s.out(), w, w


ICONS = {
    "screw": lambda a: i_screw(a.get("head", "pan"), a.get("L", 16), a.get("d", 3)),
    "nut": lambda a: i_nut(a.get("d", 3), a.get("nyloc", False)),
    "washer": lambda a: i_washer(a.get("d", 3)),
    "insert": lambda a: i_insert(a.get("d", 4.3), a.get("L", 4)),
    "dowel": lambda a: i_dowel(a.get("d", 8), a.get("L", 30)),
    "board": lambda a: i_board(a.get("w", 30), a.get("h", 12), a.get("text", "")),
    "print": lambda a: i_print(a.get("text", "print"), a.get("w", 20), a.get("h", 9)),
    "label": lambda a: i_label(a.get("text", "?"), a.get("w")),
    "round": lambda a: i_round(a.get("d", 10), a.get("inner", 0), a.get("fill", "#fff")),
    "glue": lambda a: i_glue(),
    "screwdriver": lambda a: i_screwdriver(a.get("text", "PH2")),
    "hexkey": lambda a: i_hexkey(str(a.get("text", "3"))),
    "drill": lambda a: i_drill(),
    "tape": lambda a: i_tape(),
    "square": lambda a: i_square(),
    "clamp": lambda a: i_clamp(),
    "people": lambda a: i_people(a.get("n", 2)),
}


# ============================================================================ book state and hooks
class Book:
    """Everything a page needs: the spec, its folder, the STL renderer and the running contents list."""

    def __init__(self, spec, base):
        self.spec, self.base = spec, pathlib.Path(base)
        self.names = spec.get("names", {})
        self.toc = []
        self.renderer = None
        self.audit = False

    def path(self, p):
        p = pathlib.Path(p)
        return p if p.is_absolute() else self.base / p

    def render(self):
        if self.renderer is None:
            from render3d import Renderer
            stl = self.spec.get("stl_dir")
            if not stl:
                raise ValueError('a "render" picture needs "stl_dir" in the book spec')
            self.renderer = Renderer(self.path(stl), self.spec.get("up", "z"))
        return self.renderer


# Extensions set these. part_extra: extra mm under each parts-box cell; part_cell(s, book, cx, y_bottom);
# contents_cell(s, book, x, y, n_parts); cover(s, book).
HOOKS = {"part_extra": lambda book: 0, "part_cell": None, "contents_cell": None, "cover": None}


def icon_of(book, part):
    ic = part.get("icon", {"type": "label", "text": part.get("id", "?")})
    if isinstance(ic, str):
        ic = {"type": ic}
    if "file" in ic:
        return _from_file(book.path(ic["file"]), ic.get("w", 20))
    if ic["type"] not in ICONS:
        raise ValueError(f'unknown icon "{ic["type"]}"; known: {", ".join(sorted(ICONS))}')
    return ICONS[ic["type"]](ic)


# ============================================================================ pictures: fn(book, pic, rect) -> svg
def pic_render(book, pic, rect):
    """STL line drawing. pic: {parts: [{name, style, off}], az, el, labels: [{at, text, dx, dy, red}],
    arrows: [[at0, at1]], caption}. Parts may be given as names; style defaults to ink."""
    x, y, w, h = rect
    parts = [p if isinstance(p, dict) else {"name": p} for p in pic["parts"]]
    anchors = {}
    for i, lab in enumerate(pic.get("labels", [])):
        anchors[f"l{i}"] = lab["at"]
    for i, (a, b) in enumerate(pic.get("arrows", [])):
        anchors[f"a{i}"], anchors[f"b{i}"] = a, b
    spec = dict(parts=parts, az=pic.get("az", -35), el=pic.get("el", 28), anchors=anchors, margin=pic.get("margin", .06))
    png, a, _ = book.render().shot(spec, W=int(w * 10), H=int(h * 10))
    s = Svg()
    s.image(x, y, w, h, png)
    at = lambda k: (x + a[k][0] * w, y + a[k][1] * h)  # noqa: E731
    for i in range(len(pic.get("arrows", []))):
        (x0, y0), (x1, y1) = at(f"a{i}"), at(f"b{i}")
        s.arrow(x0, y0, x1, y1, ACC, .5)
    for i, lab in enumerate(pic.get("labels", [])):
        c = ACC if lab.get("red") else INK
        ax, ay = at(f"l{i}")
        dx, dy = lab.get("dx", 14), lab.get("dy", -8)
        s.circ(ax, ay, .7, .3, c, c)
        s.line(ax, ay, ax + dx, ay + dy, .25, c)
        anchor, tx = ("end", ax + dx - 1) if dx < 0 else ("start", ax + dx + 1)
        for j, ln in enumerate(str(lab["text"]).split("\n")):
            s.text(tx, ay + dy + 1 + j * 3.1, ln, 2.6, anchor, 600 if j == 0 else 400, c if j == 0 else "#333")
    if pic.get("caption"):
        s.text(x, y + h + 3.5, pic["caption"], 2.5, c=MID)
    return s.out()


def pic_image(book, pic, rect):
    """A photo, screenshot or SVG drawing, with optional numbered red callouts at fractions of the image:
    pic: {image: path, callouts: [{x, y, n}], caption}. Keep a real photo's aspect; it is fitted, not cropped."""
    x, y, w, h = rect
    p = book.path(pic["image"])
    data = p.read_bytes()
    s = Svg()
    iw, ih = image_size(p, data)
    k = min(w / iw, h / ih)
    dw, dh = iw * k, ih * k
    ox, oy = x, y + (h - dh)
    if p.suffix.lower() == ".svg":
        s.image(ox, oy, dw, dh, data, "image/svg+xml")
    else:
        s.image(ox, oy, dw, dh, data, mimetypes.guess_type(str(p))[0] or "image/png")
    if pic.get("frame", True):
        s.rect(ox, oy, dw, dh, .3, FAINT)
    for c in pic.get("callouts", []):
        cx, cy = ox + c["x"] * dw, oy + c["y"] * dh
        s.circ(cx, cy, 3, .5, ACC, "#fff")
        s.text(cx, cy + 1.2, c.get("n", ""), 3.2, "middle", 700, ACC)
    if pic.get("caption"):
        s.text(x, y + h + 3.5, pic["caption"], 2.5, c=MID)
    return s.out()


def image_size(p, data):
    if p.suffix.lower() == ".svg":
        import re
        m = re.search(r'viewBox="([\d.\-e ]+)"', data.decode(errors="replace"))
        return tuple(float(v) for v in m.group(1).split()[2:]) if m else (4, 3)
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        import struct
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        import struct
        i = 2
        while i < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            m = data[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return (4, 3)


PICTURES = {"render": pic_render, "image": pic_image}


def picture(book, pic, rect):
    if not pic:
        return ""
    kind = pic.get("kind") or next((k for k in ("parts", "image") if k in pic), None)
    kind = {"parts": "render"}.get(kind, kind)
    if kind not in PICTURES:
        raise ValueError(f'unknown picture kind "{kind}"; known: {", ".join(sorted(PICTURES))}')
    return PICTURES[kind](book, pic, rect)


# ============================================================================ the step page
def parts_box(s, book, parts):
    """Draw the parts box at the top left; returns its bottom edge (0 if no parts)."""
    if not parts:
        return 0
    cells = []
    for pt in parts:
        svg, w, h = icon_of(book, pt)
        sc = pt.get("scale") or min(2.0, 22 / max(w, h, 1)) if max(w, h) > 0 else 1
        spec = pt.get("spec") or book.names.get(pt.get("id", ""), "")
        lines = wrap(spec, 15)[:2]
        cw = max(w * sc, 21, max((len(x) for x in lines), default=0) * 1.25)
        cells.append((svg, w * sc, h * sc, sc, pt.get("qty", 1), pt.get("id", ""), lines, cw))
    rows, row, rw = [], [], 6
    for c in cells:
        if rw + c[7] + 5 > 150 and row:
            rows.append(row)
            row, rw = [], 6
        row.append(c)
        rw += c[7] + 5
    rows.append(row)
    x0, y = 10, 29
    bw = max(sum(c[7] + 5 for c in r) for r in rows) + 6
    extra = HOOKS["part_extra"](book)
    heights = [max(c[2] for c in r) + 21 + extra for r in rows]
    s.rect(x0, y, bw, sum(heights) + 2, .4, r=2)
    for r, rh in zip(rows, heights):
        x = x0 + 6
        for svg, w, h, sc, qty, pid, lines, cw in r:
            s.g(x + (cw - w) / 2, y + 3 + (rh - extra - 21 - h) / 2, sc, svg)
            yb = y + rh - extra - 12.5
            s.text(x + cw / 2, yb, f"{qty}x" if isinstance(qty, int) else qty, 3.4, "middle", 700)
            for j, ln in enumerate(lines):
                s.text(x + cw / 2, yb + 3.4 + j * 2.8, ln, 2.3, "middle", c="#333")
            s.text(x + cw / 2, y + rh - extra - 1.6, pid, 2.0, "middle", c=MID)
            if HOOKS["part_cell"]:
                HOOKS["part_cell"](s, book, x + cw / 2, y + rh)
            x += cw + 5
        y += rh
    return y + 2


def text_column(s, steps, notes, y=14):
    for i, st in enumerate(steps):
        lines = wrap(st, 62)
        s.text(TX, y, f"{i + 1}", 3.1, weight=700)
        for j, ln in enumerate(lines):
            s.text(TX + 5, y + j * 4.1, ln, 3.1)
        y += len(lines) * 4.1 + 1.6
    for n in notes:
        ls = wrap(n, 66)
        for j, ln in enumerate(ls):
            s.text(TX, y + 1 + j * 3.7, ln, 2.8, c="#a33" if str(n).startswith(("⚠", "🚫")) else MID)
        y += len(ls) * 3.7 + 1
    return y


def step_page(book, p):
    """p: {num, title, stage, parts, picture, steps, notes, check, wide}. wide: the picture spans the page under
    the text instead of the left column (for flows and timelines)."""
    num = str(p.get("num", ""))
    book.toc.append((num, p.get("title", ""), p.get("stage", ""), len(p.get("parts", []))))
    s = Svg()
    s.rect(0, 0, PW, PH, 0, fill="#fff")
    if p.get("stage"):
        s.text(10, 9, p["stage"].upper(), 2.3, c=MID, weight=600)
    s.text(10, 23, num, 15, weight=700)
    s.text(10 + len(num) * 8.6 + 3, 22.5, p.get("title", ""), 4.4, weight=600)
    bottom = parts_box(s, book, p.get("parts", []))
    ty = text_column(s, p.get("steps", []), p.get("notes", []))
    top = max(bottom + 5, 32)
    if p.get("wide"):
        top = max(top, ty + 4)
        rect = (10, top, PW - 20, PH - 17 - top)
    else:
        rect = (10, top, TX - 14, PH - 17 - top)
    s.add(picture(book, p.get("picture"), rect))
    if p.get("check"):
        ok_box(s, 10, PH - 12, p["check"])
    s.text(PW - 10, PH - 6, num, 2.6, "end", c=MID)
    return svg_page(s.out(), "p" + num.replace(".", "-").replace(" ", "-"))


# ============================================================================ front matter
def cover_page(book, p):
    s = Svg()
    sp = book.spec
    s.text(10, 40, sp.get("title", "Build book"), 26, weight=800)
    if sp.get("subtitle"):
        s.text(10, 52, sp["subtitle"], 5, c=MID)
    if sp.get("tagline"):
        s.text(10, 62, sp["tagline"], 3.4)
    for i, ln in enumerate(sp.get("meta", [])):
        s.text(PW - 10, 40 + i * 5, ln, 2.8, "end", c=MID)
    s.add(picture(book, p.get("picture"), (40, 72, PW - 80, PH - 84)))
    s.text(PW - 10, PH - 6, sp.get("date") or datetime.date.today().isoformat(), 2.6, "end", c=MID)
    if HOOKS["cover"]:
        HOOKS["cover"](s, book)
    return svg_page(s.out(), "cover")


LEGEND = {
    "parts": "Parts box: what this step uses, how many, and its ID.",
    "ink": "Black lines: what you work on in this step. Grey lines: already built, for orientation.",
    "new": "Pale red fill: what this step adds.",
    "red": "Red: where it goes, or what to check.",
    "check": "Check: do not start the next page until this passes.",
    "warn": "⚠ unverified: a guess or an unmeasured number. Measure first.",
    "gate": "🚫 gate: a decision or a missing part blocks this step.",
}


LEGEND_GLYPHS = {}   # key -> fn(s, x, y): extensions draw their own legend glyphs


def legend_page(book, p):
    s = Svg()
    y = 60
    for key in p.get("items", list(LEGEND)):
        t = LEGEND.get(key, key)
        x = 30
        if key in LEGEND_GLYPHS:
            LEGEND_GLYPHS[key](s, x, y)
        elif key == "parts":
            s.rect(x - 8, y - 6, 16, 9, .4, r=1.5)
            s.text(x, y + 1, "4x", 3.2, "middle", 700)
        elif key == "ink":
            s.line(x - 8, y - 2.5, x + 8, y - 2.5, .45)
            s.line(x - 8, y + 1, x + 8, y + 1, .3, FAINT)
        elif key == "new":
            s.rect(x - 6, y - 5, 12, 6, .35, INK, "#fbe1dc")
        elif key == "red":
            s.circ(x, y - 1, 2.6, .4, fill=ACC)
        elif key == "check":
            ok_box(s, x - 3, y - 4, "")
        s.text(48, y, t, 3.4)
        y += 13
    q = {"num": "How to read", "title": "", "steps": p.get("steps", ["Build in page order, once.",
                                                                     "Before each session, read the next two pages and get anything missing."])}
    page = step_page(book, q)
    book.toc.pop()
    book.toc.append(("", "How to read", "", 0))
    head, tail = page.rsplit("</svg>", 1)
    return head + s.out() + "</svg>" + tail


def contents_page(book, offset):
    entries = list(enumerate(book.toc))
    s = Svg()
    s.text(10, 23, "Contents", 15, weight=700)
    half = (len(entries) + 1) // 2
    for ci, col in enumerate([entries[:half], entries[half:]]):
        x0, y = 10 + ci * 143, 40
        s.text(x0, y, "page", 2.4, c=MID)
        s.text(x0 + 12, y, "step", 2.4, c=MID)
        s.text(x0 + 30, y, "title", 2.4, c=MID)
        s.line(x0, y + 1.5, x0 + 136, y + 1.5, .3)
        last = None
        for pg, (num, title, stage, n) in col:
            if stage and stage != last:
                y += 7
                s.text(x0, y, stage.upper(), 2.3, c=MID, weight=600)
                last = stage
            y += 5.6
            s.text(x0 + 6, y, str(pg + offset), 3, "end")
            s.text(x0 + 12, y, num, 3, weight=700)
            s.text(x0 + 30, y, (title or "")[:60] + (f"  ·  {n} parts" if n else ""), 3)
            if HOOKS["contents_cell"]:
                HOOKS["contents_cell"](s, book, x0, y, n)
    return svg_page(s.out(), "contents")


PAGE_KINDS = {"step": step_page, "cover": cover_page, "legend": legend_page}


# ============================================================================ the book
def build(spec, base):
    book = Book(spec, base)
    pages_in = spec.get("pages", [])
    if not any(p.get("kind") == "cover" for p in pages_in):
        pages_in = [{"kind": "cover", "picture": spec.get("cover_picture")}] + pages_in
    if spec.get("legend", True) and not any(p.get("kind") == "legend" for p in pages_in):
        pages_in = pages_in[:1] + [{"kind": "legend", **(spec.get("legend") if isinstance(spec.get("legend"), dict) else {})}] + pages_in[1:]
    out = []
    try:
        for p in pages_in:
            kind = p.get("kind", "step")
            if kind not in PAGE_KINDS:
                raise ValueError(f'unknown page kind "{kind}"; known: {", ".join(sorted(PAGE_KINDS))}')
            res = PAGE_KINDS[kind](book, p)
            out.extend(res if isinstance(res, list) else [res])
    finally:
        if book.renderer:
            book.renderer.close()
    if spec.get("contents", True):
        out.insert(1, contents_page(book, 3))     # cover = 1, contents = 2, toc starts at 3
    return book, out


def html(spec, pages):
    title = escape(spec.get("title", "Build book") + " · " + spec.get("subtitle", "build book"))
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{{--desk:#e6e6e2;--shadow:rgba(0,0,0,.22)}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--desk:#262624;--shadow:rgba(0,0,0,.6);color-scheme:dark}}}}
:root[data-theme="dark"]{{--desk:#262624;--shadow:rgba(0,0,0,.6);color-scheme:dark}}
body{{margin:0;background:var(--desk);padding:16px}}
.page{{display:block;width:100%;max-width:1100px;margin:0 auto 16px;background:#fff;box-shadow:0 1px 4px var(--shadow)}}
@media print{{@page{{size:A4 landscape;margin:0}}body{{padding:0;background:#fff}}.page{{width:297mm;height:210mm;max-width:none;margin:0;box-shadow:none;break-after:page}}}}
</style></head><body>
{chr(10).join(pages)}
</body></html>
"""


def load(path):
    path = pathlib.Path(path)
    return json.loads(path.read_text()), path.parent
