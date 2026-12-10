"""Starter CAD run: a plywood wall shelf in build123d, with design checks and an inspector summary.

  python shelf_cad.py                 # print checks
  python shelf_cad.py --stl out/shelf # + one STL per part and out/shelf/summary.json
  python ../pack_inspector.py out/shelf/summary.json out/shelf shelf_inspector.html

Copy this file for a new project: change the constants, the parts() function and the checks.
Units mm, y up, x left->right, z back->front.
"""
import itertools, json, pathlib, sys
from build123d import Align, Box, Location, export_stl
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dims import Dims

# ---------------------------------------------------------------- constants (every number lives here)
d = Dims("Wall shelf", process="hand_saw", material="ply_mr")   # same registry as shelf_lofi.py
T = d.given("T", 18, "Ply thickness", tol=d.material_tol(), why="you: 18 mm ply")
W = d.open("W", 600, "Outside width")
H = d.open("H", 900, "Outside height")
D = d.open("D", 250, "Depth")
SHELVES = 3                    # shelves between top and bottom
SHEET = (2440, 1220)           # stock sheet
CUT_SHORT = 1                  # shelves cut 1 mm short of the inside width: room for ply and saw error
MAX_SPAN = 800                 # rough sag limit for 18 mm ply shelves carrying books
MIN = (Align.MIN, Align.MIN, Align.MIN)


def panel(x, y, z, at):
    return Box(x, y, z, align=MIN).moved(Location(at))


def parts():
    p = {"side_left": panel(T, H, D, (0, 0, 0)), "side_right": panel(T, H, D, (W - T, 0, 0)),
         "back": panel(W - 2 * T, H, T, (T, 0, 0))}
    n = SHELVES + 2                                   # bottom, shelves, top
    for i in range(n):
        y = 0 if i == 0 else H - T if i == n - 1 else round(i * (H - T) / (n - 1))
        p[f"shelf_{i + 1}"] = panel(W - 2 * T - CUT_SHORT, T, D - T, (T + CUT_SHORT / 2, y, T))
    return p


def checks(p):
    out = []
    bad = [f"{a}/{b}" for a, b in itertools.combinations(p, 2) if (p[a] & p[b]).volume > 1]
    out.append({"name": "No parts overlap", "ok": not bad, "detail": ", ".join(bad) or f"{len(p)} parts, pairwise"})
    big = []
    for k, s in p.items():
        bb = s.bounding_box(); dims = sorted([bb.size.X, bb.size.Y, bb.size.Z])[1:]
        if dims[1] > SHEET[0] or dims[0] > SHEET[1]: big.append(k)
    out.append({"name": "Every panel fits the sheet", "ok": not big, "detail": ", ".join(big) or f"{SHEET[0]} x {SHEET[1]}"})
    span = W - 2 * T
    out.append({"name": "Shelf span", "ok": span <= MAX_SPAN, "detail": f"{span} mm (limit {MAX_SPAN})"})
    d.derived("shelf_len", span - CUT_SHORT, "Shelf length", "W - 2T - 1 (cut 1 short)")
    d.derived("inside", span, "Inside width between sides", "W - 2T", tol=(-2 * d.material_tol()[1], -2 * d.material_tol()[0]))
    d.items["shelf_len"]["tol"] = list(d.process_tol())
    out.append(d.stack("Shelf fits between the sides", plus=["inside"], minus=["shelf_len"], need=(-1.5, 4.0)))   # screwed butt joint: a 1.5 squeeze or a 4 gap is fine
    return out


def main():
    p = parts(); c = checks(p)
    d.place("W", (0, H + 40, D), (W, H + 40, D)); d.place("H", (-40, 0, D), (-40, H, D))
    d.place("D", (W + 40, 0, 0), (W + 40, 0, D)); d.place("shelf_len", (T, 0, D + 30), (W - T, 0, D + 30))
    for x in c: print("PASS" if x["ok"] else "FAIL", x["name"], "-", x["detail"])
    if "--stl" not in sys.argv: return
    out = pathlib.Path(sys.argv[sys.argv.index("--stl") + 1]); out.mkdir(parents=True, exist_ok=True)
    for k, s in p.items(): export_stl(s, str(out / f"{k}.stl"))
    explode = {"side_left": [-160, 0, 0], "side_right": [160, 0, 0], "back": [0, 0, -180]}
    summary = {
        "title": "Wall shelf · CAD run 1", "sub": f"{W} × {H} × {D} mm · {T} mm ply · {len(p)} panels",
        "size": [W, H, D], "q": 25,
        "groups": {"ply": {"label": "Plywood", "note": f"{T} mm", "color": "#d9b98c"}},
        "parts": [{"name": k, "group": "ply", "explode": explode.get(k, [0, 0, 140])} for k in p],
        "checks": c,
        "dims": d.to_json(),
        "cards": [{"title": "How it goes together",
                   "html": "<ul><li>Shelves glue and screw between the sides.</li><li>The back squares it up.</li></ul>"}],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
