"""Solve the camera of a real photo from hand-picked landmarks, so a render can match it.

  python solve_camera.py landmarks.json cams.json

landmarks.json:
  {"size": [1080, 1440],                      # the photo, upright (exif_transpose first!)
   "shots": {"p1": [[[x, y, z], [u, v]], ...]}} # model point in mm (y up) -> pixel in the photo

Pick 8-12 well spread box corners on a gridded copy of the photo. Sweeps the focal length and
keeps the solve with the lowest reprojection error (5-10 px is good). Writes, per shot,
{pos, fwd, up, vfov} in model space, ready for a three.js PerspectiveCamera.
"""
import json, sys
import numpy as np, cv2

L = json.load(open(sys.argv[1])); w, h = L["size"]; out = {}
for k, pts in L["shots"].items():
    X = np.array([p[0] for p in pts], float); u = np.array([p[1] for p in pts], float)
    best = None
    for f in range(400, 3000, 10):
        K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]], float)
        ok, r, t = cv2.solvePnP(X, u, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
        pr, _ = cv2.projectPoints(X, r, t, K, None)
        e = np.sqrt(((pr.reshape(-1, 2) - u) ** 2).sum(1)).mean()
        if best is None or e < best[0]: best = (e, f, r, t)
    e, f, r, t = best; R, _ = cv2.Rodrigues(r); C = (-R.T @ t).ravel()
    fwd = R.T @ np.array([0, 0, 1.]); up = -(R.T @ np.array([0, 1., 0]))
    vfov = 2 * np.degrees(np.arctan((h / 2) / f))
    print(f"{k}: error {e:.1f} px, f {f}, vfov {vfov:.1f}, camera at {C.round(0)}")
    out[k] = {"pos": C.tolist(), "fwd": fwd.tolist(), "up": up.tolist(), "vfov": vfov}
json.dump(out, open(sys.argv[2], "w"), indent=1)
