"""Cedar lo-fi v8: wood back, slat lips + spacer clamps, single slots, handles, drop-in nuts, interlocks."""
import math, sys
from shapely.geometry import Polygon as SPoly, box as sbox, Point as SPt
from shapely.ops import unary_union
PAGE = sys.argv[1]
head = open(PAGE).read().split("</style>")[0]
head += """
:root { --wood: #c8955a; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --wood: #a8763f; } }
:root[data-theme="dark"] { --wood: #a8763f; }
svg .seat { fill: var(--cardboard); stroke: var(--ink); stroke-width: .5; }
svg .clamp { fill: var(--sheet); stroke: var(--accent); stroke-width: .7; }
svg .sleeve { fill: none; stroke: var(--accent); stroke-width: .8; stroke-dasharray: 4 2; }
svg .hex { fill: var(--sheet); stroke: var(--ink); stroke-width: .4; }
svg .railk { fill: none; stroke: var(--steel-edge); stroke-width: 1.6; stroke-linejoin: miter; }
svg .woodf { fill: var(--wood); stroke: var(--ink); stroke-width: .45; }
svg .nut { fill: var(--ink-soft); }
svg .slot { fill: none; stroke: var(--ink); stroke-width: .5; stroke-dasharray: 2 1.5; }
svg .callout { font-size: 4.2px; fill: var(--accent); font-family: var(--mono); }
.q li { margin-bottom: 4px; }
</style>"""

# ------------------------------------------------------------------ geometry (z from the back, y up)
A0, B = (113.0, 200.0), (198.0, 25.0)             # slope line, 7 mm further back than v9
TOP_Y = 207.0                                      # handle slot sits right on the top rail; 8 mm bar above
L = math.dist(A0, B); U = ((B[0]-A0[0])/L, (B[1]-A0[1])/L); N = (-U[1], U[0])
if N[0] < 0: N = (-N[0], -N[1])
A = (A0[0] + (TOP_Y - A0[1]) * (B[0]-A0[0]) / (B[1]-A0[1]), TOP_Y)     # slope meets the new top
PSU = (17.0, 104.0, 14.0, 164.0)
SLEEVE_BACK, SLEEVE_TOP, SLEEVE_BOT, SLEEVE_IN = 14.0, 166.0, 14.0, 13.5   # back slats now touch the sleeve, like the bottom ones
RAILS = {
  "top":    ((60.5, 180.0), (1, 0), (0, 1)),
  "slope1": ((A0[0] + 0.30*(B[0]-A0[0]), A0[1] + 0.30*(B[1]-A0[1])), U, N),
  "slope2": ((A0[0] + 0.75*(B[0]-A0[0]), A0[1] + 0.75*(B[1]-A0[1])), U, N),
}
BOT = [(18, 53), (65, 100), (112, 147), (159, 194)]       # bottom slats, z ranges, y 8..14
BOT_Y = (8.0, 14.0)
BACK = [(37.5, 72.5), (107.5, 142.5)]                     # 2 back slats, y ranges, z 8..14
BACK_Z = (8.0, 14.0)
HANDLE = (25.0, 89.0, 185.0, 199.0)                       # z0 z1 y0 y1: starts 1 mm above the top clamp
HAT = [(-17.5, 0), (-13.5, 0), (-13.5, -7.5), (13.5, -7.5), (13.5, 0), (17.5, 0)]
BASE = [(-25.5, -1), (-13.5, -1), (-13.5, -7.5), (13.5, -7.5), (13.5, -1), (25.5, -1), (25.5, -11.5), (-25.5, -11.5)]
CLAMP = [(-25.5, 0), (-12.2, 0), (-12.2, -6.5), (12.2, -6.5), (12.2, 0), (25.5, 0), (25.5, 4), (-25.5, 4)]
BOARD_EW = (25.5, 95.5, 90.0, 158.0)

