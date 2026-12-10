#!/usr/bin/env bash
# One-time setup for Build Book. Safe to re-run. Reuses the maker-skills venv ($MAKER_VENV, default ~/.maker-skills/venv).
set -uo pipefail
HOME_DIR="${MAKER_HOME:-$HOME/.maker-skills}"; VENV="${MAKER_VENV:-$HOME_DIR/venv}"
export PIP_CACHE_DIR="$HOME_DIR/cache/pip" PLAYWRIGHT_BROWSERS_PATH=0
command -v python3 >/dev/null || { echo "Python 3 isn't installed. Get it from python.org (on a Mac: xcode-select --install), then run this again."; exit 1; }
mkdir -p "$HOME_DIR"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV" || { echo "Couldn't make the Python folder at $VENV."; exit 1; }
P="$VENV/bin/python"
if "$P" -m pip --version >/dev/null 2>&1; then PIPI=("$P" -m pip install -q --disable-pip-version-check)
elif [ -x "$HOME_DIR/boot/bin/uv" ]; then PIPI=(env UV_CACHE_DIR="$HOME_DIR/cache/uv" "$HOME_DIR/boot/bin/uv" pip install -q --python "$P")
else "$P" -m ensurepip -q >/dev/null 2>&1; PIPI=("$P" -m pip install -q); fi
echo "· Installing Playwright and its Chromium (a few hundred MB, one time)..."
"${PIPI[@]}" playwright || { echo "Couldn't install Playwright. Check the internet connection and run this again."; exit 1; }
"$P" -m playwright install chromium >/dev/null 2>&1 || { echo "Couldn't download Chromium. On a Mac, run this outside Claude Code's sandbox."; exit 1; }
echo "Build Book is ready."
echo "MAKER_PY=$P"
