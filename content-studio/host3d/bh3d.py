#!/usr/bin/env python3
"""Long video 1 ("Black hole mein gire toh kya hoga?") — 3D scene CLIPS for a 16:9 edit (bpy, Cycles CPU).
Each scene is an independent fixed-length clip, so the edit can trim/stretch it to the voice later (no voice timing needed).
  python3 bh3d.py build <scene> <work_dir>          -> <scene>.blend
  python3 bh3d.py render <scene> <work_dir> [--w 1280] [--samples 6] [--frames a:b] [--stills 1,2]
  python3 bh3d.py list
Scenes: fall, friend, collapse, telescopes, ring, drives, galaxy, merge, ligo, lensing, clocks, spaghetti, smallbig, inside, sun"""
import sys, json, math, random, time
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

SCENES = {'fall': 8, 'friend': 6, 'collapse': 7, 'telescopes': 7, 'ring': 6, 'drives': 7, 'galaxy': 6, 'merge': 8, 'ligo': 6,
          'lensing': 7, 'clocks': 6, 'spaghetti': 8, 'smallbig': 7, 'inside': 5, 'sun': 8}
if sys.argv[1] == 'list': print(' '.join(SCENES)); sys.exit(0)
MODE, SCN, WORK = sys.argv[1], sys.argv[2], Path(sys.argv[3]); WORK.mkdir(parents=True, exist_ok=True)
FPS = 24; BL = WORK / f'{SCN}.blend'; DUR = SCENES[SCN]
def opt(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d

if MODE == 'render':
    bpy.ops.wm.open_mainfile(filepath=str(BL)); sc = bpy.context.scene; W = int(opt('--w', '1280'))
    sc.render.resolution_x = W; sc.render.resolution_y = W * 9 // 16; sc.cycles.samples = int(opt('--samples', '6'))
    sc.cycles.use_denoising = True; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'FAST'
    st_ = opt('--stills')
    if st_: frames = [int(round(float(x) * FPS)) for x in st_.split(',')]
    else:
        fa, fb = (int(x) for x in opt('--frames', f'{sc.frame_start}:{sc.frame_end + 1}').split(':')); frames = range(fa, min(fb, sc.frame_end + 1))
    out = WORK / (f'{SCN}_stills' if st_ else f'{SCN}_frames'); out.mkdir(exist_ok=True)
    for f in frames:
        p = out / f'f{f:05d}.png'
        if p.exists() and not st_: continue
        sc.frame_set(f); sc.render.filepath = str(p) + '.tmp.png'; t1 = time.time(); bpy.ops.render.render(write_still=True)
        Path(str(p) + '.tmp.png').rename(p); print('frame', f, round(time.time() - t1, 1), flush=True)
    sys.exit(0)

# ------------------------------------------------------------------ helpers
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS; R = random.Random(5)
def F(t): return int(round(t * FPS))
def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def emis(name, col, s=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = s
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m, e
def box(n, loc, size, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = n; o.scale = size; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cyl(n, loc, r, d, m, rot=(0, 0, 0), v=24, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); o = bpy.context.object; o.name = n; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def sph(n, loc, r, m, parent=None, seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.name = n
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def torus(n, loc, R_, r, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=10)
    o = bpy.context.object; o.name = n; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def text(n, s, loc, size, m, rot=(math.pi / 2, 0, 0), parent=None, ext=0.05):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object; o.name = n; o.data.body = s; o.data.size = size
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = ext; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def ks(o, t, s):
    o.scale = s if isinstance(s, tuple) else (s, s, s); o.keyframe_insert('scale', frame=F(t))
def popin(o, t, full=1.0, d=0.35, start=0.0):
    full = full if isinstance(full, tuple) else (full,) * 3
    ks(o, start, (0, 0, 0)); ks(o, t - 0.01, (0, 0, 0)); ks(o, t + d * 0.7, tuple(v * 1.18 for v in full)); ks(o, t + d, full)
def kloc(o, t, p): o.location = p; o.keyframe_insert('location', frame=F(t))
def cam_rig(lens, vertical):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.clip_end = 900
    if vertical: cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
    else: cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
    cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    tg = bpy.data.objects.new('Tgt', None); sc.collection.objects.link(tg)
    c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    def key(t, cp, tp): kloc(cam, t, cp); kloc(tg, t, tp)
    return key
def coin_obj(n, r=0.12):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g)
    gold = mat('gold', (1.0, 0.72, 0.15), 0.25, 0.9, (1.0, 0.6, 0.1), 2.5)
    cyl(n + 'D', (0, 0, 0), r, r * 0.22, gold, (math.pi / 2, 0, 0), 32, g)
    glow, _ = emis(n + 'glow', (1.0, 0.7, 0.2), 5.0); sph(n + 'G', (0, 0, 0), r * 0.55, glow, g)
    return g
def world(col, strength):
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*col, 1); bg.inputs['Strength'].default_value = strength
def finish(f0, f1):
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.use_persistent_data = True
    for m_ in bpy.data.materials: m_.cycles.emission_sampling = 'NONE'
    for o in sc.objects:                       # motion paths: smooth bezier everywhere except explicit linear ones
        ad = o.animation_data
        if ad and ad.action and hasattr(ad.action, 'fcurves'):
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
    bpy.ops.wm.save_as_mainfile(filepath=str(BL)); print('built', SCN, f0, f1)


# ------------------------------------------------------------------ shared props (upgraded look)
def bevel(o, w=0.03, seg=3):
    m = o.modifiers.new('Bevel', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    return o
def area(n, loc, tgt, energy, size, col=(1, 1, 1)):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def chat_texture(path, title, bubbles):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (360, 720), (24, 38, 46)); d = ImageDraw.Draw(im)
    try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24); sm = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except Exception: fnt = sm = None
    d.rectangle([0, 0, 360, 86], fill=(32, 44, 51)); d.ellipse([16, 22, 58, 64], fill=(90, 120, 140)); d.text((70, 30), title, fill=(235, 235, 235), font=fnt)
    y = 120
    for mine, txt in bubbles:
        w = 26 + 12 * len(txt); x0 = 360 - w - 16 if mine else 16
        d.rounded_rectangle([x0, y, x0 + w, y + 54], 16, fill=(0, 92, 75) if mine else (32, 44, 51)); d.text((x0 + 14, y + 14), txt, fill=(240, 240, 240), font=sm); y += 76
    d.rounded_rectangle([14, 650, 346, 700], 24, fill=(32, 44, 51)); im.save(path)
def img_emis(name, path, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(path)); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ti.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs[0]); return m
def phone(n, loc, rotz, tex, scale=1.0, tilt=0.0):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.location = loc; g.rotation_euler = (tilt, 0, rotz); g.scale = (scale,) * 3
    body = mat(n + 'body', (0.04, 0.045, 0.05), 0.18, 0.6); frame = mat(n + 'fr', (0.6, 0.62, 0.66), 0.2, 1.0)
    bevel(box(n + 'B', (0, 0, 0), (0.78, 0.09, 1.62), body, parent=g), 0.08, 4)
    bevel(box(n + 'F', (0, 0.002, 0), (0.8, 0.07, 1.64), frame, parent=g), 0.09, 4)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.047, 0), rotation=(math.pi / 2, 0, 0)); s_ = bpy.context.object
    s_.scale = (0.72, 1.54, 1); s_.data.materials.append(img_emis(n + 'scr', tex, 3.0)); s_.parent = g
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.reset(); bpy.ops.object.mode_set(mode='OBJECT')
    return g