def slope_z(y, inset=0.0):
    a = (A0[0] - inset*N[0], A0[1] - inset*N[1]); b = (B[0] - inset*N[0], B[1] - inset*N[1])
    t = (y - a[1]) / (b[1] - a[1]); return a[0] + t * (b[0] - a[0])
SLEEVE_POLY = SPoly([(SLEEVE_BACK, SLEEVE_BOT), (SLEEVE_BACK, SLEEVE_TOP), (slope_z(SLEEVE_TOP, SLEEVE_IN), SLEEVE_TOP),
                     (slope_z(SLEEVE_BOT, SLEEVE_IN), SLEEVE_BOT)]).buffer(-6, join_style=1).buffer(6, join_style=1)

def place(c, u, n, P): return [(c[0] + a*u[0] + b*n[0], c[1] + a*u[1] + b*n[1]) for a, b in P]
EX, EY = 30.0, 272.0
def e(p): return (round(p[0] + EX, 2), round(EY - p[1], 2))
def pts(ps): return " ".join(f"{x},{y}" for x, y in map(e, ps))
def rect(z0, z1, y0, y1, cls, extra=""):
    x, y = e((z0, y1)); return f'<rect class="{cls}" x="{x}" y="{y}" width="{z1-z0:.2f}" height="{y1-y0:.2f}" {extra}/>'

def outline_poly():
    core = SPoly([(0, 0), (0, TOP_Y), A, B, (205, 22), (209, 14), (209, 0)])
    p = core.buffer(-6, join_style=1).buffer(6, join_style=1)
    R = 22.0; cy = TOP_Y - R; c = (slope_z(cy, R), cy)
    t1, t2 = (c[0], TOP_Y), (c[0] + R*N[0], c[1] + R*N[1])
    cut = SPoly([t1, (A[0] + 1, TOP_Y + 1), t2]).buffer(0.01).difference(SPt(c).buffer(R, 64))
    Rb = 20.0                                                   # top-back corner: nothing there, round it off
    cut2 = sbox(-1, TOP_Y - Rb, Rb, TOP_Y + 1).difference(SPt(Rb, TOP_Y - Rb).buffer(Rb, 64))
    return p.difference(cut).difference(cut2)
def handle_poly():
    z0, z1, y0, y1 = HANDLE; r = (y1 - y0) / 2
    return sbox(z0 + r, y0, z1 - r, y1).union(SPt(z0 + r, y0 + r).buffer(r, 24)).union(SPt(z1 - r, y0 + r).buffer(r, 24))
def bot_slots(): return [sbox(z0 - 0.2, BOT_Y[0] - 0.2, z1 + 0.2, BOT_Y[1] + 0.2) for z0, z1 in BOT]
def back_slots(): return [sbox(BACK_Z[0] - 0.2, y0 - 0.2, BACK_Z[1] + 0.2, y1 + 0.2) for y0, y1 in BACK]

def path_of(poly):
    out = []
    for ring in [poly.exterior] + list(poly.interiors):
        out.append("M " + " L ".join(f"{x},{y}" for x, y in map(e, list(ring.coords))) + " Z")
    return " ".join(out)

def keep_out_common():
    k = [SPoly(place(c, u, n, BASE)).buffer(3) for c, u, n in RAILS.values()]
    k += [q.buffer(5) for q in bot_slots() + back_slots()] + [handle_poly().buffer(6)]
    return unary_union(k)

def hexes(zone, keep, r=8.0, web=2.6):
    dx, dy = r*math.sqrt(3) + web, 1.5*r + web*0.87
    minx, miny, maxx, maxy = zone.bounds; out = []; row = 0; y = miny
    while y < maxy:
        x = minx + (dx/2 if row % 2 else 0)
        while x < maxx:
            h = SPoly([(x + r*math.cos(math.radians(60*k + 30)), y + r*math.sin(math.radians(60*k + 30))) for k in range(6)])
            if zone.contains(h) and not keep.intersects(h): out.append(h)
            x += dx
        y += dy; row += 1
    return out

