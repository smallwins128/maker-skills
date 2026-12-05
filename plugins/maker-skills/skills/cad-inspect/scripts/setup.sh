#!/usr/bin/env bash
# One-time setup for the maker-skills (cad-inspect, maker-reel). Safe to re-run.
#   bash setup.sh            -> CAD (build123d) + lo-fi + inspector + screenshots
#   bash setup.sh --reel     -> also the photo-match / reel packages
# Installs into one venv, $MAKER_VENV (default ~/.maker-skills/venv), and prints MAKER_PY=<python to use>.
# Needs only some python3 (any version) and internet. If there's no Python 3.10+, it fetches one with uv (from PyPI).
set -euo pipefail
HOME_DIR="${MAKER_HOME:-$HOME/.maker-skills}"; VENV="${MAKER_VENV:-$HOME_DIR/venv}"
# keep caches, the uv Python and Chromium inside $HOME_DIR / the venv (also works inside Claude Code's sandbox)
export UV_CACHE_DIR="$HOME_DIR/cache/uv" UV_PYTHON_INSTALL_DIR="$HOME_DIR/python" PIP_CACHE_DIR="$HOME_DIR/cache/pip" PLAYWRIGHT_BROWSERS_PATH=0
mkdir -p "$HOME_DIR"
command -v python3 >/dev/null || { echo "No python3 found. Install Python from python.org (or: xcode-select --install on macOS), then re-run."; exit 1; }
if [ ! -x "$VENV/bin/python" ]; then
  # bootstrap uv into a tiny venv with whatever python3 exists, then let uv provide Python 3.12
  [ -x "$HOME_DIR/boot/bin/uv" ] || { python3 -m venv "$HOME_DIR/boot" && "$HOME_DIR/boot/bin/python" -m pip install -q uv; }
  "$HOME_DIR/boot/bin/uv" venv -q --python 3.12 "$VENV"
fi
UV="$HOME_DIR/boot/bin/uv"; P="$VENV/bin/python"
[ -x "$UV" ] || { python3 -m venv "$HOME_DIR/boot" && "$HOME_DIR/boot/bin/python" -m pip install -q uv; }
"$UV" pip install -q --python "$P" build123d trimesh shapely numpy playwright
[ "${1:-}" = "--reel" ] && "$UV" pip install -q --python "$P" opencv-python-headless pillow imageio-ffmpeg ezdxf
"$P" -m playwright install chromium >/dev/null
"$P" -c "import build123d, trimesh, shapely, playwright; print('ok: python', __import__('sys').version.split()[0])"
echo "MAKER_PY=$P"
