"""Build a book from its JSON spec: HTML always, PDF and page PNGs on request.

    python make_book.py book.json                      # -> book.html next to the spec
    python make_book.py book.json --pdf book.pdf       # + PDF (A4 landscape, one page per step)
    python make_book.py book.json --png shots/         # + one PNG per page, to check by eye
    python make_book.py book.json --plugin path/to/ext.py   # load an extension (more icons, pictures, pages)

Render pictures and the PDF need Chromium: on macOS run this outside Claude Code's sandbox.
"""
import argparse, importlib.util, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bookkit as K  # noqa: E402


def load_plugin(path):
    spec = importlib.util.spec_from_file_location(pathlib.Path(path).stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out", help="HTML path (default: the spec's name with .html)")
    ap.add_argument("--pdf")
    ap.add_argument("--png")
    ap.add_argument("--plugin", action="append", default=[])
    a, rest = ap.parse_known_args(argv)
    mods = [load_plugin(p) for p in a.plugin]
    for m in mods:
        if hasattr(m, "configure"):
            m.configure(rest)
    spec, base = K.load(a.spec)
    book, pages = K.build(spec, base)
    out = pathlib.Path(a.out) if a.out else pathlib.Path(a.spec).with_suffix(".html")
    out.write_text(K.html(spec, pages))
    print(f"{len(pages)} pages -> {out}")
    if a.pdf or a.png:
        from print_pdf import print_pages
        print_pages(pages, a.pdf, a.png)
    return out


if __name__ == "__main__":
    main()
