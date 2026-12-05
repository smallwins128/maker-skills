"""Render a seek(t) page that returns PNG data URLs to numbered frames.

  python render_frames.py page.html out_dir [seconds=3] [fps=30]
Headless Chromium with SwiftShader; on macOS it can't launch inside Claude Code's sandbox, run unsandboxed.
"""
import asyncio, base64, os, sys
from playwright.async_api import async_playwright
page, out = os.path.abspath(sys.argv[1]), sys.argv[2]; dur = float(sys.argv[3]) if len(sys.argv) > 3 else 3; fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
os.makedirs(out, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 400, "height": 400})
        await pg.goto("file://" + page); await pg.wait_for_function("window.READY===true", timeout=60000)
        for i in range(round(dur * fps)):
            u = await pg.evaluate(f"seek({i / fps})"); open(f"{out}/f{i:04d}.png", "wb").write(base64.b64decode(u.split(",")[1]))
        await b.close()
asyncio.run(main())