def plate_svg(side):
    o = outline_poly().difference(handle_poly()).difference(unary_union(bot_slots() + back_slots()))
    keep = keep_out_common()
    if side < 0:
        zone = SLEEVE_POLY.buffer(-5)
        keep = keep.union(sbox((PSU[0]+PSU[1])/2 - 46, 56, (PSU[0]+PSU[1])/2 + 46, 78))
    else:
        o = o.difference(sbox(PSU[0] + 5, PSU[2] + 5, PSU[1] - 5, PSU[3] - 5))
        zone = o.buffer(-7).difference(sbox(PSU[0] - 8, 0, PSU[1] + 8, PSU[3] + 8)).difference(sbox(0, 165, 300, 300))
    hs = hexes(zone, keep)
    for h in hs: o = o.difference(h)
    return f'<path class="plate" d="{path_of(o)}" fill-rule="evenodd"/>', len(hs)

def rails_svg():
    out = []
    for c, u, n in RAILS.values():
        out.append(f'<polygon class="seat" points="{pts(place(c, u, n, BASE))}"/>')
        out.append(f'<polyline class="railk" points="{pts(place(c, u, n, HAT))}"/>')
        out.append(f'<polygon class="clamp" points="{pts(place(c, u, n, CLAMP))}"/>')
        for a in (-21.5, 21.5):                                    # drop-in nut under each clamp screw
            q = place(c, u, n, [(a - 2.75, -7.5), (a + 2.75, -7.5), (a + 2.75, -9.9), (a - 2.75, -9.9)])
            out.append(f'<polygon class="nut" points="{pts(q)}"/>')
    return "".join(out)

def slats_svg(side):
    out = []
    for z0, z1 in BOT:
        out.append(rect(z0, z1, *BOT_Y, "woodf"))
        zc = (z0 + z1) / 2; out.append(rect(zc - 2.75, zc + 2.75, SLEEVE_BOT + 1.6, SLEEVE_BOT + 4.0, "nut"))
    for y0, y1 in BACK:
        out.append(rect(*BACK_Z, y0, y1, "woodf"))
        yc = (y0 + y1) / 2; out.append(rect(SLEEVE_BACK + 1.6, SLEEVE_BACK + 4.0, yc - 2.75, yc + 2.75, "nut"))
    return "".join(out)

def ribs_svg():
    out = []
    zc, yw = RAILS["top"][0][0], RAILS["top"][0][1] - 7.5
    out.append(rect(zc - 6, zc + 6, SLEEVE_TOP, yw, "", 'fill="var(--accent)" opacity=".6"'))
    for k in ("slope1", "slope2"):
        c, u, n = RAILS[k]
        q = place(c, u, n, [(-6, -7.5), (6, -7.5), (6, -SLEEVE_IN), (-6, -SLEEVE_IN)])
        out.append(f'<polygon points="{pts(q)}" fill="var(--accent)" opacity=".6"/>')
    return "".join(out)

def sleeve_svg():
    ring = list(SLEEVE_POLY.exterior.coords)
    z0, z1, y0, y1 = BOARD_EW
    return (f'<polygon class="sleeve" points="{pts(ring)}"/>' +
            rect(z0, z1, y0, y1, "", 'rx="2" fill="var(--board-fill)" stroke="var(--pcb)" stroke-width=".7" opacity=".9"') +
            f'<text class="tiny" x="{e(((z0+z1)/2, y1-14))[0]}" y="{e(((z0+z1)/2, y1-14))[1]}" text-anchor="middle">ATX board on the end wall</text>')

