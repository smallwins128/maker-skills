"""Starter CAD run: a plywood wall shelf in build123d, with design checks and an inspector summary.

  python shelf_cad.py                 # print checks
  python shelf_cad.py --stl out/shelf # + one STL per part and out/shelf/summary.json
  python ../pack_inspector.py out/shelf/summary.json out/shelf shelf_inspector.html

Copy this file for a new project: change the constants, the parts() function and the checks.
Units mm, y up, x left->right, z back->front.
"""
import itertools, json, pathlib, sys
from build123d import Align, Box, Location, export_stl

# ---------------------------------------------------------------- constants (every number lives here)
W, H, D = 600, 900, 250        # outside width, height, depth
T = 18                         # ply thickness
SHELVES = 3                    # shelves between top and bottom
SHEET = (2440, 1220)           # stock sheet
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
        p[f"shelf_{i + 1}"] = panel(W - 2 * T, T, D - T, (T, y, T))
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
    return out


def main():
    p = parts(); c = checks(p)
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
        "cards": [{"title": "How it goes together",
                   "html": "<ul><li>Shelves glue and screw between the sides.</li><li>The back squares it up.</li></ul>"}],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
