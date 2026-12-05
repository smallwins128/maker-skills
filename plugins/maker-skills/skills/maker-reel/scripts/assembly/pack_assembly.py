"""Fill assemble_tpl.html with STL parts and a camera -> assembly.html.

  python pack_assembly.py order.json stl_dir cams.json SHOT assembly.html

order.json: [["part_name", start_s, [dx, dy, dz] fly-in offset mm, spin_deg, "metal"?], ...]
  (part_name.stl in stl_dir, model units mm, y up). Order them the way it's really built.
Then: python render_frames.py assembly.html frames/ (transparent PNGs) and composite over the photo.
"""
import base64, json, os, sys
import trimesh
order, stl, cams, shot, out = sys.argv[1:6]; parts = []
for row in json.load(open(order)):
    n, t, off, spin = row[:4]; m = trimesh.load(os.path.join(stl, n + ".stl")); c = m.bounds.mean(0)
    parts.append({"n": n, "t": t, "off": off, "spin": spin, "c": c.round(2).tolist(), "metal": len(row) > 4,
                  "g": base64.b64encode((m.triangles - c).astype("<f4").reshape(-1).tobytes()).decode()})
tpl = open(os.path.join(os.path.dirname(__file__), "assemble_tpl.html")).read()
open(out, "w").write(tpl.replace("/*DATA*/null", json.dumps({"parts": parts, "cam": json.load(open(cams))[shot]})))
print(out, len(parts), "parts")