def padlock(n, col=(0.25, 1.0, 0.55), parent=None, s=1.0):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g)
    if parent: g.parent = parent
    g.scale = (s,) * 3
    bm_ = mat(n + 'b', (0.08, 0.09, 0.1), 0.25, 0.8, col, 1.2); sh = mat(n + 's', (0.85, 0.87, 0.9), 0.15, 1.0)
    bevel(box(n + 'Body', (0, 0, 0), (0.7, 0.28, 0.56), bm_, parent=g), 0.06, 3)
    shk = torus(n + 'Shk', (0, 0, 0.3), 0.22, 0.055, sh, (math.pi / 2, 0, 0), parent=g)
    hole, _ = emis(n + 'h', col, 6.0); cyl(n + 'Hole', (0, -0.15, 0.02), 0.06, 0.03, hole, (math.pi / 2, 0, 0), parent=g)
    return g, shk
def key3d(n, col, glow, parent=None, s=1.0):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g)
    if parent: g.parent = parent
    g.scale = (s,) * 3
    m = mat(n + 'm', col, 0.2, 1.0, glow, 2.0)
    torus(n + 'Ring', (-0.32, 0, 0), 0.16, 0.05, m, (math.pi / 2, 0, 0), parent=g)
    cyl(n + 'Shaft', (0.1, 0, 0), 0.04, 0.62, m, (0, math.pi / 2, 0), parent=g)
    for k, x in enumerate((0.28, 0.38)): box(n + f'T{k}', (x, 0, -0.07), (0.05, 0.05, 0.12 + 0.05 * k), m, parent=g)
    return g
def msgbox(n):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g)
    bub_m = mat(n + 'bub', (0.05, 0.7, 0.45), 0.3, 0.0, (0.05, 0.75, 0.45), 1.4)
    bub = box(n + 'Bub', (0, 0, 0), (0.9, 0.16, 0.5), bub_m, parent=g)
    tw, _ = emis(n + 'tw', (1, 1, 1), 4.0); txt = text(n + 'Txt', 'Hi! :)', (0, -0.2, 0), 0.26, tw, parent=g)
    steel = mat(n + 'st', (0.5, 0.52, 0.56), 0.35, 0.7)
    cage = box(n + 'Box', (0, 0, 0), (1.15, 0.42, 0.75), steel, parent=g)
    return g, bub, txt, cage
def server_rack(n, loc, h=4.0, rotz=0.0):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.location = loc; g.rotation_euler = (0, 0, rotz)
    rm = mat(n + 'm', (0.05, 0.055, 0.065), 0.3, 0.7)
    bevel(box(n + 'Body', (0, 0, h / 2), (1.6, 1.0, h), rm, parent=g), 0.04, 2)
    led_cols = [emis(n + f'l{i}', c, 5.0)[0] for i, c in enumerate(((0.2, 1.0, 0.4), (0.2, 0.6, 1.0), (1.0, 0.6, 0.1)))]
    for k in range(int(h / 0.28)):
        z = 0.25 + k * 0.28; box(n + 'Slot', (0, -0.51, z), (1.4, 0.02, 0.2), mat(n + f's{k % 2}', (0.12, 0.13, 0.15), 0.4, 0.5), parent=g)
        for j in range(4): box(n + 'Led', (-0.6 + j * 0.08, -0.53, z), (0.04, 0.02, 0.04), R.choice(led_cols), parent=g)
    tw, _ = emis(n + 'tw', (0.9, 0.95, 1), 3.0); text(n + 'T', 'SERVER', (0, -0.53, h + 0.35), 0.32, tw, parent=g)
    return g
def scrambled(n, loc, t0, t1, rot=(math.pi / 2, 0, 0)):
    rm, _ = emis(n + 'm', (1.0, 0.2, 0.2), 5.0); o = text(n, '#@!%&*?', loc, 0.62, rm, rot)
    popin(o, t0, 1.0, 0.3); ks(o, t1, 1.0); ks(o, t1 + 0.25, 0.0); return o
