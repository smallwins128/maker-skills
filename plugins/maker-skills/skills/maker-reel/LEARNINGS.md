# maker-reel learnings

Dated lines, newest last. Add one after each run when something surprised you.

- 2026-10-27: see `references/craft.md` (first model reel: 4 preview rounds, most avoidable).
- 2026-11-05: a "sleeve .ps" from a designer was really an Illustrator PDF with the flat print artwork; `pdftoppm -r 300` plus a crop to the visible wrap gives an exact label texture. Check `head -c` of any design file before assuming its format.
- 2026-11-05: physical materials can wash a saturated label to near-white and make condensation read as polka dots. Start with label envMapIntensity ~0.3, hemisphere ~0.45, exposure ~0.95 and droplet opacity ~0.16 at 0.03-0.1 cm; compare label colour with the source art in the first contact sheet.
- 2026-11-05: in 9:16 at FOV 38, a 15 cm can framed from 35 cm fills the frame and collides with top-third captions. Wide shots need ~45-50 cm with the target raised so the can top sits below ~30 % of frame height.
- 2026-11-05: floor reflection without Reflector: render the world with scale.y = -1, clear depth, draw a semi-transparent floor that fades into a CSS backdrop, render the world again. ~2 s/frame on SwiftShader.
- 2026-11-05: browser three.js product shots can read as "too fake" (no refraction, DOF, motion blur, soft light). For product ads use Blender Cycles (`pip install bpy` runs headless). Iterate at 50% resolution (540x960): ~4 min a frame on 4 CPUs.
- 2026-11-05: 250 mL slim can: the shrink sleeve covers the whole body, into the bottom curve and up a short neck; only the rolled rim and lid are metal. The 10 mm strip at the wrap's edge is the glue overlap; crop it.
- 2026-11-05: refractive water meshes touching an opaque surface render as black specks in Cycles. Do condensation as a Voronoi bump on a clear coat, and drips as transparent + glossy (fresnel), no refraction.
- 2026-11-05: Blender light power at product scale: a 0.45 m area key ~5 W, rim strips ~4 W. Set lights `visible_camera = False`; pass absolute paths to `render.filepath`.
- 2026-11-05: frozen-moment blur: key each object at frames 0 and 2 along its velocity, fps 120, shutter ~0.12, render frame 1.
- 2026-12-04: photo-matched teaser (real photo <-> render flicker): see `references/photo-match.md`. No system ffmpeg on a fresh Mac: `imageio-ffmpeg` ships one.
