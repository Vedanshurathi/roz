#!/usr/bin/env python3
"""Avir's open world for the browser game (Phase 1): the villa + gated society (luxury_villa.py), the "Avir Nagar"
railway station 150 m south and the underground "Avir Chowk" metro at the east end of the main street (transit3d.py),
joined by roads, a metro entrance stairway and one ground. Exports world.glb for three.js (Draco, GPU instancing).

  python3 -I game_world.py <villa.blend> <rail_arrive.blend> <metro_arrive.blend> <out_dir> <game_tex_dir> <district.blend> [--no-export]

Node names the game reads: TRAIN_LA / TRAIN_LP / TRAIN_LT (locals), TRAIN_MT (metro), SPAWN (start), AREA_* (empties
marking the map labels), NOCOL_* (visual only, no collision), COL_* (invisible collision helpers).
Material names keep their kind (pfTiles, corr, ballast, bld*, ...) so the game can swap in procedural textures."""
import math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

VILLA, RAIL, METRO, OUT = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]); OUT.mkdir(parents=True, exist_ok=True)
DISTRICT = next((a for a in sys.argv[5:] if a.endswith('district.blend')), None)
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

# ---------------- metro entrances: stairway from the street down to the island platform (one per station)
# local metro frame: island centre line y=0, stair from x=-31 (platform, z=MPZ) up to x=-13 (z = ground = +11.6)
x0, x1 = -31.0, -13.0; HX0, HX1 = -29.0, -12.5      # HX: opening through the station ceiling and the street (head room)
GTEX = Path(sys.argv[5]) if len(sys.argv) > 5 and not sys.argv[5].startswith('--') else Path(METRO).parent / 'tex'
TEXD = Path(METRO).parent / 'tex'
if not TEXD.exists(): TEXD = GTEX   # fall back to the game texture dir (metro/rail signage live there too)
def sign_mat(name, file):
    sm = bpy.data.materials.new(name); sm.use_nodes = True; nt = sm.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(file)); nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ti.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0; return sm
