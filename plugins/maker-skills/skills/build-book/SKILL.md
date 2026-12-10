---
name: build-book
description: Turn a finished design (STL files, or photos of each build step) into a flat-pack style assembly manual - one step per A4 landscape page with a parts box, a clean line drawing, a few numbered lines and a check box, plus a cover, a how-to-read page and a contents page. Output is HTML and a PDF. Use when someone says "make assembly instructions", "build book", "manual for my kit", "IKEA-style instructions", "step by step build guide", or has STL parts or build photos and wants a manual people can follow.
---

# Build Book

Flat-pack style build books from a JSON spec. Every drawing is a line drawing of your own STL, or your own photo.
It never generates images.

> Read `LEARNINGS.md` in this folder before starting; it overrides the steps below.

## What you need
- **Your parts as STL files**, one file per part. Text to CAD (the `cad-inspect` skill) writes these when it models
  a part; any CAD program that exports STL works too. Or **photos of each step** instead.
- **Python 3 and Chromium.** Run `bash scripts/setup.sh` once. If Text to CAD or Build to Reel is already set up,
  it reuses their folder `~/.maker-skills/venv`.
- On macOS, anything that opens Chromium (drawing STLs, printing the PDF) has to run outside Claude Code's
  sandbox. Ask the user to approve that.

## Steps
1. **Ask what they have.** STL files (where?), step photos, or both. Ask the part sizes and screw sizes you can't read
   off the files. Never guess a screw size.
2. **Copy `assets/starter/shelf_book.json`** and the `shelf_stl/` folder beside it as a working example. Change
   `stl_dir`, `names` and the pages. Keep one action per line and a check at the foot of every page.
3. **Build:** `python scripts/make_book.py book.json --pdf book.pdf --png shots/`
   Use the python that `setup.sh` prints (`MAKER_PY`). `--png` writes one picture per page: look at every one.
4. **Check by eye** that no text is clipped, each drawing shows the part named on its page, and the steps are in
   the order you would build.
5. **Tell the builder to build the item from the book once** before they trust it.

## The spec (see `assets/starter/shelf_book.json`)
- Book: `title`, `subtitle`, `tagline`, `meta`, `stl_dir`, `up` (`y` or `z`), `names` (part and hardware ids to
  words), `cover_picture`, `legend`.
- Each page (`pages`): `num`, `stage`, `title`, `parts` (icon, `qty`, `id`, `spec`), `picture`, `steps`,
  `notes` (start with ⚠ for unverified, 🚫 for a gate), `check`.
- Picture kinds: `parts` (a line drawing of named STLs, with `style`, `az`, `el`, `labels`, `arrows`) or `image`
  (your photo or SVG, with numbered `callouts`).
- Icons: screw, nut, washer, insert, dowel, board, print, label, round, glue, screwdriver, hexkey, drill, tape,
  square, clamp, people, or `{"file": "your.svg"}`.

## Rules
- **Real only.** Drawings come from the user's STL, pictures from the user's photos.
- **The model wins.** If a page and the CAD disagree, rebuild the page.
- **No claims we can't back.** No load ratings, no build times the user has not timed. Mark anything unverified
  with ⚠.
- **Metadata.** Photos can carry GPS and camera data. Re-save them without it before putting them in a book that
  will be shared.

## If it does not run
- *"No Chromium could start"*: run `bash scripts/setup.sh` outside the sandbox.
- *"unknown icon" / "unknown page kind"*: the error lists the valid names.
- *A part is missing from a drawing*: the name in `picture.parts` must match the STL's file name, without `.stl`.

Selling what you build? The paid add-on **Maker Listing Kit: Manual, Photos & Reel** adds the full A4 and US Letter
manual workflow, listing photos for each shop, a reel and a commercial-use licence on top of this skill.
