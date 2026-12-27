#!/usr/bin/env python3
"""Avir's open world for the browser game (Phase 1): the villa + gated society (luxury_villa.py), the "Avir Nagar"
railway station 150 m south and the underground "Avir Chowk" metro at the east end of the main street (transit3d.py),
joined by roads, a metro entrance stairway and one ground. Exports world.glb for three.js (Draco, GPU instancing).

  python3 -I game_world.py <villa.blend> <rail_arrive.blend> <metro_arrive.blend> <out_dir> [--no-export]

Node names the game reads: TRAIN_LA / TRAIN_LP / TRAIN_LT (locals), TRAIN_MT (metro), SPAWN (start), AREA_* (empties
marking the map labels), NOCOL_* (visual only, no collision), COL_* (invisible collision helpers).
Material names keep their kind (pfTiles, corr, ballast, bld*, ...) so the game can swap in procedural textures."""
import math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

VILLA, RAIL, METRO, OUT = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]); OUT.mkdir(parents=True, exist_ok=True)
RAIL_OFF = Vector((13.0, -150.0, 0.0)); METRO_OFF = Vector((260.0, -12.5, -11.6))   # entrance on the south side of the main street
MPZ = 0.495 + 1.1   # metro platform height in transit3d.py (local)

bpy.ops.wm.open_mainfile(filepath=VILLA); sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA', 'FONT', 'SPEAKER'): bpy.data.objects.remove(o, do_unlink=True)

def append(path, offset, prefix, drop=()):
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = list(src.objects)
    c = bpy.data.collections.new(prefix); sc.collection.children.link(c); out = []
    for o in dst.objects:
        if o is None or o.type in ('LIGHT', 'CAMERA') or o.name.startswith(drop): continue
        c.objects.link(o); out.append(o)
        if o.animation_data: o.animation_data_clear()
        for con in list(getattr(o, 'constraints', [])): o.constraints.remove(con)
    for o in out:
        if o.parent is None: o.location = Vector(o.location) + offset
    return out
rail = append(RAIL, RAIL_OFF, 'Rail', drop=('Ground', 'CityN', 'Cam', 'Tgt', 'Protos'))
metro = append(METRO, METRO_OFF, 'Metro', drop=('Cam', 'Tgt', 'Protos', 'Esc'))
for o in list(sc.objects):
    if o.name.startswith('Proto') or o.hide_render: bpy.data.objects.remove(o, do_unlink=True)
rail = list(bpy.data.collections['Rail'].all_objects); metro = list(bpy.data.collections['Metro'].all_objects)   # after the removals
for nm in ('LA', 'LP', 'LT', 'MT'):
    o = bpy.data.objects.get(nm)
    if o: o.name = f'TRAIN_{nm}'

def mat(name, col, rough=0.6, metal=0.0, emit=None, es=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def box(n, loc, size, m, rot=(0, 0, 0), coll=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); (coll or sc.collection).objects.link(o)
    o.location = loc; o.rotation_euler = rot; me.materials.append(m); return o
def empty(n, loc):
    e = bpy.data.objects.new(n, None); sc.collection.objects.link(e); e.location = loc; return e
G = bpy.data.collections.new('Links'); sc.collection.children.link(G)

# ---------------- metro entrance: stairway from the street (east end) down to the island platform
# local metro frame: island centre line y=0, stair from x=-31 (platform, z=MPZ) up to x=-13 (z = ground = +11.6)
W0 = METRO_OFF; z_top = -W0.z; rise = z_top - MPZ; x0, x1 = -31.0, -13.0; run = x1 - x0; ang = math.atan2(rise, run)
step_m = mat('stairStone', (0.62, 0.62, 0.6), 0.7); wall_m = mat('shaftWall', (0.86, 0.87, 0.88), 0.4); blue = mat('wBlueG', (0.08, 0.3, 0.78), 0.35)
n_st = int(rise / 0.17)
for k in range(n_st):
    t = (k + 0.5) / n_st; x = x0 + run * t; z = MPZ + rise * t
    box(f'NOCOL_Step{k}', W0 + Vector((x, 0, z - 0.09)), (run / n_st + 0.02, 2.6, 0.18), step_m, coll=G)
ramp = box('COL_MetroRamp', W0 + Vector(((x0 + x1) / 2, 0, MPZ + rise / 2 - 0.02)), (math.hypot(run, rise), 2.6, 0.05), step_m, (0, -ang, 0), coll=G)
for s in (-1, 1):
    box(f'ShaftWall{s}', W0 + Vector(((x0 + x1) / 2 + 1, s * 1.45, MPZ + rise / 2 + 1.2)), (run + 2, 0.15, rise + 2.4), wall_m, coll=G)
    box(f'ShaftBand{s}', W0 + Vector(((x0 + x1) / 2 + 1, s * 1.37, MPZ + rise / 2 + 1.2)), (run + 2, 0.02, 0.3), blue, (0, -ang, 0), coll=G)
    hr = box(f'NOCOL_Rail{s}', W0 + Vector(((x0 + x1) / 2, s * 1.3, MPZ + rise / 2 + 0.95)), (math.hypot(run, rise), 0.05, 0.05), mat('steelG', (0.6, 0.62, 0.65), 0.3, 1.0), (0, -ang, 0), coll=G)
box('ShaftRoof', W0 + Vector(((x0 + x1) / 2 + 4, 0, z_top + 2.6)), (14, 3.4, 0.2), mat('kioskRoof', (0.08, 0.3, 0.78), 0.4), coll=G)
for sx in (-3, 11):
    for s in (-1, 1): box(f'KioskPost{sx}{s}', W0 + Vector((x1 + sx - 3, s * 1.55, z_top + 1.3)), (0.15, 0.15, 2.6), mat('steelG', (0.6, 0.62, 0.65), 0.3, 1.0), coll=G)
img = bpy.data.images.load(str(Path(METRO).parent / 'tex' / 'metro_name.png'))
sm = bpy.data.materials.new('kioskSign'); sm.use_nodes = True; nt = sm.node_tree; b = nt.nodes['Principled BSDF']
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img; nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); nt.links.new(ti.outputs['Color'], b.inputs['Emission Color'])
b.inputs['Emission Strength'].default_value = 1.0
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); uv = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    for lp in f.loops: lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
bmesh.ops.scale(bm, vec=(4.0, 1.0, 1), verts=bm.verts); me = bpy.data.meshes.new('KioskSign'); bm.to_mesh(me); bm.free(); me.materials.append(sm)
for s, rz in ((1, 0.0), (-1, math.pi)):
    so = bpy.data.objects.new(f'KioskSign{s}', me); G.objects.link(so); so.location = W0 + Vector((x1 + 1, 0, z_top + 3.3)); so.rotation_euler = (math.pi / 2, 0, math.pi / 2 + rz)