def studio_lights(center, scale=1.0, warm=True):
    c = Vector(center)
    area('Key', c + Vector((-4, -5, 6)) * scale, c, 900 * scale ** 2, 4 * scale, (1.0, 0.92, 0.85) if warm else (0.9, 0.95, 1.0))
    area('Rim', c + Vector((5, 6, 4)) * scale, c, 600 * scale ** 2, 3 * scale, (0.75, 0.9, 1.0))
    area('Fill', c + Vector((6, -4, 2)) * scale, c, 250 * scale ** 2, 5 * scale, (0.6, 0.7, 1.0))
def dof(cam_obj, focus_obj, fstop=2.2):
    cam_obj.data.dof.use_dof = True; cam_obj.data.dof.focus_object = focus_obj; cam_obj.data.dof.aperture_fstop = fstop


# ------------------------------------------------------------------ GPS props
def earth(n, loc, r):
    m = bpy.data.materials.new(n + 'm'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4 / r; nz.inputs['Detail'].default_value = 6
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.52; cr.color_ramp.elements[0].color = (0.02, 0.12, 0.35, 1)
    cr.color_ramp.elements[1].position = 0.56; cr.color_ramp.elements[1].color = (0.12, 0.38, 0.12, 1)
    e2 = cr.color_ramp.elements.new(0.68); e2.color = (0.45, 0.38, 0.22, 1)
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    o = sph(n, loc, r, m, seg=64)
    atm, _ = emis(n + 'atm', (0.25, 0.55, 1.0), 0.6)
    a_ = sph(n + 'Atm', loc, r * 1.025, atm, seg=64)
    am = a_.data.materials[0]; nt2 = am.node_tree; e = nt2.nodes['Emission']; o2 = nt2.nodes['Material Output']
    lw = nt2.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35; tr = nt2.nodes.new('ShaderNodeBsdfTransparent'); mx = nt2.nodes.new('ShaderNodeMixShader')
    nt2.links.new(lw.outputs['Facing'], mx.inputs['Fac']); nt2.links.new(tr.outputs[0], mx.inputs[1]); nt2.links.new(e.outputs[0], mx.inputs[2]); nt2.links.new(mx.outputs[0], o2.inputs[0])
    return o
def stars(n=400, rad=300):
    sm, _ = emis('star', (1, 1, 1), 6.0)
    for k in range(n):
        th = R.uniform(0, 2 * math.pi); ph = math.acos(R.uniform(-1, 1))
        sph('Star', (rad * math.sin(ph) * math.cos(th), rad * math.sin(ph) * math.sin(th), rad * math.cos(ph)), R.uniform(0.15, 0.5), sm, seg=6)
def satellite(n, s=1.0):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.scale = (s,) * 3
    gold = mat(n + 'g', (0.9, 0.65, 0.2), 0.3, 1.0); panel = mat(n + 'p', (0.05, 0.1, 0.3), 0.2, 0.6, (0.05, 0.15, 0.5), 0.6)
    bevel(box(n + 'Body', (0, 0, 0), (0.6, 0.6, 0.9), gold, parent=g), 0.05, 2)
    for sx in (-1, 1):
        box(n + 'Arm', (sx * 0.55, 0, 0), (0.5, 0.06, 0.06), mat(n + 'a', (0.7, 0.7, 0.72), 0.3, 1.0), parent=g)
        box(n + 'Panel', (sx * 1.25, 0, 0), (1.0, 0.04, 0.55), panel, parent=g)
    led, _ = emis(n + 'led', (0.3, 1.0, 0.6), 8.0); sph(n + 'Led', (0, -0.32, 0.3), 0.07, led, g)
    cyl(n + 'Ant', (0, 0, -0.6), 0.14, 0.3, mat(n + 'w', (0.9, 0.9, 0.92), 0.3, 0.5), parent=g)
    return g
def ring(n, col, s0, t0, t1, center, r_end):
    m, e = emis(n + 'm', col, 3.0)
    o = torus(n, center, 1.0, 0.025, m)
    o.rotation_mode = 'QUATERNION'
    ks(o, 0, 0.0); ks(o, t0 - 0.01, 0.0); ks(o, t0, s0); ks(o, t1, r_end); ks(o, t1 + 0.01, 0.0)
    return o
def map_texture(path):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (720, 1280), (233, 236, 239)); d = ImageDraw.Draw(im)
    for x in range(-200, 900, 90): d.line([(x, 0), (x + 260, 1280)], fill=(255, 255, 255), width=14)
    for y in range(0, 1280, 120): d.line([(0, y), (720, y + 60)], fill=(255, 255, 255), width=10)
    d.line([(360, 1280), (380, 0)], fill=(255, 200, 80), width=28)
    for (x, y, w, h) in ((40, 120, 200, 140), (480, 400, 180, 220), (60, 820, 220, 160), (470, 980, 200, 160)):
        d.rectangle([x, y, x + w, y + h], fill=(198, 230, 196))
    d.rectangle([0, 600, 720, 640], fill=(165, 205, 240)); im.save(path)
def pin(n, col, s=1.0):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.scale = (s,) * 3
    m = mat(n + 'm', col, 0.3, 0.1, col, 1.2); w = mat(n + 'w', (1, 1, 1), 0.3, 0, (1, 1, 1), 1.0)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.25, depth=0.7, location=(0, 0, 0.35), rotation=(math.pi, 0, 0)); c = bpy.context.object; c.data.materials.append(m); c.parent = g
    sph(n + 'H', (0, 0, 0.78), 0.28, m, g); sph(n + 'D', (0, -0.2, 0.8), 0.11, w, g)
    return g


