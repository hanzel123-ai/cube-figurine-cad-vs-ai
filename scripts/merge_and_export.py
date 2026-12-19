"""
CA6119 Assignment 2 - merge the hand-modelled parts into one solid and export OBJ.

Use it on cube_figure_parts.blend (the version where every part is still a separate,
coloured object). The parts themselves are NOT changed: the script builds a new
object called CAD_model from copies, hides the parts, and exports the OBJ.

How to run:
  1. File -> Open -> cube_figure_parts.blend
  2. Scripting tab -> New -> paste this file -> Run (Alt+P / Option+P)
  3. Read the report at the bottom of the Info area or the pop-up; the OBJ is saved
     next to the .blend file as CAD_model.obj
"""

import os
import re

import math

import bmesh
import bpy
from mathutils import Vector

ORDER = ["lower", "trim", "torso", "face", "helmet", "helmetback", "crest",
         "eye_r", "eye_l", "shoulder_r", "shoulder_l", "arm_r", "arm_l",
         "fist_r", "fist_l", "foot_r", "foot_l", "torso_v", "briefs_f", "briefs_b",
         "helmet_v", "fin_r", "fin_l", "cuff_r", "cuff_l", "ankle_r", "ankle_l"]
ALIASES = {"skin": "face", "fool_r": "foot_r"}

# design location (mm) / rotation (deg) from the parts table
EXPECTED = {
    "lower": ((0, 0, 4.5), (0, 0, 0)), "trim": ((0, 0, 9.75), (0, 0, 0)),
    "torso": ((0, 0, 15.25), (0, 0, 0)), "face": ((0, -11.1, 25.25), (0, 0, 0)),
    "helmet": ((0, 0, 41.25), (0, 0, 0)), "helmetback": ((0, 13.5, 25.25), (0, 0, 0)),
    "crest": ((0, -2.5, 52.5), (0, 0, 0)),
    "eye_r": ((-10, -25.9, 41), (90, 20, 0)), "eye_l": ((10, -25.9, 41), (90, -20, 0)),
    "shoulder_r": ((-25.4, -12, 17), (0, 90, 0)), "shoulder_l": ((25.4, -12, 17), (0, 90, 0)),
    "arm_r": ((-27, -16, 21), (60, 0, 0)), "arm_l": ((27, -16, 16), (95, 0, 0)),
    "fist_r": ((-27.5, -23, 25), (0, 0, 0)), "fist_l": ((27.5, -23.5, 15), (0, 0, 0)),
    "foot_r": ((-18, -26, 6.5), (90, 0, 0)), "foot_l": ((18, -26, 6.5), (90, 0, 0)),
    "torso_v": ((0, -25.1, 13.3), (90, 0, 0)), "briefs_f": ((0, -25.1, 5.5), (-90, 0, 0)),
    "briefs_b": ((0, 25.1, 5.5), (-90, 0, 0)), "helmet_v": ((0, -24.8, 30.3), (-90, 0, 0)),
    "fin_r": ((-25.8, -13, 46.5), (90, 0, 0)), "fin_l": ((25.8, -13, 46.5), (90, 0, 0)),
    "cuff_r": ((-27, -19, 22.75), (60, 0, 0)), "cuff_l": ((27, -18.8, 15.8), (95, 0, 0)),
    "ankle_r": ((-18, -25.5, 6.5), (90, 0, 0)), "ankle_l": ((18, -25.5, 6.5), (90, 0, 0)),
}
MOVE_LIMIT = 1e9   # report-only: parts are merged where the modeller placed them


def norm(name):
    n = name.lower().strip().replace("-", "_").replace(" ", "_")
    return ALIASES.get(n, n)


report = []

if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")

old = bpy.data.objects.get("CAD_model")
if old:
    bpy.data.objects.remove(old, do_unlink=True)