def sign_plane(name, loc, w, h, m, rot):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops: lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); G.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
HOLES = []
def metro_entrance(W0, metro_objs, tag, sign_file):
    z_top = -W0.z; rise = z_top - MPZ; run = x1 - x0; ang = math.atan2(rise, run)
    step_m = mat('stairStone', (0.62, 0.62, 0.6), 0.7); wall_m = mat('shaftWall', (0.86, 0.87, 0.88), 0.4); blue = mat('wBlueG', (0.08, 0.3, 0.78), 0.35)
    steel = mat('steelG', (0.6, 0.62, 0.65), 0.3, 1.0); n_st = int(rise / 0.17)
    for k in range(n_st):
        t = (k + 0.5) / n_st; box(f'NOCOL_Step{tag}{k}', W0 + Vector((x0 + run * t, 0, MPZ + rise * t - 0.09)), (run / n_st + 0.02, 2.6, 0.18), step_m, coll=G)
    box(f'COL_MetroRamp{tag}', W0 + Vector(((x0 + x1) / 2, 0, MPZ + rise / 2 - 0.02)), (math.hypot(run, rise), 2.6, 0.05), step_m, (0, -ang, 0), coll=G)
    for s in (-1, 1):
        box(f'ShaftWall{tag}{s}', W0 + Vector(((x0 + x1) / 2 + 1, s * 1.45, MPZ + rise / 2 + 1.2)), (run + 2, 0.15, rise + 2.4), wall_m, coll=G)
        box(f'ShaftBand{tag}{s}', W0 + Vector(((x0 + x1) / 2 + 1, s * 1.37, MPZ + rise / 2 + 1.2)), (run + 2, 0.02, 0.3), blue, (0, -ang, 0), coll=G)
        box(f'NOCOL_Rail{tag}{s}', W0 + Vector(((x0 + x1) / 2, s * 1.3, MPZ + rise / 2 + 0.95)), (math.hypot(run, rise), 0.05, 0.05), steel, (0, -ang, 0), coll=G)
    box(f'ShaftRoof{tag}', W0 + Vector(((x0 + x1) / 2 + 4, 0, z_top + 2.6)), (14, 3.4, 0.2), mat('kioskRoof', (0.08, 0.3, 0.78), 0.4), coll=G)
    for sx in (-3, 11):
        for s in (-1, 1): box(f'KioskPost{tag}{sx}{s}', W0 + Vector((x1 + sx - 3, s * 1.55, z_top + 1.3)), (0.15, 0.15, 2.6), steel, coll=G)
    sm = sign_mat(f'kioskSign{tag}', sign_file)
    for s, rz in ((1, 0.0), (-1, math.pi)): sign_plane(f'KioskSign{tag}{s}', W0 + Vector((x1 + 1, 0, z_top + 3.3)), 4.0, 1.0, sm, (math.pi / 2, 0, math.pi / 2 + rz))
    cut = box(f'CUT_Stair{tag}', W0 + Vector(((HX0 + HX1) / 2, 0, 6.0)), (HX1 - HX0, 2.8, 30), step_m); cut.hide_render = True; cut.hide_viewport = True
    for o in list(metro_objs):
        if o.name not in bpy.data.objects or o.type != 'MESH': continue
        base = o.name.split('.')[0]; wl = o.matrix_world.translation - W0
        if base in ('Ceil', 'CeilP') or (o.name.startswith('Lin') and abs(wl.y) < 1.5):
            md = o.modifiers.new('stair', 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        elif o.name.startswith(('MPax', 'Bench', 'Col')) and x0 - 2 < wl.x < x1 + 2 and abs(wl.y) < 1.8:
            bpy.data.objects.remove(o, do_unlink=True)
    HOLES.append((W0.x + HX0, W0.x + HX1, W0.y - 1.4, W0.y + 1.4))
    return W0 + Vector((x1, 0, z_top))
CHOWK_TOP = metro_entrance(METRO_OFF, metro, 'A', TEXD / 'metro_name.png')

# second metro station "Cyber City" (same build, Cyber City signs, no train), a tunnel piece between the two stations
M2_OFF = Vector((620.0, -12.5, -11.6))
metro2 = append(METRO, M2_OFF, 'Metro2', drop=('Cam', 'Tgt', 'Protos', 'Esc', 'MT', 'MPax'))
for o in list(metro2):
    if o.name in bpy.data.objects and o.hide_render: bpy.data.objects.remove(o, do_unlink=True)
metro2 = list(bpy.data.collections['Metro2'].all_objects)
swap = {}      # Cyber City copies of the station-name materials
for o in metro2:
    for slot in getattr(o, 'material_slots', []):
        m = slot.material
        if not m or not m.use_nodes: continue
        if m.name in swap: slot.material = swap[m.name]; continue
        imgs = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and Path(n.image.filepath).name in ('metro_name.png', 'metro_wall.png')]
        if not imgs: continue
        m2 = m.copy(); m2.name = m.name.split('.')[0] + '_cc'; swap[m.name] = m2; slot.material = m2
        for n in m2.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and Path(n.image.filepath).name in ('metro_name.png', 'metro_wall.png'):
                n.image = bpy.data.images.load(str(GTEX / Path(n.image.filepath).name.replace('.png', '_cc.png')))
