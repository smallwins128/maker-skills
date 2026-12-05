# maker-skills

**Claude Code skills for people who design things and then actually build them.**

I'm building furniture with a CNC router, 3D-printing parts, and filming it as I go. These are the two
skills I use with Claude every time: one to **design** (sketch → 3D model you can poke at), one to
**show** it (reels from the same model and my phone photos).

<p>
  <img src="docs/teaser-assembly.gif" width="200" alt="Plywood parts assembling into place over a photo">
  <img src="docs/cnc-toolpaths.gif" width="200" alt="Glowing CNC toolpaths traced onto a plywood sheet">
  <img src="docs/teaser-flicker.gif" width="200" alt="Real photo flickering into a navy and white render">
  <img src="docs/colour-roulette.gif" width="200" alt="Colour roulette cycling through colourways">
</p>

*Day 2 of a cat-proof plywood stand for a 3D printer: parts assembling into the real photo, the real cut file traced
onto the CNC, photo ↔ render flicker, and a colour roulette. All made with `maker-reel`.*

## The skills

### `cad-inspect`: sketch it, then inspect it
- **Lo-fi drafting sheet:** to-scale side/front/top views, details and dims, generated from one block of
  constants, ending with "Need your call" questions. Iterate 10 times in an afternoon.
- **3D CAD inspector:** a single HTML page (three.js) with an explode slider, section cut, part groups,
  weights and pass/fail design checks (overlaps, bed/sheet fit, clearances). Share one link.
- Then print-ready STLs or CNC DXFs, only after you say go.

### `maker-reel`: build-in-public reels from your model
- **Model reels:** deterministic three.js scenes rendered frame by frame to 1080×1920 MP4.
- **Photo flicker:** solves your phone camera from a few landmarks, renders the model from that exact
  angle, inpaints the real object out, and jump-cuts between them. Perfect looping GIF.
- **Assembly, CNC trace, colour roulette** shots, plus a product-ad template (real label art on a can).
- Craft notes on hooks, vertical framing, caption safe zones and loops.

Each skill carries a `LEARNINGS.md`: dated lessons from real builds (e.g. *CNC ply slots at t+0.5 needed a mallet;
default to t+1.0 and cut a test coupon*). Claude reads them first, and you add to them.

## Install

In Claude Code:
```
/plugin marketplace add smallwins128/maker-skills
/plugin install maker-skills@maker-skills
```
Or copy `plugins/maker-skills/skills/*` into `~/.claude/skills/`.

Then just talk: *"lofi a wall shelf for 3 plants, 900 wide"*, *"inspector for this build123d model"*,
*"make a 5 s teaser flicking between this photo and the navy render"*.

**Setup is automatic.** On first use Claude runs the skill's `scripts/setup.sh`: one venv in `~/.maker-skills/`
with build123d, trimesh, Playwright + Chromium (and OpenCV/ffmpeg for reels). All it needs is any `python3` and
internet; if your Python is older than 3.10 it fetches 3.12 for you. No Node, no Homebrew. On macOS, approve the
setup and render commands to run outside Claude Code's sandbox (headless Chromium can't start inside it).

**First thing to try:** *"show me the cad-inspect demo"*. You get a to-scale lo-fi sheet and a 3D inspector of a
600 × 900 plywood wall shelf with passing design checks, then Claude asks what you want to build.

## Layout
```
plugins/maker-skills/skills/
  cad-inspect/   SKILL.md · LEARNINGS.md · scripts/ (setup.sh, shot.py) · assets/ (starter shelf, lo-fi CSS, inspector template + packer, examples)
  maker-reel/    SKILL.md · LEARNINGS.md · references/ · scripts/ (setup.sh, render_reel.py, photo_match/, assembly/) · templates/
```

MIT licensed. Made by a PM who can't stop building things. Issues and your own LEARNINGS lines are welcome.