# holes for the stair: ceiling slabs of the station + the street ground above it
HX0, HX1 = -29.0, -12.5   # opening (local x) through the station ceiling and the street: head room over the upper stairs
cut = box('CUT_Stair', W0 + Vector(((HX0 + HX1) / 2, 0, 6.0)), (HX1 - HX0, 2.8, 30), step_m); cut.hide_render = True; cut.hide_viewport = True
for o in list(metro):
    if o.name not in bpy.data.objects: continue
    if o.name.split('.')[0] in ('Ceil', 'CeilP') or o.name.startswith('Soffit') or o.name.startswith(('Col', 'Hang', 'Bench', 'Lin', 'MPax')):
        if o.type == 'MESH' and (o.name.split('.')[0] in ('Ceil', 'CeilP') or (o.name.startswith('Lin') and abs((o.matrix_world.translation - W0).y) < 1.5)):
            md = o.modifiers.new('stair', 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        elif o.type == 'MESH' and o.name.startswith(('MPax', 'Bench', 'Col')):
            wl = o.matrix_world.translation - W0
            if x0 - 2 < wl.x < x1 + 2 and abs(wl.y) < 1.8: bpy.data.objects.remove(o, do_unlink=True)

# ---------------- one ground + roads + station access
grass = mat('groundGrass', (0.16, 0.3, 0.1), 0.95); asph = mat('asphalt', (0.08, 0.085, 0.09), 0.85); pave = mat('paving', (0.45, 0.43, 0.4), 0.85)
ax0, ax1, hy = W0.x + HX0, W0.x + HX1, W0.y; hx, hw = (ax0 + ax1) / 2, ax1 - ax0      # hole in the street level over the stairs
for nme, cx, cy, sx, sy in (('GroundW', (-700 + ax0) / 2, 0, 700 + ax0, 1400), ('GroundE', (ax1 + 700) / 2, 0, 700 - ax1, 1400),
                            ('GroundN', hx, (hy + 1.4 + 700) / 2, hw, 700 - (hy + 1.4)), ('GroundS', hx, (hy - 1.4 - 700) / 2, hw, 700 + (hy - 1.4))):
    box(nme, (cx, cy, -0.32), (sx, sy, 0.3), grass, coll=G)          # top at -0.17, just under the society road (-0.14)
box('RoadE', ((163 + 272) / 2, -5.6, -0.17), (272 - 163, 7.2, 0.06), asph, coll=G)          # main street extended to the metro kiosk
box('RoadSW', (-100.0, -73.0, -0.17), (8.0, 134.0, 0.06), asph, coll=G)                     # south road to the station
box('RoadSW2', (-120.0, -5.6, -0.17), (44.0, 7.2, 0.06), asph, coll=G)
box('Plaza', (RAIL_OFF.x - 60, RAIL_OFF.y + 20.5, -0.17), (120.0, 15.0, 0.06), pave, coll=G)
RPZ = 0.495 + 0.84
st = box('COL_P3Ramp', (RAIL_OFF.x - 70, RAIL_OFF.y + 15.2, RPZ / 2 - 0.05), (6.0, 4.6, 0.12), pave, (math.atan2(RPZ, 4.6), 0, 0), coll=G)
st.name = 'P3Ramp'

# open Avir's gate (the game lets you walk in) and drop the society's point lights' bulbs collision-free
for o in list(sc.objects):
    if o.name.startswith(('GateDrive', 'GateWalk')): bpy.data.objects.remove(o, do_unlink=True)

# ---------------- map markers + spawn
empty('SPAWN', (18.6, -4.5, 0.1))                        # on the street in front of Avir's gate
empty('AREA_Avir_Villa', (13.0, 14.0, 0.0)); empty('AREA_Avir_Nagar_Station', RAIL_OFF + Vector((0, 0, 0)))
empty('AREA_Avir_Chowk_Metro', W0 + Vector((x1, 0, z_top)))

# ---------------- materials: keep image textures, bake every procedural base colour to a flat representative colour
def rep_color(sock, depth=0):
    if depth > 6 or not sock.is_linked: return tuple(sock.default_value)[:3] if hasattr(sock, 'default_value') and len(tuple(sock.default_value)) >= 3 else None
    n = sock.links[0].from_node
    if n.type == 'VALTORGB':
        es = n.color_ramp.elements; return tuple(sum(e.color[i] for e in es) / len(es) for i in range(3))
    if n.type == 'TEX_BRICK':
        c1 = tuple(n.inputs['Color1'].default_value)[:3]; mo = tuple(n.inputs['Mortar'].default_value)[:3]
        return tuple(0.55 * mo[i] + 0.45 * c1[i] for i in range(3))
    if n.type in ('MIX', 'MIX_RGB'):
        for key in ('A', 'Color1', 'B', 'Color2'):
            s_ = n.inputs.get(key)
            if s_ is not None:
                c = rep_color(s_, depth + 1)
                if c: return c
    for s_ in n.inputs:
        if s_.type == 'RGBA':
            c = rep_color(s_, depth + 1)
            if c: return c
    return None
n_img = n_flat = n_glass = 0
for m in bpy.data.materials:    # glass_mat (Transparent+Glossy mix, no Principled) -> Principled with alpha so glTF keeps it see-through
    if not m.use_nodes or not m.node_tree: continue
    nodes = m.node_tree.nodes
    if any(n.type == 'BSDF_TRANSPARENT' for n in nodes) and not any(n.type == 'BSDF_PRINCIPLED' for n in nodes):
        tint = next(n for n in nodes if n.type == 'BSDF_TRANSPARENT').inputs['Color'].default_value[:3]
        nodes.clear(); out = nodes.new('ShaderNodeOutputMaterial'); b = nodes.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = 0.04; b.inputs['Alpha'].default_value = 0.22
        m.node_tree.links.new(b.outputs[0], out.inputs[0])
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
        try: m.blend_method = 'BLEND'
        except Exception: pass
        n_glass += 1
print('glass materials converted', n_glass)
for m in bpy.data.materials:
    if not m.use_nodes or not m.node_tree: continue
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: continue
    bc = b.inputs['Base Color']
    if bc.is_linked and bc.links[0].from_node.type == 'TEX_IMAGE': n_img += 1; continue
    if bc.is_linked:
        c = rep_color(bc) or (0.6, 0.6, 0.6)
        for l in list(bc.links): m.node_tree.links.remove(l)
        bc.default_value = (*c, 1); n_flat += 1
    for key in ('Normal', 'Roughness', 'Metallic', 'Emission Strength'):
        s_ = b.inputs.get(key)
        if s_ is not None and s_.is_linked and key != 'Emission Strength':
            for l in list(s_.links): m.node_tree.links.remove(l)
print('materials: image', n_img, 'flattened', n_flat, 'total', len(bpy.data.materials))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'world.blend'))
if '--no-export' in sys.argv: sys.exit(0)
for o in sc.objects: o.select_set(False)
kw = dict(filepath=str(OUT / 'world.glb'), export_format='GLB', export_apply=True, export_animations=False, export_cameras=False,
          export_lights=False, export_extras=False, export_image_format='AUTO', use_visible=True)
for k, v in (('export_draco_mesh_compression_enable', True), ('export_draco_mesh_compression_level', 6), ('export_gpu_instances', True)):
    kw[k] = v
try: bpy.ops.export_scene.gltf(**kw)
except TypeError as e:
    print('exporter option missing:', e); kw.pop('export_gpu_instances', None); bpy.ops.export_scene.gltf(**kw)
print('exported', OUT / 'world.glb', round((OUT / 'world.glb').stat().st_size / 1e6, 1), 'MB')
