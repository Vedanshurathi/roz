#!/usr/bin/env python3
"""Reel 7 hook, 3D recreation (Blender/bpy, Cycles CPU): an empty city street, a man slowly pulling a red handcart full of
99 glowing phones (the 2020 "Google Maps Hacks" art project, recreated with a generic figure), then a crane up to a map-like
top view where the empty road turns green -> red. 9:16.
  python3 maps3d_street.py build <work_dir> <timeline.json>         -> street.blend
  python3 maps3d_street.py render <work_dir> [--frames a:b] [--w 720] [--samples 8] [--stills 1.0,7.5]
Times come from the reel timeline: lines 0 (hook), 1 (cart), 2 (road turns red); the scene ends at line 3's start."""
import sys, json, math, random, time
from pathlib import Path
import bpy
from mathutils import Vector

MODE, WORK = sys.argv[1], Path(sys.argv[2]); WORK.mkdir(parents=True, exist_ok=True)
FPS = 24
def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d

if MODE == 'render':
    bpy.ops.wm.open_mainfile(filepath=str(WORK / 'street.blend'))
    sc = bpy.context.scene; W = int(opt('--w', '720'))
    sc.render.resolution_x = W; sc.render.resolution_y = W * 16 // 9; sc.cycles.samples = int(opt('--samples', '8'))
    sc.cycles.use_denoising = True; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'FAST'
    st = opt('--stills')
    if st: frames = [int(round(float(s) * FPS)) for s in st.split(',')]
    else:
        fa, fb = (int(x) for x in opt('--frames', f'0:{sc.frame_end + 1}').split(':')); frames = range(fa, min(fb, sc.frame_end + 1))
    out = WORK / ('stills' if st else 'frames'); out.mkdir(exist_ok=True)
    for f in frames:
        p = out / f'f{f:05d}.png'
        if p.exists() and not st: continue
        sc.frame_set(f); sc.render.filepath = str(p) + '.tmp.png'; t1 = time.time(); bpy.ops.render.render(write_still=True)
        Path(str(p) + '.tmp.png').rename(p); print('frame', f, round(time.time() - t1, 1), flush=True)
    sys.exit(0)

# ------------------------------------------------------------------ build
T = json.load(open(sys.argv[3])); L = T['lines']
t_cart, t_red, t_end = L[1]['start'], L[2]['start'], L[3]['start']
END = int(math.ceil(t_end * FPS)) + 2
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, END; sc.render.fps = FPS
R = random.Random(7)

