"""Photo <-> render flicker loop: a 5 s, 30 fps teaser that jump-cuts between a real photo and a
render from the same camera (solve_camera.py), with zoom jars and RGB-split glitches.

  python flicker.py photo.jpg render.png cams.json SHOT "x0,y0,z0,x1,y1,z1" out_name [--crop X0]

render.png: transparent background (alpha), same aspect as the photo, ideally with a shadow catcher.
The bounding box (mm) of the REAL object is projected through the camera and inpainted out of the
photo first, otherwise its old edges peek out around the render. Starts and ends on the photo so
the loop is seamless. Writes out_name.mp4, out_name.gif (540 px) and a contact sheet.
Needs opencv-python-headless, pillow, numpy, imageio-ffmpeg (ships its own ffmpeg).
"""
import argparse, itertools, json, os, subprocess
import numpy as np, cv2, imageio_ffmpeg
from PIL import Image, ImageOps

a = argparse.ArgumentParser()
for n in ("photo", "render", "cams", "shot", "bbox", "out"): a.add_argument(n)
a.add_argument("--crop", type=int, default=None, help="x offset of the 9:16 crop (default centre)")
A = a.parse_args(); FF = imageio_ffmpeg.get_ffmpeg_exe()
ph0 = ImageOps.exif_transpose(Image.open(A.photo)).convert("RGB")
H = 1920; W = round(ph0.width * H / ph0.height)
ph = np.array(ph0.resize((W, H), Image.LANCZOS))
r = np.array(Image.open(A.render).convert("RGBA").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
al = r[..., 3:]; core = (al[..., 0] > 0.5).astype(np.uint8)
ring = cv2.dilate(core, np.ones((31, 31), np.uint8))
c = json.load(open(A.cams))[A.shot]; C = np.array(c["pos"]); fw = np.array(c["fwd"]); up = np.array(c["up"]); rt = np.cross(fw, up)
f = (H / 2) / np.tan(np.radians(c["vfov"]) / 2); b = [float(v) for v in A.bbox.split(",")]; pts = []
for X in itertools.product((b[0], b[3]), (b[1], b[4]), (b[2], b[5])):
    d = np.array(X) - C; z = d @ fw; pts.append([W / 2 + f * (d @ rt) / z, H / 2 - f * (d @ up) / z])
hull = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(hull, cv2.convexHull(np.int32(pts)), 1)
ring = np.maximum(ring, cv2.dilate(hull, np.ones((25, 25), np.uint8)))
clean = cv2.inpaint(cv2.cvtColor(ph, cv2.COLOR_RGB2BGR), ring * 255, 9, cv2.INPAINT_TELEA)
clean = cv2.cvtColor(clean, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
rgb = r[..., :3] * np.array([1.03, 1.0, 0.95], np.float32)             # warm toward the photo's light
grain = np.random.default_rng(1).normal(0, 0.018, rgb.shape[:2] + (1,)).astype(np.float32)
comp = (clean * (1 - al) + np.clip(rgb + grain, 0, 1) * al) * 255
x0 = A.crop if A.crop is not None else (W - 1080) // 2
P = ph[:, x0:x0 + 1080].copy(); R = comp.astype(np.uint8)[:, x0:x0 + 1080].copy()

def jar(img, s, dx, dy):
    M = np.float32([[s, 0, (1 - s) * 540 + dx], [0, s, (1 - s) * 960 + dy]])
    return cv2.warpAffine(img, M, (1080, 1920), borderMode=cv2.BORDER_REFLECT)
def glitch(img, rng):
    o = img.copy()
    for _ in range(7):
        y = rng.integers(0, 1800); h = rng.integers(20, 140); o[y:y + h] = np.roll(o[y:y + h], rng.integers(-90, 90), axis=1)
    o[..., 0] = np.roll(o[..., 0], 14, axis=1); o[..., 2] = np.roll(o[..., 2], -14, axis=1); return o

# (source, frames, glitch): 150 frames @ 30 fps, P = photo, R = render
SEQ = [("P",24,0),("R",2,0),("P",2,0),("R",1,1),("P",4,0),("R",3,0),("P",1,1),("R",36,0),
       ("P",2,0),("R",2,1),("P",2,0),("R",30,0),("P",2,1),("R",2,0),("P",1,1),("P",36,0)]
rng = np.random.default_rng(7); frames = []
for i, (src, n, gl) in enumerate(SEQ):
    base = P if src == "P" else R; calm = i in (0, len(SEQ) - 1)
    s, dx, dy = (1, 0, 0) if calm else (float(rng.choice([1.0, 1.03, 1.06, 1.09])), int(rng.integers(-24, 24)), int(rng.integers(-24, 24)))
    for j in range(n):
        fr = jar(base, s + (0.0009 * j if src == "R" and n > 20 else 0), dx, dy)
        frames.append(glitch(fr, rng) if gl else fr)
p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264",
                      "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", A.out + ".mp4"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
for fr in frames: p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()
subprocess.run([FF, "-y", "-i", A.out + ".mp4", "-vf", "fps=30,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=3",
                "-loop", "0", A.out + ".gif"], stderr=subprocess.DEVNULL)
subprocess.run([FF, "-y", "-i", A.out + ".mp4", "-vf", "select='not(mod(n\\,10))',scale=270:-1,tile=8x2", "-frames:v", "1", A.out + "_sheet.png"], stderr=subprocess.DEVNULL)
print(A.out, os.path.getsize(A.out + ".mp4") // 1024, "KB mp4")