# ------------------------------------------------------------------ black hole props
def bh_disk_mat(n, inner=(1.0, 0.85, 0.55), mid=(1.0, 0.42, 0.08), outer=(0.55, 0.06, 0.01), strength=1.5):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); vl = nt.nodes.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'
    nt.links.new(tc.outputs['Object'], vl.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*inner, 1); el[1].position = 1.0; el[1].color = (0, 0, 0, 1)
    e1 = el.new(0.35); e1.color = (*mid, 1); e2 = el.new(0.7); e2.color = (*outer, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1.0; mr.inputs['From Max'].default_value = 3.2
    nt.links.new(vl.outputs['Value'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], cr.inputs['Fac'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 3.0; wv.inputs['Distortion'].default_value = 2.0; wv.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(wv.outputs['Fac'], mul.inputs[0]); mul.inputs[1].default_value = strength
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(mul.outputs[0], add.inputs[0]); add.inputs[1].default_value = strength * 0.4
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(cr.outputs['Color'], e.inputs['Color'])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(mr.outputs['Result'], inv.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; nt.links.new(add.outputs[0], m2.inputs[0]); nt.links.new(inv.outputs[0], m2.inputs[1])
    nt.links.new(m2.outputs[0], e.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeAddShader')   # additive: order independent, no seams
    nt.links.new(tr.outputs[0], mx.inputs[0]); nt.links.new(e.outputs[0], mx.inputs[1])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def disk(n, r_in, r_out, m, parent=None, seg=160):
    import bmesh
    me = bpy.data.meshes.new(n); bm = bmesh.new()
    vi = [bm.verts.new((r_in * math.cos(2 * math.pi * k / seg), r_in * math.sin(2 * math.pi * k / seg), 0)) for k in range(seg)]
    vo = [bm.verts.new((r_out * math.cos(2 * math.pi * k / seg), r_out * math.sin(2 * math.pi * k / seg), 0)) for k in range(seg)]
    for k in range(seg): bm.faces.new((vi[k], vo[k], vo[(k + 1) % seg], vi[(k + 1) % seg]))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def blackhole(n, loc, r=1.0, tilt=1.2, spin=True, dur=8.0, cam=None, disk_on=True):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.location = loc
    blk, _ = emis(n + 'blk', (0, 0, 0), 0.0); hz = sph(n + 'Horizon', (0, 0, 0), r, blk, g, seg=48)
    if disk_on:
        dm = bh_disk_mat(n + 'disk'); d = disk(n + 'Disk', r * 1.12, r * 4.2, dm, g); d.rotation_euler = (math.pi / 2 - tilt, 0, 0)
        # object coords are in metres: rescale the ramp by the disk size
        for nd in dm.node_tree.nodes:
            if nd.type == 'MAP_RANGE': nd.inputs['From Min'].default_value = r * 1.12; nd.inputs['From Max'].default_value = r * 4.2
            if nd.type == 'TEX_WAVE': nd.inputs['Scale'].default_value = 7.0 / r
        if spin:
            d.rotation_mode = 'ZXY'; d.keyframe_insert('rotation_euler', frame=0)
            d.rotation_euler = (math.pi / 2 - tilt, 0, 2.0 * dur); d.keyframe_insert('rotation_euler', frame=F(dur))
            for fc in (d.animation_data.action.fcurves if hasattr(d.animation_data.action, 'fcurves') else []):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        hm = bh_disk_mat(n + 'halo', strength=0.9); h = disk(n + 'Halo', r * 1.25, r * 2.6, hm, g)
        for nd in hm.node_tree.nodes:
            if nd.type == 'MAP_RANGE': nd.inputs['From Min'].default_value = r * 1.25; nd.inputs['From Max'].default_value = r * 2.6
            if nd.type == 'TEX_WAVE': nd.inputs['Scale'].default_value = 7.0 / r
        if cam:
            c = h.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    pr, _ = emis(n + 'pr', (1.0, 0.75, 0.45), 4.0); ring_ = torus(n + 'Photon', (0, 0, 0), r * 1.2, r * 0.022, pr, parent=g)
    if cam:
        c = ring_.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return g
def astronaut(n, s=1.0):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.scale = (s,) * 3
    suit = mat(n + 's', (0.92, 0.92, 0.9), 0.5); visor = mat(n + 'v', (0.9, 0.6, 0.15), 0.08, 1.0); dark = mat(n + 'd', (0.2, 0.22, 0.25), 0.4)
    sph(n + 'Torso', (0, 0, 0), 0.42, suit, g); g.children[-1].scale = (1, 0.8, 1.35)
    sph(n + 'Helmet', (0, 0, 0.78), 0.3, suit, g, 32); sph(n + 'Visor', (0, -0.13, 0.8), 0.22, visor, g, 32)
    box(n + 'Pack', (0, 0.38, 0.1), (0.55, 0.25, 0.7), dark, parent=g)
    for sx in (-1, 1):
        cyl(n + 'Arm', (sx * 0.5, 0, 0.15), 0.11, 0.75, suit, (0, sx * 0.5, 0), parent=g)
        cyl(n + 'Leg', (sx * 0.18, 0, -0.85), 0.13, 0.85, suit, (0, sx * 0.08, 0), parent=g)
    return g
def tint_keys(m, keys):    # keys: [(t, color, strength)] on a Principled emission
    b = m.node_tree.nodes['Principled BSDF']
    for t, c, s_ in keys:
        b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Color'].keyframe_insert('default_value', frame=F(t))
        b.inputs['Emission Strength'].default_value = s_; b.inputs['Emission Strength'].keyframe_insert('default_value', frame=F(t))
def clock(n, loc, s, col):
    g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.location = loc; g.scale = (s,) * 3
    face = mat(n + 'f', (0.95, 0.95, 0.92), 0.4, 0, (1, 1, 1), 0.6); rim = mat(n + 'r', col, 0.3, 0.8, col, 1.0)
    cyl(n + 'Face', (0, 0, 0), 1.0, 0.12, face, (math.pi / 2, 0, 0), 48, g); torus(n + 'Rim', (0, 0, 0), 1.02, 0.08, rim, (math.pi / 2, 0, 0), g)
    hand = bpy.data.objects.new(n + 'Hand', None); sc.collection.objects.link(hand); hand.parent = g; hand.location = (0, -0.1, 0)
    box(n + 'H', (0, 0, 0.42), (0.07, 0.03, 0.84), mat(n + 'h', (0.05, 0.05, 0.05), 0.4), parent=hand)
    return g, hand
def space(n_stars=600):
    world((0, 0, 0), 0.0); stars(n_stars, 400)

# ================================================================== SCENES
key = cam_rig(32, False); cam = sc.camera
if SCN == 'fall':
    space(); bh = blackhole('BH', (0, 40, 0), 4.0, dur=DUR, cam=cam)
    a = astronaut('Astro', 1.0); am = bpy.data.materials['Astros']
    for f in range(0, F(DUR) + 1, 2):
        t = f / FPS; u = 1 - (1 - t / DUR) ** 2.2
        a.location = (0.2 * math.sin(t), 2 + 28 * u, 0.3 * math.cos(t * 0.7)); a.keyframe_insert('location', frame=f)
        a.rotation_euler = (0.2 * t, 0.1 * t, 0.3 * t); a.keyframe_insert('rotation_euler', frame=f)
    tint_keys(am, [(0, (1, 0.4, 0.2), 0.0), (DUR * 0.55, (1, 0.4, 0.2), 0.0), (DUR, (1, 0.15, 0.05), 2.5)])
    key(0, (1.5, -5, 1.6), (0, 6, 0)); key(DUR * 0.6, (1.2, 14, 1.2), (0, 30, 0)); key(DUR, (1.0, 22, 1.0), (0, 40, 0))
    focus = bpy.data.objects.new('Focus', None); sc.collection.objects.link(focus); focus.parent = a; dof(cam, focus, 4.0)
if SCN == 'friend':
    space(); bh = blackhole('BH', (0, 30, 0), 5.0, dur=DUR, cam=cam)
    a = astronaut('Astro', 0.8); am = bpy.data.materials['Astros']
    for f in range(0, F(DUR) + 1, 2):
        t = f / FPS; u = 1 - math.exp(-1.6 * t)
        a.location = (-6 + 0.8 * u, 30 - 18 + 11.2 * u, 0.5); a.keyframe_insert('location', frame=f)
    tint_keys(am, [(0, (1, 0.3, 0.1), 0.0), (1.5, (1, 0.3, 0.1), 0.3), (DUR, (0.9, 0.05, 0.02), 3.0)])
    key(0, (-14, -6, 4), (-3, 26, 0)); key(DUR, (-12, -2, 3.5), (-3, 28, 0))
if SCN == 'collapse':
    space(); sun_m, sun_e = emis('star', (1.0, 0.32, 0.05), 1.6); st_ = sph('Star', (0, 20, 0), 6, sun_m, seg=48)
    for t, s_ in ((0, 1.0), (1.5, 1.08), (2.6, 1.0), (3.6, 0.06)): ks(st_, t, s_)
    ks(st_, 3.7, 0.0)
    fl, fe = emis('flash', (1, 1, 1), 0.0); fs = sph('Flash', (0, 20, 0), 3, fl, seg=24)
    fe.inputs['Strength'].default_value = 0; fe.inputs['Strength'].keyframe_insert('default_value', frame=F(3.5))
    fe.inputs['Strength'].default_value = 60; fe.inputs['Strength'].keyframe_insert('default_value', frame=F(3.7))
    fe.inputs['Strength'].default_value = 0; fe.inputs['Strength'].keyframe_insert('default_value', frame=F(4.3))
    bh = blackhole('BH', (0, 20, 0), 1.6, dur=DUR, cam=cam); popin(bh, 3.75, 1.0, 0.5)
    lm, _ = emis('ray', (1.0, 0.9, 0.6), 6.0)
    for k in range(14):   # light rays fall in and vanish
        ang = 2 * math.pi * k / 14; r0 = 16
        o = cyl(f'Ray{k}', (0, 0, 0), 0.06, 1.6, lm, v=8); o.rotation_mode = 'QUATERNION'
        d = Vector((math.cos(ang), 0, math.sin(ang))); o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        kloc(o, 4.3 + 0.1 * k, tuple(Vector((0, 20, 0)) + d * r0)); kloc(o, 5.6 + 0.1 * k, tuple(Vector((0, 20, 0)) + d * 1.6)); ks(o, 0, 0.0); ks(o, 4.25 + 0.1 * k, 1.0); ks(o, 5.6 + 0.1 * k, 1.0); ks(o, 5.65 + 0.1 * k, 0.0)
    key(0, (0, -14, 2), (0, 20, 0)); key(DUR, (2, -4, 1.5), (0, 20, 0))
if SCN == 'telescopes':
    space(); E = earth('Earth', (0, 0, 0), 6.0)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (0.8, 0.2, -0.7)
    dm = mat('dish', (0.9, 0.9, 0.92), 0.3, 0.3); gm, _ = emis('dglow', (1.0, 0.6, 0.2), 6.0); lm, _ = emis('link', (1.0, 0.6, 0.2), 4.0)
    pts = []
    for k, (lat, lon) in enumerate(((20, -100), (-23, -68), (19, -155), (37, -3), (-90, 0), (32, -110), (10, 20), (45, 80))):
        la, lo = math.radians(lat), math.radians(lon); p = Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))) * 6.05
        g = bpy.data.objects.new(f'Dish{k}', None); sc.collection.objects.link(g); g.location = p; g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(p.normalized())
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.45, radius2=0.05, depth=0.25, location=(0, 0, 0.35), rotation=(math.pi, 0, 0)); c = bpy.context.object; c.data.materials.append(dm); c.parent = g
        sph(f'DG{k}', (0, 0, 0.5), 0.08, gm, g); popin(g, 0.4 + 0.25 * k, 1.0, 0.3); pts.append(p * 1.08)
    for k in range(len(pts) - 1):
        a_, b_ = pts[k], pts[k + 1]; d = b_ - a_; o = cyl(f'Link{k}', tuple((a_ + b_) / 2), 0.03, d.length, lm, v=8)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); popin(o, 2.8 + 0.12 * k, (1, 1, 1), 0.3)
    rg = blackhole('Ring', (0, 0, 10.5), 1.2, dur=DUR, cam=cam, disk_on=False); popin(rg, 4.6, 1.0, 0.6)
    E.rotation_euler = (0, 0, 0); E.keyframe_insert('rotation_euler', frame=0); E.rotation_euler = (0, 0, 0.6); E.keyframe_insert('rotation_euler', frame=F(DUR))
    key(0, (0, -20, 6), (0, 0, 2)); key(DUR, (6, -22, 10), (0, 0, 6))
