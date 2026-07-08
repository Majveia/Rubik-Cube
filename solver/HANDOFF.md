# Wednesday Cube — Solver + Animated Walkthrough — HANDOFF

## Goal
An interactive 3D replica of the retail **Rubik's Greyscale Wednesday Cube** (Spin Master
6070863) plus an **animated layer-by-layer solve walkthrough** that teaches solving
*starting from the white side* (the only side the user can currently unify). The teaching
method is the standard beginner Layer-By-Layer: white cross → white corners → middle layer →
last (dark) layer.

Methodology follows the user's **validate-offline-first** ethos: the cube engine and solver
were built and proven in Python (thousands of random scrambles, 100% solve rate) BEFORE any
of it touches the browser. The artifact needs **no runtime solver** — it replays precomputed,
validated solutions.

Design system = the user's canonical **reliquary** language (see bottom).

---

## Status
- **DELIVERABLE 1 (replica)**: DONE in a prior session → `wednesday-cube.html` (static replica,
  already in outputs). Not part of this handoff except as visual reference to reuse.
- **DELIVERABLE 2 (animated walkthrough)**: Solver DONE + validated. **Artifact NOT built yet.**
- Optional: upgrade the "Thing" hand stand to something more sculpted (not started).

---

## File map (all in /home/claude — this dir resets between sessions, so pull everything out)

### Canonical (keep these)
| file | role |
|---|---|
| `cube_core.py` | Move engine. Generates the 27 move permutations (U D F B L R + `'`/`2` + x y z) from 3D sticker geometry. No hand-typed tables. All invariants pass. |
| `cube.py` | **Fast piece-indexed cube model** used by the solver. State = `(cstate[8], estate[12])`, each entry a location code. Exact (3000/3000 vs facelets), O(1) queries. |
| `solver.py` | Beginner LBL solver + move simplifier + `full_solve()` export helper. |
| `lltable.py` | Builds + pickles the last-layer table (`lltab.pkl`). |
| `tables.py` | Builds + pickles the cross table (`crosstab.pkl`). |
| `export_solves.py` | Generates `solves.json` (the curated example solves the artifact consumes). |
| `solves.json` | **The data the artifact loads.** 9 curated solves + shade ramps + face map. |
| `lltab.pkl` `crosstab.pkl` `midtab.pkl` | Precomputed tables (rebuildable; see below). |

### Scratch / debug (safe to delete)
`cubie.py cubie2.py cubie3.py cubie4.py solver2.py dbg.py dbg2.py findins.py prof.py
t2.py t3.py t4.py t5.py t6.py test_solve.py validate.py validate2.py verify_anim.py`
(These were used to derive/verify things. `verify_anim.py` is worth keeping the *idea* of —
see "Animation rule" — but the file itself had a typo on its import line.)

---

## Cube conventions (READ THIS before touching the solver or the animation)

- **Faces**: `U R F D L B` (internal order). Axes: x=right(R+), y=up(U+), z=front(F+).
- **Solve orientation**: the solver builds the **first layer on D (bottom)** and the
  **last layer on U (top)**. In the greyscale mapping, **D = white** (the layer the user
  builds first) and **U = dark** (the "yellow"-analog last layer). Standard beginner method,
  standard last-layer-on-top algorithms.
- **Move notation**: 18 face moves only in solutions — `{U,D,F,B,L,R} × {'', "'", "2"}`.
  Solutions contain **no cube rotations** (x/y/z), so the animation only needs single-face
  layer-turn logic.
- **Slot indexing** (piece index == home slot index):
  - Corners 0..7 = `[UFR, UFL, UBL, UBR, DFR, DFL, DBL, DBR]`
  - Edges 0..11 = `[UF, UR, UB, UL, DF, DR, DB, DL, FR, FL, BR, BL]`
  - So: D-cross edges = pieces 4,5,6,7; D-corners = 4,5,6,7; middle edges = 8,9,10,11;
    last-layer = corners 0-3 + edges 0-3.
- **State repr** (`cube.py`): corner code = `slot*3 + ori` (ori 0..2), edge code = `slot*2 + ori`
  (ori 0..1). `SOLVED = ((0,3,6,9,12,15,18,21),(0,2,4,...,22))`. `apply(state, move)` is pure
  table lookup (`MOVEC`/`MOVEE`). Helpers: `corner_solved/edge_solved(state, slot)`,
  `corner_loc/edge_loc(state, piece)`, `corner_at/edge_at(state, slot)`.

---

## Solver architecture (`solver.py`)

Beginner LBL, four phases. Each phase is solved by a **precomputed BFS table** (fast) so full
solves run in ~65 ms and validation over thousands of scrambles is feasible:

1. **White cross** — `solve_cross()`, from `crosstab.pkl`. Coordinate = the 4 D-edges'
   codes (190,080 states = full coverage). BFS-from-solved parent table; solution = inverse
   of the forward path.
2. **White corners** — `first_corners()`. Per corner, two small **restricted-move BFS**
   searches: (a) if the corner is buried in a non-adjacent bottom slot, extract it to the top
   using that slot's faces; (b) insert from the top using the target slot's faces. Restricted
   moves keep the search tiny and can't disturb already-placed pieces.
3. **Middle layer** — `solve_middle_tab()`, from `midtab.pkl`. Coordinate = the 4 middle-edge
   codes (26,880 states = full coverage). Macros = U turns + first-layer-preserving maneuvers
   (filtered by `preserves_first_layer`). Falls back to `middle_bfs()` if a coordinate is ever
   missing (it isn't, in practice).
4. **Last layer** — `solve_LL()`, from `lltab.pkl`. Macro-BFS over standard algorithms
   (EO / Sune / AntiSune / T / Ua / Ub / A / Y perms) that **provably preserve F2L** (filtered
   by `preserves_f2l`). Table has exactly **62,208 states = the full last-layer group**, which
   confirms the macro set generates all of LL.

`simplify(seq)` cancels/combines adjacent same-face moves (e.g. `U U2`→`U'`, `F F'`→∅),
iterated to a fixpoint. `full_solve(scramble)` runs all four phases, asserts solved, returns
the 4-phase breakdown with simplified per-phase move lists.

### Rebuild the tables (needed if `cube.py`/`solver.py` change the coordinate defs)
```bash
python3 lltable.py      # -> lltab.pkl   (~13 s)
python3 tables.py       # -> crosstab.pkl (~11 s)
python3 -c "import pickle,solver; solver.build_mid_table(); pickle.dump(solver._MIDTAB,open('midtab.pkl','wb'))"  # -> midtab.pkl (~3 s)
```
Scripts that consume the solver load the three pickles into `solver._LLTAB / _CROSSTAB / _MIDTAB`
(see `export_solves.py` for the pattern).

### Regenerate example solves
```bash
python3 export_solves.py   # -> solves.json
```

---

## Validation status
- `cube_core.py`: order-4, move·inverse, f2=f·f, U-handedness (UF→UL), 200 scramble/inverse,
  x2 flip — all pass.
- `cube.py`: 3000/3000 equivalence with the facelet geometry; 500/500 scramble/inverse.
- `solver.py`: **3500/3500 random scrambles solved** (2000 + 1500 batches), simplifier
  verified to preserve the solved state. Solution length avg ~90 moves (honest for the
  beginner method), min 20, max ~133.

---

## `solves.json` schema (what the artifact loads)
```jsonc
{
  "faceShades": { "U":6, "D":1, "F":2, "B":5, "R":3, "L":4 },   // 1-based shade numbers, see below
  "shadesEnhanced": ["#FCFCFA","#C4C4C1","#8C8C89","#565654","#333331","#121211"], // legibility ramp (default)
  "shadesTrue":     ["#F2F2F0","#C9C9C7","#9C9C9A","#7A7A78","#4E4E4C","#262625"], // estimated real cube
  "solves": [
    {
      "scramble": ["L'","U'", ...],        // apply INSTANTLY to solved to reach the start state
      "phases": [                           // then animate these in order
        { "name": "cross",   "moves": [...] },
        { "name": "corners", "moves": [...] },
        { "name": "middle",  "moves": [...] },
        { "name": "last",    "moves": [...] }
      ],
      "total": 57
    }
  ]
}
```
**GOTCHA — shade indexing**: `faceShades` values are **1-based shade numbers** (shade 1 =
lightest/white … shade 6 = darkest). To get the hex: `ramp[shadeNumber - 1]`. So the solved
cube is: **D (bottom) = white/shade 1 (put the RUBIK'S logo here)**, **U (top) = dark/shade 6**,
F=shade 2, B=shade 5, R=shade 3, L=shade 4. (This is the retail cube viewed with white on the
bottom — same physical cube, the natural teaching orientation. Opposite pairs (1,6)(2,5)(3,4)
are preserved.)

---

## Animation rule (CRITICAL — get the sign right or the cube "solves" to a scramble)

The artifact should **not** track logical state — the meshes are the truth. Build 27 cubies at
integer positions `{-1,0,1}³`; to play a move, reparent the 9 layer cubies under a pivot, tween,
then bake world transforms and round positions. Colors ride along on the child stickers.

For a move token, derive axis + direction the SAME way `cube_core` generated the tables (so it
matches by construction):
```
face f -> normal n (unit axis with sign); ax = axis index; sgn = +1 or -1
k0     = 3 if sgn > 0 else 1
amount = 1 for "f", 3 for "f'", 2 for "f2"
k      = (k0 * amount) % 4
layer  = cubies with round(position[ax]) == sgn
rotate that layer by k quarter-turns, right-hand rule about the +axis
```
For smooth animation use the **signed shortest** angle with the same final position:
`k==1 → +90°, k==3 → −90°, k==2 → 180°` about the +axis unit vector. Rounding after bake snaps
everything back to the lattice. (Confirmed in Python that this reproduces every `MOVES[token]`
permutation — re-confirm in code before wiring, it's a 20-line check.)

**Display orientation**: internal face → world position is the **identity** (internal U is
world-up, internal R is world-right, …), so an internal move letter is literally the world face
to rotate. Color each cubie's outward stickers by `ramp[faceShades[worldFace] - 1]`.

**Playback flow**: reset to solved → apply `scramble` instantly → animate phases move-by-move.
Step-back = animate the inverse of the previous move. Speed slider scales tween duration.
Respect `prefers-reduced-motion` (snap instead of tween).

---

## Remaining work

### 1. Build the animated walkthrough artifact (the main task)
Single self-contained HTML file. Three.js **r128 from cdnjs** (note: r128 has no
`RoundedBoxGeometry`/`OrbitControls` — reuse the prior replica's approach: black `BoxGeometry`
cubie bodies + rounded `ExtrudeGeometry` sticker tiles with a clearcoat material, PMREM studio
env, custom drag-orbit + wheel/pinch zoom).

Features:
- Cube is the hero, centered, large.
- **4-phase tracker** (White cross · White corners · Middle layer · Last layer) that advances
  as the playhead crosses phase boundaries.
- **Move ticker / notation strip** showing the current phase's moves with the current one
  highlighted.
- Controls: **Play/Pause**, **Step back / Step forward** (move-by-move), **Speed** slider,
  **Scramble/Reset**, **New scramble** (cycles through the 9 baked solves).
- **Contrast toggle**: enhanced ramp (default, legible) ↔ true ramp.
- Palette legend.
- Per-phase narration (static copy keyed by phase name):
  - cross: "Build a plus of white edges on the bottom, each lined up with its side center."
  - corners: "Drop each white corner into the bottom layer so its two side colors match."
  - middle: "Slot the four middle-layer edges (no white, no dark) between matching centers."
  - last: "Finish the dark top layer: make the dark cross, then position and twist the last pieces."
- Embed `solves.json` **inline** as a JS object (self-contained, no fetch).
- Start narrative bridges the user's experience: "You can already unify the white face — here it
  is on the bottom. Build from there."

### 2. (Optional) sculpt the "Thing" hand stand
The prior replica has a cylinder/sphere placeholder hand. Upgrade to something more anatomical.

---

## Reliquary design system (follow exactly)
- **Dark (default)**: pure `#000` OLED void. **Light mode required** via `prefers-color-scheme`
  (warm off-white, not stark).
- **Accent**: terracotta `#D97757`, used with restraint.
- **Type**: **Instrument Serif** (display, from Google Fonts) + **Geist / Geist Mono** (body +
  move notation; load `@fontsource/geist-sans` + `geist-mono` from jsdelivr, fall back to
  `ui-sans-serif, system-ui` / `ui-monospace`).
- **Mark**: `✻` is the only persistent glyph (small, in the header).
- Respect `prefers-reduced-motion`. Minimal chrome, thin hairlines, one bold element (the cube).
- The `//` typographic convention is the user's own threshold marker (optional flavor in headers).

## Pitfalls already hit (don't repeat)
- Facelet BFS is far too slow in Python — the fast **piece-indexed** model is why solves are ~65 ms.
- Single-sticker orientation rules are **not** valid cocycles; `cube.py` sidesteps this by
  tracking sticker positions exactly (correct by construction). Don't try to "simplify" it back
  into additive orientation math without re-validating 3000/3000.
- A signature that tracks **slot occupants** is NOT closed under moves (a move pulls untracked
  pieces into tracked slots) → false dedup → BFS silently misses solutions. Track **piece
  locations** instead (this bug cost real time).
- Restricted-move corner insertion fails when the target corner is buried in a non-adjacent
  bottom slot → hence the two-phase extract-then-insert.
- The last-layer group is 62,208 states — if your LL table isn't that size, your macro set
  doesn't generate all of LL (or a macro doesn't preserve F2L).