lp, nl = plate_svg(-1)
rp_svg, nr = plate_svg(1)
c_top = RAILS["top"][0]
end_svg = f'''
<svg viewBox="0 0 300 302" role="img" aria-label="End view of Cedar v8: taller plate with a handle, wood back and base held by lips and spacer clamps, three DIN rails, sleeve, ATX board">
  <line class="bench" x1="4" y1="{EY}" x2="296" y2="{EY}"/>
  {lp}
  {rect(PSU[0], PSU[1], PSU[2], PSU[3], "dash", 'rx="5"')}
  {sleeve_svg()}
  {rails_svg()}
  {slats_svg(-1)}
  {ribs_svg()}
  {rect(c_top[0]-21.5, c_top[0]+21.5, 180, 232, "dash")}
  <text class="tiny" x="{e((c_top[0], 216))[0]}" y="{e((c_top[0], 216))[1]}" text-anchor="middle">KV121</text>
  <text class="lblb" x="{e((c_top[0], 238))[0]}" y="{e((c_top[0], 238))[1]}" text-anchor="middle">TOP · terminals + switch</text>
  <text class="callout" x="{e((HANDLE[1] - 50, 190))[0]}" y="{e((HANDLE[1] - 50, 190))[1]}">handle</text>
  <text class="lblb" x="{e((-3, 90))[0]}" y="{e((-3, 90))[1]}" text-anchor="middle" transform="rotate(-90 {e((-3,90))[0]} {e((-3,90))[1]})">WOOD BACK × 2</text>
  <text class="lblb" x="{e((150, 158))[0]}" y="{e((150, 158))[1]}">PROTO 1</text>
  <text class="lblb" x="{e((185, 82))[0]}" y="{e((185, 82))[1]}">PROTO 2</text>
  <rect x="{e(((PSU[0]+PSU[1])/2 - 42, 77))[0]}" y="{e(((PSU[0]+PSU[1])/2, 77))[1]}" width="84" height="20" rx="2" fill="var(--sheet)" stroke="var(--ink-soft)" stroke-width=".3"/>
  <text class="dim" x="{e(((PSU[0]+PSU[1])/2, 70))[0]}" y="{e(((PSU[0]+PSU[1])/2, 70))[1]}" text-anchor="middle">PSU on bottom slats 1–2</text>
  <text class="dim acctext" x="{e(((PSU[0]+PSU[1])/2, 62.5))[0]}" y="{e(((PSU[0]+PSU[1])/2, 62.5))[1]}" text-anchor="middle">dashed blue = sleeve</text>
  <text class="dim" x="{e((113, -6))[0]}" y="{e((113, -6))[1]}" text-anchor="middle">4 bottom slats · each screws up into the sleeve</text>
  <g class="soft">
    <line x1="14" y1="{EY-TOP_Y}" x2="14" y2="{EY}"/><line x1="10" y1="{EY-TOP_Y}" x2="18" y2="{EY-TOP_Y}"/><line x1="10" y1="{EY}" x2="18" y2="{EY}"/>
    <line x1="{EX}" y1="{EY+16}" x2="{EX+209}" y2="{EY+16}"/><line x1="{EX}" y1="{EY+12}" x2="{EX}" y2="{EY+20}"/><line x1="{EX+209}" y1="{EY+12}" x2="{EX+209}" y2="{EY+20}"/>
  </g>
  <text class="dim" transform="translate(10 {EY-TOP_Y/2}) rotate(-90)" text-anchor="middle">207 (handle right on the top rail)</text>
  <text class="dim" x="{EX+104.5}" y="{EY+26}" text-anchor="middle">209 deep (was 216)</text>
  <text class="lblb" x="288" y="200" text-anchor="middle">YOU</text>
  <path class="acc" d="M288 206 L288 214 M282 210 L275 210" stroke-width=".8"/><path d="M272 210 L277 207.5 L277 212.5 Z" fill="var(--accent)"/>
</svg>'''