if SCN == 'ring':
    space(300); r_m = bh_disk_mat('m87', inner=(1, 0.85, 0.5), mid=(1.0, 0.45, 0.1), outer=(0.4, 0.05, 0.0), strength=5.0)
    o = disk('M87', 1.0, 2.6, r_m); 
    for nd in r_m.node_tree.nodes:
        if nd.type == 'MAP_RANGE': nd.inputs['From Min'].default_value = 1.0; nd.inputs['From Max'].default_value = 2.6
    o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 10, 0)
    blk = mat('blk', (0, 0, 0), 1.0); sph('Shadow', (0, 10.05, 0), 1.0, blk, seg=48)
    o.keyframe_insert('rotation_euler', frame=0); o.rotation_euler = (math.pi / 2, 0.5, 0); o.keyframe_insert('rotation_euler', frame=F(DUR))
    key(0, (0, 4.5, 0), (0, 10, 0)); key(DUR, (0, -6, 0.5), (0, 10, 0))
if SCN == 'drives':
    space(400); E = earth('Earth', (0, 0, 0), 6.0)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (0.8, 0.2, -0.7)
    snow = mat('snow', (0.95, 0.97, 1.0), 0.6); cap = sph('Ice', (0, 0, -5.4), 2.8, snow, seg=32); cap.scale = (1, 1, 0.3)
    stn = box('Station', (0.4, -0.6, -6.05), (0.6, 0.4, 0.25), mat('stn', (0.8, 0.2, 0.15), 0.4))
    pl = bpy.data.objects.new('Plane', None); sc.collection.objects.link(pl); pl.scale = (2.2, 2.2, 2.2)
    wm = mat('plane', (0.92, 0.93, 0.95), 0.3, 0.4)
    cyl('Fus', (0, 0, 0), 0.22, 2.4, wm, (math.pi / 2, 0, 0), parent=pl); box('Wing', (0, 0.1, 0), (2.6, 0.5, 0.06), wm, parent=pl); box('Tail', (0, 1.1, 0.35), (0.06, 0.4, 0.6), wm, parent=pl)
    cm = mat('crate', (0.75, 0.55, 0.3), 0.7); hm_, _ = emis('hdd', (0.3, 0.8, 1.0), 4.0)
    for k in range(4):
        b_ = box(f'Crate{k}', (0, 2.0 + 0.9 * k, -0.4), (0.5, 0.5, 0.5), cm, parent=pl); box(f'Lbl{k}', (0, 2.0 + 0.9 * k, -0.14), (0.3, 0.3, 0.02), hm_, parent=pl)
    for f in range(0, F(DUR) + 1, 2):
        t = f / FPS; a_ = -1.2 + 2.4 * t / DUR; p = Vector((8.0 * math.sin(a_), -8.0 * math.cos(a_) * 0.6, 3.0 - 7.0 * t / DUR))
        pl.location = p; pl.keyframe_insert('location', frame=f)
        nx = Vector((8.0 * math.cos(a_), 8.0 * math.sin(a_) * 0.6, -7.0 / DUR * DUR / 2.4)); pl.rotation_mode = 'QUATERNION'
        pl.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(nx.normalized()); pl.keyframe_insert('rotation_quaternion', frame=f)
    key(0, (0, -24, 6), (0, 0, 1)); key(DUR, (5, -24, -3), (0, 0, -3))
