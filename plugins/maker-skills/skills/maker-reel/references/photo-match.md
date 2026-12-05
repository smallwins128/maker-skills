# Photo-matched shots

Learned on a CNC plywood 3D-printer stand (2026-12-04): two 5 s teaser loops, an assembly opener,
a CNC trace and a colour roulette, all from two iPhone photos and the CAD model.

## 1. Solve the camera (`scripts/photo_match/solve_camera.py`)
- `ImageOps.exif_transpose` first: iPhone JPGs come in sideways.
- Draw a 50 px grid over the upright photo and read 8-12 landmark pixels off it: box corners,
  shelf edges, castor centres. Spread them across the whole object and in depth.
- Pair each with its model point in mm (y up). The script sweeps the focal length and keeps the
  lowest reprojection error. 5-10 px is good; iPhone main camera came out at vfov 68-79°.
- If the error is over ~20 px, one landmark is wrong. Drop points one at a time.

## 2. Render from that camera
- Same three.js scene as the model, `PerspectiveCamera(vfov, w/h)`, position/up/lookAt from `cams.json`.
- Transparent background (`alpha: true, setClearColor(0, 0)`), and a `ShadowMaterial` floor so the
  object casts a soft shadow onto the photo. Render at 2x and downsample.
- Match the light roughly: a warm key from the photo's window side, a cool fill.

## 3. Composite + flicker (`scripts/photo_match/flicker.py`)
- **Inpaint the real object first.** Project the real object's bounding box through the camera,
  dilate, `cv2.inpaint` it out of the photo, then lay the render on top. Without this the old
  object's edges peek out around the render.
- Warm the render slightly (x1.03, 1.0, 0.95) and add grain (sigma ~0.018) so it sits in the photo.
- 150 frames at 30 fps: start and end on the photo so the GIF loops seamlessly; short R/P stutters,
  two long render holds with a slow creep zoom, a few RGB-split glitch frames.

## 4. Assembly opener (`scripts/assembly/`)
- One STL per part, ordered the way it's really built (castors, deck, sides, back, lid...).
- Each part flies in from an offset with an ease-out-back snap (0.45 s each, staggered ~0.1 s),
  rendered transparent through the solved camera, then composited over a blurred, dimmed copy of
  the photo that focus-pulls into the sharp photo as the last part lands. An empty-room inpaint
  looked smeary; the blur reads better.

## 5. CNC toolpath trace
- Flatten the real sheet DXF (`ezdxf` path flattening) into polylines, in cutting order (inside
  cuts first, outlines last).
- Map the 2440 x 1220 sheet onto the board in a machine photo with a homography (4 hand-picked
  board corners; extrapolate corners that are off frame).
- Clip mask = the board quad minus a polygon around the gantry and spindle, so lines pass behind the machine.
- Draw progressively with additive glow (inside cuts cyan, outlines orange), a bright head at the
  bit, sawdust particles, a slow push-in and a buzz. True scale is honest but big parts run off
  frame; the small cut-outs near the bit read best.

## 6. Colour roulette
- Render every colourway from one solved camera once, then cut between them with frame holds
  that grow like a wheel slowing: `[2]*10 + [3]*5 + [4]*3 + [5, 6, 8, 10, 13]`, then a ~1.2 s hold
  on the pick with a tick sound per change.
- Put the colourway name in a pill near the bottom (above the platform's caption area) and keep the
  top third clear for the question overlay.

## Stitching with the user's own footage
Deliver separate clips with ~0.3-0.5 s of handle at the joins (keep cutting / hold the frame), so
they can drop their own shot in between and trim to the beat.
