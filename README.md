# Cube Figurine: Manual CAD vs. AI Modeling

**From a physical toy to a watertight, print-ready 3D model — built by hand in Blender, then re-built by an LLM-generated Python script, and benchmarked against an AI image-to-3D pipeline.**

> Course project · CA6119 (Group 6), Dec 2026 · [Presentation video (YouTube)](https://youtu.be/6vvFgu8dY1M) · [中文说明](README.zh-CN.md)

<p align="center">
  <img src="images/reference_photos/00_overview.jpg" width="48%" alt="Six reference photos of the physical figurine">
  <img src="images/renders/CAD_model_overview.png" width="40%" alt="Rendered manual CAD model">
</p>
<p align="center"><sub>Left: six-view reference photos I took of the physical figurine. Right: my manual Blender CAD model.</sub></p>

---

## My role (Member A — Liu Yuhan)

This was a four-person project comparing traditional CAD with AI modeling. I owned the **traditional-modeling track and the LLM text-to-CAD experiment**, and produced the inputs every other teammate built on:

| What I did | Outcome |
|---|---|
| **Reference capture** — photographed the figurine from 6 orthogonal views, measured with a ruler | Dataset reused as the input for the team's Tripo image-to-3D experiments and as the visual ground truth |
| **Manual CAD modeling** in Blender — 25 parametric primitives, bevels, exact Boolean union | `CAD_model.obj`: **1 connected component, two-manifold, 0 holes, 0 boundary edges**, 2,550 verts / 5,112 tris, 64 × 56 × 54 mm |
| **Python automation** of the Boolean assembly (`bpy` + `bmesh`) | Replaced 26 error-prone manual merges with a repeatable script that sorts parts, skips duplicates, rebuilds missing parts from a design table, merges, self-checks topology and exports |
| **LLM text-to-CAD experiment (E05)** — prompted Claude to write a fully parametric Blender script, debugged and ran it | Watertight model in **~5 min generation + ~1 min run**, vs. ~3 h manual; closest of all AI methods to the reference (mean deviation **1.0 %** of helmet width) |
| **Mesh QA** in MeshLab — topology, manifoldness, degenerate faces | Verified the model topology and found a residual zero-area face (documented with its MeshLab fix) — evidence that even clean CAD output needs checking |
| **Team coordination** — wrote the hand-off package, task split and timeline for B/C/D; presented slides 1–3 | Project delivered on schedule |

**Skills demonstrated:** 3D modeling (Blender) · Python scripting for CAD (`bpy`, `bmesh`) · computational geometry & mesh topology · prompt engineering / LLM-assisted code generation · mesh quality inspection (MeshLab) · design for additive manufacturing awareness · technical documentation & team coordination.

---

## 1. Manual CAD model

<p align="center">
  <img src="images/renders/CAD_model_front.png" width="24%">
  <img src="images/renders/CAD_model_right_side.png" width="24%">
  <img src="images/renders/CAD_model_back.png" width="24%">
  <img src="images/renders/CAD_model_front_45.png" width="24%">
</p>

- **Workflow:** photos + ruler estimates → a [parts table](docs/parts_table.md) of 25 primitives (cubes, cylinders, UV spheres, cones, triangular prisms) with exact positions/rotations in mm → bevels → exact-solver Boolean union → OBJ with per-part colour materials.
- **Design for robustness:** neighbouring parts are deliberately embedded 0.5–1 mm into each other, because coplanar contacts make Boolean unions produce holes and fragments.
- **Deliberate simplifications:** chest logo, mouth and underside brand lettering were omitted (IP reasons).
- **Effort:** ~3 h for modeling and inspection (≈2 h building/correcting parts, ≈1 h merging, fixing, exporting and checking).

Full step-by-step log, including every problem I hit and how I fixed it: **[docs/modeling_log.md](docs/modeling_log.md)**.

<p align="center">
  <img src="images/meshlab/meshlab_topology_check.jpg" width="55%">
  <img src="images/meshlab/meshlab_topology_log.jpg" width="40%">
</p>
<p align="center"><sub>MeshLab "Compute Topological Measures": 0 boundary edges, 1 connected component, two-manifold, 0 holes.</sub></p>

## 2. Automating the assembly — [`scripts/merge_and_export.py`](scripts/merge_and_export.py)

Merging 26 parts by hand repeatedly went wrong (the first attempt silently lost a fist). I wrote a Blender script that makes the merge deterministic and self-verifying:

- Normalises object names, resolves aliases/typos (`fool_r → foot_r`) and **skips accidental duplicates** (`arm_l.001`) via regex.
- Merges in a fixed order defined by a design table, and **rebuilds a missing base part** from its recorded dimensions.
- Works on evaluated copies (modifiers applied) so the source parts stay untouched and editable.
- Runs exact-solver Boolean unions one by one, then **self-checks** the result with `bmesh`: non-manifold edge count and a flood-fill count of disconnected pieces.
- Exports the OBJ with materials and shows a report pop-up.

## 3. LLM text-to-CAD experiment (E05) — [`scripts/cube_figure_llm.py`](scripts/cube_figure_llm.py)

<p align="center"><img src="images/llm/LLM_model_overview.png" width="60%"></p>

I used Claude to generate a **fully parametric** Blender Python script from my measurements, then debugged it through two revision rounds:

- Every dimension (body, layer heights, eyes, arms, feet, crest, edge radius) is a named parameter in mm — change a number, re-run, get a new model.
- Colour bands are produced by `bisect_plane` cuts so each face carries exactly one material; feet use a single cylinder with a coloured cuff band instead of two coaxial cylinders (a known Boolean failure case from my manual work).
- Appendages are fused with sequential exact Boolean unions (more reliable than one collection union); optional `SHELL_T` hollows the part for manufacturing studies.
- **Debugging I did:** the first run stalled on macOS (a hidden file-permission prompt when exporting to Desktop) — fixed by exporting to the home folder via an env-overridable `EXPORT_PATH`; reduced segment count 48 → 32 for speed.

Result: 1,887 verts / 3,778 tris, one closed shell, 0 boundary edges, 65 × 55 × 54 mm.

## 4. Results — how the three methods compare

The team compared my two models with the best AI image-to-3D result (Tripo, four-view input, "E04"). Mesh audit and Hausdorff analysis were done by teammate C, slicing by teammate D; raw numbers are in [`data/`](data/).

| | **A · Manual Blender (mine)** | **E05 · LLM script (mine)** | B · Tripo E04 (four photos) |
|---|---|---|---|
| Time | ~3 h | ~5 min generate + ~1 min run | 126 s platform time |
| Triangles | 5,112 | 3,778 | 1,461,843 |
| Components (raw) | **1** | **1** | 166 |
| Boundary edges | **0** | **0** | 43,725 (247 after vertex weld) |
| Dimensional control | exact per part | parametric | uncalibrated scale |
| Mean deviation vs. A* | — | **1.0 %** | 1.9 % |
| P95 deviation vs. A* | — | **2.9 %** | 6.7 % |

<sub>*Surface distance after scale/orientation alignment, as % of normalised helmet width; 200k samples.</sub>

<p align="center"><img src="images/team/hausdorff_heatmaps.png" width="80%"></p>

**3D-print check (teammate D, PrusaSlicer, PLA, software estimate):** my CAD model sliced successfully; printing it back-down cut estimated time by ~11 % (3 h 48 m → 3 h 24 m) and support material by ~67 % versus upright.

**Takeaways**
- Manual CAD gives exact, editable dimensions and the cleanest topology, at the cost of time.
- An LLM-written parametric script reached a watertight, dimensionally faithful model in minutes — but missed features (side fins) and still needed an engineer to debug and validate it.
- Photo-based AI captured appearance fastest, but produced a 1.4 M-triangle mesh with open boundaries that needs repair before manufacturing.
- Even my closed manual mesh later showed self-intersection flags under stricter checks — **a closed mesh is not automatically print-safe**, which is why I build verification into my scripts.

---

## Repository structure

```
models/           CAD_model.obj/.mtl (manual) · cube_figure_llm.obj/.mtl (LLM)
blender/          cube_figure_parts_before_merge.blend · cube_figure_final_merged.blend
scripts/          merge_and_export.py · cube_figure_llm.py
images/           reference_photos/ · renders/ · meshlab/ · llm/ · team/
docs/             modeling_log.md · parts_table.md
data/             mesh audit, Hausdorff and slicing results (team analysis)
```

## Reproduce

1. Install [Blender](https://www.blender.org/) (4.x or later).
2. **LLM model:** Blender → *Scripting* → open `scripts/cube_figure_llm.py` → *Run*. The OBJ is written to your home folder (override with env var `CUBE_FIGURE_EXPORT`). Edit the `PARAMETERS` block to change the design.
3. **Manual model:** open `blender/cube_figure_parts_before_merge.blend` → *Scripting* → run `scripts/merge_and_export.py`. `CAD_model.obj` is written next to the `.blend` file.
4. Inspect with [MeshLab](https://www.meshlab.net/): *Filters → Quality Measure and Computations → Compute Topological Measures*.

## Credits

Group 6, CA6119 — Liu Yuhan, Liu Yaodong, Peng Ruixiang, Wang Mengyuan.
**A (Liu Yuhan, me)** — reference photos, manual CAD, merge script, LLM experiment E05, coordination. **B** — Tripo AI experiments. **C** — model comparison, mesh audit, Hausdorff analysis. **D** — DFM review, slicing, slides and video. Figures in `images/team/` and files in `data/` are teammates' work, included for context.

The physical figurine is a commercial product photographed for study purposes only; logos and lettering were intentionally not modeled.
