#!/usr/bin/env python3
"""Reel 9 ("Kya WhatsApp tumhare message padh sakta hai?") 3D scenes (bpy, Cycles CPU) — upgraded look: bevelled glossy phones,
soft area + rim lights, depth of field, glowing keys and padlocks.
  hook  (9:16, lines 0-1): a phone on a dark glossy desk sends a green message bubble; a steel box with a glowing padlock
        snaps around it and flies past a server rack whose red scanner sees only scrambled "#@!%&"; then the mood turns red:
        a 6-digit code floats above a phone while a shadowy hand reaches for it.
  flow  (6:5 card, lines 3-6): You and Dost phones, each with a public (green) and private (gold, under glass) key; the
        message is locked, passes the server (no key → scrambled), and Dost's private key opens it.
  python3 wa3d.py build <hook|flow> <work_dir> <data.json>
  python3 wa3d.py render <hook|flow> <work_dir> [--w 540] [--samples 4] [--frames a:b] [--stills 1,2]"""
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

# ================================================================== HOOK
if SCN == 'hook':
    T0, T1, TQ = st(0), st(1), st(2)
    world((0.01, 0.012, 0.02), 0.5)
    desk = mat('desk', (0.02, 0.022, 0.028), 0.12, 0.3); box('Desk', (0, 0, -0.05), (40, 40, 0.1), desk)
    chat_texture(WORK / 'chat.png', 'Dost', [(False, 'Kal plan?'), (True, 'Haan, 5 baje'), (False, 'Kisi ko mat batana')])
    ph = phone('Phone', (0, 0, 0.06), 0.0, WORK / 'chat.png', 1.0, -math.pi / 2)       # lying screen-up
    studio_lights((0, 0, 0.5), 1.0)
    mb, bub, txt, cage = msgbox('Msg'); lock, shk = padlock('Lock', parent=mb, s=0.6); lock.location = (0, -0.25, 0.05)
    rack = server_rack('Rack', (0.5, 7.5, 0), 5.0); rack2 = server_rack('Rack2', (-2.0, 8.5, 0), 4.2); rack3 = server_rack('Rack3', (3.0, 8.8, 0), 4.6)
    UP = wt(0, 'message') - 0.2; LK = UP + 0.7; SV = wt(0, 'पढ़') - 0.3
    ks(mb, 0, 0.0); ks(mb, UP, 0.0); ks(mb, UP + 0.3, 1.0)
    kloc(mb, UP, (0, 0, 0.3)); kloc(mb, UP + 0.4, (0, 0, 1.6)); kloc(mb, LK + 0.3, (0, 0, 1.8)); kloc(mb, SV, (0.4, 6.0, 2.6)); kloc(mb, T1 - 0.2, (0.4, 6.0, 2.6)); ks(mb, T1 - 0.2, 1.0); ks(mb, T1 + 0.05, 0.0)
    CS = (1.15, 0.42, 0.75); ks(cage, 0, 0.0); ks(cage, LK - 0.01, 0.0); ks(cage, LK + 0.25, CS)
    ks(lock, 0, 0.0); ks(lock, LK + 0.1, 0.0); ks(lock, LK + 0.35, 0.72); ks(lock, LK + 0.45, 0.6)
    beam_m, beam_e = emis('scan', (1.0, 0.1, 0.1), 3.0)
    beam = cyl('Scan', (0.45, 6.8, 3.2), 0.6, 0.04, beam_m, (math.pi / 2, 0, 0), v=32); popin(beam, SV - 0.1, 1.0, 0.2)
    kloc(beam, SV, (0.45, 6.4, 3.4)); kloc(beam, SV + 0.6, (0.45, 6.4, 2.0)); kloc(beam, SV + 1.2, (0.45, 6.4, 3.2))
    scrambled('Scr', (0.45, 5.9, 3.5), SV + 0.4, T1 - 0.1)
    # line 1: red mood, a 6-digit code floats over a phone; a shadowy hand reaches for it
    red_l = area('RedKey', (9, -2, 4), (12, 0, 1), 0, 3, (1.0, 0.1, 0.08))
    red_l.data.energy = 0; red_l.data.keyframe_insert('energy', frame=F(T1 - 0.3)); red_l.data.energy = 1400; red_l.data.keyframe_insert('energy', frame=F(T1 + 0.2))
    chat_texture(WORK / 'otp.png', 'WhatsApp code', [(False, 'Code: 481 926'), (False, 'Do not share')])
    ph2 = phone('Phone2', (12, 0, 0.06), 0.0, WORK / 'otp.png', 1.0, -math.pi / 2)
    digm = mat('dig', (0.9, 0.1, 0.1), 0.3, 0.2, (1.0, 0.15, 0.1), 3.5)
    digs = []
    for k, dch in enumerate('481926'):
        o = text(f'D{k}', dch, (11.25 + 0.3 * k, 0.0, 1.4), 0.36, digm, (math.pi / 2, 0, 0), ext=0.06); popin(o, T1 + 0.3 + 0.08 * k, 1.0, 0.3); digs.append(o)
    shadow = mat('shadow', (0.01, 0.01, 0.012), 0.6)
    hand = bpy.data.objects.new('Hand', None); sc.collection.objects.link(hand)
    sph('Palm', (0, 0, 0), 0.32, shadow, hand)
    for k in range(4): cyl(f'Fing{k}', (-0.18 + 0.12 * k, -0.35, 0.05), 0.05, 0.42, shadow, (math.pi / 2 + 0.2, 0, 0), parent=hand)
    cyl('Arm', (0, 0.7, -0.1), 0.18, 1.3, shadow, (math.pi / 2 - 0.2, 0, 0), parent=hand)
    kloc(hand, 0, (13.8, 2.5, 1.8)); kloc(hand, T1 + 0.8, (13.8, 2.5, 1.8)); kloc(hand, TQ - 0.3, (12.3, 1.1, 1.55))
    key = cam_rig(30, True)
    key(0, (0.05, -1.1, 2.3), (0, 0, 0.1)); key(UP + 0.2, (0.2, -3.0, 2.2), (0, 0, 1.0))
    key(LK + 0.4, (1.4, -3.4, 2.6), (0, 0, 1.75)); key(SV, (2.2, 2.5, 3.3), (0.4, 6.0, 2.8)); key(T1 - 0.15, (1.6, 3.6, 3.4), (0.4, 6.0, 3.0))
    key(T1 - 0.05, (12.3, -5.0, 3.2), (12, 0, 1.0)); key(TQ + 0.2, (12.8, -4.0, 2.6), (12.3, 0.4, 1.3))
    focus = bpy.data.objects.new('Focus', None); sc.collection.objects.link(focus)
    kloc(focus, 0, (0, 0, 0.1)); kloc(focus, UP + 0.3, (0, 0, 1.2)); kloc(focus, LK + 0.4, (0, 0, 1.8)); kloc(focus, SV, (0.4, 6.0, 2.6)); kloc(focus, T1 - 0.1, (0.4, 6.0, 2.6)); kloc(focus, T1, (12, 0, 1.2))
    dof(sc.camera, focus, 2.8)
    finish(0, F(TQ) + 4)

