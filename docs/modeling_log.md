# Manual modeling log

Author: Liu Yuhan (Member A) · Completed 2026-12-05

## Summary

| Item | Value |
|---|---|
| Tool | Blender (free) + MeshLab |
| Method | 25 primitives (cube, cylinder, UV sphere, cone, triangular prism) + bevel + exact Boolean union |
| Dimension source | Six-view photos + ruler estimates; body ≈ 50 × 50 × 52 mm, overall with arms and fins 64 × 56 × 54 mm |
| Mesh | 2,550 vertices, 5,112 triangles (after triangulation), units in mm |
| Topology (MeshLab) | 1 connected component, two-manifold, 0 holes, 0 boundary edges |
| Time | ~3 h modeling + inspection (~3.5–4 h including software setup and photography) |
| Starting level | No prior Blender experience; main difficulties were coordinates, rotations, unit setup and Boolean merging |
| Deliberately omitted | Chest emblem, mouth, underside brand lettering (IP); ankle rings |

## Process

1. **Capture** — photographed the figurine from front, back, left, right, top and bottom on a neutral background; estimated dimensions with a ruler (camera perspective makes the nearest face look ~10–20 % larger, so sizes were corrected by cross-checking views).
2. **Unit setup** — metric, `scale_length = 0.001`, so 1 Blender unit = 1 mm.
3. **Parts table** — broke the figurine into colour blocks and appendages, and recorded every part's size, location and rotation (see [parts_table.md](parts_table.md)). Every value is typed in, so any part can be changed precisely later.
4. **Primitive modeling** — built each part from a primitive, applied scale, added bevels to match the soft toy edges, assigned one colour material per part.
5. **Assembly** — merged all parts with exact-solver Boolean unions, first by hand, then with [`merge_and_export.py`](../scripts/merge_and_export.py).
6. **Export & QA** — exported OBJ + MTL, checked in MeshLab (*Compute Topological Measures*, non-manifold selection, zero-area faces).

## Problems encountered and how I solved them

| # | Problem | Root cause | Fix |
|---|---|---|---|
| 1 | Holes and stray fragments after Boolean union | Parts whose faces were exactly coplanar / touching | Embed neighbouring parts 0.5–1 mm into each other so the solver always sees a real volume overlap |
| 2 | Toe of the foot split off as a separate piece | Two coaxial cylinders (foot + ankle ring) with identical cap geometry | Switched the cylinder cap type to *triangle fan* (and, in the LLM version, used one cylinder with a colour band instead) |
| 3 | New cylinders came out triangular | Blender remembers the last operator parameters (vertices = 3 from the prism) | Reset vertices to 32 — now check operator panels after every add |
| 4 | Merged model was missing a fist; an object got duplicated | 26 manual merge steps are easy to get wrong | Wrote a Python script that merges in a fixed order, skips `.001` duplicates, reports missing parts and rebuilds the base block from the parts table |
| 5 | MeshLab found one zero-area face (2 triangles) in the exported OBJ | Boolean residue | *Remove Zero Area Faces* in MeshLab; documented as evidence that even clean CAD output has small defects |

## Files

- `blender/cube_figure_parts_before_merge.blend` — every part as a separate, coloured, editable object. Note: `arm_r.001`, `briefs_f.001`, `fin_r.001` are the left arm, rear briefs and left fin (duplicated, not renamed); `fool_r` is the right foot (typo). The merge script handles these names.
- `blender/cube_figure_final_merged.blend` — merged `CAD_model`, with the original parts hidden in the same file.
- `models/CAD_model.obj` + `.mtl` — final deliverable, coloured, mm.