def mat(name, col, rough=0.6, emit=None, estr=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m
def box(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = size; o.data.materials.append(m); return o
def cyl(name, loc, r, d, m, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.data.materials.append(m); return o
def sph(name, loc, r, m, sc_=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); o = bpy.context.object; o.name = name
    o.scale = sc_; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

M = dict(road=mat('road', (0.055, 0.058, 0.065), 0.85), walk=mat('walk', (0.42, 0.40, 0.38), 0.9), line=mat('line', (0.9, 0.9, 0.85), 0.5),
         curb=mat('curb', (0.6, 0.58, 0.55), 0.8), win=mat('win', (0.05, 0.06, 0.08), 0.15, (1.0, 0.78, 0.45), 1.2),
         trunk=mat('trunk', (0.18, 0.11, 0.06)), leaf=mat('leaf', (0.09, 0.22, 0.08), 0.8), pole=mat('pole', (0.12, 0.12, 0.13), 0.4, metal=0.6),
         lamp=mat('lamp', (1, 1, 1), 0.3, (1.0, 0.85, 0.6), 6.0))
BLD = [(0.55, 0.47, 0.40), (0.72, 0.66, 0.58), (0.38, 0.36, 0.40), (0.62, 0.45, 0.35), (0.80, 0.78, 0.72), (0.45, 0.50, 0.55)]
bm = [mat(f'b{i}', c, 0.85) for i, c in enumerate(BLD)]

# street along +Y
Y0, Y1 = -40, 140
box('Road', (0, (Y0 + Y1) / 2, -0.05), (9, Y1 - Y0, 0.1), M['road'])
for s in (-1, 1):
    box(f'Walk{s}', (s * 6.25, (Y0 + Y1) / 2, 0.06), (3.5, Y1 - Y0, 0.12), M['walk'])
    box(f'Curb{s}', (s * 4.55, (Y0 + Y1) / 2, 0.06), (0.15, Y1 - Y0, 0.14), M['curb'])
for y in range(Y0, Y1, 6): box(f'Dash{y}', (0, y, 0.005), (0.18, 3.0, 0.01), M['line'])
for s in (-1, 1): box(f'Edge{s}', (s * 4.1, (Y0 + Y1) / 2, 0.005), (0.12, Y1 - Y0, 0.01), M['line'])
# buildings with window grids
for s in (-1, 1):
    y = Y0
    while y < Y1:
        w = R.uniform(9, 15); h = R.uniform(14, 24); d = 10; x = s * (8.2 + d / 2); m = R.choice(bm)
        box(f'Bld{s}_{y:.0f}', (x, y + w / 2, h / 2), (d, w - 0.4, h), m)
        for fl in range(1, int(h / 3.2)):
            for k in range(int(w / 2.4)):
                if R.random() < 0.8:
                    box('Win', (s * 8.12, y + 1.4 + k * 2.4, fl * 3.2), (0.1, 1.2, 1.6), M['win'])
        y += w
    for y in range(Y0 + 4, Y1, 14):   # trees + lamps on the sidewalk
        cyl('Trunk', (s * 7.2, y, 1.4), 0.14, 2.8, M['trunk']); sph('Crown', (s * 7.2, y, 3.6), 1.4, M['leaf'], (1, 1, 1.2))
        cyl('Pole', (s * 5.0, y + 7, 2.6), 0.07, 5.2, M['pole']); sph('Lamp', (s * 4.6, y + 7, 5.2), 0.22, M['lamp'])
# a few parked cars, far from the walking lane (the road itself stays empty)
car_cols = [(0.6, 0.05, 0.05), (0.08, 0.15, 0.35), (0.75, 0.75, 0.75), (0.1, 0.1, 0.1)]
for i, y in enumerate((-18, 58, 86, 112)):
    s = 1 if i % 2 else -1; cm = mat(f'car{i}', car_cols[i % 4], 0.25, metal=0.4)
    box('CarBody', (s * 3.3, y, 0.55), (1.8, 4.3, 0.7), cm); box('CarTop', (s * 3.3, y - 0.2, 1.1), (1.6, 2.2, 0.5), mat(f'glass{i}', (0.05, 0.07, 0.09), 0.05))

# --- the man (generic stylised figure) + handcart full of phones
WALK = 1.05                                    # m/s: a slow walk
def ypos(t): return -2 + WALK * t
skin = mat('skin', (0.55, 0.38, 0.28), 0.6); hood = mat('hood', (0.12, 0.14, 0.18), 0.8); jean = mat('jean', (0.10, 0.14, 0.25), 0.8)
shoe = mat('shoe', (0.9, 0.9, 0.9), 0.5); cap_m = mat('capm', (0.08, 0.08, 0.08), 0.6)
man = bpy.data.objects.new('Man', None); sc.collection.objects.link(man)
def part(o, parent): o.parent = parent; return o
torso = part(sph('Torso', (0, 0, 1.25), 0.24, hood, (1.05, 0.72, 1.55)), man)
head = part(sph('Head', (0, 0.02, 1.78), 0.13, skin, (1, 1.05, 1.15)), man)
part(sph('Hair', (0, -0.01, 1.84), 0.135, cap_m, (1.03, 1.06, 0.75)), man)
hips = part(sph('Hips', (0, 0, 0.92), 0.2, jean, (1.1, 0.75, 0.6)), man)
def limb(name, piv, length, r, m, foot=None):
    p = bpy.data.objects.new(name + 'Piv', None); sc.collection.objects.link(p); p.parent = man; p.location = piv
    seg = cyl(name, (0, 0, -length / 2), r, length, m); seg.parent = p
    if foot: f = box(name + 'Foot', (0, 0.07, -length - 0.04), (0.11, 0.26, 0.09), foot); f.parent = p
    else: h = sph(name + 'Hand', (0, 0, -length - 0.04), 0.06, skin); h.parent = p
    return p
legL, legR = limb('LegL', (-0.1, 0, 0.9), 0.82, 0.075, jean, shoe), limb('LegR', (0.1, 0, 0.9), 0.82, 0.075, jean, shoe)
armL = limb('ArmL', (-0.3, 0, 1.52), 0.62, 0.06, hood)
armR = limb('ArmR', (0.3, 0, 1.52), 0.74, 0.06, hood)                   # right arm reaches back to the cart handle
cart = bpy.data.objects.new('Cart', None); sc.collection.objects.link(cart)
red = mat('cartred', (0.75, 0.06, 0.04), 0.35); steel = mat('steel', (0.5, 0.5, 0.52), 0.3, metal=0.9); tyre = mat('tyre', (0.03, 0.03, 0.03), 0.8)
CW, CL = 1.05, 1.45
for o in (box('Bed', (0, 0, 0.42), (CW, CL, 0.05), red), box('SideL', (-CW / 2, 0, 0.55), (0.04, CL, 0.28), red),
          box('SideR', (CW / 2, 0, 0.55), (0.04, CL, 0.28), red), box('Back', (0, -CL / 2, 0.55), (CW, 0.04, 0.28), red),
          box('Front', (0, CL / 2, 0.55), (CW, 0.04, 0.28), red),
          cyl('Axle', (0, -0.15, 0.25), 0.025, CW + 0.3, steel, (0, math.pi / 2, 0)),
          cyl('Handle', (0, CL / 2 + 0.55, 0.62), 0.022, 1.15, steel, (math.radians(-70), 0, 0)),
          cyl('Grip', (0, CL / 2 + 1.08, 0.82), 0.03, 0.5, tyre, (0, math.pi / 2, 0))): o.parent = cart
wheels = []
for s in (-1, 1):
    w = cyl('Wheel', (s * (CW / 2 + 0.12), -0.15, 0.25), 0.25, 0.08, tyre, (0, math.pi / 2, 0)); w.parent = cart; wheels.append(w)
# 99 phones (9 x 11), screens show a tiny navigation map (generated texture: generic, no brand)
from PIL import Image, ImageDraw
img = Image.new('RGB', (90, 180), (22, 30, 44)); d = ImageDraw.Draw(img)
for x in range(-30, 90, 22): d.line([(x, 0), (x + 30, 180)], fill=(52, 66, 88), width=4)
d.rectangle([0, 60, 90, 68], fill=(52, 66, 88)); d.line([(45, 180), (45, 0)], fill=(255, 50, 35), width=11)
d.ellipse([35, 108, 55, 128], fill=(60, 150, 255)); d.rectangle([0, 0, 90, 24], fill=(20, 150, 80))
tex_p = WORK / 'phone_screen.png'; img.save(tex_p)
scr = bpy.data.materials.new('screen'); scr.use_nodes = True; nt = scr.node_tree; nt.nodes.clear()
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(tex_p)); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 3.5
out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ti.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
body = mat('phonebody', (0.02, 0.02, 0.025), 0.3)
PW, PL = 0.085, 0.165
for i in range(9):
    for j in range(11):
        if i * 11 + j >= 99: break
        x = -CW / 2 + 0.07 + i * ((CW - 0.14) / 8); y = -CL / 2 + 0.09 + j * ((CL - 0.18) / 10)
        hgt = 0.47 + 0.02 * ((i + j) % 3)
        b_ = box('Phone', (x, y, hgt), (PW, PL, 0.012), body, (0, 0, R.uniform(-0.15, 0.15))); b_.parent = cart
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, hgt + 0.0065), rotation=(0, 0, b_.rotation_euler.z))
        p = bpy.context.object; p.scale = (PW * 0.9, PL * 0.9, 1); p.data.materials.append(scr); p.parent = cart
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.reset(); bpy.ops.object.mode_set(mode='OBJECT')

