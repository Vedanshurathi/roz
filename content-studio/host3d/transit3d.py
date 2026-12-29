#!/usr/bin/env python3
"""Avir's world: an underground METRO station ("अविर चौक / Avir Chowk") and a busy suburban RAILWAY station
("अविर नगर / AVIR NAGAR"), with a metro train, a suburban local (EMU), a crowd, signs and city around — original designs,
built from primitives in bpy (Cycles CPU). Learned from the owner's two reference reels (a 3D metro-tunnel explainer and a
crowded local-train station): white tiled metro box with a blue band, linear ceiling lights, yellow tactile strip, tunnel
portals; island platforms with butterfly sheds, foot overbridge, overhead wires, yellow name boards, crowds at the doors.

  python3 -I transit3d.py build <scene> <work> --tex <tex_dir>        -> <work>/<scene>.blend
  python3 -I transit3d.py render <scene> <work> [--w 1080] [--aspect 9:16|16:9] [--samples 8] [--frames a:b] [--stills 1,4]
  python3 -I transit3d.py plates <world> <work> --tex <tex_dir> [--w 1080] [--land] [--samples 32]   # Avir seated on a bench
Scenes: metro_arrive (train leaves the tunnel and stops), metro_walk (dolly down the platform), rail_aerial (crane over the
station as a local pulls in), rail_arrive (platform level, crowd at the edge, local arrives).  Worlds for plates: metro, rail.
Sign textures: transit_signs.py <tex_dir>."""
import sys, json, math, random, time
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

