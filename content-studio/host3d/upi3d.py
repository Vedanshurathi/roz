#!/usr/bin/env python3
"""Reel 8 ("UPI se paise seconds mein kaise?") 3D scenes (bpy, Cycles CPU).
  hook  (9:16, lines 0-1): a night chai stall; a phone scans the QR, a glowing ₹10 coin flies out, loops through 4 glowing
        pillars (app → NPCI → bank → bank) in the sky and comes back "ting"; then a crane up over a night city full of
        flying payment sparks ("har second ~9,500").
  flow  (6:5 card, lines 3-6): phone (UPI app) → NPCI hub tower → your bank (PIN lock, −₹10) → shopkeeper's bank (+₹10, ✓).
  python3 upi3d.py build <hook|flow> <work_dir> <data.json>
  python3 upi3d.py render <hook|flow> <work_dir> [--w 540] [--samples 4] [--frames a:b] [--stills 1,2]"""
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

# ================================================================== HOOK
if SCN == 'hook':
    T0, T1, TQ = st(0), st(1), st(2)
    world((0.02, 0.025, 0.05), 0.6)
    wood = mat('wood', (0.35, 0.18, 0.08), 0.6); steel = mat('steel', (0.7, 0.7, 0.72), 0.25, 1.0); cloth = mat('tarp', (0.8, 0.25, 0.05), 0.8)
    ground = mat('ground', (0.08, 0.075, 0.07), 0.85); wall = mat('wall', (0.32, 0.11, 0.07), 0.9)
    box('Ground', (0, 0, -0.05), (80, 80, 0.1), ground)
    # stall
    box('Counter', (0, 0, 0.5), (2.2, 0.9, 1.0), wood); box('Top', (0, 0, 1.02), (2.3, 1.0, 0.05), mat('top', (0.2, 0.2, 0.22), 0.3, 0.6))
    for x in (-1.1, 1.1): cyl('Post', (x, 0.4, 1.6), 0.04, 3.2, steel)
    box('Roof', (0, 0.0, 3.2), (2.8, 1.8, 0.06), cloth, (0.18, 0, 0))
    box('Back', (0, 1.6, 1.8), (6, 0.2, 3.6), wall)
    for k, c in enumerate(((0.9, 0.75, 0.1), (0.1, 0.5, 0.8), (0.85, 0.2, 0.3))): box('Poster', (-1.6 + k * 1.4, 1.48, 2.0), (0.8, 0.02, 1.1), mat(f'pst{k}', c, 0.7))
    bulb_m, _ = emis('bulb', (1.0, 0.75, 0.4), 30.0); sph('Bulb', (0, 0.2, 2.75), 0.09, bulb_m)
    bl = bpy.data.lights.new('BulbL', 'POINT'); bl.energy = 160; bl.color = (1.0, 0.7, 0.4); bl.shadow_soft_size = 0.15
    blo = bpy.data.objects.new('BulbL', bl); sc.collection.objects.link(blo); blo.location = (0, 0.1, 2.6)
    kettle = cyl('Kettle', (-0.6, 0.1, 1.25), 0.2, 0.42, steel); cyl('Spout', (-0.36, 0.1, 1.32), 0.035, 0.3, steel, (0, 1.0, 0))
    glass = mat('chai', (0.75, 0.42, 0.18), 0.2, emit=(0.4, 0.2, 0.05), es=0.3)
    for k in range(5): cyl('Glass', (-0.15 + k * 0.17, -0.2, 1.11), 0.05, 0.16, glass, v=16)
    # QR stand (generic pattern, no brand)
    from PIL import Image, ImageDraw
    rq = random.Random(3); im = Image.new('RGB', (210, 260), (255, 255, 255)); d = ImageDraw.Draw(im)
    for i in range(21):
        for j in range(21):
            if rq.random() < 0.5: d.rectangle([10 + i * 9, 10 + j * 9, 18 + i * 9, 18 + j * 9], fill=(10, 10, 10))
    for (x, y) in ((10, 10), (136, 10), (10, 136)):
        d.rectangle([x, y, x + 63, y + 63], fill=(10, 10, 10)); d.rectangle([x + 9, y + 9, x + 54, y + 54], fill=(255, 255, 255)); d.rectangle([x + 18, y + 18, x + 45, y + 45], fill=(10, 10, 10))
    d.rectangle([0, 205, 210, 260], fill=(20, 120, 60)); d.text((60, 220), "SCAN & PAY", fill=(255, 255, 255))
    qp = WORK / 'qr.png'; im.save(qp)
    qm = bpy.data.materials.new('qr'); qm.use_nodes = True; nt = qm.node_tree; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(qp))
    nt.links.new(ti.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    stand = bpy.data.objects.new('Stand', None); sc.collection.objects.link(stand); stand.location = (0.55, -0.15, 1.05); stand.rotation_euler = (0, 0, 0)
    box('StandB', (0, 0, 0.17), (0.26, 0.03, 0.34), mat('standb', (0.95, 0.95, 0.95), 0.4), (0.25, 0, 0), stand)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.02, 0.17), rotation=(math.pi / 2 + 0.25, 0, 0)); q = bpy.context.object
    q.scale = (0.21, 0.26, 1); q.data.materials.append(qm); q.parent = stand
    # hand + phone scanning
    skin = mat('skin', (0.55, 0.36, 0.25), 0.55); black = mat('ph', (0.02, 0.02, 0.025), 0.3)
    scr_m, scr_e = emis('screen', (0.15, 0.45, 1.0), 2.5)
    hand = bpy.data.objects.new('Hand', None); sc.collection.objects.link(hand)
    box('Phone', (0, 0, 0), (0.08, 0.012, 0.16), black, parent=hand)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.0065, 0), rotation=(math.pi / 2, 0, 0)); s_ = bpy.context.object; s_.scale = (0.072, 0.15, 1); s_.data.materials.append(scr_m); s_.parent = hand
    sph('Palm', (0, 0.03, -0.05), 0.055, skin, hand); cyl('Arm', (0, 0.14, -0.15), 0.045, 0.35, skin, (1.1, 0, 0), parent=hand)
    TAP = wt(0, 'चाय') + 0.1
    kloc(hand, 0, (0.75, -1.2, 1.35)); kloc(hand, TAP, (0.58, -0.55, 1.27)); kloc(hand, TAP + 1.2, (0.58, -0.55, 1.27)); kloc(hand, TAP + 1.8, (0.8, -1.3, 1.3))
    hand.rotation_euler = (0.25, 0, 0)
    for t, c in ((0, (0.15, 0.45, 1.0)), (TAP + 0.3, (0.15, 0.45, 1.0)), (TAP + 0.45, (0.1, 0.9, 0.35)), (TAP + 1.6, (0.1, 0.9, 0.35))):
        scr_e.inputs['Color'].default_value = (*c, 1); scr_e.inputs['Color'].keyframe_insert('default_value', frame=F(t))
    # four glowing pillars in the sky + the coin's loop
    PCOL = [(0.2, 0.55, 1.0), (1.0, 0.45, 0.1), (0.3, 0.9, 0.5), (0.85, 0.3, 1.0)]
    PILL = [(-4.5, 13, 9), (-1.5, 15, 12), (1.5, 15, 12), (4.5, 13, 9)]
    for i, (p, c) in enumerate(zip(PILL, PCOL)):
        pm, _ = emis(f'pil{i}', c, 1.1); o = cyl(f'Pillar{i}', (p[0], p[1], p[2] / 2), 0.35, p[2], pm, v=24); popin(o, TAP + 0.6 + 0.15 * i, 1.0, 0.4)
        ring = torus(f'PRing{i}', (p[0], p[1], p[2] + 0.3), 0.9, 0.06, pm); popin(ring, TAP + 0.7 + 0.15 * i, 1.0, 0.4)
    coin = coin_obj('Coin', 0.16)
    path = [(0.58, -0.5, 1.35)] + [(p[0], p[1], p[2] + 0.3) for p in PILL] + [(0.3, -1.2, 5.0)]
    tA = TAP + 0.5; tB = T1 - 0.35; ks(coin, 0, 0.0); ks(coin, tA - 0.01, 0.0); ks(coin, tA + 0.2, 1.0)
    for k, p in enumerate(path): kloc(coin, tA + (tB - tA) * k / (len(path) - 1), p)
    ks(coin, tB, 1.0); ks(coin, tB + 0.2, 1.6); ks(coin, tB + 0.45, 0.0)
    coin.rotation_euler = (0, 0, 0); coin.keyframe_insert('rotation_euler', frame=F(tA)); coin.rotation_euler = (0, 0, 40); coin.keyframe_insert('rotation_euler', frame=F(tB))
    # night city (line 1): buildings with lit windows + many flying payment sparks
    winm, _ = emis('win', (1.0, 0.72, 0.38), 0.7); bcol = [mat(f'bd{i}', c, 0.8) for i, c in enumerate(((0.12, 0.12, 0.15), (0.16, 0.13, 0.12), (0.1, 0.12, 0.16)))]
    for i in range(70):
        x, y = R.uniform(-60, 60), R.uniform(22, 120); h = R.uniform(8, 38); w = R.uniform(4, 9)
        if abs(x) < 9 and y < 30: continue
        box('Bld', (x, y, h / 2), (w, w, h), R.choice(bcol))
        for fl in range(2, int(h), 3):
            if R.random() < 0.7: box('Win', (x, y - w / 2 - 0.02, fl), (w * 0.8, 0.05, 0.9), winm)
    bpy.ops.object.select_all(action='DESELECT'); ws = [o for o in sc.objects if o.name.startswith('Win')]
    for o in ws: o.select_set(True)
    bpy.context.view_layer.objects.active = ws[0]; bpy.ops.object.join()
    spark_cols = [emis(f'sp{i}', c, 9.0)[0] for i, c in enumerate(((1.0, 0.7, 0.2), (0.3, 0.7, 1.0), (0.3, 1.0, 0.5)))]
    for i in range(90):
        s = sph('Spark', (0, 0, 0), 0.28, R.choice(spark_cols), seg=8)
        a = Vector((R.uniform(-55, 55), R.uniform(25, 115), R.uniform(10, 40))); b = Vector((R.uniform(-55, 55), R.uniform(25, 115), R.uniform(10, 40)))
        mid = (a + b) / 2 + Vector((0, 0, R.uniform(8, 20)))
        t0 = T1 - 0.6 + R.uniform(0, 1.2); dur = R.uniform(1.2, 2.2)
        while t0 < TQ + 0.5:
            for k in range(5):
                u = k / 4; p = (1 - u) ** 2 * a + 2 * (1 - u) * u * mid + u * u * b
                kloc(s, t0 + dur * u, tuple(p))
            a, b = b, Vector((R.uniform(-55, 55), R.uniform(25, 115), R.uniform(10, 40))); mid = (a + b) / 2 + Vector((0, 0, R.uniform(8, 20))); t0 += dur
        ks(s, 0, 0.0); ks(s, T1 - 0.7, 0.0); ks(s, T1 - 0.2, 1.0)
    # camera: on the phone + QR → follow the coin up through the pillars → back down on "ting" → crane up over the city
    key = cam_rig(26, True)
    key(0, (1.75, -2.5, 1.75), (0.45, -0.2, 1.2)); key(TAP + 0.2, (1.4, -2.1, 1.6), (0.5, -0.25, 1.22))
    key(tA + 0.9, (0.0, -15.0, 6.0), (0, 13, 9)); key(tA + (tB - tA) * 0.55, (0.5, -13.0, 8.0), (0.5, 14, 11))
    key(tB, (0.3, -10.0, 7.0), (0.5, 10, 8)); key(T1 + 0.3, (0.0, -9.0, 8.0), (0, 22, 11))
    key(T1 + 2.2, (0, -8, 20), (0, 50, 16)); key(TQ + 0.2, (0, -2, 34), (0, 60, 18))
    finish(0, F(TQ) + 4)

