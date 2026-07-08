# Wednesday Cube ✻

An interactive 3D replica and **animated layer-by-layer solve walkthrough** for the retail
greyscale **Rubik's Wednesday Cube** (Spin Master 6070863), taught the way you'd actually
start it: from the white side you can already unify.

The walkthrough replays **precomputed, validated** solves — there's no solver running in the
browser. The cube engine and beginner Layer-By-Layer solver were built and proven in Python
first (3,500 / 3,500 random scrambles solved, 100% rate) before any of it touched the page.

## Open it

Open [`wednesday-cube-walkthrough.html`](wednesday-cube-walkthrough.html) in any modern
browser. It's a single self-contained file — the nine example solves are embedded inline, so
the only thing it fetches is Three.js r128 (from cdnjs) and its fonts on first load.

### What you get

- A greyscale cube rendered as the hero of the page, with drag-to-orbit and wheel/pinch zoom.
- A **four-phase tracker** — White cross · White corners · Middle layer · Last layer — that
  advances as the playhead crosses each boundary.
- A **move ticker** showing the current phase's notation with the active move highlighted.
- Transport controls: play/pause, step forward/back (move-by-move), a speed slider,
  reset, and **New scramble** (cycles the nine baked solves).
- A **contrast toggle** — an enhanced, legible greyscale ramp (default) or the estimated
  true retail shades — plus a palette legend.
- Reliquary design language: OLED-black dark mode, a warm off-white light mode
  (`prefers-color-scheme`), terracotta accent, Instrument Serif + Geist. Honors
  `prefers-reduced-motion` (snaps instead of tweening).

Keyboard: `Space` play/pause · `←`/`→` step · `R` reset · `N` new scramble.

## Teaching orientation

The cube is shown with **white on the bottom** — the natural beginner orientation. Opposite
faces keep their pairs (shade 1↔6, 2↔5, 3↔4):

| shade | 1 (lightest) | 2 | 3 | 4 | 5 | 6 (darkest) |
|---|---|---|---|---|---|---|
| face | **D** (white, bottom) | F | R | L | B | **U** (dark, top) |

Put the RUBIK'S logo on the white (bottom) face.

## Repository layout

```
wednesday-cube-walkthrough.html   the artifact (self-contained; embeds solves.json inline)
solver/                           the validated Python engine + solver that produced the data
  cube_core.py                    move engine — 27 move permutations from 3D sticker geometry
  cube.py                         fast piece-indexed cube model used by the solver
  solver.py                       beginner LBL solver + simplifier + full_solve() export helper
  tables.py / lltable.py          build the precomputed BFS tables
  export_solves.py                regenerates solves.json (the curated example solves)
  solves.json                     9 curated solves + shade ramps + face map
  HANDOFF.md                      full design + methodology notes
```

## Rebuild the data (optional)

The precomputed BFS tables (`*.pkl`) are git-ignored because they regenerate in ~30s:

```bash
cd solver
python3 lltable.py        # -> lltab.pkl    (~13s)
python3 tables.py         # -> crosstab.pkl (~11s)
python3 -c "import pickle,solver; solver.build_mid_table(); pickle.dump(solver._MIDTAB, open('midtab.pkl','wb'))"  # -> midtab.pkl (~3s)
python3 export_solves.py  # -> solves.json  (then paste the object into the HTML's DATA block)
```

## How the animation stays honest

The meshes are the source of truth — there's no separate logical cube state to drift out of
sync. Twenty-seven cubies sit on the integer lattice `{-1,0,1}³`; a move reparents the nine
layer cubies under a pivot, tweens the signed-shortest rotation, then bakes the world
transforms and snaps everything back onto the lattice. Each move's axis and direction are
derived exactly the way `cube_core.py` generated its permutation tables, so the animation
matches the validated solver by construction — confirmed by replaying all nine solves
(scramble + every phase move) and checking all 54 stickers return to their solved faces.