# ================================================================== FLOW
if SCN == 'flow':
    T1, T2, T3, T4, TE = st(3), st(4), st(5), st(6), st(7)
    world((0.02, 0.03, 0.05), 1.0)
    floor = mat('floor', (0.02, 0.025, 0.035), 0.15, 0.4); box('Floor', (0, 0, -0.05), (80, 80, 0.1), floor)
    gridm, _ = emis('grid', (0.05, 0.4, 0.3), 0.6)
    for k in range(-20, 21, 2):
        box('GX', (k, 0, 0.002), (0.015, 60, 0.004), gridm); box('GY', (0, k, 0.002), (60, 0.015, 0.004), gridm)
    studio_lights((0, 1, 1.5), 1.6)
    chat_texture(WORK / 'you.png', 'Dost', [(True, 'Hi!')]); chat_texture(WORK / 'dost.png', 'Tum', [(False, 'Hi!')])
    YOU, DOST, SRV = Vector((-5.5, 0, 1.4)), Vector((5.5, 0, 1.4)), Vector((0, 4.5, 0))
    pY = phone('You', tuple(YOU), 0.35, WORK / 'you.png', 1.6); pD = phone('Dost', tuple(DOST), -0.35, WORK / 'dost.png', 1.6)
    tw, _ = emis('lbl', (1, 1, 1), 3.0); text('LY', 'YOU', (YOU.x, YOU.y - 0.3, 0.12), 0.45, tw, (math.radians(70), 0, 0)); text('LD', 'DOST', (DOST.x, DOST.y - 0.3, 0.12), 0.45, tw, (math.radians(70), 0, 0))
    server_rack('Rack', tuple(SRV), 4.2); server_rack('RackL', (-2.0, 5.6, 0), 3.4); server_rack('RackR', (2.0, 5.6, 0), 3.6)
    # keys: public (green) and private (gold, under a glass dome) above each phone
    G, GG, GO, GOG = (0.2, 0.9, 0.45), (0.1, 1.0, 0.4), (1.0, 0.75, 0.2), (1.0, 0.6, 0.1)
    glass = bpy.data.materials.new('glass'); glass.use_nodes = True; gb = glass.node_tree.nodes['Principled BSDF']
    gb.inputs['Base Color'].default_value = (0.8, 0.95, 1.0, 1); gb.inputs['Roughness'].default_value = 0.05; gb.inputs['Transmission Weight'].default_value = 1.0
    kPubY = key3d('PubY', G, GG, s=1.3); kPubY.location = YOU + Vector((-0.7, 0, 2.0)); kPrivY = key3d('PrivY', GO, GOG, s=1.3); kPrivY.location = YOU + Vector((0.7, 0, 2.0))
    kPubD = key3d('PubD', G, GG, s=1.3); kPubD.location = DOST + Vector((-0.7, 0, 2.0)); kPrivD = key3d('PrivD', GO, GOG, s=1.3); kPrivD.location = DOST + Vector((0.7, 0, 2.0))
    domes = [sph('DomeY', tuple(YOU + Vector((0.7, 0, 2.0))), 0.55, glass, seg=32), sph('DomeD', tuple(DOST + Vector((0.7, 0, 2.0))), 0.55, glass, seg=32)]
    PUB, PRIV = wt(3, 'public') - 0.1, wt(3, 'private') - 0.1
    for o in (kPubY, kPubD): popin(o, PUB, 1.3, 0.35)
    for o in (kPrivY, kPrivD) + tuple(domes): popin(o, PRIV, 1.3 if o.name.startswith('Priv') else 1.0, 0.35)
    for o in (kPubY, kPubD, kPrivY, kPrivD):
        o.rotation_euler = (0, 0, 0); o.keyframe_insert('rotation_euler', frame=F(T1)); o.rotation_euler = (0, 0, 6.28 * 3); o.keyframe_insert('rotation_euler', frame=F(TE + 1))
    # Dost's public key copy flies to You ("sabko milti hai")
    kCopy = key3d('PubCopy', G, GG, s=1.3); popin(kCopy, wt(3, 'सबको') - 0.05, 1.3, 0.25)
    kloc(kCopy, wt(3, 'सबको') - 0.05, tuple(DOST + Vector((-0.7, 0, 2.0)))); kloc(kCopy, wt(3, 'मिलती') + 0.6, tuple(YOU + Vector((-0.7, 0, 3.0))))
    # message bubble → locked box
    mb, bub, txt, cage = msgbox('Msg'); lock, shk = padlock('Lock', parent=mb, s=0.65); lock.location = (0, -0.27, 0.05)
    SEND, LOCK = wt(4, 'Message') - 0.05, wt(4, 'लॉक') - 0.1
    ks(mb, 0, 0.0); ks(mb, SEND, 0.0); ks(mb, SEND + 0.3, 1.25)
    kloc(mb, SEND, tuple(YOU + Vector((0, -0.3, 0.6)))); kloc(mb, SEND + 0.5, tuple(YOU + Vector((1.2, -0.6, 1.6)))); kloc(mb, T3 - 0.2, tuple(YOU + Vector((1.4, -0.6, 1.7))))
    CS = (1.15, 0.42, 0.75); ks(cage, 0, 0.0); ks(cage, LOCK - 0.01, 0.0); ks(cage, LOCK + 0.25, CS)
    ks(lock, 0, 0.0); ks(lock, LOCK + 0.1, 0.0); ks(lock, LOCK + 0.35, 0.8); ks(lock, LOCK + 0.45, 0.65)
    # past the server: red scan, scrambled text, a crossed-out key
    AT = SRV + Vector((0, -1.4, 2.6))
    kloc(mb, T3 + 0.2, tuple(YOU + Vector((1.4, -0.6, 1.7)))); kloc(mb, T3 + 1.6, tuple(AT)); kloc(mb, T4 - 0.3, tuple(AT))
    beam_m, _ = emis('scan', (1.0, 0.12, 0.1), 3.0); beam = cyl('Scan', tuple(AT + Vector((0, 0, 0.9))), 0.8, 0.04, beam_m, v=32)
    SC = wt(5, 'server'); popin(beam, SC, 1.0, 0.2)
    kloc(beam, SC, tuple(AT + Vector((0, 0, 0.9)))); kloc(beam, SC + 0.7, tuple(AT + Vector((0, 0, -0.6)))); kloc(beam, SC + 1.4, tuple(AT + Vector((0, 0, 0.9)))); ks(beam, T4 - 0.3, 1.0); ks(beam, T4, 0.0)
    scrambled('Scr', tuple(AT + Vector((0, -0.1, 1.5))), wt(5, 'ताला') - 0.4, T4 - 0.2)
    nok = key3d('NoKey', (0.5, 0.5, 0.55), (0.3, 0.3, 0.35), s=0.8); nok.location = AT + Vector((-1.8, 0, 0.8))
    xm, _ = emis('x', (1.0, 0.1, 0.1), 5.0); x1 = box('X1', tuple(nok.location), (0.08, 0.08, 1.1), xm, (0, 0.785, 0)); x2 = box('X2', tuple(nok.location), (0.08, 0.08, 1.1), xm, (0, -0.785, 0))
    for o in (nok, x1, x2): popin(o, wt(5, 'चाबी') - 0.1, 0.8 if o is nok else 1.0, 0.3); ks(o, T4 - 0.2, 0.8 if o is nok else 1.0); ks(o, T4 + 0.1, 0.0)
    # to Dost: the private key flies into the lock, shackle opens, box dissolves, "Hi! :)" remains
    kloc(mb, T4 + 0.2, tuple(AT)); kloc(mb, T4 + 1.4, tuple(DOST + Vector((-1.3, -0.6, 1.7)))); kloc(mb, TE + 0.5, tuple(DOST + Vector((-1.3, -0.6, 1.7))))
    OPEN = wt(6, 'ताला') - 0.1
    kloc(kPrivD, OPEN - 1.0, tuple(DOST + Vector((0.7, 0, 2.0)))); kloc(kPrivD, OPEN - 0.1, tuple(DOST + Vector((-1.3, -1.3, 1.75))))
    ks(domes[1], OPEN - 1.1, 1.0); ks(domes[1], OPEN - 0.9, 0.0)
    kloc(shk, OPEN, (0, 0, 0.3)); kloc(shk, OPEN + 0.3, (0, 0, 0.62))
    ks(cage, OPEN + 0.3, CS); ks(cage, OPEN + 0.6, 0.0); ks(lock, OPEN + 0.4, 0.65); ks(lock, OPEN + 0.7, 0.0); ks(kPrivD, OPEN + 0.5, 1.3); ks(kPrivD, OPEN + 0.8, 0.0)
    # camera
    key = cam_rig(28, False)
    key(T1 - 0.3, (0, -11.5, 5.2), (0, 1.2, 2.6)); key(PRIV + 0.6, (-1.0, -10.5, 5.0), (0, 1, 3.0))
    key(T2 - 0.2, (-6.5, -7.5, 4.6), (-4.6, 0, 2.6)); key(T2 + 2.6, (-4.5, -7.0, 4.4), (-3.8, 0, 3.0))
    key(T3 - 0.2, (-2.5, -6.5, 4.6), (-1.5, 2.5, 3.0)); key(T3 + 2.8, (1.5, -4.2, 4.4), (0, 3.1, 4.0))
    key(T4 - 0.2, (2.5, -5.5, 4.6), (2.0, 1.5, 3.2)); key(T4 + 2.0, (5.0, -6.0, 4.0), (4.4, 0, 3.0)); key(TE + 0.2, (3.6, -6.5, 4.0), (4.4, 0, 3.0))
    focus = bpy.data.objects.new('Focus', None); sc.collection.objects.link(focus); focus.parent = mb
    dof(sc.camera, focus, 4.0)
    finish(F(T1) - 6, F(TE) + 4)