# ================================================================== FLOW
if SCN == 'flow':
    T1, T2, T3, T4, TE = st(3), st(4), st(5), st(6), st(7)
    world((0.015, 0.02, 0.04), 0.7)
    floor = mat('floor', (0.03, 0.035, 0.05), 0.25, 0.3); box('Floor', (0, 0, -0.05), (80, 80, 0.1), floor)
    gridm, _ = emis('grid', (0.15, 0.3, 0.6), 0.8)
    for k in range(-20, 21, 2):
        box('GX', (k, 0, 0.002), (0.02, 60, 0.004), gridm); box('GY', (0, k, 0.002), (60, 0.02, 0.004), gridm)
    POS = dict(phone=Vector((-7, 0, 0)), npci=Vector((0, 3, 0)), bankA=Vector((5, -3.5, 0)), bankB=Vector((7.5, 3.5, 0)))
    # phone
    black = mat('ph', (0.02, 0.02, 0.025), 0.3); scr_m, scr_e = emis('scr', (0.2, 0.5, 1.0), 2.2)
    ph = bpy.data.objects.new('PhoneG', None); sc.collection.objects.link(ph); ph.location = POS['phone'] + Vector((0, 0, 2.2)); ph.rotation_euler = (0, 0, -0.5)
    box('PhB', (0, 0, 0), (1.9, 0.18, 3.8), black, parent=ph)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.1, 0), rotation=(math.pi / 2, 0, 0)); s_ = bpy.context.object; s_.scale = (1.7, 3.5, 1); s_.data.materials.append(scr_m); s_.parent = ph
    white = mat('white', (0.95, 0.95, 0.95), 0.4, emit=(1, 1, 1), es=0.8)
    text('PhT', 'UPI', (0, -0.16, 0.5), 0.7, white, parent=ph); text('PhR', '₹10', (0, -0.16, -0.5), 0.6, white, parent=ph)
    # NPCI hub tower with rings
    hubm = mat('hub', (0.08, 0.09, 0.12), 0.3, 0.7); glow_o, glow_e = emis('hubglow', (1.0, 0.45, 0.1), 4.0)
    hub = bpy.data.objects.new('Hub', None); sc.collection.objects.link(hub); hub.location = POS['npci']
    cyl('HubT', (0, 0, 2.6), 0.9, 5.2, hubm, v=8, parent=hub); cyl('HubCore', (0, 0, 2.6), 0.95, 0.3, glow_o, v=8, parent=hub)
    rings = [torus(f'HubR{k}', (0, 0, 1.4 + k * 1.3), 1.5 + 0.2 * k, 0.07, glow_o, parent=hub) for k in range(3)]
    text('HubTxt', 'NPCI', (0, -0.95, 4.4), 0.62, white, parent=hub)
    for k, r in enumerate(rings):
        r.rotation_euler = (0.3, 0, 0); r.keyframe_insert('rotation_euler', frame=F(T1 - 1))
        r.rotation_euler = (0.3, 0, (1 if k % 2 else -1) * 30); r.keyframe_insert('rotation_euler', frame=F(TE + 1))
    # banks: columns + pediment
    def bank(n, pos, col, label):
        g = bpy.data.objects.new(n, None); sc.collection.objects.link(g); g.location = pos
        m = mat(n + 'm', col, 0.5); stone = mat(n + 's', (0.85, 0.85, 0.82), 0.6)
        box(n + 'Base', (0, 0, 0.2), (3.2, 2.2, 0.4), stone, parent=g); box(n + 'Body', (0, 0.2, 1.6), (2.8, 1.6, 2.4), m, parent=g)
        for k in range(4): cyl(n + 'Col', (-1.05 + k * 0.7, -0.75, 1.6), 0.14, 2.4, stone, parent=g)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.3, depth=0.9, location=(0, 0, 3.25), rotation=(0, 0, math.pi / 4)); c = bpy.context.object
        c.scale = (1.0, 0.55, 1); c.data.materials.append(stone); c.parent = g
        text(n + 'T', label, (0, -1.0, 2.95), 0.36, mat(n + 'tm', (0.1, 0.1, 0.12), 0.4), parent=g)
        stack = bpy.data.objects.new(n + 'Stack', None); sc.collection.objects.link(stack); stack.parent = g; stack.location = (1.9, -1.0, 0.4)
        gold = mat(n + 'gold', (1.0, 0.72, 0.15), 0.25, 0.9, (1.0, 0.6, 0.1), 1.2)
        for k in range(6): cyl(n + 'Coin', (0, 0, 0.06 + k * 0.13), 0.32, 0.11, gold, parent=stack)
        return g, stack
    bA, stA = bank('BankA', POS['bankA'], (0.2, 0.45, 0.95), 'BANK'); bB, stB = bank('BankB', POS['bankB'], (0.2, 0.75, 0.4), 'BANK')
    # glowing paths
    def tube(n, a, b, col):
        m, e = emis(n, col, 2.5); a = Vector(a); b = Vector(b); d = b - a
        o = cyl(n, tuple((a + b) / 2), 0.06, d.length, m, v=12)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        e.inputs['Strength'].default_value = 0.3; e.inputs['Strength'].keyframe_insert('default_value', frame=F(T1 - 1)); return e
    H = Vector((0, 0, 1.0))
    eP = tube('PathPN', POS['phone'] + H, POS['npci'] + H, (0.3, 0.6, 1.0)); eA = tube('PathNA', POS['npci'] + H, POS['bankA'] + H, (0.3, 0.6, 1.0))
    eB = tube('PathNB', POS['npci'] + H, POS['bankB'] + H, (0.3, 1.0, 0.5))
    def flare(e, t, s=6.0, back=1.2):
        e.inputs['Strength'].default_value = 0.3; e.inputs['Strength'].keyframe_insert('default_value', frame=F(t - 0.2))
        e.inputs['Strength'].default_value = s; e.inputs['Strength'].keyframe_insert('default_value', frame=F(t))
        e.inputs['Strength'].default_value = back; e.inputs['Strength'].keyframe_insert('default_value', frame=F(t + 1.0))
    # the payment packet
    pk = coin_obj('Packet', 0.35)
    P0, PN, PA, PB = POS['phone'] + Vector((1.2, -0.3, 1.4)), POS['npci'] + Vector((0, 0, 1.2)), POS['bankA'] + Vector((0, -1.3, 1.2)), POS['bankB'] + Vector((0, -1.3, 1.2))
    ks(pk, 0, 0.0); ks(pk, T1 + 0.2, 0.0); ks(pk, T1 + 0.5, 1.0)
    kloc(pk, T1, tuple(P0)); kloc(pk, T1 + 0.6, tuple(P0)); kloc(pk, T1 + 2.4, tuple(PN))
    flare(eP, T1 + 0.8); flare(glow_e, T1 + 2.4, 12, 4)
    # s2: lookup — an ID card hologram above the hub + both paths ping
    card = bpy.data.objects.new('IDCard', None); sc.collection.objects.link(card); card.location = POS['npci'] + Vector((0, -0.5, 6.6))
    cm = mat('card', (0.04, 0.08, 0.2), 0.4, emit=(0.1, 0.25, 0.6), es=0.6); box('CardB', (0, 0, 0), (4.6, 0.05, 1.5), cm, parent=card)
    tw, _ = emis('cardtxt', (1, 1, 1), 6.0); text('CardT', 'chaiwala@upi', (0, -0.08, 0), 0.62, tw, parent=card)
    popin(card, wt(4, 'UPI') - 0.05, 1.0, 0.4); flare(eA, wt(4, 'कटेगा') - 0.1); flare(eB, wt(4, 'जाएगा') - 0.1)
    kloc(pk, T2, tuple(PN)); kloc(pk, T3 - 0.6, tuple(PN))
    # s3: to your bank; PIN lock pops, opens; coin stack shrinks
    kloc(pk, T3 + 0.9, tuple(PA)); flare(eA, T3 + 0.3)
    lock = bpy.data.objects.new('Lock', None); sc.collection.objects.link(lock); lock.location = POS['bankA'] + Vector((0, -1.4, 4.4))
    lm = mat('lockm', (1.0, 0.45, 0.1), 0.3, 0.2, (1.0, 0.35, 0.05), 1.5); sh_m = mat('shk', (0.8, 0.82, 0.85), 0.2, 1.0)
    box('LockB', (0, 0, 0), (1.0, 0.4, 0.8), lm, parent=lock)
    shk = torus('Shackle', (0, 0, 0.45), 0.32, 0.07, sh_m, (math.pi / 2, 0, 0), parent=lock)
    popin(lock, wt(5, 'PIN') - 0.1, 1.0, 0.4)
    kloc(shk, wt(5, 'check') + 0.1, (0, 0, 0.45)); kloc(shk, wt(5, 'check') + 0.4, (0, 0, 0.75))
    for k, c in enumerate(stA.children):
        s0 = 1.0 if k < 3 else 1.0; ks(c, 0, 1.0); ks(c, wt(5, 'काटता') - 0.1 + 0.05 * k, 1.0)
        if k >= 3: ks(c, wt(5, 'काटता') + 0.25 + 0.05 * k, 0.0)
    # s4: to the shopkeeper's bank; stack grows; big check mark
    kloc(pk, T4 - 0.2, tuple(PA)); kloc(pk, T4 + 0.5, tuple(PN)); kloc(pk, T4 + 1.6, tuple(PB)); flare(eB, T4 + 0.8)
    for k, c in enumerate(stB.children):
        if k < 3: ks(c, 0, 1.0)
        else: ks(c, 0, 0.0); ks(c, wt(6, 'credit') + 0.1 + 0.08 * k, 0.0); ks(c, wt(6, 'credit') + 0.35 + 0.08 * k, 1.0)
    chk = bpy.data.objects.new('Check', None); sc.collection.objects.link(chk); chk.location = POS['bankB'] + Vector((0, -1.4, 5.2))
    gm, _ = emis('checkm', (0.2, 1.0, 0.45), 5.0)
    box('Ck1', (-0.35, 0, -0.1), (0.25, 0.2, 0.8), gm, (0, 0.8, 0), chk); box('Ck2', (0.3, 0, 0.15), (0.25, 0.2, 1.5), gm, (0, -0.6, 0), chk)
    popin(chk, wt(6, 'done') - 0.1, 1.0, 0.4)
    ks(pk, T4 + 1.6, 1.0); ks(pk, T4 + 1.9, 0.0)
    # camera: wide establishing → phone → hub (ID card) → bank A (lock) → bank B (check) → wide
    key = cam_rig(28, False)
    key(T1 - 0.3, (-12, -16, 9), (-4, 1, 2)); key(T1 + 1.6, (-6, -12, 6), (-3, 2, 2.5))
    key(T2 - 0.2, (-1, -11, 6.5), (0, 3, 4)); key(T2 + 2.4, (1.5, -8.5, 7.2), (0, 2, 5.4))
    key(T3 - 0.2, (3, -11, 5.5), (4, -2, 2.8)); key(T3 + 2.4, (6.5, -10, 5.2), (5, -3, 3.2))
    key(T4 - 0.2, (14, -3, 8), (5, 3, 3)); key(T4 + 1.8, (13.5, 0.5, 7), (7.5, 3.5, 3.2)); key(TE + 0.2, (2, -17, 10), (1.5, 1, 2.5))
    finish(F(T1) - 6, F(TE) + 4)