# rebuild the base block if it was consumed by an earlier manual merge
if not any(norm(o.name) == "lower" for o in bpy.data.objects if o.type == "MESH"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 4.5))
    lo = bpy.context.active_object
    lo.name = "lower"
    lo.scale = (50, 50, 9)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = lo.modifiers.new("Bevel", "BEVEL")
    bv.width = 2
    bv.segments = 3
    mat = bpy.data.materials.get("blue")
    if mat:
        lo.data.materials.append(mat)
    report.append("lower rebuilt from parts table (50 x 50 x 9, bevel 2)")

parts, skipped = [], []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name not in bpy.context.view_layer.objects:
        continue
    if re.search(r"\.\d{3}$", o.name):          # accidental duplicates like arm_l.001
        skipped.append(o.name)
        continue
    parts.append(o)

rank = {n: i for i, n in enumerate(ORDER)}
parts.sort(key=lambda o: rank.get(norm(o.name), 999))
names = [norm(o.name) for o in parts]
missing = [n for n in ORDER if n not in names]
unknown = [o.name for o in parts if norm(o.name) not in rank]

report.append(f"parts found: {len(parts)}")
if missing:
    report.append("NOT FOUND: " + ", ".join(missing))
if unknown:
    report.append("extra objects also merged: " + ", ".join(unknown))
if skipped:
    report.append("skipped duplicates: " + ", ".join(skipped))

# evaluated copies (bevel etc. applied), parts stay untouched
depsgraph = bpy.context.evaluated_depsgraph_get()
copies = []
for o in parts:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(depsgraph))
    c = bpy.data.objects.new("tmp_" + o.name, me)
    c.matrix_world = o.matrix_world.copy()
    bpy.context.scene.collection.objects.link(c)
    exp = EXPECTED.get(norm(o.name))
    if exp and (o.location - Vector(exp[0])).length > MOVE_LIMIT:
        c.location = Vector(exp[0])
        c.rotation_euler = [math.radians(a) for a in exp[1]]
        report.append(f"moved back to design position: {o.name}")
    copies.append(c)

base = copies[0]
base.name = "CAD_model"
for o in bpy.context.view_layer.objects:
    o.select_set(o == base)
bpy.context.view_layer.objects.active = base

for tool in copies[1:]:
    m = base.modifiers.new("Union", "BOOLEAN")
    m.operation = "UNION"
    m.operand_type = "OBJECT"
    m.object = tool
    m.solver = "EXACT"
    if hasattr(m, "material_mode"):
        m.material_mode = "TRANSFER"
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)

for o in parts:
    o.hide_set(True)
for o in bpy.data.objects:
    if o.type == "MESH" and o is not base and o.name in bpy.context.view_layer.objects:
        o.hide_set(True)

bm = bmesh.new()
bm.from_mesh(base.data)
nonman = sum(1 for e in bm.edges if not e.is_manifold)
seen, pieces = set(), []
for f in bm.faces:
    if f.index in seen:
        continue
    stack, count = [f], 0
    while stack:
        g = stack.pop()
        if g.index in seen:
            continue
        seen.add(g.index)
        count += 1
        for e in g.edges:
            stack.extend(e.link_faces)
    pieces.append(count)
bm.free()
pieces.sort(reverse=True)
report.append(f"CAD_model faces: {len(base.data.polygons)}, non-manifold edges: {nonman}")
report.append(f"pieces: main {pieces[0]} faces, small pieces: {len(pieces) - 1} "
              "(remove in MeshLab: Remove Isolated pieces (wrt Face Num.) = 10)")

folder = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")
path = os.path.join(folder, "CAD_model.obj")
for o in bpy.context.view_layer.objects:
    o.select_set(o == base)
bpy.ops.wm.obj_export(filepath=path, export_selected_objects=True,
                      apply_modifiers=True, export_materials=True)
report.append(f"exported: {path}")

text = "\n".join(report)
print(text)


def draw(self, context):
    for line in text.split("\n"):
        self.layout.label(text=line)


try:
    bpy.context.window_manager.popup_menu(draw, title="Merge report", icon="INFO")
except Exception:
    pass