if SCN == 'galaxy':
    space(300); cols = [emis(f'g{i}', c, 2.2)[0] for i, c in enumerate(((0.8, 0.85, 1.0), (1.0, 0.85, 0.6), (0.6, 0.7, 1.0)))]
    for i in range(1400):
        arm = i % 2; t = R.uniform(0.2, 1.0); th = arm * math.pi + 4.2 * t + R.gauss(0, 0.25); rr = 20 * t
        sph('S', (rr * math.cos(th) + R.gauss(0, 0.6), rr * math.sin(th) + R.gauss(0, 0.6), R.gauss(0, 0.4)), R.uniform(0.05, 0.13), R.choice(cols), seg=6)
    core, _ = emis('core', (1.0, 0.7, 0.35), 3.0); sph('Core', (0, 0, 0), 1.2, core, seg=24)
    em, _ = emis('earthm', (0.2, 0.6, 1.0), 10.0); bm_, _ = emis('bh1', (0.7, 0.3, 1.0), 10.0)
    E_ = sph('EarthPt', (11, 4, 0.3), 0.35, em, seg=16); B_ = sph('BH1Pt', (11.9, 4.6, 0.3), 0.3, bm_, seg=16)
    for o in (E_, B_): popin(o, 2.0, 1.0, 0.4)
    key(0, (0, -40, 26), (0, 0, 0)); key(DUR, (7, -12, 9), (11.4, 4.3, 0))
