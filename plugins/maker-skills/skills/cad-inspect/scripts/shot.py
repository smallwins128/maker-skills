"""Screenshot a lo-fi sheet (one PNG per .view) or an inspector (iso/front/left/top) to check it.

  python shot.py lofi page.html out_dir
  python shot.py inspector page.html out_dir

Prints page errors. Read the PNGs before sharing: look for clipped labels, overlaps, empty views.
On macOS, headless Chromium can't start inside Claude Code's sandbox: run this unsandboxed.
"""
import asyncio, os, sys
import importlib.util
_pw = os.path.join(os.path.dirname(importlib.util.find_spec('playwright').origin), 'driver', 'package', '.local-browsers')
if os.path.isdir(_pw): os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '0')  # setup.sh keeps Chromium inside the venv
from playwright.async_api import async_playwright

mode, page_path, out = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3]
os.makedirs(out, exist_ok=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 1300, "height": 900})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        html = open(page_path).read()
        if "<html" not in html.lower():  # inspector pages ship without a doctype (Artifact wraps them)
            html = "<!doctype html><meta charset=utf-8>" + html
            page_path2 = os.path.join(out, "_wrapped.html"); open(page_path2, "w").write(html)
        else:
            page_path2 = page_path
        await pg.goto("file://" + page_path2); await pg.wait_for_timeout(2500)
        shots = []
        if mode == "lofi":
            v = pg.locator(".view")
            for i in range(await v.count()):
                f = f"{out}/view{i + 1}.png"; await v.nth(i).screenshot(path=f); shots.append(f)
        else:
            for name in ("iso", "front", "left", "top"):
                await pg.click(f'#views button[data-v="{name}"]'); await pg.wait_for_timeout(1200)
                f = f"{out}/{name}.png"; await pg.locator(".stage").screenshot(path=f); shots.append(f)
            await pg.screenshot(path=f"{out}/full.png", full_page=True); shots.append(f"{out}/full.png")
        print("\n".join(shots)); print("errors:", errs or "none")
        await b.close()

asyncio.run(main())
