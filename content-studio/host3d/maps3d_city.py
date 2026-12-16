#!/usr/bin/env python3
"""Reel 7 explainer, 3D (same street as maps3d_street.py, without the man and cart): how Google Maps knows the traffic.
  s1   cars drive; every car's phone sends a beam of location+speed up to a cloud "server"
  s1b  cars on one lane slow down and bunch up -> the map strip on that lane turns green -> amber -> red
  s2   history: 24 hourly bars rise beside the road (evening peak), then the strip further ahead turns red in advance
  s3   reports: a road-block barrier, construction cones and a crash pop up, each with a red map pin
Renders the top card of the split screen (6:5).
  python3 maps3d_city.py build <work_dir> <street.blend> <data.json>
  python3 maps3d_city.py render <work_dir> [--frames a:b] [--w 720] [--samples 6] [--stills 20,27]"""
import sys, json, math, random, time
from pathlib import Path
import bpy

MODE, WORK = sys.argv[1], Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True)
FPS = 24
def opt(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d

if MODE == 'render':
    bpy.ops.wm.open_mainfile(filepath=str(WORK / 'city.blend'))
    sc = bpy.context.scene; W = int(opt('--w', '720'))
    sc.render.resolution_x = W; sc.render.resolution_y = W * 5 // 6; sc.cycles.samples = int(opt('--samples', '6'))
    sc.cycles.use_denoising = True; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'FAST'
    st = opt('--stills')
    if st: frames = [int(round(float(s) * FPS)) for s in st.split(',')]
    else:
        fa, fb = (int(x) for x in opt('--frames', f'{sc.frame_start}:{sc.frame_end + 1}').split(':')); frames = range(fa, min(fb, sc.frame_end + 1))
    out = WORK / ('stills' if st else 'frames'); out.mkdir(exist_ok=True)
    for f in frames:
        p = out / f'f{f:05d}.png'
        if p.exists() and not st: continue
        sc.frame_set(f); sc.render.filepath = str(p) + '.tmp.png'; t1 = time.time(); bpy.ops.render.render(write_still=True)
        Path(str(p) + '.tmp.png').rename(p); print('frame', f, round(time.time() - t1, 1), flush=True)
    sys.exit(0)

# ------------------------------------------------------------------ build
D = json.load(open(sys.argv[4])); L = D['lines']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
T1, T1B, T2, T3, TE = st(4), st(5), st(6), st(7), st(8)
bpy.ops.wm.open_mainfile(filepath=sys.argv[3])
sc = bpy.context.scene; OB = bpy.data.objects
# drop the hook's man, cart, camera and map strip
keep_mats = {m.name: m for m in bpy.data.materials}
for o in list(sc.objects):
    if o.name.startswith(('Man', 'Torso', 'Head', 'Hair', 'Hips', 'Leg', 'Arm', 'Cart', 'Bed', 'Side', 'Back', 'Front', 'Axle', 'Handle',
                          'Grip', 'Wheel', 'Phone', 'Plane', 'MapStrip', 'Cam', 'Tgt')):
        bpy.data.objects.remove(o, do_unlink=True)
FA, FB = int(T1 * FPS) - 6, int(math.ceil(TE * FPS)) + 2
sc.frame_start, sc.frame_end = FA, FB
R = random.Random(11)

def mat(name, col, rough=0.5, emit=None, estr=0.0, metal=0.0, alpha=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    if alpha is not None: b.inputs['Alpha'].default_value = alpha
    return m
def box(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = size; o.data.materials.append(m); return o
def cyl(name, loc, r, d, m, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.data.materials.append(m); return o
def cone(name, loc, r1, d, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r1, depth=d, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.data.materials.append(m); return o
def sph(name, loc, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8); o = bpy.context.object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def emis(name, col, strength=4.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if alpha < 1:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    else: nt.links.new(e.outputs[0], o.inputs[0])
    return m, e
def keyscale(o, t, s):
    o.scale = s; o.keyframe_insert('scale', frame=int(round(t * FPS)))
def popin(o, t, full=None, d=0.35):
    full = full or tuple(o.scale); keyscale(o, FA / FPS, (0, 0, 0)); keyscale(o, t - 0.01, (0, 0, 0))
    keyscale(o, t + d * 0.7, tuple(v * 1.15 for v in full)); keyscale(o, t + d, full)

# ---- traffic: two lanes, simple car-following simulation (northbound lane jams in s1b)
CAR_COLS = [(0.75, 0.08, 0.06), (0.9, 0.9, 0.9), (0.1, 0.25, 0.6), (0.08, 0.08, 0.08), (0.85, 0.6, 0.1), (0.2, 0.45, 0.3)]
carm = [mat(f'cc{i}', c, 0.25, metal=0.35) for i, c in enumerate(CAR_COLS)]; glass = mat('cglass', (0.03, 0.04, 0.05), 0.05)
beam_m, _ = emis('beam', (0.25, 0.6, 1.0), 3.0, 0.55); dot_m, _ = emis('dot', (0.35, 0.7, 1.0), 8.0)
JAM0, JAM1 = 18.0, 60.0                         # jam zone on the northbound lane (y metres)
VMAX, VSLOW, GAP = 9.0, 1.0, 6.5
cars = []
for lane, x, d in ((0, 2.0, 1), (1, -2.0, -1)):
    ys = sorted(R.uniform(-30, 125) for _ in range(9))
    for k, y in enumerate(ys):
        g = bpy.data.objects.new('CarG', None); sc.collection.objects.link(g)
        m = R.choice(carm)
        for o in (box('CarB', (0, 0, 0.55), (1.8, 4.2, 0.7), m), box('CarT', (0, -0.2, 1.08), (1.6, 2.1, 0.45), glass)): o.parent = g
        dot = sph('PhoneDot', (0, 0.3, 1.55), 0.16, dot_m); dot.parent = g
        beam = cyl('Beam', (0, 0.3, 1.55 + 14), 0.05, 28, beam_m); beam.parent = g; popin(beam, T1 + 1.0 + 0.08 * len(cars), (1, 1, 1))
        if d < 0: g.rotation_euler = (0, 0, math.pi)
        cars.append(dict(g=g, lane=lane, x=x, d=d, y=y))
# simulate positions per frame
for lane in (0, 1):
    cs = sorted([c for c in cars if c['lane'] == lane], key=lambda c: c['y'] * c['d'], reverse=True)   # leader first
    for f in range(FA, FB + 1, 2):
        t = f / FPS
        for i, c in enumerate(cs):
            v = VMAX
            if lane == 0 and t > T1B - 0.4 and JAM0 < c['y'] < JAM1: v = VSLOW
            if i > 0:
                gap = (cs[i - 1]['y'] - c['y']) * c['d']
                if gap < GAP + 2: v = min(v, max(0.0, gap - GAP) * 2)
            c['y'] += c['d'] * v * 2 / FPS
            if c['y'] > 130: c['y'] -= 160
            if c['y'] < -35: c['y'] += 160
            c['g'].location = (c['x'], c['y'], 0); c['g'].keyframe_insert('location', frame=f)
for c in cars:
    ad = c['g'].animation_data
    if ad and ad.action and hasattr(ad.action, 'fcurves'):
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ---- the cloud "server" the beams go to
srv_m, _ = emis('srv', (0.85, 0.92, 1.0), 2.5)
cloud = bpy.data.objects.new('Cloud', None); sc.collection.objects.link(cloud); cloud.location = (0, 40, 30)
for dx, dy, r in ((0, 0, 3.2), (-3, 0.5, 2.4), (3.1, 0.2, 2.5), (-1.4, -0.5, 2.2), (1.6, -0.4, 2.3)):
    s_ = sph('CloudP', (dx, dy, 0), r, srv_m); s_.parent = cloud
popin(cloud, T1 + 0.6, (1, 1, 1), 0.5)

# ---- map strips per lane (green -> amber -> red on the jam; later the predicted stretch further ahead)
def strip(name, x, y0, y1):
    m, e = emis(name, (0.05, 0.85, 0.25), 3.0, 0.0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, (y0 + y1) / 2, 0.04)); o = bpy.context.object; o.name = name; o.scale = (2.4, y1 - y0, 1)
    o.data.materials.append(m); mx = m.node_tree.nodes['Mix Shader']; return e, mx
def keycol(e, mx, t, col, fac):
    f = int(round(t * FPS)); e.inputs['Color'].default_value = (*col, 1); e.inputs['Color'].keyframe_insert('default_value', frame=f)
    mx.inputs['Fac'].default_value = fac; mx.inputs['Fac'].keyframe_insert('default_value', frame=f)
G, A_, RD = (0.05, 0.85, 0.25), (1.0, 0.65, 0.0), (1.0, 0.04, 0.02)
for nm, x, y0, y1, red_at in (('SJam', 2.0, JAM0, JAM1, T1B + 1.2), ('SFree', 2.0, -35, JAM0, None), ('SAhead', 2.0, JAM1, 130, 'pred'),
                              ('SSouth', -2.0, -35, 130, None)):
    e, mx = strip(nm, x, y0, y1)
    keycol(e, mx, FA / FPS, G, 0.0); keycol(e, mx, T1B - 0.3, G, 0.0); keycol(e, mx, T1B + 0.2, G, 0.75)
    if red_at == 'pred':
        PR = wt(6, 'पहले') - 0.2
        keycol(e, mx, PR - 0.6, G, 0.75); keycol(e, mx, PR, A_, 0.85); keycol(e, mx, PR + 0.7, RD, 0.9)
    elif red_at: keycol(e, mx, red_at - 0.9, A_, 0.85); keycol(e, mx, red_at, RD, 0.9)

# ---- s2: 24 hourly bars beside the road ("roz is time kaisi rehti hai")
barm = mat('bar', (0.35, 0.55, 0.95), 0.4, (0.2, 0.4, 1.0), 0.6); peakm = mat('barpk', (0.95, 0.25, 0.15), 0.4, (1.0, 0.2, 0.1), 1.2)
HRS = [0.15, 0.1, 0.08, 0.08, 0.12, 0.3, 0.6, 0.85, 1.0, 0.8, 0.6, 0.55, 0.6, 0.55, 0.55, 0.6, 0.75, 0.95, 1.0, 0.85, 0.6, 0.45, 0.3, 0.2]
pan = box('ChartPanel', (0, 44.3, 7.0), (9.4, 0.1, 6.6), mat('panel', (0.02, 0.03, 0.06), 0.5, (0.02, 0.04, 0.1), 0.5))
popin(pan, T2 + 0.9, (9.4, 0.1, 6.6))
for h, v in enumerate(HRS):
    b = box('Bar', (-4.2 + h * 0.365, 44, 4.2), (0.3, 0.3, 1), peakm if v >= 0.95 else barm)
    bpy.context.view_layer.update()
    b.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 0.5)))       # grow from the ground
    full = (0.3, 0.3, 0.2 + 5.5 * v); keyscale(b, FA / FPS, (0.3, 0.3, 0.0)); t0 = T2 + 1.2 + 0.07 * h
    keyscale(b, t0, (0.3, 0.3, 0.0)); keyscale(b, t0 + 0.45, full)

# ---- s3: reports with map pins
pin_m = mat('pin', (0.9, 0.08, 0.06), 0.3, (1.0, 0.1, 0.05), 1.5); white = mat('pwhite', (0.95, 0.95, 0.95), 0.4)
stripe = mat('stripe', (0.9, 0.1, 0.05), 0.4); orange = mat('cone', (1.0, 0.35, 0.0), 0.5)
def pin(x, y, t):
    g = bpy.data.objects.new('Pin', None); sc.collection.objects.link(g); g.location = (x, y, 4.2)
    c = cone('PinC', (0, 0, -0.9), 0.55, 1.8, pin_m, (math.pi, 0, 0)); c.parent = g
    s_ = sph('PinH', (0, 0, 0.35), 0.75, pin_m); s_.parent = g; s2_ = sph('PinD', (0, 0, 0.35), 0.3, white); s2_.parent = g
    popin(g, t, (1, 1, 1), 0.4); return g
TB, TC, TA = wt(7, 'रास्ता'), wt(7, 'construction'), wt(7, 'accident')
# road block on the southbound lane
blk = bpy.data.objects.new('Block', None); sc.collection.objects.link(blk); blk.location = (-2.0, 70, 0)
for k in range(5):
    o = box('BlkS', (-1.6 + k * 0.8, 0, 0.9), (0.78, 0.25, 0.5), stripe if k % 2 == 0 else white); o.parent = blk
for sx in (-2.0, 2.0):
    o = box('BlkL', (sx * 0.95, 0, 0.5), (0.12, 0.12, 1.0), white); o.parent = blk
popin(blk, TB, (1, 1, 1)); pin(-2.0, 70, TB + 0.15)
# construction cones + a work zone
wz = bpy.data.objects.new('Work', None); sc.collection.objects.link(wz); wz.location = (-2.6, 92, 0)
for k in range(6):
    c_ = cone('Cone', (0.9 * math.sin(k), k * 1.4 - 3, 0.45), 0.3, 0.9, orange); c_.parent = wz
o = box('Dig', (0.6, 0, 0.05), (2.2, 5.0, 0.1), mat('dig', (0.3, 0.2, 0.12), 0.9)); o.parent = wz
popin(wz, TC, (1, 1, 1)); pin(-2.6, 92, TC + 0.15)
# a crash: two cars at an angle
cr = bpy.data.objects.new('Crash', None); sc.collection.objects.link(cr); cr.location = (2.0, 104, 0)
for k, (dx, ang) in enumerate(((0, 0.35), (0.6, -0.9))):
    g = bpy.data.objects.new('CrashCar', None); sc.collection.objects.link(g); g.parent = cr; g.location = (dx, k * 3.6, 0); g.rotation_euler = (0, 0, ang)
    for o in (box('CrB', (0, 0, 0.55), (1.8, 4.2, 0.7), carm[k * 2]), box('CrT', (0, -0.2, 1.08), (1.6, 2.1, 0.45), glass)): o.parent = g
popin(cr, TA, (1, 1, 1)); pin(2.0, 106, TA + 0.15)

# ---- camera (6:5 card): angled aerial over the traffic; lower and closer on the jam; along the bars; orbit the reports
cd = bpy.data.cameras.new('Cam'); cd.lens = 26; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_end = 700
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('Tgt', None); sc.collection.objects.link(tgt)
con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
def key(t, cpos, tpos):
    f = int(round(t * FPS)); cam.location = cpos; cam.keyframe_insert('location', frame=f); tgt.location = tpos; tgt.keyframe_insert('location', frame=f)
key(FA / FPS, (1.5, -14, 15), (0, 30, 3)); key(T1 + 3.5, (1.0, -6, 21), (0, 36, 13))          # traffic + beams to the cloud
key(T1B - 0.2, (2.5, 2, 14), (1.5, 36, 0)); key(T1B + 2.5, (3.0, 11, 9), (2, 38, 0))            # the jam turns red
key(T2 - 0.2, (2.0, 22, 9), (0, 44, 5)); key(T2 + 3.0, (0.3, 31, 7.5), (0, 44, 7))            # history bars
key(wt(6, 'पहले') - 0.5, (1, 24, 14), (1.5, 62, 0)); key(T3 - 0.2, (1, 40, 14), (0, 76, 0))   # predicted red ahead
key(T3 + 2.5, (0.5, 58, 12), (-1, 86, 0)); key(TE + 0.1, (1, 76, 13), (0, 104, 0))           # reports along the road
sc.render.film_transparent = False
for m_ in bpy.data.materials:
    m_.cycles.emission_sampling = 'NONE'          # glowing windows/screens/beams: not sampled as lights (huge speed-up)
sc.cycles.light_sampling_threshold = 0.05
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / 'city.blend')); print('built city', FA, FB)
