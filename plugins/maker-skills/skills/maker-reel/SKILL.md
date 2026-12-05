---
name: maker-reel
description: Make a short vertical reel (Instagram/Shorts, 1080x1920) from a build - a 3D model coming together, a real photo flickering into a recoloured render from the exact same camera, parts assembling in place, a CNC toolpath trace, a colour roulette - or a product launch ad from real label art. Shot plan, camera path, captions, frame-by-frame render to MP4/GIF. Use when the user wants a reel, a build-in-public clip, a teaser loop, a before/after, a launch video or a product ad.
---

# maker-reel

Build-in-public content from models you already have. Every shot is deterministic (three.js or
Blender, rendered frame by frame), so every run is reproducible and cheap to re-cut.

> Read `LEARNINGS.md` in this folder before starting; it overrides the steps below.

## First run: set up once
Check for `~/.maker-skills/venv/bin/python`. If it's missing, run `bash scripts/setup.sh --reel` from this skill's folder. It needs only some `python3` and internet: it fetches Python 3.12 with uv if the
system one is older, installs build123d, trimesh, shapely, numpy and Playwright with Chromium into that venv, and
prints `MAKER_PY=...`. Use that python for every script below. On macOS, run setup and anything that opens Chromium
outside Claude Code's sandbox (the Chromium download and launch both fail inside it); ask the user to approve that.
If setup fails, show the user the last lines of output and the fix it suggests; don't hand-install pieces.

## Shot types (mix them)
| Shot | What it is | Files |
|---|---|---|
| **Model reel** | Camera moves through a three.js scene, objects drop in on the beat, captions | `scripts/render_reel.py`, `templates/hello_reel.html`, `references/craft.md` |
| **Photo flicker** | Real photo jump-cuts with a recoloured render from the same camera (great looping GIF) | `scripts/photo_match/`, `references/photo-match.md` |
| **Assembly** | Plain parts fly in one by one and land exactly where they sit in the photo | `scripts/assembly/` |
| **CNC trace** | The real cut file's toolpaths glow onto the sheet in a machine shot | `references/photo-match.md` (CNC section) |
| **Colour roulette** | Fast-then-slowing swaps through colourways, landing on the pick; top third left for a question | `references/photo-match.md` |
| **Product ad** | A can or bottle wrapped in its real flat label art | `templates/product_reel.html`, `templates/reel.example.json`, `templates/blender_can_burst.py` |

## Steps
1. **Keep it true.** Only show what exists or what the user has confirmed; plans appear as glowing
   "next" outlines. For a product ad, every on-screen claim must be printed on the approved label;
   quote it, don't paraphrase into a new claim. Ask about anything unconfirmed before rendering.
2. **Write the shot plan first:** a table of time, camera, what moves and caption. Use hook, hero,
   whip, tease, loop (`references/craft.md`). Pick the music (BPM) first and land objects on beats.
   Leave a few frames of handle at each end of a clip that will be stitched to the user's own footage.
3. **Build the scene.** Start from `templates/hello_reel.html` (the smallest valid page). A page for `render_reel.py` must expose `window.seek(t)` (everything is a
   function of t), `window.REEL = {DUR, FPS}` and `window.READY` once fonts are loaded.
   Product mode: copy `templates/product_reel.html` next to a `reel.json`, the label image and `fonts/`;
   extract the label from the print PDF with `pdftoppm -r 300` and crop the visible wrap; edit only `reel.json`.
4. **Preview stills** (`--preview t1,…`), tile them with ffmpeg `hstack`, read the contact sheet, fix,
   repeat. Check camera clipping, framing in the vertical frame, and caption contrast.
5. **Render** the full MP4, then tile one frame per second (`fps=1,tile=8x2`) as the last check.
   Name it `YYYY-MM-DD Name vN.mp4`. Commit the page source and scripts, not the MP4 or the photos.
6. **Record what you learned** as a dated line in `LEARNINGS.md`.

## Commands
```
$MAKER_PY scripts/render_reel.py --root templates --page hello_reel.html out --preview 0.3,1.5   # stills
$MAKER_PY scripts/render_reel.py --root templates --page hello_reel.html "2026-12-05 Hello v1.mp4"
```
`--three node_modules/three` serves a local three.js if the CDN is blocked. ffmpeg comes from imageio-ffmpeg.
A 15 s reel is 450 frames, about 3 minutes on SwiftShader. On macOS, run renders outside Claude Code's sandbox.

## Brand files
Client label art, logos and personal photos stay out of git. Commit only templates and scripts.

## Done when
The MP4 plays cleanly start to end, every object is true, and the source is committed.
