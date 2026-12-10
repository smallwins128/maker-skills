# cad-inspect learnings

Dated lines, newest last. Add one after each run when something surprised you.

- 2026-10-30: headless Chromium in a locked-down network can't reach cdnjs; route three.js to a local
  `npm pack three@0.128.0` copy with Playwright (route `**/three.min.js` to it in `scripts/shot.py`).
- 2026-11-03: build123d `Plane(x_dir, z_dir)` sets y_dir = z × x. Check it before trusting a profile: a (z, y)
  outline extruded on `Plane(x_dir=(0,0,1), z_dir=(1,0,0))` comes out upside down (use x_dir=(0,0,-1) and negate z).
  The overlap check missed it because the flipped part sat below the bench, so also check each part's bounding box.
- 2026-11-03: publish the inspector from a copy without doctype/html/head/body tags; the claude.ai Artifact tool wraps it.
- 2026-11-03: people iterate fast in lo-fi (10 versions in a day). Patch the generator, don't rewrite it, and keep each
  round's reply to what changed plus the open questions.
- 2026-11-03: when the user calls something over-engineered, take it out completely; don't half-keep it.
- 2026-11-09: `extrude(face, t)` follows the face's normal, so a hole ring traced the other way round extrudes to -Z,
  the cut misses and the solid shifts. Pass `dir=(0, 0, 1)` to every extrude of a traced outline and its holes, then
  check one bounding box.
- 2026-11-09: for a model over ±327 mm (a 1000 mm frame), set "q": 25 in summary.json or the packer refuses it.
- 2026-11-09: default to one flat plate per joint rather than wrap-round brackets; say what it costs in a number.
- 2026-11-19: if the sheet can't be previewed (sandboxed session, no local server), validate the SVG with
  xml.dom.minidom, keep every viewBox generous, and say it wasn't visually checked. Clipped arcs and labels are the
  usual misses.
- 2026-12-04: CNC plywood joints at slot = t + 0.5 (12.5 for "12 mm" MR ply) were far too tight: every tab needed a
  mallet and a second person, and the piece can't come apart again. Default slot = t + 1.0 unless the real sheet is
  measured, cut a test coupon first, offer a light wedge instead of a press fit, and plan finishing for an assembled
  piece (or paint before assembly).
- 2026-12-10: feedback from a maker: the useful thing is a quick way to tell the model which dimensions are true.
  Show unconfirmed dims in every view, let the user tick them on the page and paste one line back; treat confirmed
  ones as constraints. Add material and process tolerances and a worst-case fit check rather than nominal-only.