if SCN == 'merge':
    space(300)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=60, location=(0, 20, -4)); gr = bpy.context.object
    gm, _ = emis('gridm', (0.3, 0.6, 1.0), 2.0); gr.data.materials.append(gm); wf = gr.modifiers.new('WF', 'WIREFRAME'); wf.thickness = 0.03
    wv = gr.modifiers.new('Wave', 'WAVE'); wv.start_position_x = 0; wv.start_position_y = 0; wv.height = 0.6; wv.width = 3.0; wv.speed = 0.35; wv.time_offset = -F(DUR * 0.55); wv.falloff_radius = 60
    gr.modifiers.move(1, 0)
    bA = blackhole('BHA', (0, 20, 0), 1.0, dur=DUR, cam=cam); bB = blackhole('BHB', (0, 20, 0), 1.2, dur=DUR, cam=cam)
    TM = DUR * 0.55
    for f in range(0, F(DUR) + 1, 1):
        t = f / FPS
        if t < TM:
            u = t / TM; rr = 6 * (1 - u) ** 0.7 + 0.3; ang = 40 * u ** 1.6
            bA.location = (rr * math.cos(ang), 20 + rr * math.sin(ang), 0); bB.location = (-rr * math.cos(ang), 20 - rr * math.sin(ang), 0)
        else: bA.location = bB.location = (0, 20, 0)
        bA.keyframe_insert('location', frame=f); bB.keyframe_insert('location', frame=f)
    ks(bA, TM - 0.05, 1.0); ks(bA, TM + 0.05, 0.0); ks(bB, TM, 1.2); ks(bB, TM + 0.3, 1.8)
    fl, fe = emis('flash', (1, 0.95, 0.85), 0.0); sph('Flash', (0, 20, 0), 2.5, fl, seg=24)
    fe.inputs['Strength'].default_value = 0; fe.inputs['Strength'].keyframe_insert('default_value', frame=F(TM - 0.1))
    fe.inputs['Strength'].default_value = 40; fe.inputs['Strength'].keyframe_insert('default_value', frame=F(TM))
    fe.inputs['Strength'].default_value = 0; fe.inputs['Strength'].keyframe_insert('default_value', frame=F(TM + 0.5))
    key(0, (0, -6, 10), (0, 20, -1)); key(DUR, (5, -10, 8), (0, 20, -2))
if SCN == 'ligo':
    world((0.02, 0.03, 0.05), 0.8); ground = mat('ground', (0.25, 0.3, 0.2), 0.9); box('Ground', (0, 0, -0.1), (200, 200, 0.2), ground)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (0.9, 0.2, -0.7)
    pipe = mat('pipe', (0.85, 0.85, 0.82), 0.4, 0.3); lz, lze = emis('laser', (1.0, 0.1, 0.1), 8.0)
    armX = cyl('ArmX', (20, 0, 0.6), 0.5, 40, pipe, (0, math.pi / 2, 0)); armY = cyl('ArmY', (0, 20, 0.6), 0.5, 40, pipe, (math.pi / 2, 0, 0))
    box('Hall', (0, 0, 1.5), (5, 5, 3), mat('hall', (0.8, 0.8, 0.78), 0.6))
    for n_, p in (('EndX', (40, 0, 1.2)), ('EndY', (0, 40, 1.2))): box(n_, p, (3, 3, 2.4), mat(n_ + 'm', (0.8, 0.8, 0.78), 0.6))
    bx = cyl('BeamX', (20, 0, 1.3), 0.06, 40, lz, (0, math.pi / 2, 0)); by = cyl('BeamY', (0, 20, 1.3), 0.06, 40, lz, (math.pi / 2, 0, 0))
    rg, _ = emis('wave', (0.3, 0.6, 1.0), 2.5)
    for k in range(3):
        wr = torus(f'Ripple{k}', (20, 20, 2), 1.0, 0.012, rg); t0 = 1.6 + 0.35 * k
        for t, s_ in ((0, (0, 0, 0)), (t0, (1, 1, 1)), (t0 + 3.0, (40, 40, 1)), (t0 + 3.05, (0, 0, 0))): wr.scale = s_; wr.keyframe_insert('scale', frame=F(t))
    for f in range(F(2.6), F(4.6), 2):
        t = f / FPS; s_ = 1 + 0.05 * math.sin(28 * t)
        armX.scale = (1, 1, s_); armX.keyframe_insert('scale', frame=f); armY.scale = (1, 1, 2 - s_); armY.keyframe_insert('scale', frame=f)
    key(0, (-25, -30, 30), (15, 15, 0)); key(DUR, (-18, -22, 22), (12, 12, 0))
if SCN == 'lensing':
    space(800); bh = blackhole('BH', (0, 30, 0), 3.0, dur=DUR, cam=cam)
    sm, _ = emis('ering', (0.9, 0.95, 1.0), 8.0)
    for k in range(160):   # Einstein ring of starlight just outside the shadow
        a_ = 2 * math.pi * k / 160; rr = 3.0 * 1.45 + R.gauss(0, 0.08)
        o = sph(f'E{k}', (rr * math.cos(a_), 30 - 0.5, rr * math.sin(a_)), 0.05, sm, seg=6); ks(o, 0, 0.0); ks(o, 2.0 + 0.01 * k, 0.0); ks(o, 3.2 + 0.01 * k, 1.0)
    key(0, (0, -30, 4), (0, 30, 0)); key(DUR, (0, 12, 1.0), (0, 30, 0))
