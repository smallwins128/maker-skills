"""Print book pages to an A4-landscape PDF (one page per step) and/or one PNG per page for checking.

    python print_pdf.py book.html book.pdf
    python print_pdf.py book.html --png shots/
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from render3d import launch  # noqa: E402

CSS = """@page{size:A4 landscape;margin:0}
html,body{margin:0;padding:0;background:#fff}
svg.page{display:block;width:297mm;height:210mm;page-break-after:always;break-after:page}"""


def print_pages(svgs, pdf=None, png_dir=None):
    from playwright.sync_api import sync_playwright
    doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{chr(10).join(svgs)}</body></html>'
    with sync_playwright() as pw:
        b = launch(pw)
        p = b.new_page()
        if pdf:
            p.set_content(doc, wait_until="load")
            p.pdf(path=str(pdf), format="A4", landscape=True, print_background=True, margin=dict(top="0", right="0", bottom="0", left="0"))
            print("pdf ->", pdf)
        if png_dir:
            d = pathlib.Path(png_dir)
            d.mkdir(parents=True, exist_ok=True)
            p.set_viewport_size({"width": 1485, "height": 1050})
            for i, s in enumerate(svgs):
                p.set_content(f'<html><body style="margin:0">{s.replace("<svg ", "<svg width=1485 height=1050 ", 1)}</body></html>')
                p.screenshot(path=str(d / f"p{i + 1:02d}.png"))
            print(len(svgs), "png ->", d)
        b.close()


def main(argv):
    png = None
    if "--png" in argv:
        i = argv.index("--png")
        png = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    src = pathlib.Path(argv[0])
    svgs = re.findall(r'<svg class="page"[\s\S]*?</svg>', src.read_text())
    print_pages(svgs, argv[1] if len(argv) > 1 else (None if png else src.with_suffix(".pdf")), png)


if __name__ == "__main__":
    main(sys.argv[1:])