SCENES = {'metro_arrive': 8, 'metro_walk': 8, 'rail_aerial': 9, 'rail_arrive': 9}
MODE, SCN, WORK = sys.argv[1], sys.argv[2], Path(sys.argv[3]); WORK.mkdir(parents=True, exist_ok=True)
FPS = 24
def opt(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
TEX = Path(opt('--tex', WORK / 'tex'))

if MODE == 'render':
    bpy.ops.wm.open_mainfile(filepath=str(WORK / f'{SCN}.blend')); sc = bpy.context.scene; W = int(opt('--w', '1080'))
    a, b = (int(x) for x in opt('--aspect', sc.get('aspect', '9:16')).split(':'))
    sc.render.resolution_x = W; sc.render.resolution_y = W * b // a; sc.cycles.samples = int(opt('--samples', '8'))
    sc.cycles.use_denoising = True; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'FAST'
    cam = sc.camera.data
    if a < b: cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
    else: cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36
    st_ = opt('--stills'); tag = f'{SCN}_{a}x{b}'
    if st_: frames = [int(round(float(x) * FPS)) for x in st_.split(',')]
    else:
        fa, fb = (int(x) for x in opt('--frames', f'{sc.frame_start}:{sc.frame_end + 1}').split(':')); frames = range(fa, min(fb, sc.frame_end + 1))
    out = WORK / (f'{tag}_stills' if st_ else f'{tag}_frames'); out.mkdir(exist_ok=True)
    for f in frames:
        p = out / f'f{f:05d}.png'
        if p.exists() and not st_: continue
        sc.frame_set(f); sc.render.filepath = str(p) + '.tmp.png'; t1 = time.time(); bpy.ops.render.render(write_still=True)
        Path(str(p) + '.tmp.png').rename(p); print('frame', f, round(time.time() - t1, 1), flush=True)
    sys.exit(0)

# ------------------------------------------------------------------ helpers
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS; R = random.Random(7)
def F(t): return int(round(t * FPS))
MATS = {}
def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0.0, coat=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    MATS[name] = m; return m
def emis(name, col, s=4.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = s
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); MATS[name] = m; return m
def img_mat(name, path, emit=0.0, rough=0.5):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(path)); ti.extension = 'CLIP'
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if emit: nt.links.new(ti.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m
def noise_mat(name, c1, c2, scale=8.0, rough=0.6, bump=0.0, detail=6.0, metal=0.0):
    """Two-tone procedural surface (granite, concrete, ballast, rust) with optional bump."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.65
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bump:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    MATS[name] = m; return m
def stripes_mat(name, c1, c2, axis='x', scale=10.0, rough=0.5, bump=0.0, metal=0.0):
    """Wave stripes (corrugated sheet, tiles, louvres)."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale
    w.bands_direction = axis.upper(); nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(w.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bump:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; nt.links.new(w.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    MATS[name] = m; return m
def windows_mat(name, wall, glass=(0.08, 0.1, 0.13), sx=3.0, sz=3.2, lit=0.0):
    """Building facade: wall colour with a grid of dark (optionally lit) windows, via a brick texture in object space."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sp.outputs['X'], ad.inputs[0]); nt.links.new(sp.outputs['Y'], ad.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ad.outputs[0], cb.inputs['X']); nt.links.new(sp.outputs['Z'], cb.inputs['Y'])   # facade (along x or y, z)
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / sx, 1 / sz, 1); nt.links.new(cb.outputs[0], mp.inputs['Vector'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.32
    br.inputs['Mortar Smooth'].default_value = 0.0; br.offset = 0.0; br.squash = 1.0
    br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    br.inputs['Color1'].default_value = (*glass, 1); br.inputs['Color2'].default_value = (*glass, 1); br.inputs['Mortar'].default_value = (*wall, 1)
    nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    gm = nt.nodes.new('ShaderNodeNewGeometry'); gs = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(gm.outputs['Normal'], gs.inputs[0])
    ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(gs.outputs['Z'], ab.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(ab.outputs[0], mx.inputs['Factor'])
    nt.links.new(br.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (*wall, 1)            # roofs: plain wall colour
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6
    if lit:
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(br.outputs['Fac'], inv.inputs[1])
        b.inputs['Emission Color'].default_value = (1.0, 0.82, 0.55, 1); nt.links.new(inv.outputs[0], b.inputs['Emission Strength'])
    MATS[name] = m; return m
def obj(n, me, m=None, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.location = loc
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def _mk(n, bm, loc, rot, scale, m, parent, smooth=False):
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = scale
    if m: me.materials.append(m)
    if parent: o.parent = parent
    return o
def box(n, loc, size, m, rot=(0, 0, 0), parent=None, bev=0.0):
    """Unit cube scaled to size (built with bmesh: much faster than bpy.ops when there are thousands of parts)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts)   # size baked: textures + bevels in metres
    o = _mk(n, bm, loc, rot, (1, 1, 1), m, parent, smooth=bool(bev))
    if bev: md = o.modifiers.new('B', 'BEVEL'); md.width = bev; md.segments = 3; md.limit_method = 'ANGLE'
    return o
def cyl(n, loc, r, d, m, rot=(0, 0, 0), v=24, parent=None, fill='NGON'):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=(fill != 'NOTHING'), segments=v, radius1=r, radius2=r, depth=d)
    o = _mk(n, bm, loc, rot, (1, 1, 1), m, parent, smooth=v >= 16)
    if v >= 16:
        for p in o.data.polygons:
            if abs(p.normal.z) > 0.99: p.use_smooth = False
    return o
def sph(n, loc, r, m, parent=None, seg=16, scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=r)
    return _mk(n, bm, loc, (0, 0, 0), scale, m, parent, smooth=True)
def plane(n, loc, size, m, rot=(0, 0, 0), parent=None):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops: lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
    bmesh.ops.scale(bm, vec=(*size, 1), verts=bm.verts)
    return _mk(n, bm, loc, rot, (1, 1, 1), m, parent)
def arr(o, count, offset):
    md = o.modifiers.new('A', 'ARRAY'); md.count = count; md.use_relative_offset = False; md.use_constant_offset = True
    md.constant_offset_displace = tuple(v / (o.scale[i] or 1) for i, v in enumerate(offset)); return o   # offset is in scaled local space
def empty(n, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(n, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
def area(n, loc, tgt, energy, size, col=(1, 1, 1), sy=None):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = energy; l.color = col
    if sy: l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy
    else: l.size = size
    o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def join(objs, name):
    """Apply modifiers + transforms of objs and join them into one multi-material mesh (bpy.ops; used for a few dozen
    templates only: commuter prototypes and one mesh per train-car variant)."""
    for o in objs:
        for md in list(o.modifiers):
            with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=md.name)
    for o in objs: o.parent = None if o.parent is None else o.parent
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; return o
def kloc(o, t, p): o.location = p; o.keyframe_insert('location', frame=F(t))
def cam_rig(lens):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 1200
    cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    tg = bpy.data.objects.new('Tgt', None); sc.collection.objects.link(tg)
    c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    def key(t, cp, tp): kloc(cam, t, cp); kloc(tg, t, tp)
    return key, cam, tg
def world_sky(top, horizon, strength=1.0, sun_dir=None):
    """Physical sky if this Blender has one, else a flat colour (underground scenes pass strength 0)."""
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    bg.inputs['Color'].default_value = (*horizon, 1); bg.inputs['Strength'].default_value = strength
    if strength <= 0: return
    sk = nt.nodes.new('ShaderNodeTexSky')
    for t in ('MULTIPLE_SCATTERING', 'SINGLE_SCATTERING', 'NISHITA', 'HOSEK_WILKIE', 'PREETHAM'):
        try: sk.sky_type = t; break
        except Exception: pass
    try: sk.sun_elevation = math.radians(42); sk.sun_rotation = math.radians(140)
    except Exception: pass
    try: sk.sun_disc = False
    except Exception: pass
    nt.links.new(sk.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.35 * strength
def drive(o, t0, t1, x0, x1, ease='out', y=None, z=None):
    """Per-frame x keys: 'out' = constant deceleration to a stop at x1, 'in' = accelerate from x0, 'lin' = constant."""
    y = o.location.y if y is None else y; z = o.location.z if z is None else z
    for f in range(F(t0), F(t1) + 1):
        u = (f / FPS - t0) / max(1e-6, t1 - t0)
        k = 1 - (1 - u) ** 2 if ease == 'out' else (u * u if ease == 'in' else u)
        o.location = (x0 + (x1 - x0) * k, y, z); o.keyframe_insert('location', frame=f)
def finish(f0, f1, aspect='9:16', exposure=0.0):
    sc.frame_start, sc.frame_end = f0, f1; sc['aspect'] = aspect
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 4; sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exposure
    sc.render.use_persistent_data = True
    for m_ in bpy.data.materials: m_.cycles.emission_sampling = 'NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / f'{SCN}.blend')); print('built', SCN, f0, f1, len(sc.objects), 'objects')


# ------------------------------------------------------------------ shared parts
PAINT_W = mat('paintW', (0.86, 0.88, 0.9), 0.28, 0.0, coat=0.6)
STEEL = mat('steel', (0.55, 0.57, 0.6), 0.32, 1.0)
DARK = mat('dark', (0.035, 0.037, 0.04), 0.5, 0.2)
RUBBER = mat('rubber', (0.02, 0.02, 0.02), 0.8)
GLASS = mat('glassDark', (0.015, 0.02, 0.025), 0.05, 0.0, coat=1.0)
WARM_IN = emis('interior', (1.0, 0.93, 0.8), 1.4)
HEAD = emis('headlight', (1.0, 0.97, 0.9), 40.0)
TAIL = emis('taillight', (1.0, 0.05, 0.03), 12.0)

def track(n, x0, x1, y, z=0.0, ballast=True, slab=False):
    """Broad-gauge style track: ballast bed (or concrete slab), concrete sleepers every 0.65 m, two rails."""
    L = x1 - x0; g = empty(n, (0, 0, 0))
    if ballast:
        bm = noise_mat('ballast', (0.22, 0.21, 0.19), (0.42, 0.4, 0.37), 60.0, 0.95, 0.6, 3.0)
        box(n + 'Bal', ((x0 + x1) / 2, y, z + 0.1), (L, 3.4, 0.25), bm, parent=g)
        box(n + 'BalS', ((x0 + x1) / 2, y, z - 0.05), (L, 4.4, 0.2), bm, parent=g)
    if slab:
        box(n + 'Slab', ((x0 + x1) / 2, y, z + 0.1), (L, 2.8, 0.2), noise_mat('slab', (0.42, 0.42, 0.42), (0.55, 0.55, 0.54), 3.0, 0.9, 0.2), parent=g)
    slp = noise_mat('sleeper', (0.5, 0.5, 0.48), (0.62, 0.61, 0.58), 12.0, 0.85, 0.3)
    n_s = int(L / 0.65); s = box(n + 'Slp', (x0 + 0.3, y, z + 0.27), (0.26, 2.6, 0.16), slp, parent=g); arr(s, n_s, (0.65, 0, 0))
    for side in (-0.84, 0.84):
        box(n + f'Rail{side}', ((x0 + x1) / 2, y + side, z + 0.41), (L, 0.07, 0.13), STEEL, parent=g)
        box(n + f'RailH{side}', ((x0 + x1) / 2, y + side, z + 0.48), (L, 0.075, 0.03), mat('railTop', (0.78, 0.78, 0.8), 0.18, 1.0), parent=g)
    return g
RAIL_TOP = 0.495

def person(n, loc, rotz, palette, female=False, h=1.68, pose=0):
    """Low-poly commuter (stylised, like the reference game crowd): shoes, legs, tapered torso, arms apart from the body,
    hands, head + hair; kurta + dupatta for women; optional backpack. Joined into one mesh."""
    skin = mat(f'skin{palette[0]}', [(0.5, 0.32, 0.21), (0.4, 0.25, 0.16), (0.6, 0.41, 0.28), (0.33, 0.21, 0.14)][palette[0]], 0.5)
    top = mat(f'top{palette[1]}', palette[2], 0.7); bot = mat(f'bot{palette[3]}', palette[4], 0.8)
    hair = mat('hair', (0.02, 0.018, 0.016), 0.55); s = h / 1.7; P = []
    for sx in (-0.1, 0.1):
        P.append(box('sh', (sx * s, -0.04 * s, 0.035 * s), (0.1 * s, 0.25 * s, 0.07 * s), DARK, bev=0.02))
        P.append(cyl('l', (sx * s, 0, 0.45 * s), 0.08 * s, 0.82 * s, bot if not female else bot, v=10))
    if female:
        k = cyl('k', (0, 0, 1.02 * s), 0.2 * s, 0.78 * s, top, v=14); k.scale = (1.0, 0.75, 1.0); P.append(k)
        d = box('d', (0.04 * s, -0.12 * s, 1.18 * s), (0.42 * s, 0.03 * s, 0.32 * s), bot, rot=(0, 0.5, 0)); P.append(d)
    else:
        t = cyl('t', (0, 0, 1.12 * s), 0.23 * s, 0.56 * s, top, v=14); t.scale = (1.0, 0.62, 1.0); P.append(t)
        P.append(cyl('hip', (0, 0, 0.86 * s), 0.2 * s, 0.12 * s, bot, v=14))
    for sx in (-1, 1):
        lift = 0.0
        ax = sx * 0.3 * s; a = cyl('a', (ax, 0, 1.13 * s), 0.05 * s, 0.56 * s, top, rot=(0, sx * 0.08, 0), v=10)
        if lift: a.location = (ax, -0.18 * s, 1.3 * s)
        P.append(a)
        P.append(sph('hd', (ax + sx * 0.01, -0.36 * s if lift else 0, (1.5 if lift else 0.82) * s), 0.05 * s, skin, seg=8))
    P.append(cyl('n', (0, 0, 1.44 * s), 0.05 * s, 0.1 * s, skin, v=10))
    P.append(sph('h', (0, 0, 1.57 * s), 0.105 * s, skin, seg=14, scale=(0.95, 1.0, 1.15)))
    P.append(sph('hr', (0, 0.015 * s, 1.61 * s), 0.11 * s, hair, seg=14, scale=(1.0, 1.05, 0.95 if not female else 1.08)))
    if female: P.append(sph('bun', (0, 0.11 * s, 1.57 * s), 0.06 * s, hair, seg=10))
    if pose == 2: P.append(box('bag', (0, 0.17 * s, 1.12 * s), (0.3 * s, 0.14 * s, 0.4 * s), mat(f'bag{palette[1] % 3}', [(0.1, 0.12, 0.2), (0.35, 0.1, 0.08), (0.12, 0.25, 0.15)][palette[1] % 3], 0.7), bev=0.03))
    o = join(P, n); o.location = loc; o.rotation_euler = (0, 0, rotz); return o
TOPS = [(0.7, 0.1, 0.12), (0.12, 0.28, 0.6), (0.9, 0.88, 0.82), (0.12, 0.42, 0.28), (0.95, 0.55, 0.08), (0.45, 0.16, 0.5), (0.85, 0.85, 0.85),
        (0.18, 0.18, 0.2), (0.88, 0.32, 0.45), (0.25, 0.55, 0.72), (0.55, 0.38, 0.22), (0.95, 0.85, 0.3)]
BOTS = [(0.09, 0.13, 0.26), (0.06, 0.06, 0.07), (0.3, 0.3, 0.32), (0.5, 0.44, 0.34), (0.12, 0.17, 0.3), (0.8, 0.75, 0.68), (0.07, 0.1, 0.18)]
PROTOS = []
def crowd_protos(k=14):
    if PROTOS: return PROTOS
    hide = empty('Protos', (0, 0, -500))
    for i in range(k):
        pal = (i % 4, i % len(TOPS), TOPS[(i * 5) % len(TOPS)], i % len(BOTS), BOTS[(i * 3) % len(BOTS)])
        p = person(f'Proto{i}', (0, 0, -500), 0, pal, female=(i % 3 == 1), h=R.uniform(1.55, 1.78), pose=i % 3)
        p.hide_render = True; p.hide_viewport = True; PROTOS.append(p)
    return PROTOS
def crowd(n, region, count, facing=None, avoid=()):
    """Scatter linked copies of the prototypes inside region (x0, x1, y0, y1, z); facing: angle or None for random."""
    ps = crowd_protos(); x0, x1, y0, y1, z = region; out = []
    for i in range(count):
        for _ in range(20):
            x, y = R.uniform(x0, x1), R.uniform(y0, y1)
            if all((x - ax) ** 2 + (y - ay) ** 2 > ar ** 2 for ax, ay, ar in avoid) and all((x - o.location.x) ** 2 + (y - o.location.y) ** 2 > 0.36 for o in out): break
        p = R.choice(ps); o = bpy.data.objects.new(f'{n}{i}', p.data); sc.collection.objects.link(o)
        o.location = (x, y, z); o.rotation_euler = (0, 0, (facing if facing is not None else R.uniform(0, 6.283)) + R.uniform(-0.5, 0.5)); out.append(o)
    return out

def bench(n, loc, rotz, m_seat, m_leg=STEEL):
    """Platform bench (seat top 0.47 m, back rest), facing local -y."""
    g = empty(n, loc); g.rotation_euler = (0, 0, rotz)
    box(n + 'S', (0, 0, 0.44), (2.0, 0.46, 0.06), m_seat, parent=g, bev=0.015)
    box(n + 'B', (0, 0.26, 0.78), (2.0, 0.05, 0.5), m_seat, parent=g, bev=0.015)
    for sx in (-0.85, 0.85):
        box(n + 'L', (sx, 0.02, 0.22), (0.06, 0.42, 0.44), m_leg, parent=g); box(n + 'Lb', (sx, 0.24, 0.6), (0.06, 0.05, 0.75), m_leg, parent=g)
    return g


# ------------------------------------------------------------------ METRO: underground station "Avir Chowk"
# x along the platform, island platform y -4..4 (top z 1.1), tracks at y = +-5.6, track walls at y = +-7.9, ceiling z 5.6.
MX = 48.0; MPZ = 0.495 + 1.1   # platform 1.1 m above rail top
def metro_train(n, cars=4):
    """Metro train: white stainless body, blue band, dark window band with lit interior, plug doors, sloped cab front.
    Origin = front coupler at rail height on the track centre line; cars extend towards -x."""
    g = empty(n); L = 21.0; W_ = 2.9; blue = mat('mBlue', (0.08, 0.28, 0.75), 0.3, 0.1, coat=0.6)
    door = mat('mDoor', (0.8, 0.82, 0.85), 0.3, 0.3)
    route = img_mat('mRoute', TEX / 'metro_route.png', 6.0); num = img_mat('mNum', TEX / 'metro_door.png', 0.0, 0.4)
    variants = {}
    for c in range(cars):
        cx_real = -L / 2 - c * (L + 0.8); key_ = 'end' if c == cars - 1 else 'mid'
        if key_ in variants: obj(f'{n}Car{c}', variants[key_], None, (cx_real, 0, 0), g); continue
        cx = 0.0; before = set(sc.objects)
        body = box(f'{n}Body{c}', (cx, 0, 2.35), (L, W_, 3.2), PAINT_W, parent=g, bev=0.18)
        box(f'{n}Roof{c}', (cx, 0, 3.96), (L - 1.6, W_ - 1.0, 0.06), mat('roofG', (0.6, 0.62, 0.64), 0.5, 0.4), parent=g, bev=0.04)
        for k in range(2): box(f'{n}AC{c}{k}', (cx - 5 + 10 * k, 0, 4.1), (3.2, 1.6, 0.25), mat('roofG', (0.6, 0.62, 0.64), 0.5, 0.4), parent=g, bev=0.05)
        for side in (-1, 1):
            y = side * (W_ / 2 + 0.003)
            box(f'{n}Win{c}{side}', (cx, y, 2.62), (L - 1.4, 0.02, 0.9), GLASS, parent=g)
            box(f'{n}Lit{c}{side}', (cx, side * (W_ / 2 - 0.05), 2.62), (L - 1.6, 0.02, 0.8), WARM_IN, parent=g)
            box(f'{n}Blue{c}{side}', (cx, y * 1.001, 1.95), (L - 0.4, 0.02, 0.16), blue, parent=g)
            box(f'{n}Blue2{c}{side}', (cx, y * 1.001, 3.2), (L - 0.4, 0.02, 0.06), blue, parent=g)
            for d in range(4):      # a dark doorway recess baked into the body; the sliding door panel is a separate object (below)
                dx = cx - L / 2 + 2.6 + d * 5.27
                box(f'{n}Dway{c}{side}{d}', (dx, side * (W_ / 2 - 0.03), 2.05), (1.5, 0.02, 2.05), mat('mDoorway', (0.06, 0.07, 0.09), 0.6), parent=g)
            plane(f'{n}No{c}{side}', (cx + L / 2 - 1.2, y * 1.008, 1.55), (0.42, 0.42), num, rot=(math.pi / 2, 0, 0 if side < 0 else math.pi), parent=g)
        for bx in (cx - L / 2 + 3.2, cx + L / 2 - 3.2):
            box(f'{n}Bog{c}{bx}', (bx, 0, 0.55), (2.6, 2.2, 0.45), DARK, parent=g)
            for wx in (-0.9, 0.9):
                for wy in (-0.84, 0.84): cyl(f'{n}Wh', (bx + wx, wy, 0.43), 0.43, 0.12, STEEL, rot=(math.pi / 2, 0, 0), v=20, parent=g)
        box(f'{n}Skirt{c}', (cx, 0, 0.82), (L - 7.5, 2.5, 0.35), DARK, parent=g)
        if c < cars - 1: box(f'{n}Gang{c}', (cx - L / 2 - 0.4, 0, 2.3), (1.0, 2.2, 2.6), RUBBER, parent=g)
        new = [o for o in sc.objects if o not in before and o.type == 'MESH']
        car = join(new, f'{n}Car{c}'); variants[key_] = car.data; car.parent = g; car.location = (cx_real, 0, 0)
    # plug doors as SEPARATE sliding objects (the game slides them open while the metro dwells at a platform)
    for c in range(cars):
        cxr = -L / 2 - c * (L + 0.8)
        for side in (-1, 1):
            y = side * (W_ / 2 + 0.012); S = 'L' if side < 0 else 'R'
            for d in range(4):
                dx = cxr - L / 2 + 2.6 + d * 5.27
                box(f'{n}Door{c}{S}{d}a', (dx, y, 2.05), (1.42, 0.03, 2.0), door, parent=g)
                box(f'{n}Door{c}{S}{d}b', (dx, y * 1.001, 2.45), (1.0, 0.03, 0.85), GLASS, parent=g)
                box(f'{n}Door{c}{S}{d}c', (dx - 0.71, y * 1.002, 2.05), (0.05, 0.03, 2.0), DARK, parent=g)
    # cab front (car 0, +x end): black glass mask over the upper half, headlights low at the corners, route display
    fx = 0.0
    box(f'{n}Mask', (fx + 0.01, 0, 3.0), (0.06, W_ - 0.35, 1.45), GLASS, parent=g, bev=0.08)
    plane(f'{n}Route', (fx + 0.05, 0, 3.5), (1.0, 0.3), route, rot=(math.pi / 2, 0, math.pi / 2), parent=g)
    for sy in (-0.95, 0.95):
        box(f'{n}HL{sy}', (fx + 0.02, sy, 1.62), (0.06, 0.4, 0.16), HEAD, parent=g, bev=0.03)
        box(f'{n}TL{sy}', (fx + 0.02, sy * 0.95, 1.38), (0.06, 0.22, 0.07), mat('tlOff', (0.25, 0.02, 0.02), 0.3), parent=g)
    box(f'{n}BlueF', (fx + 0.01, 0, 2.0), (0.04, W_ - 0.25, 0.16), blue, parent=g)
    plane(f'{n}NoF', (fx + 0.04, 0, 1.25), (0.42, 0.42), num, rot=(math.pi / 2, 0, math.pi / 2), parent=g)
    box(f'{n}Coup', (fx + 0.3, 0, 0.95), (0.6, 0.3, 0.25), DARK, parent=g)
    return g

def build_metro():
    world_sky((0, 0, 0), (0, 0, 0), 0.0)
    floor = bpy.data.materials.new('pfTiles'); floor.use_nodes = True; nt = floor.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 0.6; br.inputs['Row Height'].default_value = 0.6; br.inputs['Mortar Size'].default_value = 0.006
    br.inputs['Color1'].default_value = (0.62, 0.62, 0.6, 1); br.inputs['Color2'].default_value = (0.7, 0.7, 0.68, 1); br.inputs['Mortar'].default_value = (0.4, 0.4, 0.4, 1)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.22
    wall = stripes_mat('wallTile', (0.86, 0.87, 0.88), (0.92, 0.93, 0.94), 'x', 0.9, 0.3)
    blue = mat('wBlue', (0.08, 0.3, 0.78), 0.35)
    ceil = stripes_mat('ceil', (0.8, 0.81, 0.82), (0.9, 0.9, 0.91), 'y', 1.2, 0.6)
    tact = stripes_mat('tactile', (0.85, 0.65, 0.12), (0.95, 0.78, 0.2), 'y', 6.0, 0.6, 0.4)
    L = 2 * MX
    # platform + edges
    box('Plat', (0, 0, MPZ / 2), (L, 8.0, MPZ), floor)
    for s in (-1, 1):
        box(f'Tact{s}', (0, s * 3.3, MPZ + 0.003), (L, 0.6, 0.006), tact)
        box(f'Edge{s}', (0, s * 3.93, MPZ + 0.004), (L, 0.14, 0.008), mat('edgeW', (0.95, 0.95, 0.95), 0.4))
        box(f'EdgeF{s}', (0, s * 3.98, MPZ / 2), (L, 0.06, MPZ), mat('edgeG', (0.35, 0.36, 0.38), 0.5))
        box(f'Wall{s}', (0, s * 7.95, 0.75), (L, 0.2, 1.5), wall)                     # low track-side parapet (was a full tiled wall)
        box(f'WBand{s}', (0, s * 7.84, 1.4), (L, 0.02, 0.18), blue)
        box(f'WSkirt{s}', (0, s * 7.84, 0.25), (L, 0.02, 0.5), mat('wSkirt', (0.25, 0.27, 0.3), 0.6))
        box(f'TunWall{s}', (0, s * 11.5, 2.9), (L, 0.25, 5.4), mat('tunWall', (0.28, 0.29, 0.31), 0.85))   # dark tunnel wall set back, so the track is open and the train reads clearly
        track(f'Trk{s}', -MX - 120, MX + 120, s * 5.6, 0.0, ballast=False, slab=True)
        box(f'Bed{s}', (0, s * 5.95, -0.05), (L + 240, 4.0, 0.1), noise_mat('bed', (0.3, 0.3, 0.3), (0.4, 0.4, 0.39), 4.0, 0.9))
        for k in range(7):      # wall roundels + name panels between them
            x = -36 + k * 12
            plane(f'Roundel{s}{k}', (x, s * 11.36, 3.4), (2.8, 1.4), img_mat('mWall', TEX / 'metro_wall.png', 0.8), rot=(math.pi / 2, 0, 0 if s > 0 else math.pi))
    box('Ceil', (0, 0, 6.3), (L, 24.4, 0.2), ceil)
    for s in (-1, 1): box(f'Soffit{s}', (0, s * 8.0, 5.9), (L, 7.2, 0.04), ceil)
    box('CeilP', (0, 0, 5.6), (L, 8.2, 0.08), ceil)
    for k in range(5):          # linear lights
        y = -3.2 + k * 1.6
        box(f'Lin{k}', (0, y, 5.55), (L - 2, 0.12, 0.04), emis('lin', (1.0, 0.98, 0.95), 9.0))
    for s in (-1, 1): box(f'LinT{s}', (0, s * 6.6, 5.86), (L - 2, 0.12, 0.04), emis('lin', (1.0, 0.98, 0.95), 9.0))
    # end walls with circular tunnel portals, tunnel tubes beyond
    tun = stripes_mat('tunnel', (0.5, 0.5, 0.5), (0.62, 0.62, 0.61), 'x', 0.7, 0.85)
    for e in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new(f'End{e}'); bm.to_mesh(me); bm.free()
        end = obj(f'End{e}', me, wall, (e * (MX + 0.15), 0, 3.0)); end.scale = (0.3, 16.0, 6.4)
        for s in (-1, 1):
            cut = cyl(f'Cut{e}{s}', (e * (MX + 0.15), s * 5.6, 2.35), 2.55, 2.0, None, rot=(0, math.pi / 2, 0), v=48)
            md = end.modifiers.new('cut', 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; cut.hide_render = True; cut.hide_viewport = True
            t = cyl(f'Tube{e}{s}', (e * (MX + 60.3), s * 5.6, 2.35), 2.6, 120, tun, rot=(0, math.pi / 2, 0), v=48, fill='NOTHING')
            t.data.polygons.foreach_set('use_smooth', [True] * len(t.data.polygons)); bpy.context.view_layer.objects.active = t
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
            for k in range(18): box(f'TL{e}{s}{k}', (e * (MX + 4 + k * 6), s * 5.6 + s * 2.1, 3.6), (0.8, 0.06, 0.06), emis('tunL', (1, 0.95, 0.85), 6.0))
    # columns + hanging signs + benches on the island
    col = mat('colW', (0.9, 0.9, 0.9), 0.3)
    for k in range(9):
        x = -40 + k * 10
        for s in (-1, 1):
            box(f'Col{k}{s}', (x, s * 1.6, 3.35), (0.7, 0.7, 4.5), col, bev=0.04)
            box(f'ColB{k}{s}', (x, s * 1.6, 3.2), (0.72, 0.72, 0.35), blue)
        if k % 2 == 0:
            g = empty(f'Hang{k}', (x + 5, 0, 4.7))
            for s in (-1, 1): plane(f'HangP{k}{s}', (0, s * 0.03, 0), (2.4, 0.6), img_mat('mName', TEX / 'metro_name.png', 1.2), rot=(math.pi / 2, 0, 0 if s < 0 else math.pi), parent=g)
            box(f'HangR{k}', (0, 0, 0.55), (0.04, 0.04, 0.6), STEEL, parent=g)
        else:
            g = empty(f'Next{k}', (x + 5, 0, 4.75))
            for s in (-1, 1): plane(f'NextP{k}{s}', (0, s * 0.03, 0), (1.9, 0.36), img_mat('mNext', TEX / 'metro_next.png', 3.0), rot=(math.pi / 2, 0, 0 if s < 0 else math.pi), parent=g)
        seat = mat('benchS', (0.62, 0.64, 0.68), 0.25, 0.9)
        if k < 8: bench(f'BenchA{k}', (x + 5, -0.45, MPZ), 0, seat); bench(f'BenchB{k}', (x + 5, 0.45, MPZ), math.pi, seat)
    # escalator well (centre of the island)
    esc = mat('escSteel', (0.45, 0.47, 0.5), 0.3, 0.9)
    g = empty('Esc', (-14.0, 0, MPZ))
    for s in (-0.75, 0.75):
        e_ = box(f'EscB{s}', (0, s, 2.4), (11.0, 1.1, 0.15), esc, parent=g); e_.rotation_euler = (0, -0.52, 0)
        gl = box(f'EscG{s}', (0, s + 0.6 * (1 if s > 0 else -1), 3.0), (11.0, 0.03, 0.9), mat('glassC', (0.8, 0.9, 0.95), 0.05, 0.0), parent=g); gl.rotation_euler = (0, -0.52, 0)
    box('EscFrame', (-14.0, 0, MPZ + 0.5), (2.2, 2.7, 1.0), esc)
    # people waiting
    crowd('MPax', (-40, 40, -3.0, -1.0, MPZ), 34, facing=0.0, avoid=[(-14, 0, 6), (-33, -3.1, 4.5), (5, -1.5, 3.0)] + [(x, -2.3, 1.6) for x in range(0, 34, 2)])   # clear the camera paths
    crowd('MPax2', (-40, 40, 1.0, 3.0, MPZ), 22, facing=math.pi, avoid=[(-14, 0, 6)])
    for k in range(9): area(f'Fill{k}', (-40 + k * 10, 0, 5.4), (-40 + k * 10, 0, 0), 140, 4.0, (1, 0.98, 0.95), sy=2.0)
    for s in (-1, 1): area(f'FillT{s}', (0, s * 6.5, 5.7), (0, s * 6.5, 0), 900, L, (1, 0.98, 0.95), sy=1.2)


# ------------------------------------------------------------------ RAILWAY: suburban station "Avir Nagar"
# x along the tracks; P1 side platform y -14..-8.45, T1 y -6.6, island P2 y -4.75..4.75, T2 y 6.6, P3 side y 8.45..13,
# through lines T3 y 17, T4 y 21.6. Platforms 0.84 m above rail top (z of rail top = RAIL_TOP). Shed over x -70..70.
RPZ = RAIL_TOP + 0.84; PX = 95.0
def local_train(n, cars=9, livery=(0.38, 0.12, 0.5)):
    """Suburban EMU: white body, purple skirt + roof band, barred windows, wide open doorways (3 per side), curved roof,
    pantographs on motor cars. Origin = front at rail height on the track centre line; cars extend towards -x."""
    g = empty(n); L = 20.0; W_ = 3.66; pur = mat(f'ePur{livery}', livery, 0.35, 0.1, coat=0.5)
    white = mat('eWhite', (0.85, 0.86, 0.85), 0.35, 0.05, coat=0.4); grill = mat('eGrill', (0.7, 0.72, 0.74), 0.3, 0.9)
    inner = mat('eInner', (0.12, 0.13, 0.14), 0.7); roofm = mat('eRoof', (0.55, 0.56, 0.57), 0.55, 0.5)
    dest = img_mat('eDest', TEX / 'rail_dest.png', 5.0); carno = img_mat('eNo', TEX / 'rail_car_no.png', 0.0, 0.4)
    variants = {}
    for c in range(cars):
        cx_real = -L / 2 - c * (L + 0.6); key_ = ('pan' if c % 3 == 0 else 'plain') + ('end' if c == cars - 1 else '')
        if key_ in variants: obj(f'{n}Car{c}', variants[key_], None, (cx_real, 0, 0), g); continue
        cx = 0.0; before = set(sc.objects)
        box(f'{n}Body{c}', (cx, 0, 2.55), (L, W_, 3.3), white, parent=g, bev=0.08)
        for sy_ in (-1, 1): box(f'{n}Skirt{c}{sy_}', (cx, sy_ * (W_ / 2 - 0.02), 1.25), (L, 0.06, 0.7), pur, parent=g, bev=0.02)   # thin side panels: the coach stays hollow inside
        rf = cyl(f'{n}Roof{c}', (cx, 0, 4.15), W_ / 2, L, roofm, rot=(0, math.pi / 2, 0), v=32, parent=g); rf.scale = (0.19, 1.0, 1.0)
        for side in (-1, 1):
            y = side * (W_ / 2 + 0.004)
            box(f'{n}Band{c}{side}', (cx, y, 3.85), (L, 0.02, 0.22), pur, parent=g)
            for d in range(3):                    # open doorways with a grab pole
                dx = cx - L / 2 + 3.4 + d * 6.6
                box(f'{n}Dw{c}{side}{d}', (dx, y * 1.002, 2.35), (1.35, 0.03, 2.25), inner, parent=g)
                cyl(f'{n}Pole{c}{side}{d}', (dx, side * (W_ / 2 - 0.15), 2.35), 0.025, 2.2, grill, parent=g)
                box(f'{n}DwL{c}{side}{d}', (dx, y * 1.003, 3.5), (1.6, 0.03, 0.06), mat('eYel', (0.95, 0.75, 0.1), 0.4), parent=g)
            for w in range(4):                    # window bays between doors with bars
                wx = cx - L / 2 + 0.95 + w * 6.6 + (0 if w < 3 else -2.0)
                for ww in range(2):
                    x_ = wx + ww * 1.05 + (0.0 if w < 3 else 0)
                    if w == 3 and ww == 1: continue
                    box(f'{n}Win{c}{side}{w}{ww}', (x_ + 0.6, y * 1.002, 2.75), (0.85, 0.02, 0.85), inner, parent=g)
                    for b_ in range(4): box(f'{n}Bar{c}{side}{w}{ww}{b_}', (x_ + 0.6, y * 1.005, 2.45 + b_ * 0.2), (0.86, 0.02, 0.025), grill, parent=g)
            plane(f'{n}No{c}{side}', (cx + L / 2 - 1.3, y * 1.006, 1.25), (0.8, 0.4), carno, rot=(math.pi / 2, 0, 0 if side < 0 else math.pi), parent=g)
        for bx in (cx - L / 2 + 3.0, cx + L / 2 - 3.0):
            box(f'{n}Bog{c}{bx}', (bx, 0, 0.62), (2.8, 2.4, 0.5), DARK, parent=g)
            for wx in (-1.0, 1.0):
                for wy in (-0.84, 0.84): cyl(f'{n}Wh', (bx + wx, wy, 0.48), 0.48, 0.12, STEEL, rot=(math.pi / 2, 0, 0), v=20, parent=g)
        box(f'{n}Und{c}', (cx, 0, 0.85), (L - 8, 2.6, 0.35), DARK, parent=g)
        if c % 3 == 0:                            # pantograph
            p0 = (cx + 4, 0, 4.25); box(f'{n}PB{c}', p0, (1.6, 1.2, 0.12), DARK, parent=g)
            a1 = box(f'{n}PA{c}', (cx + 4, 0, 4.75), (1.4, 0.06, 0.06), STEEL, parent=g); a1.rotation_euler = (0, 0.6, 0)
            a2 = box(f'{n}PA2{c}', (cx + 4, 0, 5.3), (1.4, 0.06, 0.06), STEEL, parent=g); a2.rotation_euler = (0, -0.6, 0)
            box(f'{n}PH{c}', (cx + 4, 0, 5.62), (0.12, 1.8, 0.06), STEEL, parent=g)
        if c < cars - 1: box(f'{n}Gap{c}', (cx - L / 2 - 0.3, 0, 2.4), (0.6, 2.6, 2.8), RUBBER, parent=g)
        new = [o for o in sc.objects if o not in before and o.type == 'MESH']
        car = join(new, f'{n}Car{c}'); variants[key_] = car.data; car.parent = g; car.location = (cx_real, 0, 0)
    # cab front
    box(f'{n}Front', (0.05, 0, 2.55), (0.12, W_, 3.3), white, parent=g, bev=0.06)
    for sy in (-0.85, 0.85): box(f'{n}FW{sy}', (0.12, sy, 2.95), (0.04, 1.3, 0.9), GLASS, parent=g)
    box(f'{n}FSk', (0.12, 0, 1.25), (0.04, W_, 0.7), pur, parent=g)
    plane(f'{n}Dest', (0.15, 0, 3.75), (1.3, 0.32), dest, rot=(math.pi / 2, 0, math.pi / 2), parent=g)
    box(f'{n}HL', (0.14, 0, 4.1), (0.05, 0.3, 0.3), HEAD, parent=g)
    for sy in (-1.3, 1.3): box(f'{n}ML{sy}', (0.14, sy, 1.7), (0.05, 0.2, 0.2), HEAD, parent=g)
    box(f'{n}Cow', (0.4, 0, 0.7), (0.6, 2.6, 0.3), DARK, parent=g)
    l = bpy.data.lights.new(n + 'Beam', 'SPOT'); l.energy = 600; l.spot_size = 0.8
    bo = bpy.data.objects.new(n + 'Beam', l); sc.collection.objects.link(bo); bo.visible_camera = False; l.shadow_soft_size = 0.05; bo.parent = g; bo.location = (0.5, 0, 3.6); bo.rotation_euler = (0, math.pi / 2 + 0.15, 0)
    return g

def shed(n, x0, x1, y, width, zc, col_y=(0.0,)):
    """Butterfly platform shed: steel columns every 6 m, corrugated roof sloping to a central gutter."""
    roof = stripes_mat('corr', (0.42, 0.47, 0.45), (0.55, 0.6, 0.58), 'y', 18.0, 0.55, 0.35, 0.4)
    under = mat('shedUnder', (0.2, 0.22, 0.23), 0.7); paint = mat('shedPaint', (0.15, 0.32, 0.28), 0.5, 0.3)
    L = x1 - x0
    for s in (-1, 1):
        r = box(f'{n}R{s}', ((x0 + x1) / 2, y + s * width / 4, zc + 0.25), (L, width / 2 + 0.2, 0.06), roof); r.rotation_euler = (s * 0.1, 0, 0)
        u = box(f'{n}U{s}', ((x0 + x1) / 2, y + s * width / 4, zc + 0.2), (L, width / 2 + 0.2, 0.02), under); u.rotation_euler = (s * 0.1, 0, 0)
    n_c = int(L / 6) + 1
    for cy in col_y:
        c = box(f'{n}C{cy}', (x0, y + cy, (RPZ + zc) / 2), (0.3, 0.3, zc - RPZ), paint); arr(c, n_c, (6, 0, 0))
    b = box(f'{n}Beam', (x0, y, zc + 0.05), (0.2, width, 0.3), paint); arr(b, n_c, (6, 0, 0))
    gl = box(f'{n}Gut', ((x0 + x1) / 2, y, zc + 0.12), (L, 0.35, 0.15), paint)
    return gl

def fob(n, x, y0, y1, deck):
    """Foot overbridge: covered steel truss deck across all tracks, stairs down to each platform."""
    blue = mat('fobBlue', (0.12, 0.3, 0.6), 0.45, 0.3); deckm = noise_mat('fobDeck', (0.45, 0.45, 0.44), (0.55, 0.55, 0.53), 5.0, 0.9)
    L = y1 - y0; yc = (y0 + y1) / 2
    box(f'{n}Deck', (x, yc, deck), (4.0, L, 0.3), deckm)
    for sx in (-2.0, 2.0):
        box(f'{n}Top{sx}', (x + sx, yc, deck + 2.6), (0.15, L, 0.15), blue); box(f'{n}Bot{sx}', (x + sx, yc, deck + 0.2), (0.15, L, 0.2), blue)
        for k in range(int(L / 2.5)):
            yy = y0 + 1.25 + k * 2.5; d = box(f'{n}D{sx}{k}', (x + sx, yy, deck + 1.4), (0.08, 0.08, 2.9), blue); d.rotation_euler = (0.7 if k % 2 else -0.7, 0, 0)
            box(f'{n}V{sx}{k}', (x + sx, yy - 1.25, deck + 1.4), (0.1, 0.1, 2.5), blue)
    r = box(f'{n}Roof', (x, yc, deck + 2.85), (4.8, L + 0.6, 0.08), stripes_mat('corr', (0.42, 0.47, 0.45), (0.55, 0.6, 0.58), 'y', 18.0, 0.55, 0.35, 0.4))
    for py in (-11.2, 0.0, 10.7):
        for s in (-1, 1): box(f'{n}Leg{py}{s}', (x + s * 1.6, py + 0.0, (RPZ + deck) / 2), (0.4, 0.4, deck - RPZ), blue)
        st = box(f'{n}St{py}', (x - 5.0, py, (RPZ + deck) / 2), (8.6, 2.2, 0.25), deckm); st.rotation_euler = (0, math.atan2(deck - RPZ, 8.0), 0)
        for s in (-1, 1):
            hr = box(f'{n}SH{py}{s}', (x - 5.0, py + s * 1.1, (RPZ + deck) / 2 + 0.9), (8.6, 0.05, 0.05), blue); hr.rotation_euler = st.rotation_euler

def ohe(n, x0, x1, ys, mast_y, top=6.9, wire=5.6):
    """Overhead electrification: masts every 30 m with a portal boom, contact + catenary wires over each track."""
    m_ = mat('oheM', (0.35, 0.37, 0.38), 0.5, 0.8); cu = mat('copper', (0.45, 0.3, 0.18), 0.35, 1.0)
    for k in range(int((x1 - x0) / 30) + 1):
        x = x0 + k * 30
        for my in mast_y: box(f'{n}M{k}{my}', (x, my, top / 2), (0.3, 0.3, top), m_)
        box(f'{n}Boom{k}', (x, (min(mast_y) + max(mast_y)) / 2, top), (0.25, abs(max(mast_y) - min(mast_y)), 0.35), m_)
        for y in ys: box(f'{n}Dr{k}{y}', (x, y, (top + wire) / 2), (0.03, 0.03, top - wire), m_)
    for y in ys:
        box(f'{n}CW{y}', ((x0 + x1) / 2, y, wire), (x1 - x0, 0.015, 0.015), cu)
        box(f'{n}Cat{y}', ((x0 + x1) / 2, y, wire + 0.9), (x1 - x0, 0.012, 0.012), cu)

def city(n, x0, x1, y0, y1, seed=3, rows=1):
    """Pastel Indian mid-rise blocks with window grids, water tanks, a few trees."""
    r = random.Random(seed); cols = [(0.78, 0.45, 0.36), (0.75, 0.66, 0.42), (0.42, 0.62, 0.58), (0.82, 0.68, 0.52), (0.55, 0.52, 0.72),
                                     (0.85, 0.55, 0.3), (0.6, 0.7, 0.78), (0.88, 0.76, 0.6)]
    x = x0
    while x < x1:
        w = r.uniform(9, 18); h = r.choice([9.0, 12.0, 15.0, 18.0, 24.0, 30.0]); d = r.uniform(10, 16)
        yy = y0 + d / 2 if y1 > y0 else y0 - d / 2
        m = windows_mat(f'bld{r.randint(0, 7)}', r.choice(cols), sx=r.choice([2.6, 3.0, 3.4]))
        b = box(f'{n}B{int(x)}', (x + w / 2, yy, h / 2), (w - 0.6, d, h), m)
        box(f'{n}Par{int(x)}', (x + w / 2, yy, h + 0.4), (w - 0.4, d + 0.2, 0.8), mat('parapet', (0.9, 0.9, 0.88), 0.7))
        if r.random() < 0.7: cyl(f'{n}Tank{int(x)}', (x + w / 2 + r.uniform(-2, 2), yy, h + 1.4), 0.7, 1.4, mat('tank', (0.08, 0.08, 0.09), 0.6), v=12)
        x += w
    tm = mat('tree', (0.16, 0.35, 0.12), 0.8); trunk = mat('trunk', (0.3, 0.2, 0.12), 0.9)
    for k in range(int((x1 - x0) / 9)):
        tx = x0 + k * 9 + r.uniform(-2, 2); ty = y0 - (1 if y1 > y0 else -1) * r.uniform(2, 4)
        cyl(f'{n}Tr{k}', (tx, ty, 1.5), 0.18, 3.0, trunk, v=8); sph(f'{n}Tc{k}', (tx, ty, 4.2), r.uniform(1.8, 2.6), tm, seg=10, scale=(1, 1, 0.85))

def build_rail():
    world_sky((0.22, 0.42, 0.8), (0.8, 0.86, 0.93), 1.0)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.2; sun.angle = 0.02; sun.color = (1.0, 0.95, 0.86)
    so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (0.85, 0.25, 0.9)
    ground = noise_mat('ground', (0.26, 0.24, 0.2), (0.36, 0.33, 0.27), 0.08, 0.95)
    box('Ground', (0, 0, -0.15), (900, 300, 0.3), ground)
    pf = noise_mat('pfTop', (0.42, 0.4, 0.37), (0.52, 0.5, 0.46), 1.5, 0.85, 0.05)
    edge = mat('pfEdge', (0.62, 0.6, 0.56), 0.8); yline = mat('yLine', (0.98, 0.78, 0.08), 0.6); wline = mat('wLine', (0.95, 0.95, 0.92), 0.6)
    for nme, y0, y1 in (('P1', -14.0, -8.45), ('P2', -4.75, 4.75), ('P3', 8.45, 13.0)):
        yc, w = (y0 + y1) / 2, y1 - y0
        box(nme, (0, yc, RPZ / 2), (2 * PX, w, RPZ), pf)
        for ye, s in ((y0, 1), (y1, -1)):
            if (nme == 'P1' and s == 1) or (nme == 'P3' and s == -1): continue
            box(f'{nme}Y{s}', (0, ye + s * 0.75, RPZ + 0.004), (2 * PX, 0.15, 0.008), yline)
            box(f'{nme}W{s}', (0, ye + s * 0.22, RPZ + 0.004), (2 * PX, 0.3, 0.008), wline)
            box(f'{nme}C{s}', (0, ye + s * 0.02, RPZ / 2), (2 * PX, 0.04, RPZ), edge)
        for e in (-1, 1):   # ramps at both ends
            rp = box(f'{nme}Ramp{e}', (e * (PX + 4), yc, RPZ / 2 - 0.2), (8.4, w, 0.3), pf); rp.rotation_euler = (0, e * 0.1, 0)
    for nme, y in (('T1', -6.6), ('T2', 6.6), ('T3', 17.0), ('T4', 21.6)): track(nme, -420, 420, y, 0.0)
    shed('S2', -72, 72, 0.0, 9.0, 5.4, (0.0,))
    shed('S1', -60, 60, -11.0, 6.0, 5.0, (-1.5,))
    shed('S3', -60, 60, 10.7, 5.2, 5.0, (1.4,))
    fob('FOB', 52.0, -15.5, 14.5, 7.4)
    ohe('OHE', -400, 400, (-6.6, 6.6, 17.0, 21.6), (-7.7, 15.2, 23.3))
    # station building on the P1 side
    bld = windows_mat('stationBld', (0.86, 0.58, 0.42), sx=3.2, sz=3.6)
    box('StnBld', (-10, -20.5, 4.5), (60, 13, 9), bld); box('StnRoof', (-10, -20.5, 9.2), (61, 14, 0.5), mat('stnRoof', (0.55, 0.22, 0.15), 0.7))
    plane('StnName', (-10, -13.95, 7.4), (14.0, 4.4), img_mat('rName', TEX / 'rail_name.png', 0.3), rot=(math.pi / 2, 0, 0))
    # name boards on legs, platform number boards, benches, chai stall, indicator boards
    nm = img_mat('rName', TEX / 'rail_name.png', 0.3); legm = mat('legBlack', (0.05, 0.05, 0.05), 0.5)
    for k, x in enumerate((-80, -40, 0, 40, 80)):
        for yb, rz in ((0.0, 0), (-11.0, 0), (10.7, math.pi)):
            g = empty(f'NB{k}{yb}', (x + 6, yb, RPZ))
            for s in (-1, 1): plane(f'NBp{k}{yb}{s}', (0, s * 0.03, 2.6), (3.2, 1.0), nm, rot=(math.pi / 2, 0, 0 if s < 0 else math.pi), parent=g)
            for lx in (-1.5, 1.5): box(f'NBl{k}{yb}{lx}', (lx, 0, 1.3), (0.08, 0.08, 2.6), legm, parent=g)
    for k, x in enumerate((-55, -25, 5, 35)):
        g = empty(f'Ind{k}', (x, 0, 4.4))
        for s in (-1, 1): plane(f'IndP{k}{s}', (0, s * 0.04, 0), (2.4, 0.6), img_mat('rBoard', TEX / 'rail_board.png', 3.5), rot=(math.pi / 2, 0, 0 if s < 0 else math.pi), parent=g)
        box(f'IndB{k}', (0, 0, 0), (2.5, 0.06, 0.7), DARK, parent=g); box(f'IndR{k}', (0, 0, 0.6), (0.05, 0.05, 0.6), STEEL, parent=g)
        for s in (-1, 1): plane(f'PfNo{k}{s}', (x + 3, s * 0.05, 4.4), (0.6, 0.6), img_mat('rPf2', TEX / 'rail_pf2.png', 0.4), rot=(math.pi / 2, 0, 0 if s < 0 else math.pi))
    seat = noise_mat('stoneSeat', (0.5, 0.48, 0.45), (0.6, 0.58, 0.55), 20.0, 0.8)
    for k in range(10):
        x = -62 + k * 13
        bench(f'RBenchA{k}', (x, -0.45, RPZ), 0, seat); bench(f'RBenchB{k}', (x, 0.45, RPZ), math.pi, seat)
    g = empty('Chai', (-30, 2.6, RPZ))
    box('ChaiBox', (0, 0, 1.0), (2.6, 1.6, 2.0), mat('chaiBlue', (0.1, 0.35, 0.6), 0.6), parent=g, bev=0.03)
    plane('ChaiSign', (0, -0.81, 2.3), (2.4, 0.9), img_mat('rChai', TEX / 'rail_chai.png', 0.4), rot=(math.pi / 2, 0, 0), parent=g)
    box('ChaiTop', (0, -0.2, 2.15), (2.9, 2.2, 0.1), mat('chaiRoof', (0.75, 0.1, 0.08), 0.6), parent=g)
    for k in range(3): cyl(f'Kettle{k}', (-0.8 + k * 0.6, -0.6, 1.15), 0.12, 0.25, STEEL, parent=g)
    # city around
    city('CityS', -380, 380, -27.5, -60, 3); city('CityN', -380, 380, 26.0, 60, 9)
    # crowd on the platforms (denser near the edges, waiting for the local)
    crowd('RP2a', (-70, 80, -4.0, -1.2, RPZ), 150, facing=0.0, avoid=[(-30, 2.6, 2.2), (86, -3.2, 5.0), (-23, -1.6, 3.0)])
    crowd('RP2b', (-70, 70, 1.2, 4.0, RPZ), 90, facing=math.pi, avoid=[(-30, 2.6, 2.2)])
    crowd('RP1', (-60, 60, -13.5, -9.6, RPZ), 70, facing=math.pi)
    crowd('RP3', (-55, 55, 9.6, 12.5, RPZ), 45, facing=0.0)


# ------------------------------------------------------------------ scenes
if MODE == 'build':
    if SCN.startswith('metro'):
        build_metro()
        tr = metro_train('MT', 4); tr.location = (0, -5.6, RAIL_TOP)
        if SCN == 'metro_arrive':
            tr.rotation_euler = (0, 0, math.pi)          # front leads towards -x, cars trail inside the tunnel
            drive(tr, 0.0, 7.4, MX + 12, -20, 'out', -5.6, RAIL_TOP); kloc(tr, 8.0, (-20, -5.6, RAIL_TOP))
            key, cam, tg = cam_rig(22)
            key(0, (-36, -3.1, MPZ + 1.2), (MX, -5.4, MPZ + 0.9)); key(8, (-33, -3.0, MPZ + 1.3), (0, -5.4, MPZ + 1.0))
            finish(0, F(8) - 1, '9:16', exposure=-0.5)
        elif SCN == 'metro_walk':
            tr.rotation_euler = (0, 0, math.pi); tr.location = (-44, -5.6, RAIL_TOP)
            key, cam, tg = cam_rig(20)
            key(0, (28, -2.4, MPZ + 1.6), (-40, -1.0, 2.6)); key(8, (2, -2.2, MPZ + 1.6), (-50, -1.2, 2.6))
            finish(0, F(8) - 1, '16:9', exposure=-0.5)
    elif SCN.startswith('rail'):
        build_rail()
        arriving = local_train('LA', 7); arriving.location = (0, -6.6, RAIL_TOP)
        parked = local_train('LP', 9); parked.location = (PX - 6, 6.6, RAIL_TOP)
        thru = local_train('LT', 9, (0.5, 0.12, 0.12)); thru.location = (0, 21.6, RAIL_TOP)
        if SCN == 'rail_aerial':
            drive(arriving, 0.0, 8.0, -PX - 160, 70, 'out', -6.6, RAIL_TOP); kloc(arriving, 9.0, (70, -6.6, RAIL_TOP))
            drive(thru, 0.0, 9.0, -200, 120, 'lin', 21.6, RAIL_TOP)
            key, cam, tg = cam_rig(28)
            key(0, (-150, -55, 85), (-40, 0, 0)); key(9, (-30, -42, 55), (40, 0, 0))
            finish(0, F(9) - 1, '9:16', exposure=-0.6)
        elif SCN == 'rail_arrive':
            drive(arriving, 0.0, 7.5, -PX - 120, 70, 'out', -6.6, RAIL_TOP); kloc(arriving, 9.0, (70, -6.6, RAIL_TOP))
            drive(thru, 0.0, 9.0, 220, -200, 'lin', 21.6, RAIL_TOP); thru.rotation_euler = (0, 0, math.pi)
            key, cam, tg = cam_rig(24)
            key(0, (88, -3.3, RPZ + 1.5), (-PX, -6.0, RPZ + 0.8)); key(9, (86, -3.1, RPZ + 1.6), (0, -6.0, RPZ + 1.0))
            finish(0, F(9) - 1, '9:16', exposure=-0.6)
    sys.exit(0)

# ------------------------------------------------------------------ plates: Avir seated on a bench, camera conversion as in day_plates.py
if MODE == 'plates':
    S0 = Vector((0.0, 0.33, 0.62))
    land = '--land' in sys.argv; WID = int(opt('--w', '1080')); HGT = WID * 9 // 16 if land else WID * 16 // 9
    if SCN == 'metro':
        build_metro(); tr = metro_train('MT', 4); tr.location = (MX - 4, 5.6, RAIL_TOP)     # train standing on the far track
        for o in list(sc.objects):
            if o.name.startswith(('MPax', 'MPax2')) and (o.location - Vector((5.0, -0.45, MPZ))).length < 3.0: bpy.data.objects.remove(o)
        anchor = (Vector((5.0, -0.34, MPZ + 0.5)), 0.0); expo = 0.0          # hips on the bench seat, back near the backrest
        shots = {'metro_close': (1.75, 0.72, 0.35, 44), 'metro_med': (2.7, 0.8, 0.7, 30)}
    else:
        build_rail(); lp = local_train('LP', 9); lp.location = (PX - 6, 6.6, RAIL_TOP)
        for o in list(sc.objects):     # clear commuters right around Avir's bench and the camera line
            if o.name.startswith(('RP2a', 'RP2b')) and (o.location - Vector((-23.0, -0.45, RPZ))).length < 3.2: bpy.data.objects.remove(o)
        anchor = (Vector((-23.0, -0.34, RPZ + 0.5)), 0.0); expo = -0.3
        shots = {'rail_close': (1.75, 0.72, 0.35, 44), 'rail_med': (2.7, 0.8, 0.7, 30)}
    a, th = anchor; fw = Vector((math.sin(th), -math.cos(th), 0)); rt = Vector((-fw.y, fw.x, 0))
    def to_avir(w):
        d = Vector(w) - a; c, s = math.cos(-th), math.sin(-th); return S0 + Vector((c * d.x - s * d.y, s * d.x + c * d.y, d.z))
    out = {}
    finish(0, 0, '16:9' if land else '9:16', expo)
    sc.render.resolution_x, sc.render.resolution_y = WID, HGT; sc.cycles.samples = int(opt('--samples', '32')); sc.cycles.use_denoising = True
    for name, (dist, dz, side, lens) in shots.items():
        loc = a + fw * dist + rt * side + Vector((0, 0, dz)); tgt = a + Vector((0, 0, 0.65))
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = 0.05; cd.clip_end = 1200
        cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8; cd.dof.focus_distance = (loc - (a + Vector((0, 0, 0.18)))).length
        o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        p, t = to_avir(loc), to_avir(tgt)
        out[name] = {'pos': [p.x, p.z, -p.y], 'target': [t.x, t.z, -t.y], 'vfov_deg': math.degrees(2 * math.atan(18 / lens)), 'anchor': SCN, 'exposure': expo}
        sfx = '' if not land else '_land'
        if (WORK / f'bg_{name}{sfx}.png').exists(): continue
        sc.camera = o; sc.render.filepath = str(WORK / f'bg_{name}{sfx}.png'); t0 = time.time(); bpy.ops.render.render(write_still=True)
        from PIL import Image
        Image.new('RGBA', (WID, HGT), (0, 0, 0, 0)).save(WORK / f'fg_{name}{sfx}.png'); print('plate', name, round(time.time() - t0), 's', flush=True)
    old = json.load(open(WORK / 'cams.json')) if (WORK / 'cams.json').exists() else {}
    old.update(out); json.dump(old, open(WORK / 'cams.json', 'w'), indent=1); print('plates ok')
