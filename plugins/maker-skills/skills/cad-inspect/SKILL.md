---
name: cad-inspect
description: Show a physical design before it is printed, cut or built - a to-scale lo-fi drafting sheet (side, front, top views, details, notes) and then a 3D CAD inspector (explode, section, part groups, design checks) as a single shareable HTML page. Every dimension shows whether it is confirmed, with material and manufacturing tolerances and worst-case fit checks, and the user ticks the true ones and copies them back. Use when a hardware or furniture idea goes from sketch to CAD, or the user says "lofi", "sketch it", "inspector", "show me the CAD", "CAD run", or sends feedback on either.
---

# cad-inspect

Physical projects iterate the same way: lo-fi sheets until the shape is agreed, then CAD runs checked in an
inspector, then STLs or cut files. This skill is the standard for both pages and the reusable files behind them.

> Read `LEARNINGS.md` in this folder before starting; it overrides the steps below.

## First run: set up once
Check for `~/.maker-skills/venv/bin/python`. If it's missing, run `bash scripts/setup.sh` from this skill's folder
(`--reel` adds the reel packages). It needs only some `python3` and internet: it fetches Python 3.12 with uv if the
system one is older, installs build123d, trimesh, shapely, numpy and Playwright with Chromium into that venv, and
prints `MAKER_PY=...`. Use that python for every script below. On macOS, run setup and anything that opens Chromium
outside Claude Code's sandbox (the Chromium download and launch both fail inside it); ask the user to approve that.
If setup fails, show the user the last lines of output and the fix it suggests; don't hand-install pieces.

## Rules
- **Lo-fi first, CAD only on the user's "go".** Big changes go back to lo-fi; small ones go straight to the next CAD run.
- **One page per stage, one link:** republish the same lo-fi file and the same inspector file every round
  (same URL, new version, a short label like "Lo-fi v4" or "CAD run 3").
- **To scale, in mm, from one geometry block.** Every number on the sheet comes from constants at the top of the
  generator, so a change moves every view at once. Mark placeholders as placeholders.
- **Ask with the drawing:** end each sheet with "Need your call" (2-5 numbered questions) and say "Say go".
- **Save material by default:** trim plate area that carries nothing, prefer fewer, larger cut-outs.
- **No STL or cut-file downloads until sign-off.** Then send print-oriented STLs (laid flat, checked watertight)
  or DXFs.
- **Every number is a registered dimension** (`assets/dims.py`): `given` (the user said or measured it), `open` (our
  guess), `derived`, or `fit` (an allowance). Unconfirmed dims are drawn amber with a "?" in every view and listed in
  the sheet's and inspector's Dimensions panel; the user ticks what's true, types what's wrong and pastes the
  "Copy for Claude" text back. Then `d.confirm(...)` / `d.given(...)` those and never change them without asking.
- **Tolerances are part of the design.** Give each given dim its material tolerance and each made part its process
  tolerance from `assets/tolerances.json` (rules of thumb: say so), take clearances with `d.fit(...)`, and add a
  worst-case `d.stack(...)` check for every joint, slot, lid or part that must fit something. A measured value beats
  the table; ask for one (and a test coupon) before cutting a full sheet.
- **Keep the fastener list short:** reuse the sizes already in the design before adding a new one.

## Steps: lo-fi sheet
1. Copy `assets/starter/shelf_lofi.py` as the starting generator (self-contained: constants, `rect`, `hdim`,
   `vdim`, one combined SVG, notes). Page CSS is `assets/lofi_sheet.css` (a drafting sheet, light and dark).
   `assets/examples/cedar_lofi_v10.py` is a richer real example (hex fill, filleted outlines, callouts) to borrow from.
2. Views: the profile that matters most (to scale, with dims and labels), then details (sections pulled apart),
   then plans. Notes: what changed, how it holds together, need your call, placeholders. Draw dims with
   `d.hdim` / `d.vdim` and put `d.panel_html()` after the notes (`starter/shelf_lofi.py` shows all of it).
3. Check it with `$MAKER_PY scripts/shot.py lofi page.html shots/` (one PNG per `.view`), read the PNGs, fix
   clipping or overlaps, then share.

## Steps: CAD run + inspector
1. Copy `assets/starter/shelf_cad.py` (build123d, a working example of everything below). Model with
   constants on top, one function per part, `assembly()`
   returning made and bought stand-ins, and `checks()` that at least does pairwise overlap (bounding-box
   prefilter, then volume), bed or sheet fit, and the design's own clearances. Print PASS/FAIL.
2. `--stl` writes one STL per part plus `summary.json` in the shape `assets/pack_inspector.py` documents
   (groups with colours, parts with explode vectors, checks, cards, and `"dims": d.to_json()`; `d.place(key, a, b)`
   draws a dim in 3D). Models over ±327 mm need `"q": 25`.
3. `$MAKER_PY assets/pack_inspector.py summary.json <stl dir> page.html`, check it with
   `$MAKER_PY scripts/shot.py inspector page.html shots/`, then share `page.html` (on claude.ai, publish it as an Artifact; it has no doctype
   on purpose, keep it that way).
4. Commit the model and generator.

## Try it
`$MAKER_PY assets/starter/shelf_cad.py --stl out/shelf`, then pack and shoot it as above: a 600 x 900 wall
shelf with four passing checks and its dimensions to confirm. A good first message to a new user is that demo plus "what do you want to build?"

## Done when
The user has the current lo-fi or inspector link, every check passes (or the failures are named), and the open
questions are listed.