print('cyber city signs swapped', len(swap))
CYBER_TOP = metro_entrance(M2_OFF, metro2, 'B', GTEX / 'metro_name_cc.png')
tun = bpy.data.materials.get('tunnel') or mat('tunnel', (0.55, 0.55, 0.55), 0.85)
for s in (-1, 1):
    y = METRO_OFF.y + s * 5.6; z = METRO_OFF.z + 2.35
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=2.6, radius2=2.6, depth=60.0)
    bmesh.ops.reverse_faces(bm, faces=bm.faces); me = bpy.data.meshes.new(f'TubeLink{s}'); bm.to_mesh(me); bm.free(); me.materials.append(tun)
    t = bpy.data.objects.new(f'TubeLink{s}', me); G.objects.link(t); t.location = (440.0, y, z); t.rotation_euler = (0, math.pi / 2, 0)
    box(f'MTrackLink{s}', (440.0, y, METRO_OFF.z + 0.1), (60.0, 2.8, 0.2), mat('slab', (0.45, 0.45, 0.44), 0.9), coll=G)
    for side in (-0.84, 0.84): box(f'MRailLink{s}{side}', (440.0, y + side, METRO_OFF.z + 0.41), (60.0, 0.07, 0.13), mat('steelG', (0.6, 0.62, 0.65), 0.3, 1.0), coll=G)

# ---------------- railway extension east + "Cyber City" halt (side platform north of T2)
RPZ = 0.495 + 0.84
ball = bpy.data.materials.get('ballast') or mat('ballast', (0.32, 0.3, 0.28), 0.95); slpm = bpy.data.materials.get('sleeper') or mat('sleeper', (0.55, 0.55, 0.52), 0.85)
railm = mat('railTopG', (0.7, 0.7, 0.72), 0.2, 1.0)
for nm, ly in (('T1', -6.6), ('T2', 6.6), ('T3', 17.0), ('T4', 21.6)):
    y = RAIL_OFF.y + ly; xa, xb = RAIL_OFF.x + 420, 1000.0; L = xb - xa
    box(f'TrkX{nm}Bal', ((xa + xb) / 2, y, 0.1), (L, 3.4, 0.25), ball, coll=G)
    sl = box(f'TrkX{nm}Slp', (xa + 0.3, y, 0.27), (0.26, 2.6, 0.16), slpm, coll=G)
    md = sl.modifiers.new('A', 'ARRAY'); md.count = int(L / 0.65); md.use_relative_offset = False; md.use_constant_offset = True; md.constant_offset_displace = (0.65, 0, 0)
    for side in (-0.84, 0.84): box(f'TrkX{nm}Rail{side}', ((xa + xb) / 2, y + side, 0.43), (L, 0.07, 0.16), railm, coll=G)
pfm = bpy.data.materials.get('pfTop') or mat('pfTop', (0.47, 0.45, 0.42), 0.85); yl = mat('yLineG', (0.98, 0.78, 0.08), 0.6)
hy0, hy1 = RAIL_OFF.y + 6.6 + 1.85, RAIL_OFF.y + 13.0; HX_0, HX_1 = 590.0, 800.0
box('HaltPlatform', ((HX_0 + HX_1) / 2, (hy0 + hy1) / 2, RPZ / 2), (HX_1 - HX_0, hy1 - hy0, RPZ), pfm, coll=G)
box('HaltYLine', ((HX_0 + HX_1) / 2, hy0 + 0.75, RPZ + 0.004), (HX_1 - HX_0, 0.15, 0.008), yl, coll=G)
shed_m = bpy.data.materials.get('corr') or mat('corr', (0.48, 0.53, 0.51), 0.55, 0.4); post = mat('shedPaintG', (0.15, 0.32, 0.28), 0.5, 0.3)
box('HaltShed', (695.0, (hy0 + hy1) / 2, 5.0), (110.0, hy1 - hy0 + 1.0, 0.12), shed_m, (0.06, 0, 0), coll=G)
for k in range(19): box(f'HaltPost{k}', (641.0 + k * 6, hy1 - 0.8, (RPZ + 5.0) / 2), (0.25, 0.25, 5.0 - RPZ), post, coll=G)
nm_m = sign_mat('haltName', GTEX / 'rail_name_cc.png')
for k, x in enumerate((610, 680, 760)):
    for s, rz in ((1, 0.0), (-1, math.pi)): sign_plane(f'HaltName{k}{s}', (x, (hy0 + hy1) / 2, RPZ + 2.6), 3.2, 1.0, nm_m, (math.pi / 2, 0, rz))
    for lx in (-1.5, 1.5): box(f'HaltNameLeg{k}{lx}', (x + lx, (hy0 + hy1) / 2, RPZ + 1.3), (0.08, 0.08, 2.6), mat('legBlackG', (0.05, 0.05, 0.05), 0.5), coll=G)
