"""Render a reel page to a 1080x1920 MP4, frame by frame (Playwright + the ffmpeg that imageio-ffmpeg ships).

  python render_reel.py --root <dir served as /> --page <path under root> [out.mp4]
         [--three path/to/node_modules/three | three.module.js] [--preview t1,t2,...]

The page must expose window.seek(t) (draws frame t, in seconds), window.REEL = {DUR, FPS}, and set
window.READY = true once fonts and assets are loaded. It is opened with ?render so it can skip its clock.
--three serves a local three.js instead of the CDN (some networks block jsDelivr).
--preview writes JPEG stills at those times instead of a video: check these first.
On macOS, headless Chromium can't start inside Claude Code's sandbox: run this unsandboxed.
"""
import argparse, functools, http.server, importlib.util, os, re, subprocess, threading
_pw = os.path.join(os.path.dirname(importlib.util.find_spec("playwright").origin), "driver", "package", ".local-browsers")
if os.path.isdir(_pw): os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "0")
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

a = argparse.ArgumentParser(); a.add_argument("out", nargs="?", default="reel.mp4")
a.add_argument("--root", default="."); a.add_argument("--page", required=True)
a.add_argument("--three"); a.add_argument("--preview"); A = a.parse_args()
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
H = functools.partial(Quiet, directory=os.path.abspath(A.root))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    if A.three and os.path.isdir(A.three):
        def serve(route):
            f = os.path.join(A.three, re.sub(r"^.*/three@[^/]+/", "", route.request.url.split("?")[0]))
            route.fulfill(path=f, content_type="text/javascript") if os.path.exists(f) else route.abort()
        pg.route(re.compile(r"/three@[^/]+/"), serve)
    elif A.three:
        pg.route("**/three@*/build/three.module.js", lambda r: r.fulfill(path=A.three, content_type="text/javascript"))
    pg.on("pageerror", lambda e: print("page:", e))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/{A.page}?render"); pg.wait_for_function("window.READY === true", timeout=120000)
    R = pg.evaluate("window.REEL"); dur, fps = R["DUR"], R["FPS"]
    if A.preview:
        for t in A.preview.split(","):
            pg.evaluate("t => window.seek(t)", float(t)); f = f"{os.path.splitext(A.out)[0]}-{t}.jpg"
            pg.screenshot(path=f, type="jpeg", quality=85); print(f)
    else:
        ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps),
                               "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
                               "-movflags", "+faststart", A.out], stdin=subprocess.PIPE)
        n = round(dur * fps)
        for i in range(n):
            pg.evaluate("t => window.seek(t)", i / fps); ff.stdin.write(pg.screenshot(type="jpeg", quality=95))
            if i % 30 == 0: print(f"{i}/{n}", end="\r", flush=True)
        ff.stdin.close(); ff.wait(); print("\nwrote", A.out)
    b.close()
srv.shutdown()
