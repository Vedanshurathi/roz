#!/usr/bin/env python3
"""Reel 10 ("GPS: Einstein ka raaz") 3D scenes (bpy, Cycles CPU), on the reel 9 look (bevelled glossy props, area/rim lights, DOF).
  hook  (9:16, line 0): a phone map; your blue dot, and a red "Einstein-less" pin drifting 10 km away along the road; the camera
        pulls back through the screen into space: Earth, stars and GPS satellites orbiting.
  flow  (6:5 card, lines 2-6): Earth's curve with your phone; 4 satellites send expanding signal rings ("main yahan hoon + time"),
        the phone only listens; 4 distance spheres meet at the phone (pin); a satellite clock runs fast (+38 µs/day) and is
        corrected, else a ghost pin slides 10 km away.
  python3 gps3d.py build <hook|flow> <work_dir> <data.json>
  python3 gps3d.py render <hook|flow> <work_dir> [--w 540] [--samples 4] [--frames a:b] [--stills 1,2]"""
import sys, json, math, random, time
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

MODE, SCN, WORK = sys.argv[1], sys.argv[2], Path(sys.argv[3]); WORK.mkdir(parents=True, exist_ok=True)
FPS = 24; BL = WORK / f'{SCN}.blend'
def opt(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d

if MODE == 'render':
    bpy.ops.wm.open_mainfile(filepath=str(BL)); sc = bpy.context.scene; W = int(opt('--w', '540'))
    sc.render.resolution_x = W; sc.render.resolution_y = W * 16 // 9 if SCN == 'hook' else W * 5 // 6
    sc.cycles.samples = int(opt('--samples', '4'))
    sc.cycles.use_denoising = True; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'FAST'
    st = opt('--stills')
    if st: frames = [int(round(float(s) * FPS)) for s in st.split(',')]
    else:
        fa, fb = (int(x) for x in opt('--frames', f'{sc.frame_start}:{sc.frame_end + 1}').split(':')); frames = range(fa, min(fb, sc.frame_end + 1))
    out = WORK / (f'{SCN}_stills' if st else f'{SCN}_frames'); out.mkdir(exist_ok=True)
    for f in frames:
        p = out / f'f{f:05d}.png'
        if p.exists() and not st: continue
        sc.frame_set(f); sc.render.filepath = str(p) + '.tmp.png'; t1 = time.time(); bpy.ops.render.render(write_still=True)
        Path(str(p) + '.tmp.png').rename(p); print('frame', f, round(time.time() - t1, 1), flush=True)
    sys.exit(0)

# ------------------------------------------------------------------ helpers
D = json.load(open(sys.argv[4])); L = D['lines']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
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

# ================================================================== HOOK
if SCN == 'hook':
    T0, TQ = st(0), st(1)
    world((0.0, 0.0, 0.0), 0.0)
    stars(500, 400)
    E = earth('Earth', (0, 0, -60), 50)
    studio_lights((0, 0, 0), 4.0)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.5; so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (0.9, 0.3, -0.6)
    sats = []
    for k in range(6):
        sg = satellite(f'Sat{k}', 1.6); a0 = k * math.pi / 3
        for f in range(0, F(TQ) + 6, 3):
            a = a0 + 0.05 * f / FPS; sg.location = (70 * math.cos(a), 70 * math.sin(a) * 0.35 + 10, -60 + 70 * math.sin(a) * 0.94); sg.keyframe_insert('location', frame=f)
        sats.append(sg)
    # the phone map (a big lit plane near the camera's start)
    map_texture(WORK / 'map.png')
    mp = bpy.data.objects.new('MapG', None); sc.collection.objects.link(mp); mp.location = (0, 0, 0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); pl = bpy.context.object; pl.scale = (4.5, 8, 1); pl.data.materials.append(img_emis('mapm', WORK / 'map.png', 1.3)); pl.parent = mp
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.reset(); bpy.ops.object.mode_set(mode='OBJECT')
    blue = pin('You', (0.15, 0.45, 1.0), 1.2); blue.location = (0.15, -1.0, 0.0)
    red = pin('Err', (1.0, 0.15, 0.1), 1.2)
    D1 = wt(0, '10') - 0.3
    kloc(red, 0, (0.15, -1.0, 0.0)); kloc(red, D1, (0.15, -1.0, 0.0)); kloc(red, D1 + 1.3, (0.4, 3.4, 0.0))
    ks(red, 0, 0.0); ks(red, 0.35, 0.0); ks(red, 0.6, 1.3); ks(red, 0.75, 1.2)
    dm, _ = emis('dash', (1.0, 0.2, 0.15), 4.0)
    for k in range(8):
        o = box('Dash', (0.15 + 0.03 * k, -0.6 + 0.5 * k, 0.03), (0.08, 0.28, 0.02), dm); popin(o, D1 + 0.15 * k, (0.08, 0.28, 0.02), 0.15)
    # camera: top-down over the map → pull back through it and up into space
    key = cam_rig(30, True)
    key(0, (0.2, -1.2, 9.0), (0.2, 0.6, 0)); key(D1 + 1.4, (0.25, -0.6, 10.5), (0.3, 1.2, 0))
    key(D1 + 2.3, (0.5, -20, 60), (0, 20, -20)); key(TQ + 0.2, (0, -160, 100), (0, 0, -60))
    focus = bpy.data.objects.new('Focus', None); sc.collection.objects.link(focus); kloc(focus, 0, (0.2, 0.5, 0)); kloc(focus, D1 + 2.3, (0, 10, -20)); kloc(focus, TQ, (0, 0, -40))
    dof(sc.camera, focus, 5.6)
    finish(0, F(TQ) + 4)

# ================================================================== FLOW
if SCN == 'flow':
    T1, T2, T3, T4, T5, TE = st(2), st(3), st(4), st(5), st(6), st(7)
    world((0.0, 0.0, 0.0), 0.0)
    stars(400, 300)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (0.7, 0.4, -0.5)
    studio_lights((0, 0, 5), 3.0)
    E = earth('Earth', (0, 0, -40), 40)
    PH = Vector((0, 0, 0.3))
    ph = phone('Phone', tuple(PH + Vector((0, 0, 0.9))), 0.0, WORK / 'map.png' if (WORK / 'map.png').exists() else WORK / 'mapf.png', 0.6)
    if not (WORK / 'map.png').exists(): map_texture(WORK / 'mapf.png')
    SATP = [Vector((-9, 6, 13)), Vector((-3, 9, 17)), Vector((4, 8, 15)), Vector((10, 5, 12))]
    COLS = [(0.3, 0.7, 1.0), (0.3, 1.0, 0.55), (1.0, 0.75, 0.25), (1.0, 0.4, 0.8)]
    sats = []
    for k, p in enumerate(SATP):
        sg = satellite(f'Sat{k}', 2.0); sg.location = tuple(p); popin(sg, T1 + 0.2 + 0.15 * k, 2.0, 0.35)
        sg.rotation_euler = (0, 0, 0.3 * k); sg.keyframe_insert('rotation_euler', frame=F(T1)); sg.rotation_euler = (0, 0, 0.3 * k + 0.6); sg.keyframe_insert('rotation_euler', frame=F(TE + 1)); sats.append(sg)
    # s1: each satellite broadcasts rings ("main yahan hoon + time")
    for k, p in enumerate(SATP):
        for j in range(3):
            t0 = T1 + 1.2 + 0.25 * k + 1.1 * j; ring(f'R{k}{j}', COLS[k], 0.3, t0, t0 + 2.2, tuple(p), 6.0)
    tw, _ = emis('lbl', (1, 1, 1), 4.0)
    for k, p in enumerate(SATP):
        o = text(f'Hi{k}', "I'm here + time", tuple(p + Vector((0, -0.8, 2.6))), 0.7, tw); popin(o, wt(2, 'बोलते') + 0.1 * k, 1.0, 0.3); ks(o, T2 - 0.1, 1.0); ks(o, T2 + 0.15, 0.0)
    # s2: the phone only listens: beams come in, a big ear/"listening" glow; distance lines
    lm, le = emis('listen', (0.3, 1.0, 0.6), 0.0)
    halo = torus('Halo', tuple(PH + Vector((0, 0, 0.9))), 1.3, 0.05, lm, (math.pi / 2, 0, 0))
    le.inputs['Strength'].default_value = 0; le.inputs['Strength'].keyframe_insert('default_value', frame=F(T2))
    le.inputs['Strength'].default_value = 6; le.inputs['Strength'].keyframe_insert('default_value', frame=F(T2 + 0.4))
    le.inputs['Strength'].default_value = 1.5; le.inputs['Strength'].keyframe_insert('default_value', frame=F(T4))
    def beam(n, a, b, col):
        m, e = emis(n, col, 2.5); a = Vector(a); b = Vector(b); d = b - a
        o = cyl(n, tuple((a + b) / 2), 0.05, d.length, m, v=10); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o
    for k, p in enumerate(SATP):
        o = beam(f'B{k}', tuple(p), tuple(PH + Vector((0, 0, 1.0))), COLS[k]); popin(o, wt(3, 'दूरी') - 0.3 + 0.12 * k, (1, 1, 1), 0.3)
    # s3: four big translucent spheres meet at the phone → a pin pops
    glassm = []
    for k, p in enumerate(SATP):
        m = bpy.data.materials.new(f'Sph{k}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*COLS[k], 1); e.inputs['Strength'].default_value = 0.7
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.08; mx = nt.nodes.new('ShaderNodeMixShader'); oo = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(lw.outputs['Facing'], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], oo.inputs[0])
        r_ = (p - (PH + Vector((0, 0, 1.0)))).length
        o = sph(f'Dist{k}', tuple(p), r_, m, seg=48); popin(o, T3 - 0.1 + 0.2 * k, 1.0, 0.5); ks(o, T4 - 0.2, 1.0); ks(o, T4 + 0.2, 0.0)
    pn = pin('Pin', (0.15, 0.5, 1.0), 1.4); pn.location = tuple(PH + Vector((0.9, 0, 1.6))); popin(pn, wt(4, 'location') - 0.1, 1.4, 0.4)
    # s4/s5: clocks — satellite clock runs fast; then corrected (else a ghost pin drifts 10 km)
    def clock(n, loc, s, col):
        g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.location = loc; g.scale = (s,) * 3
        face = mat(n + 'f', (0.95, 0.95, 0.92), 0.4, 0, (1, 1, 1), 0.6); rim = mat(n + 'r', col, 0.3, 0.8, col, 1.0)
        cyl(n + 'Face', (0, 0, 0), 1.0, 0.12, face, (math.pi / 2, 0, 0), 48, g); torus(n + 'Rim', (0, 0, 0), 1.02, 0.08, rim, (math.pi / 2, 0, 0), g)
        hand = bpy.data.objects.new(n + 'Hand', None); sc.collection.objects.link(hand); hand.parent = g; hand.location = (0, -0.1, 0)
        box(n + 'H', (0, 0, 0.42), (0.07, 0.03, 0.84), mat(n + 'h', (0.05, 0.05, 0.05), 0.4), parent=hand)
        return g, hand
    cS, hS = clock('ClkSat', (4.0, 6.0, 10.5), 1.6, (1.0, 0.6, 0.15)); cG, hG = clock('ClkGnd', (-3.0, 0.0, 3.4), 1.4, (0.3, 0.7, 1.0))
    for o in (cS, cG): popin(o, st(5) - 0.05, 1.6 if o is cS else 1.4, 0.4)
    ta, tb = st(5), st(6) - 0.2
    for hnd, turns in ((hS, 3.4), (hG, 3.0)):
        hnd.rotation_euler = (0, 0, 0); hnd.keyframe_insert('rotation_euler', frame=F(ta)); hnd.rotation_euler = (0, -turns * 2 * math.pi, 0); hnd.keyframe_insert('rotation_euler', frame=F(tb))
    plus = text('Plus38', '+38 µs/day', (4.0, 5.8, 12.9), 0.8, mat('pl', (1, 0.6, 0.2), 0.3, 0, (1.0, 0.55, 0.15), 3.0)); popin(plus, wt(5, 'तेज़') - 0.1, 1.0, 0.3)
    ghost = pin('Ghost', (1.0, 0.15, 0.1), 1.4); g0 = PH + Vector((0.9, 0, 1.6))
    popin(ghost, wt(6, 'वरना') - 0.1, 1.4, 0.3); kloc(ghost, wt(6, 'वरना') - 0.1, tuple(g0)); kloc(ghost, wt(6, 'गलती') + 0.2, tuple(g0 + Vector((7, 3, -0.6))))
    fix, _ = emis('fix', (0.3, 1.0, 0.5), 4.0)
    ck = bpy.data.objects.new('Check', None); sc.collection.objects.link(ck); ck.location = cS.location + Vector((2.0, 0, 0))
    box('Ck1', (-0.3, 0, -0.1), (0.22, 0.2, 0.7), fix, (0, 0.8, 0), ck); box('Ck2', (0.25, 0, 0.12), (0.22, 0.2, 1.3), fix, (0, -0.6, 0), ck)
    popin(ck, wt(6, 'ठीक') - 0.05, 1.0, 0.35)
    # camera
    key = cam_rig(28, False)
    key(T1 - 0.3, (0, -18, 8), (0, 4, 9)); key(T2 - 0.4, (1.5, -16, 9), (0, 5, 11))
    key(T2 + 0.3, (1.5, -8, 3.5), (0, 0, 1.4)); key(T3 - 0.3, (0, -12, 6), (0, 2, 4))
    key(T3 + 0.4, (0, -24, 10), (0, 3, 7)); key(T4 - 0.3, (2, -22, 11), (0, 3, 8))
    key(T4 + 0.3, (0.5, -14, 7.5), (0.5, 3, 7)); key(T5 - 0.3, (1, -13, 7.5), (0.5, 3, 7))
    key(T5 + 0.4, (2, -14, 7), (2, 2, 3)); key(TE + 0.2, (4, -16, 7), (4, 2, 2.5))
    finish(F(T1) - 6, F(TE) + 4)
