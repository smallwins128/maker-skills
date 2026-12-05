# Reel craft

Learned on a workshop-wall reel, v1 and v2 (2026-10-27). v1 needed 4 preview rounds; most of what's
below would have saved 3 of them.

## Structure that holds attention
- **0–1.5 s, hook:** motion in the very first frame (walls rising out of the floor) and a
  ticking day counter with a progress bar.
- **~4–9 s, hero:** the thing the reel is about, built piece by piece (board slides onto its
  cleat, bins pop row by row on the beat).
- **Whip:** one fast move between the hero and the wide view.
- **Tease:** what's next, as glowing orange outlines.
- **Loop:** the end camera equals the start camera, so the reel loops seamlessly.

## Camera
- **Vertical frame:** 9:16 makes the horizontal FOV narrow (about 29° at a vertical FOV of 50).
  - A 1.8 m board can't fit head-on in a 3.3 m room.
  - Use FOV 62–68 for hero shots, or angle the camera along the wall.
- **Walls:** single-sided planes facing inward. The camera can sit outside the room and the near
  walls vanish.
- **Line of sight:** tall boxes (wardrobes, lofts) still block the view.
  - Check every keyframe's line of sight.
  - Wide shots work from above the open side, at y ≥ 4.5 m.
  - Move between keyframes over furniture, never through it.
- **Easing:**
  - ease-in-out cubic for moves
  - quintic for the one whip
  - ease-out on the hero push-in
  - back-ease (overshoot) for objects dropping in
- **Contrast:** a dark hero object needs a light wall behind it.

## Captions
- **Safe zone:** top third only. Keep out of the bottom ~400 px, which the platform's buttons and
  caption cover.
- **Scrim:** a dark top gradient keeps text legible over bright floors.
- **Type:** one big line (Barlow Condensed ExtraBold, about 168 px) plus one mono sub-line. At
  least 1.8 s on screen; slide up 60 px on the way in.
- **Teaser outlines:** a 1 px line is too faint at 1080 px. Use a fill opacity of 0.3 or more,
  with a slow pulse.

## Rendering
- **Determinism:** no real-time clock in render mode (`?render`). `seek(t)` sets every object, the
  camera and the captions.
- **Frames:** Playwright screenshots each frame as JPEG and pipes it into ffmpeg (`image2pipe`,
  x264, CRF 18, yuv420p, faststart).
- **Sandbox:** jsDelivr is often blocked. Install `three` locally and pass `--three`.

## Look (workshop palette)
- dark background (#101214) and fog
- light oak floor with plank lines
- warm off-white walls; light sage on the hero wall
- warm key light on the hero
- orange accent (#ff7a2f)
- coloured tabs on bins, an emissive monitor screen

## Next ideas
- **Textures:** wood grain, ply edges, pegboard holes, a matte black board.
- **Beats:** time every object to a fixed BPM.
- **Audio:** mux a track with ffmpeg (`-i track.mp3 -shortest`).