# ------------------------------------------------------------------ detail: how a slat fixes to the sleeve
det = []
def R(x, y, w, h, cls, extra=""): det.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>')
# bottom slat (left half): slat, sleeve wall above with a drop-in nut, screw from below
R(20, 60, 70, 12, "woodf"); R(20, 54.8, 70, 3.2, "", 'fill="var(--accent)" opacity=".7"')
R(49.5, 49.8, 11, 5, "nut"); det.append('<line x1="55" y1="78" x2="55" y2="49" stroke="var(--ink)" stroke-width="1.2"/>')
det.append('<rect x="50.5" y="76" width="9" height="3" fill="var(--ink)"/>')
det.append('<text class="dim" x="20" y="92">bottom slat: M3 × 10 up through the</text>')
det.append('<text class="dim" x="20" y="98">slat into a drop-in nut on the sleeve floor</text>')
det.append('<text class="lblb" x="20" y="44">SLEEVE FLOOR</text>')
# back slat (right half): slat, rib with nut channel, screw from outside
R(140, 20, 12, 70, "woodf"); R(152, 20, 3.2, 70, "", 'fill="var(--accent)" opacity=".7"')
R(155.2, 49.5, 5, 11, "nut"); det.append('<line x1="134" y1="55" x2="160" y2="55" stroke="var(--ink)" stroke-width="1.2"/>')
det.append('<rect x="132" y="50.5" width="3" height="9" fill="var(--ink)"/>')
det.append('<text class="dim" x="140" y="104">back slat: M3 × 10 through</text>')
det.append('<text class="dim" x="140" y="110">the slat into a wall nut</text>')
det.append('<text class="lblb" x="140" y="14">SLEEVE WALL</text>')
slat_svg = f'<svg viewBox="0 0 280 116" role="img" aria-label="How the wood slats screw to the sleeve">{"".join(det)}</svg>'

# ------------------------------------------------------------------ top rail plan
TX, TY = 20.0, 20.0
def tr(x): return TX + x * 1.25
cols = ["v12", "gnd", "v5", "gnd", "v33", "gnd", "v12", "v5", "gnd"]
ti = [f'<rect x="{tr(0)}" y="{TY+18}" width="{203*1.25}" height="{35*1.25*0.6}" fill="var(--steel)" stroke="var(--steel-edge)" stroke-width=".6"/>']
for x0 in (0, 191): ti.append(f'<rect class="clamp" x="{tr(x0)}" y="{TY+12}" width="{12*1.25}" height="{35*1.25*0.6+12}"/>')
for x0 in (0, 183): ti.append(f'<rect x="{tr(x0 + (0 if x0 == 0 else 0))}" y="{TY-2}" width="{20*1.25}" height="6" fill="var(--accent)" opacity=".25"/>')
for i, cn in enumerate(cols):
    x0 = 30 + 9*i
    ti.append(f'<rect class="term" x="{tr(x0)}" y="{TY+6}" width="{9*1.25}" height="{43*0.6+14}"/>')
    ti.append(f'<rect x="{tr(x0)}" y="{TY+6}" width="{9*1.25}" height="5" fill="var(--{cn})"/>')
ti.append(f'<rect x="{tr(117)}" y="{TY+4}" width="{18*1.25}" height="{43*0.6+16}" fill="var(--ink-soft)" stroke="var(--ink)" stroke-width=".5"/>')
ti.append(f'<text class="dim" x="{tr(70.5)}" y="{TY+62}" text-anchor="middle">9 × KV121 = 81</text>')
ti.append(f'<text class="dim" x="{tr(126)}" y="{TY+62}" text-anchor="middle">switch</text>')
ti.append(f'<text class="dim" x="{tr(163)}" y="{TY+62}" text-anchor="middle">56 free</text>')
ti.append(f'<text class="callout" x="{tr(1)}" y="{TY-4}">finger room behind each handle</text>')
ti.append(f'<line class="soft" x1="{tr(0)}" y1="{TY+74}" x2="{tr(203)}" y2="{TY+74}"/>')
ti.append(f'<text class="dim" x="{tr(101.5)}" y="{TY+82}" text-anchor="middle">203: 12 seat · 18 finger room · 81 terminals · 6 · 18 switch · 56 free · 12 seat</text>')
top_svg = f'<svg viewBox="0 0 300 110" role="img" aria-label="Top rail plan">{"".join(ti)}</svg>'