# walk animation: keyframe every 2 frames
for f in range(0, END + 1, 2):
    t = f / FPS; y = ypos(t); ph = 2 * math.pi * t * (WALK / 0.62) / 2      # stride ~0.62 m
    man.location = (0.6, y, 0.02 * abs(math.sin(ph * 2))); man.keyframe_insert('location', frame=f)
    legL.rotation_euler = (0.42 * math.sin(ph), 0, 0); legR.rotation_euler = (-0.42 * math.sin(ph), 0, 0)
    armL.rotation_euler = (-0.35 * math.sin(ph), 0, -0.08); armR.rotation_euler = (-0.52, 0, 0.2)     # right hand reaches back to the handle
    for o in (legL, legR, armL, armR): o.keyframe_insert('rotation_euler', frame=f)
    torso.rotation_euler = (0.08, 0, 0.04 * math.sin(ph)); torso.keyframe_insert('rotation_euler', frame=f)
    cart.location = (0.6, y - 2.2, 0); cart.keyframe_insert('location', frame=f)
    for w in wheels: w.rotation_euler = (-(y - 2.2) / 0.25, math.pi / 2, 0); w.keyframe_insert('rotation_euler', frame=f)

# map overlay on the road: a glowing strip that is red in the hook's aerial shot, hidden at street level,
# then fades in green and turns red along the road in line 2
ov = bpy.data.materials.new('overlay'); ov.use_nodes = True; nt = ov.node_tree; nt.nodes.clear()
emo = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
oo = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(emo.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], oo.inputs[0])
emo.inputs['Strength'].default_value = 3.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.6, 40, 0.03)); strip = bpy.context.object; strip.name = 'MapStrip'; strip.scale = (2.6, 120, 1)
strip.data.materials.append(ov)
GREEN, AMBER, REDC = (0.05, 0.85, 0.25, 1), (1.0, 0.65, 0.0, 1), (1.0, 0.04, 0.02, 1)
def keyov(t, col, fac):
    f = int(round(t * FPS)); emo.inputs['Color'].default_value = col; emo.inputs['Color'].keyframe_insert('default_value', frame=f)
    mx.inputs['Fac'].default_value = fac; mx.inputs['Fac'].keyframe_insert('default_value', frame=f)