for k, x in enumerate(range(650, 790, 22)):
    box(f'HaltBench{k}', (x, hy1 - 1.4, RPZ + 0.44), (2.0, 0.46, 0.06), mat('stoneSeat', (0.55, 0.53, 0.5), 0.8), coll=G)
    box(f'HaltBenchB{k}', (x, hy1 - 1.15, RPZ + 0.78), (2.0, 0.05, 0.5), mat('stoneSeat', (0.55, 0.53, 0.5), 0.8), coll=G)

# ---------------- Cyber City district (district.py)
district = append(DISTRICT, Vector((0, 0, 0)), 'District', drop=('NPC_',)) if DISTRICT else []

# ---------------- one ground (with holes over the metro stairs) + roads + station access
grass = mat('groundGrass', (0.16, 0.3, 0.1), 0.95); asph = mat('asphalt', (0.08, 0.085, 0.09), 0.85); pave = mat('paving', (0.45, 0.43, 0.4), 0.85)
gnd = box('Ground', (150.0, 0.0, -0.32), (1700.0, 1400.0, 0.3), grass, coll=G)     # top at -0.17, just under the society road (-0.14)
for k, (ax0, ax1, ay0, ay1) in enumerate(HOLES):
    c = box(f'CUT_Hole{k}', ((ax0 + ax1) / 2, (ay0 + ay1) / 2, -0.3), (ax1 - ax0, ay1 - ay0, 2.0), grass); c.hide_render = True; c.hide_viewport = True
    md = gnd.modifiers.new(f'hole{k}', 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
box('RoadE', ((163 + 470) / 2, -5.6, -0.17), (470 - 163, 7.2, 0.06), asph, coll=G)          # main street east to the metro kiosk + Cyber City
box('RoadSW', (-100.0, -73.0, -0.17), (8.0, 134.0, 0.06), asph, coll=G)                     # south road to the station
box('RoadSW2', (-120.0, -5.6, -0.17), (44.0, 7.2, 0.06), asph, coll=G)
box('Plaza', (RAIL_OFF.x - 60, RAIL_OFF.y + 20.5, -0.17), (120.0, 15.0, 0.06), pave, coll=G)
st = box('COL_P3Ramp', (RAIL_OFF.x - 70, RAIL_OFF.y + 15.2, RPZ / 2 - 0.05), (6.0, 4.6, 0.12), pave, (math.atan2(RPZ, 4.6), 0, 0), coll=G)
st.name = 'P3Ramp'

# ---------------- v4 interactives: gate + front door (animated by the game), Avir's cars (drivable), crowd + benches as data
import json
for o in list(sc.objects):
    if o.name in ('GateDrive', 'GateWalk'): o.name = 'DOOR_' + o.name
door = bpy.data.objects.get('EntryDoor'); pull = bpy.data.objects.get('EntryDoorPull')
if door:
    hinge = bpy.data.objects.new('DOOR_Entry', None); sc.collection.objects.link(hinge); hinge.location = (door.location.x - 0.7, door.location.y, 0.0)
    bpy.context.view_layer.update()
    for o in (door, pull):
        if o: mw = o.matrix_world.copy(); o.parent = hinge; o.matrix_world = mw
    door.rotation_euler = (0, 0, 0)
for old, new in (('Sedan', 'DRIVE_Sedan'), ('SUV4x4', 'DRIVE_SUV')):
    o = bpy.data.objects.get(old)
    if o: o.name = new
bpy.context.view_layer.update()
def three(v): return [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]
crowd, benches = [], []
for o in list(sc.objects):
    if o.type == 'MESH' and o.name.startswith(('RP1', 'RP2a', 'RP2b', 'RP3', 'MPax')):
        crowd.append(three(o.matrix_world.translation) + [round(o.matrix_world.to_euler().z, 3)]); bpy.data.objects.remove(o, do_unlink=True)
import re as _re
for o in sc.objects:
    if o.type == 'MESH' and (_re.match(r'^(BenchA|BenchB|RBenchA|RBenchB)\d+S(\.\d+)?$', o.name) or _re.match(r'^(BenchS|HaltBench)\d+$', o.name)):
        mw = o.matrix_world; c = mw.translation; top = c.z + 0.03
        benches.append([round(c.x, 3), round(top, 3), round(-c.y, 3), round(mw.to_euler().z, 3)])
json.dump({'crowd': crowd, 'benches': benches}, open(OUT / 'gameplay.json', 'w'))
print('crowd', len(crowd), 'benches', len(benches))

# ---------------- map markers + spawn + stops (the game reads these)
empty('SPAWN', (18.6, -4.5, 0.1))                        # on the street in front of Avir's gate
empty('AREA_Avir_Villa', (13.0, 14.0, 0.0)); empty('AREA_Avir_Nagar_Station', RAIL_OFF + Vector((0, 0, 0)))
empty('AREA_Avir_Chowk_Metro', CHOWK_TOP); empty('AREA_Cyber_City_Metro', CYBER_TOP); empty('AREA_Cyber_City', (640.0, -5.6, 0.0))
empty('AREA_Cyber_City_Halt', (700.0, (hy0 + hy1) / 2, RPZ))
for key, (dx, dy) in (('roz', (520, 22)), ('unf', (575, 22)), ('nova', (705, 23)), ('bai', (765, 22)), ('sky', (530, -36)), ('ganga', (760, -36))):
    empty(f'AREA_co_{key}', (dx, dy, 0.0))
chai = bpy.data.objects.get('ChaiBox')
if chai: empty('AREA_chai_station', chai.matrix_world.translation.copy())
empty('DRIVESPOT_auto', (RAIL_OFF.x - 40, RAIL_OFF.y + 22, 0.0))
for k in range(8): empty(f'AREA_shop_{k}', (640 + (-1 if k % 2 == 0 else 1) * 12.5, -30 - (k // 2) * 9.0, 0.0))
# platform-side alighting points (front-of-train x where it stops; the game puts Avir on the platform beside the doors)
# (beside the middle of the train: the local trails 185 m behind its front towards -x, the metro 87 m towards +x)
empty('STOP_LP_Avir_Nagar', (RAIL_OFF.x + 89 - 80, RAIL_OFF.y + 4.0, RPZ)); empty('STOP_LP_Cyber_City', (790.0 - 80, (hy0 + hy1) / 2, RPZ))
empty('STOP_MT_Cyber_City', (M2_OFF.x - 20 + 40, M2_OFF.y - 3.0, -11.6 + MPZ)); empty('STOP_MT_Avir_Chowk', (METRO_OFF.x - 20 + 40, METRO_OFF.y - 3.0, -11.6 + MPZ))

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
# NOTE: the game's three.js GLTFLoader has no DRACOLoader, so Draco is left OFF (the loader does support EXT_mesh_gpu_instancing).
for k, v in (('export_gpu_instances', True),):
    kw[k] = v
try: bpy.ops.export_scene.gltf(**kw)
except TypeError as e:
    print('exporter option missing:', e); kw.pop('export_gpu_instances', None); bpy.ops.export_scene.gltf(**kw)
print('exported', OUT / 'world.glb', round((OUT / 'world.glb').stat().st_size / 1e6, 1), 'MB')