body = f"""
<div class="wrap">
<header class="title">
  <div>
    <h1>Cedar · lo-fi v10</h1>
    <p>Six wood slats (4 under, 2 at the back) pass through their own slots in both plates and screw to the sleeve; nothing else holds them. Three DIN rails sit in seats with drop-in nuts. A handle slot sits right on the top rail, and the plates stop 8 mm above it. The PSU, end wall, sleeve and left plate locate into each other.</p>
  </div>
  <div class="tblock">
    <div><span>Project</span> <b>Cedar</b></div>
    <div><span>Date</span> <b>2026-11-03</b></div>
    <div><span>Size</span> <b>227 L × 209 D × 207 H mm</b></div>
    <div><span>Rails</span> <b>3 DIN · 6 wood slats</b></div>
    <div><span>Status</span> <b>sketch · CAD run 3 after OK</b></div>
  </div>
</header>

<div class="view">
  <h2>End view (left plate)</h2>
  <p class="sub">To scale; you sit on the right. Tan = rail seats, wood = slats, blue outline = rail clamps, grey blocks = drop-in nuts, solid blue = sleeve ribs. Every slat has its own slot in both plates, and every slat touches the sleeve: the plate keeps the same 8 mm margin behind the back slats as under the bottom ones.</p>
  <div class="svgbox">{end_svg}</div>
</div>

<div class="views2">
  <div class="view">
    <h2>Slats to sleeve</h2>
    <p class="sub">The only fixing for the wood: each slat passes through its own slot in both plates and screws to the sleeve.</p>
    <div class="svgbox">{slat_svg}</div>
  </div>
  <div class="view">
    <h2>Top rail plan</h2>
    <p class="sub">The terminals start 30 mm in, so your fingers fit behind the handle.</p>
    <div class="svgbox">{top_svg}</div>
  </div>
</div>

<div class="notes">
  <section>
    <h2>What changed from v9</h2>
    <ul>
      <li><b>Slimmer back</b>: the back slats now sit right against the sleeve, like the bottom ones. The plate keeps the same 8 mm margin behind them as under the bottom slats. The strip of plate left over from the back DIN rails is gone.</li>
      <li><b>Shallower overall:</b> everything moved 7 mm back, so the enclosure is 209 deep instead of 216. Also less plate to print.</li>
      <li><b>Top-back corner rounded R20:</b> nothing sits there.</li>
      <li><b>Back slat fixing:</b> no ribs needed now. One M3 × 10 per slat goes straight through into a drop-in nut on the sleeve's inner wall, the same as the bottom slats. 6 slats, 6 identical fixings.</li>
      <li><b>Unchanged:</b> the sleeve's 13.5 mm inset behind the slope. The rail seats need that room.</li>
    </ul>
  </section>
  <section>
    <h2>Interlocks (gentle, no screws)</h2>
    <ol class="q">
      <li><b>PSU → right plate:</b> a 2 mm pocket in the right plate's inner face, shaped to the PSU (+0.6).</li>
      <li><b>PSU → end wall:</b> a 3 mm collar on the end wall's PSU side, around the PSU outline (+0.6).</li>
      <li><b>End wall → sleeve:</b> it sits on the shell's 1.5 mm ledge, with 4 keys on its edge into notches.</li>
      <li><b>Sleeve → left plate:</b> a 1.2 mm groove in the left plate following the sleeve outline.</li>
    </ol>
    <p>Say go, and CAD run 3 builds this.</p>
  </section>
</div>
</div>
</div>
"""
open(PAGE, "w").write(head + body)
print("ok", nl, nr)