keyov(0, REDC, 0.85); keyov(1.6, REDC, 0.85); keyov(2.6, REDC, 0.0)
keyov(t_red - 0.1, GREEN, 0.0); keyov(t_red + 0.6, GREEN, 0.8); keyov(t_red + 1.8, AMBER, 0.85); keyov(t_red + 2.8, REDC, 0.9); keyov(t_end + 0.2, REDC, 0.9)

# merge static window boxes into one object (fewer objects = faster scene sync per frame)
bpy.ops.object.select_all(action='DESELECT')
ws = [o for o in sc.objects if o.name.startswith('Win')]
for o in ws: o.select_set(True)
bpy.context.view_layer.objects.active = ws[0]; bpy.ops.object.join()

# camera path (keyframes on location; a tracking target follows the cart)
cd = bpy.data.cameras.new('Cam'); cd.lens = 24; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_end = 600
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('Tgt', None); sc.collection.objects.link(tgt)
con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
def key(t, cpos, tpos):
    f = int(round(t * FPS)); y = ypos(t)
    cam.location = (cpos[0], y + cpos[1], cpos[2]); cam.keyframe_insert('location', frame=f)
    tgt.location = (tpos[0], y + tpos[1], tpos[2]); tgt.keyframe_insert('location', frame=f)
# hook: map-like aerial -> swoop down behind the cart
key(0.0, (0.6, -1.0, 34), (0.6, 2.0, 0)); key(1.6, (0.4, -6, 22), (0.6, 0.5, 0))
key(3.6, (-1.8, -8.0, 2.9), (0.6, -1.0, 1.0)); key(t_cart - 0.1, (-1.2, -5.6, 1.5), (0.6, -1.6, 0.6))
# cart: low orbit around the phones, end in front of the man
key(t_cart + 1.8, (2.6, -3.6, 1.35), (0.6, -2.4, 0.45)); key(t_cart + 3.8, (2.9, -0.2, 1.1), (0.6, -1.4, 0.8))
key(t_red - 0.2, (1.6, 3.6, 1.55), (0.6, -0.2, 1.2))
# road turns red: crane up to a map view
key(t_red + 1.6, (0.8, -3, 14), (0.6, 3, 0)); key(t_end + 0.1, (0.6, -2, 30), (0.6, 4, 0))
for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, 'fcurves') else []):
    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# light: low afternoon sun + sky
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(2); sun.color = (1.0, 0.92, 0.82)
so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(52), math.radians(12), math.radians(-35))
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.42, 0.55, 0.75, 1); bg.inputs['Strength'].default_value = 0.9
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 4
sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.use_persistent_data = True
for m_ in bpy.data.materials:
    m_.cycles.emission_sampling = 'NONE'          # glowing windows/screens/beams: not sampled as lights (huge speed-up)
sc.cycles.light_sampling_threshold = 0.05
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / 'street.blend')); print('built', END, 'frames')
