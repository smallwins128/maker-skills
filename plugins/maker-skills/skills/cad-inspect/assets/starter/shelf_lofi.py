"""Starter lo-fi sheet: a wall shelf drawn to scale from one block of constants.

  python shelf_lofi.py shelf_lofi.html

Copy this for a new project: change the constants, the views and the notes. The page CSS comes
from ../lofi_sheet.css (drafting sheet, light and dark). SVG units are mm.
"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dims import Dims

# Every number is registered: given = the user said/measured it, open = our guess (drawn amber with "?").
d = Dims("Wall shelf", process="hand_saw", material="ply_mr", tick=8)
T = d.given("T", 18, "Ply thickness", tol=d.material_tol(), why="you: 18 mm ply")
W = d.open("W", 600, "Outside width")
H = d.open("H", 900, "Outside height")
D = d.open("D", 250, "Depth")
TALL = d.open("TALL", 180, "Tallest thing on a shelf")
SHELVES = 3                                          # same constants as shelf_cad.py
CSS = (pathlib.Path(__file__).parent.parent / "lofi_sheet.css").read_text()
e = html.escape
PAD = 70


def rect(x, y, w, h, cls="plate"):
    return f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>'


def hdim(x0, x1, y, label):           # horizontal dimension line with end ticks
    return (f'<path class="soft" d="M{x0} {y}H{x1}M{x0} {y-4}v8M{x1} {y-4}v8"/>'
            f'<text class="dim" x="{(x0+x1)/2}" y="{y-3}" text-anchor="middle">{e(label)}</text>')


def vdim(x, y0, y1, label):
    return (f'<path class="soft" d="M{x} {y0}V{y1}M{x-4} {y0}h8M{x-4} {y1}h8"/>'
            f'<text class="dim" x="{x-4}" y="{(y0+y1)/2}" text-anchor="end">{e(label)}</text>')


def svg(w, h, body, label):
    return f'<svg viewBox="{-PAD} {-PAD} {w + 2*PAD} {h + 2*PAD}" role="img" aria-label="{e(label)}" style="max-height:640px">{body}</svg>'


def shelf_ys():
    n = SHELVES + 2
    return [0 if i == 0 else H - T if i == n - 1 else round(i * (H - T) / (n - 1)) for i in range(n)]


# front view (y flipped: SVG y grows down)
f = [rect(0, 0, T, H), rect(W - T, 0, T, H)] + [rect(T, H - y - T, W - 2*T, T) for y in shelf_ys()]
gap = d.derived("gap", shelf_ys()[1] - T, "Clear height between shelves", "(H - T) / 4 - T", tol=(-d.material_tol()[1], -d.material_tol()[0]))
f += [d.hdim("W", 0, W, -25), d.vdim("H", -25, 0, H), d.vdim("gap", W / 2, H - shelf_ys()[1], H - T, f"{gap} clear")]
# side view
s = [rect(0, 0, T, H, "deck"), rect(0, 0, D, H, "soft")] + [rect(T, H - y - T, D - T, T) for y in shelf_ys()]
s += [d.hdim("D", 0, D, -25), d.hdim("T", 0, T, H + 30, f"T {d.label('T')}"), f'<text class="lbl" x="{T + 4}" y="{H/2}">back {T}</text>']
checks = [d.stack("Tallest item clears a shelf", plus=["gap"], minus=["TALL"], need=(15, float('inf')))]
chk = "".join(f'<li><b>{"Pass" if c["ok"] else "Fail"}</b> {html.escape(c["name"])}: {html.escape(c["detail"])}</li>' for c in checks)

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wall shelf lo-fi</title><style>{CSS}
svg .dim {{ font-size: 16px; }} svg .lbl {{ font-size: 14px; }}
:root {{ --dim-font: 16px; --dim-stroke: 1.1; }}</style></head><body><div class="wrap">
<header class="title"><div><h1>Wall shelf · lo-fi v1</h1>
<p>{SHELVES} shelves between a top and bottom, {T} mm ply, back panel between the sides.</p></div>
<div class="tblock"><div><span>Size</span> <b>{W} W × {H} H × {D} D mm</b></div><div><span>Ply</span> <b>{T} mm</b></div>
<div><span>Status</span> <b>sketch · CAD after OK</b></div></div></header>
<div class="view"><h2>Front · Side</h2><p class="sub">To scale, mm. The back panel sits between the sides.</p>
<div class="svgbox">{svg(W + 160 + D, H, "".join(f) + f'<g transform="translate({W + 160} 0)">' + "".join(s) + "</g>", "Front and side views")}</div></div>
<div class="notes"><section><h2>How it holds together</h2><ul><li>Shelves glued and screwed through the sides.</li>
<li>The back panel stops racking.</li></ul></section>
<section><h2>Need your call</h2><ol class="q"><li>Shelf spacing even, or one tall bay?</li><li>Wall cleat or brackets?</li></ol>
<p>Say go, and CAD run 1 builds this.</p></section>
<section><h2>Checks</h2><ul>{chk}</ul><p class="unv">Worst case uses the ply's thickness tolerance (rule of thumb until measured).</p></section></div>
{d.panel_html()}
</div></body></html>"""
pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "shelf_lofi.html").write_text(page)
print("wrote", sys.argv[1] if len(sys.argv) > 1 else "shelf_lofi.html")
