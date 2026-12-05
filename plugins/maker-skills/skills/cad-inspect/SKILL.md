---
name: cad-inspect
description: Show a physical design before it is printed, cut or built - a to-scale lo-fi drafting sheet (side, front, top views, details, notes) and then a 3D CAD inspector (explode, section, part groups, design checks) as a single shareable HTML page. Use when a hardware or furniture idea goes from sketch to CAD, or the user says "lofi", "sketch it", "inspector", "show me the CAD", "CAD run", or sends feedback on either.
---

# cad-inspect

Physical projects iterate the same way: lo-fi sheets until the shape is agreed, then CAD runs checked in an
inspector, then STLs or cut files. This skill is the standard for both pages and the reusable files behind them.

> Read `LEARNINGS.md` in this folder before starting; it overrides the steps below.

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
- **Keep the fastener list short:** reuse the sizes already in the design before adding a new one.

## Steps: lo-fi sheet
1. Copy `assets/examples/cedar_lofi_v10.py` as the starting generator. Keep its helpers (`e()`, `rect`, `place`,
   hex fill, outline with fillets) and replace the geometry block. Page CSS is `assets/lofi_sheet.css`
   (a drafting sheet, light and dark).
2. Views: the profile that matters most (to scale, with dims and labels), then details (sections pulled apart),
   then plans. Notes: what changed, how it holds together, need your call, placeholders.
3. Render once with `assets/shot_lofi.js` (one screenshot per `.view`), fix clipping or overlaps, then share.

## Steps: CAD run + inspector
1. Model in build123d (or any CAD that exports STL): constants on top, one function per part, `assembly()`
   returning made and bought stand-ins, and `checks()` that at least does pairwise overlap (bounding-box
   prefilter, then volume), bed or sheet fit, and the design's own clearances. Print PASS/FAIL.
2. `--stl` writes one STL per part plus `summary.json` in the shape `assets/pack_inspector.py` documents
   (groups with colours, parts with explode vectors, checks, cards). `assets/examples/cedar_web.py` is a small example.
3. `python3 assets/pack_inspector.py summary.json <stl dir> page.html`, screenshot once with
   `assets/shot_inspector.js`, then share `page.html` (on claude.ai, publish it as an Artifact; it has no doctype
   on purpose, keep it that way).
4. Commit the model and generator.

## Done when
The user has the current lo-fi or inspector link, every check passes (or the failures are named), and the open
questions are listed.
