#!/usr/bin/env bash
# Package the free Build Book as dist/build-book.zip (one top-level folder: build-book/). Run from anywhere.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="$HERE/dist"; cd "$HERE/.."
rm -rf "$OUT"; mkdir -p "$OUT"
find build-book -name __pycache__ -prune -exec rm -rf {} +
zip -qr -X "$OUT/build-book.zip" build-book -x '*.DS_Store' '*/.claude/*' '*/__pycache__/*' '*.pyc' '*/.env' 'build-book/dist/*' 'build-book/build.sh' '*/out/*' '*.html'
LIST="$(unzip -l "$OUT/build-book.zip")"
if grep -qE '/\.claude/|__pycache__|DS_Store|\.env|/out/' <<<"$LIST"; then echo 'junk in zip'; exit 1; fi
for f in SKILL.md LEARNINGS.md scripts/bookkit.py scripts/make_book.py scripts/render3d.py scripts/print_pdf.py scripts/setup.sh scripts/test_book.py assets/starter/shelf_book.json assets/starter/shelf_stl/back.stl; do
  grep -q "build-book/$f" <<<"$LIST" || { echo "missing $f"; exit 1; }
done
T="$(mktemp -d "${TMPDIR:-/tmp}/buildbook.XXXXXX")"; unzip -q "$OUT/build-book.zip" -d "$T"
if grep -rniE '\ballwin|aneesha|pienza|quillbot|/Users/|@gmail|sk-ant|docs\.google' "$T"; then echo 'privacy grep hit'; rm -rf "$T"; exit 1; fi
rm -rf "$T"
tail -1 <<<"$LIST"
