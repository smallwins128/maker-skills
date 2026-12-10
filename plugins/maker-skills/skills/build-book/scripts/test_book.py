"""Build Book checks: build the starter shelf book, check its pages and text, and print the PDF. Run with MAKER_PY.

    python scripts/test_book.py             # HTML only, no Chromium needed for the text checks
    python scripts/test_book.py --chromium  # also draws the STL pictures and prints the PDF (outside the sandbox on macOS)
"""
import pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
START = HERE.parent / "assets" / "starter"
n = fails = 0


def check(name, ok, why=""):
    global n, fails
    n += 1
    if not ok:
        fails += 1
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"  {why}"))


sys.path.insert(0, str(HERE))
import bookkit as K  # noqa: E402

check("starter spec and STL folder ship", (START / "shelf_book.json").exists() and len(list((START / "shelf_stl").glob("*.stl"))) == 8)
spec, base = K.load(START / "shelf_book.json")
check("spec has pages", len(spec["pages"]) >= 5)
check("A4 landscape", (K.PW, K.PH) == (297, 210))
try:
    K.build({"title": "x", "pages": [{"num": "1", "title": "t", "parts": [{"icon": "nope"}]}], "legend": False, "contents": False}, base)
    check("unknown icon is refused", False, "no error")
except ValueError as e:
    check("unknown icon is refused, names the valid ones", "known:" in str(e) and "screw" in str(e))
try:
    K.build({"title": "x", "pages": [{"kind": "zzz"}], "contents": False}, base)
    check("unknown page kind is refused", False, "no error")
except ValueError as e:
    check("unknown page kind is refused", "unknown page kind" in str(e))
for name, f in K.ICONS.items():
    try:
        f({})
        ok = True
    except Exception as e:  # noqa: BLE001
        ok = False
    check(f"icon {name} draws", ok)

if "--chromium" in sys.argv:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="buildbook."))
    work = tmp / "starter"
    shutil.copytree(START, work)
    r = subprocess.run([sys.executable, str(HERE / "make_book.py"), str(work / "shelf_book.json"), "--pdf", str(work / "shelf.pdf"), "--png", str(work / "shots")],
                       capture_output=True, text=True)
    check("make_book.py builds the shelf book", r.returncode == 0, (r.stderr or r.stdout)[-300:])
    pdf = work / "shelf.pdf"
    check("PDF is written", pdf.exists() and pdf.stat().st_size > 20000)
    check("PDF has one page per book page", pdf.exists() and pdf.read_bytes().count(b"/Type /Page\n") + pdf.read_bytes().count(b"/Type /Page ") + pdf.read_bytes().count(b"/Type/Page/") >= 10)
    shots = sorted((work / "shots").glob("*.png"))
    check("one PNG per page", len(shots) == 10, str(len(shots)))
    html = (work / "shelf_book.html").read_text()
    check("HTML has the book title", "Shelf" in html)
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{n - fails}/{n} passed")
sys.exit(1 if fails else 0)