if SCN == 'clocks':
    space(400); bh = blackhole('BH', (6, 30, -2), 4.0, dur=DUR, cam=cam)
    cA, hA = clock('ClkNear', (3.0, 14, 2.6), 1.4, (1.0, 0.4, 0.15)); cB, hB = clock('ClkFar', (-4.0, 12, 1.5), 1.4, (0.3, 0.7, 1.0))
    for hnd, turns in ((hA, 0.6), (hB, 3.2)):
        hnd.rotation_euler = (0, 0, 0); hnd.keyframe_insert('rotation_euler', frame=0); hnd.rotation_euler = (0, -turns * 2 * math.pi, 0); hnd.keyframe_insert('rotation_euler', frame=F(DUR))
        for fc in (hnd.animation_data.action.fcurves if hasattr(hnd.animation_data.action, 'fcurves') else []):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    a = astronaut('Astro', 0.6); a.location = (3.5, 14, -1.0)
    key(0, (-0.5, -4, 2), (0, 14, 1.0)); key(DUR, (-0.5, -2, 1.8), (0, 14, 1.0))
if SCN == 'spaghetti':
    space(500); bh = blackhole('BH', (0, 25, 0), 4.0, dur=DUR, cam=cam)
    a = astronaut('Astro', 1.0); a.location = (2.2, 15, 0); a.rotation_euler = (math.pi / 2, 0, 0); studio_lights((2, 15, 0), 1.2)
    for t, s_ in ((0, (1, 1, 1)), (1.5, (1, 1, 1)), (4.0, (0.6, 0.6, 3.0)), (6.5, (0.25, 0.25, 9.0)), (DUR, (0.15, 0.15, 14.0))):
        a.scale = s_; a.keyframe_insert('scale', frame=F(t))
    kloc(a, 0, (2.2, 13, 0)); kloc(a, DUR, (2.0, 19, 0))
    key(0, (12, 8, 2.5), (2, 16, 0)); key(DUR, (15, 6, 3.5), (2, 19, 0))
if SCN == 'smallbig':
    space(500); bs = blackhole('BHs', (-9, 30, 0), 1.0, dur=DUR, cam=cam); bb = blackhole('BHb', (9, 30, 0), 4.5, dur=DUR, cam=cam)
    aL = astronaut('AstroL', 1.4); aR = astronaut('AstroR', 1.4); studio_lights((0, 24, 0), 3.0)
    kloc(aL, 0, (-9, 22, 0)); kloc(aL, DUR * 0.7, (-9, 27.5, 0)); kloc(aR, 0, (9, 18, 0)); kloc(aR, DUR, (9, 25.2, 0))
    for t, s_ in ((0, (1.4, 1.4, 1.4)), (DUR * 0.3, (1.4, 1.4, 1.4)), (DUR * 0.7, (0.2, 0.2, 12.0))): aL.scale = s_; aL.keyframe_insert('scale', frame=F(t))
    aL.rotation_euler = (math.pi / 2, 0, 0); aR.rotation_euler = (math.pi / 2, 0, 0)
    key(0, (0, 4, 4), (0, 26, 0)); key(DUR, (0, 8, 3.5), (0, 27, 0))
if SCN == 'inside':
    space(400); bh = blackhole('BH', (0, 20, 0), 5.0, dur=DUR, cam=cam)
    qm, _ = emis('q', (1.0, 0.85, 0.4), 6.0); q = text('Q', '?', (0, 13.5, 0), 3.0, qm, (math.pi / 2, 0, 0), ext=0.2); popin(q, 3.0, 1.0, 0.5)
    key(0, (0, -10, 1), (0, 20, 0)); key(2.6, (0, 9.5, 0.3), (0, 20, 0)); key(DUR, (0, 9.0, 0.3), (0, 20, 0))
if SCN == 'sun':
    space(400); sun_m, sun_e = emis('sunm', (1.0, 0.4, 0.06), 1.8); S_ = sph('Sun', (0, 0, 0), 3.0, sun_m, seg=48)
    sl = bpy.data.lights.new('SunL', 'POINT'); sl.energy = 60000; sl.shadow_soft_size = 3; slo = bpy.data.objects.new('SunL', sl); sc.collection.objects.link(slo)
    sl.energy = 60000; sl.keyframe_insert('energy', frame=F(2.0)); sl.energy = 0; sl.keyframe_insert('energy', frame=F(3.2))
    ks(S_, 0, 1.0); ks(S_, 2.0, 1.0); ks(S_, 3.2, 0.0)
    bh = blackhole('BH', (0, 0, 0), 0.5, dur=DUR, cam=cam); popin(bh, 3.1, 1.0, 0.5)
    em = mat('earthm', (0.15, 0.4, 0.9), 0.5); E_ = sph('Earth', (12, 0, 0), 1.2, em, seg=32)
    tint_keys(em, [(0, (0.7, 0.85, 1.0), 0.0), (3.4, (0.7, 0.85, 1.0), 0.0), (DUR, (0.7, 0.85, 1.0), 0.6)])
    b_ = em.node_tree.nodes['Principled BSDF']
    for t, c in ((0, (0.15, 0.4, 0.9)), (3.5, (0.15, 0.4, 0.9)), (DUR, (0.85, 0.92, 1.0))):
        b_.inputs['Base Color'].default_value = (*c, 1); b_.inputs['Base Color'].keyframe_insert('default_value', frame=F(t))
    om, _ = emis('orbit', (0.4, 0.6, 1.0), 1.5); torus('Orbit', (0, 0, 0), 12, 0.03, om)
    for f in range(0, F(DUR) + 1, 2):
        a_ = 0.5 * f / FPS; E_.location = (12 * math.cos(a_), 12 * math.sin(a_), 0); E_.keyframe_insert('location', frame=f)
    key(0, (0, -26, 12), (0, 0, 0)); key(DUR, (6, -24, 10), (0, 0, 0))
finish(0, F(DUR))
