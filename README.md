# maker-skills

**Claude Code skills for people who design things and then actually build them.**

Two skills that take a physical project from idea to something you can build and share:
**`cad-inspect`** turns an idea into a to-scale lo-fi sheet, then a 3D inspector with design checks;
**`maker-reel`** turns the same model and your phone photos into short vertical reels.

Made while building a pen plotter, a DIN-rail electronics enclosure, a fume extractor, workshop storage and a
CNC plywood 3D-printer stand.

<table><tr>
<td width="25%"><a href="https://smallwins128.github.io/maker-skills/demo/cedar-inspector.html"><img src="docs/gallery/cedar-inspector.jpg" alt="DIN-rail enclosure inspector"></a><br><sub><b>3D inspector</b> · DIN-rail enclosure, 10 prints</sub></td>
<td width="25%"><a href="https://smallwins128.github.io/maker-skills/demo/etch-frame-lofi.html"><img src="docs/gallery/etch-frame-lofi.jpg" alt="Pen plotter frame lo-fi"></a><br><sub><b>Lo-fi sheet</b> · pen plotter frame</sub></td>
<td width="25%"><a href="https://smallwins128.github.io/maker-skills/demo/fume-inspector.html"><img src="docs/gallery/fume-viewer.jpg" alt="Fume extractor inspector"></a><br><sub><b>3D inspector</b> · fume extractor</sub></td>
<td width="25%"><img src="docs/teaser-flicker.gif" alt="Photo flickering into a recoloured render"><br><sub><b>Reel</b> · photo ↔ render flicker</sub></td>
</tr></table>

Try them live, no install: **https://smallwins128.github.io/maker-skills**

## Gallery: real outputs

Click any image to open the **live page**; inspectors rotate, explode and section in your browser.

### Lo-fi sheets (`cad-inspect`)
<table><tr><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/pillar-door-lofi.html"><img src="docs/gallery/pillar-door-lofi.jpg" alt="Pillar door"></a><br><b>Pillar door</b><br><sub>CNC ply + acrylic, to scale</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/etch-frame-lofi.html"><img src="docs/gallery/etch-frame-lofi.jpg" alt="Pen plotter frame"></a><br><b>Pen plotter frame</b><br><sub>views, end plate, section</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/etch-gantry-lofi.html"><img src="docs/gallery/etch-gantry-lofi.jpg" alt="Plotter gantry plates"></a><br><b>Plotter gantry plates</b><br><sub>traced from the real STL</sub></td></tr><tr><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/fume-lofi.html"><img src="docs/gallery/fume-lofi.jpg" alt="Fume extractor bodies"></a><br><b>Fume extractor bodies</b><br><sub>3 options at true scale</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/fume-grilles.html"><img src="docs/gallery/fume-grilles.jpg" alt="Grille options"></a><br><b>Grille options</b><br><sub>5 printable patterns, open area</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/harbor-car-rack-lofi.html"><img src="docs/gallery/harbor-car-rack-lofi.jpg" alt="Car rack"></a><br><b>Car rack</b><br><sub>printed brackets on SKÅDIS</sub></td></tr></table>

### 3D inspectors (`cad-inspect`)
<table><tr><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/pillar-inspector.html"><img src="docs/gallery/pillar-inspector.jpg" alt="3D printer stand"></a><br><b>3D printer stand</b><br><sub>15 CNC panels, doors, checks</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/cedar-inspector.html"><img src="docs/gallery/cedar-inspector.jpg" alt="DIN-rail enclosure"></a><br><b>DIN-rail enclosure</b><br><sub>10 PLA prints, 21/21 checks</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/fume-inspector.html"><img src="docs/gallery/fume-viewer.jpg" alt="Fume extractor"></a><br><b>Fume extractor</b><br><sub>PETG body, filters, grilles</sub></td></tr><tr><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/beacon-plans.html"><img src="docs/gallery/beacon-plans.jpg" alt="Light batten arms"></a><br><b>Light batten arms</b><br><sub>3 options, tab lengths</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/etch-din-grip.html"><img src="docs/gallery/etch-din-grip-lofi.jpg" alt="DIN grip test coupon"></a><br><b>DIN grip test coupon</b><br><sub>slides on a real rail</sub></td><td width="33%"><a href="https://smallwins128.github.io/maker-skills/demo/shelf-inspector.html"><img src="docs/gallery/shelf-starter.jpg" alt="Starter wall shelf"></a><br><b>Starter wall shelf</b><br><sub>what a new user gets first</sub></td></tr></table>

Source for the pen plotter, enclosure, fume extractor and workshop pieces (build123d models, generators):
[smallwins128/pen-plotter/hardware](https://github.com/smallwins128/pen-plotter/tree/main/hardware).

## The skills

### `cad-inspect`: sketch it, then inspect it
- **Lo-fi drafting sheet:** to-scale side/front/top views, details and dims, generated from one block of
  constants, ending with "Need your call" questions. Iterate 10 times in an afternoon.
- **Dimensions you confirm:** every number our guess is drawn amber with a "?" in each view. Tick the true ones,
  type the real value where it's wrong, press "Copy for Claude" and paste: those become fixed constraints.
- **Tolerances, not just nominals:** material thickness spread (plywood labelled 12 is often 11.2-12.6), process
  tolerances and fits for FDM, CNC router, laser and hand tools, and worst-case fit checks for every slot, lid and joint.
- **3D CAD inspector:** a single HTML page (three.js) with an explode slider, section cut, part groups,
  weights and pass/fail design checks (overlaps, bed/sheet fit, clearances). Share one link.
- Then print-ready STLs or CNC DXFs, only after you say go.

### `maker-reel`: build-in-public reels from your model
- **Model reels:** deterministic three.js scenes rendered frame by frame to 1080×1920 MP4.
- **Photo flicker:** solves your phone camera from a few landmarks, renders the model from that exact
  angle, inpaints the real object out, and jump-cuts between them. Perfect looping GIF.
- **Assembly, CNC trace, colour roulette** shots, plus a product-ad template (real label art on a can).
- Craft notes on hooks, vertical framing, caption safe zones and loops.

<p>
  <img src="docs/teaser-assembly.gif" width="190" alt="Plywood parts assembling into place over a photo">
  <img src="docs/cnc-toolpaths.gif" width="190" alt="Glowing CNC toolpaths traced onto a plywood sheet">
  <img src="docs/teaser-flicker.gif" width="190" alt="Real photo flickering into a navy and white render">
  <img src="docs/colour-roulette.gif" width="190" alt="Colour roulette cycling through colourways">
</p>

*Example: a reel for the plywood printer stand: parts assembling into the real photo, the real cut file traced onto
the CNC, photo ↔ render flicker, and a colour roulette.*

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
  cad-inspect/   SKILL.md · LEARNINGS.md · scripts/ (setup.sh, shot.py) · assets/ (starter shelf, dims.py + tolerances.json, lo-fi CSS, inspector template + packer, examples)
  maker-reel/    SKILL.md · LEARNINGS.md · references/ · scripts/ (setup.sh, render_reel.py, photo_match/, assembly/) · templates/
```

MIT licensed. Made by a PM who can't stop building things. Issues and your own LEARNINGS lines are welcome.
