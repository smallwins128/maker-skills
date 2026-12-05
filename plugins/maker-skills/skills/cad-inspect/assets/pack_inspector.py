#!/usr/bin/env python3
"""Pack STLs + a summary into one self-contained inspector page (no STL downloads).

    python3 pack_inspector.py SUMMARY.json STL_DIR OUT.html

SUMMARY.json (the CAD script writes it; units mm; up axis y unless "up": "z"):
    {"title": "Cedar · CAD run 3", "sub": "227 × 209 × 207 mm · 10 prints",
     "size": [x, y, z],
     "groups": {"printed": {"label": "Printed parts", "note": "PLA", "color": "#e9e5dc", "grams": 460},
                "ghost": {"label": "Prototypes", "color": "#6fb3e0", "ghost": true}},
     "parts": [{"name": "plate_left", "group": "printed", "explode": [-110, 0, 0]}],   # one STL per name
     "checks": [{"name": "...", "ok": true, "detail": "..."}],
     "cards": [{"title": "How it goes together", "html": "<ul><li>...</li></ul>"}]}

The output has no doctype/html/head/body: publish it with the Artifact tool as is. To keep a standalone copy in a
repo, wrap it yourself. Meshes go inline as base64 int16 xyz in 0.01 mm (range ±327 mm: scale "q" down for bigger
models) + uint32 indices.
"""
import base64
import json
import pathlib
import sys

import numpy as np
import trimesh

TPL = pathlib.Path(__file__).with_name("inspector.tpl.html")


def main(summary_path, stl_dir, out):
    s = json.loads(pathlib.Path(summary_path).read_text())
    q = float(s.get("q", 100.0))
    meshes = {}
    for p in s["parts"]:
        m = trimesh.load(pathlib.Path(stl_dir) / f"{p['name']}.stl")
        m.merge_vertices()
        if np.abs(m.vertices).max() * q > 32767:
            sys.exit(f"{p['name']}: too big for int16 at q={q}; set a smaller 'q' in the summary")
        meshes[p["name"]] = dict(v=base64.b64encode(np.round(m.vertices * q).astype(np.int16).tobytes()).decode(),
                                 i=base64.b64encode(m.faces.astype(np.uint32).tobytes()).decode())
    html = TPL.read_text().replace("/*TITLE*/", s["title"]).replace("/*DATA*/null", json.dumps(dict(q=q, summary=s, meshes=meshes)))
    pathlib.Path(out).write_text(html)
    print(out, f"{len(html) / 1e6:.2f} MB, {len(meshes)} parts")


if __name__ == "__main__":
    main(*sys.argv[1:4])
