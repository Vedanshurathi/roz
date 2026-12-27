#!/usr/bin/env python3
"""Avir World v4: realistic-looking low-poly commuters (original, procedural): smooth bodies grown from a skeleton with
Blender's Skin modifier, heads with face features and hair, Indian everyday clothes painted as vertex colours (shirts,
T-shirts, kurta-pyjama, office wear, saree with pallu, salwar-kurta, jeans), one shared rig and baked clips
(Walk, Idle, Phone, Talk). Exports humans.glb with:
  HUMAN_RIG          armature with every variant skinned to it (the game clones it and shows one variant per walker)
  HMESH_<k>          skinned variant k (vertex colours, one material)
  HSTATIC_<k>        the same variant baked in its idle pose, unskinned, for instanced crowds
  python3 -I human3d.py <out_dir> [--preview]"""
import math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24
R = random.Random(4)

# ---------------- skeleton (metres, z up, facing -y like Avir)
J = {'hips': (0, 0, 0.95), 'spine': (0, 0, 1.12), 'chest': (0, 0, 1.33), 'neck': (0, 0, 1.47), 'head': (0, 0, 1.56), 'top': (0, 0, 1.74),
     'shL': (0.18, 0, 1.42), 'elL': (0.23, 0.01, 1.15), 'wrL': (0.25, -0.02, 0.9), 'haL': (0.255, -0.03, 0.81),
     'hpL': (0.095, 0, 0.92), 'knL': (0.1, -0.02, 0.5), 'anL': (0.1, 0.02, 0.08), 'toL': (0.1, -0.13, 0.02)}
for k in list(J):
    if k.endswith('L'): x, y, z = J[k]; J[k[:-1] + 'R'] = (-x, y, z)
BONES = [('hips', 'hips', 'spine', None), ('spine', 'spine', 'chest', 'hips'), ('chest', 'chest', 'neck', 'spine'), ('neck', 'neck', 'head', 'chest'),
         ('head', 'head', 'top', 'neck')]
for s in 'LR':
    BONES += [(f'upper_arm.{s}', f'sh{s}', f'el{s}', 'chest'), (f'forearm.{s}', f'el{s}', f'wr{s}', f'upper_arm.{s}'), (f'hand.{s}', f'wr{s}', f'ha{s}', f'forearm.{s}'),
              (f'thigh.{s}', f'hp{s}', f'kn{s}', 'hips'), (f'shin.{s}', f'kn{s}', f'an{s}', f'thigh.{s}'), (f'foot.{s}', f'an{s}', f'to{s}', f'shin.{s}')]
# body: skin-modifier graph (vertex, radius x/y) — x = side-to-side, y = front-back
BODY = {'pelvis': ((0, 0, 0.93), (0.15, 0.1)), 'waist': ((0, 0, 1.08), (0.135, 0.09)), 'chest': ((0, 0, 1.28), (0.165, 0.105)),
        'upchest': ((0, 0, 1.4), (0.16, 0.095)), 'neck': ((0, 0, 1.5), (0.052, 0.052)), 'neckt': ((0, 0, 1.55), (0.05, 0.05))}
for s, sg in (('L', 1), ('R', -1)):
    BODY.update({f'sh{s}': ((sg * 0.17, 0, 1.415), (0.058, 0.06)), f'el{s}': ((sg * 0.23, 0.01, 1.15), (0.042, 0.042)), f'wr{s}': ((sg * 0.25, -0.02, 0.91), (0.032, 0.026)),
                 f'ha{s}': ((sg * 0.255, -0.03, 0.82), (0.036, 0.018)), f'hp{s}': ((sg * 0.095, 0, 0.9), (0.085, 0.085)), f'th{s}': ((sg * 0.098, -0.01, 0.72), (0.075, 0.072)),
                 f'kn{s}': ((sg * 0.1, -0.02, 0.5), (0.052, 0.055)), f'ca{s}': ((sg * 0.1, 0.0, 0.32), (0.05, 0.055)), f'an{s}': ((sg * 0.1, 0.02, 0.09), (0.036, 0.04)),
                 f'he{s}': ((sg * 0.1, 0.04, 0.035), (0.038, 0.04)), f'to{s}': ((sg * 0.1, -0.13, 0.03), (0.038, 0.028))})
EDGES = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'upchest'), ('upchest', 'neck'), ('neck', 'neckt')]
for s in 'LR':
    EDGES += [('upchest', f'sh{s}'), (f'sh{s}', f'el{s}'), (f'el{s}', f'wr{s}'), (f'wr{s}', f'ha{s}'), ('pelvis', f'hp{s}'), (f'hp{s}', f'th{s}'), (f'th{s}', f'kn{s}'),
              (f'kn{s}', f'ca{s}'), (f'ca{s}', f'an{s}'), (f'an{s}', f'he{s}'), (f'he{s}', f'to{s}')]

def body_mesh(name, fem):
    me = bpy.data.meshes.new(name); names = list(BODY)
    verts = [BODY[n][0] for n in names]; edges = [(names.index(a), names.index(b)) for a, b in EDGES]
    me.from_pydata(verts, edges, []); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    sk = o.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True; sk.branch_smoothing = 0.6
    for i, n in enumerate(names):
        rx, ry = BODY[n][1]; f_ = 1.2 if n in ('pelvis', 'waist', 'chest', 'upchest') else (1.0 if n.startswith(('neck', 'ha', 'to', 'he')) else 1.32); rx *= f_; ry *= f_
        if fem:
            if n in ('chest', 'upchest'): rx *= 0.9; ry *= 1.08
            if n in ('pelvis', 'hpL', 'hpR'): rx *= 1.1
            if n.startswith(('sh', 'el', 'wr')): rx *= 0.9; ry *= 0.9
        me.skin_vertices[0].data[i].radius = (rx, ry)
    me.skin_vertices[0].data[names.index('pelvis')].use_root = True
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    return o

def add_part(base, bm_fn):
    """Append geometry built by bm_fn(bm) into object base's mesh."""
    bm = bmesh.new(); bm.from_mesh(base.data); bm_fn(bm); bm.to_mesh(base.data); bm.free()
def sphere(bm, c, r, s=(1, 1, 1), seg=14):
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 1, radius=r)
    for v in res['verts']: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) + Vector(c)
    return res['verts']
def cone(bm, c, r1, r2, d, seg=18, sy=1.0):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=d)
    for v in res['verts']: v.co = Vector((v.co.x, v.co.y * sy, v.co.z)) + Vector(c)
    return res['verts']

SKINS = [(0.55, 0.37, 0.25), (0.45, 0.29, 0.19), (0.66, 0.47, 0.33), (0.36, 0.23, 0.15), (0.6, 0.42, 0.3)]
HAIR = (0.025, 0.02, 0.018)
VARIANTS = [   # (fem, outfit, colours...)
    (0, 'shirt', (0.85, 0.85, 0.88), (0.12, 0.13, 0.2)), (0, 'tee', (0.75, 0.12, 0.1), (0.12, 0.2, 0.4)), (0, 'kurta', (0.95, 0.93, 0.86), (0.95, 0.93, 0.86)),
    (0, 'office', (0.55, 0.7, 0.88), (0.08, 0.08, 0.09)), (0, 'hoodie', (0.2, 0.22, 0.25), (0.35, 0.33, 0.3)), (0, 'tee', (0.95, 0.75, 0.1), (0.2, 0.2, 0.22)),
    (1, 'saree', (0.8, 0.1, 0.35), (0.95, 0.75, 0.2)), (1, 'saree', (0.1, 0.45, 0.45), (0.95, 0.85, 0.6)), (1, 'salwar', (0.95, 0.6, 0.1), (0.9, 0.88, 0.8)),
    (1, 'salwar', (0.3, 0.2, 0.55), (0.15, 0.15, 0.2)), (1, 'western', (0.9, 0.9, 0.92), (0.12, 0.2, 0.4)), (0, 'shirt', (0.35, 0.55, 0.35), (0.45, 0.4, 0.32)),
]
def paint(o, fem, outfit, c1, c2, skin, shoe):
    """Vertex colours by body region: c1 = top, c2 = bottom/drape."""
    me = o.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        x, y, z = v.co; ax = abs(x); col = skin
        if z < 0.11: col = shoe
        elif z < 0.92 and ax < 0.2:                                   # legs
            col = c2
            if outfit == 'kurta' and z > 0.5: col = c1
            if outfit == 'salwar' and z > 0.55: col = c1
            if outfit == 'saree': col = c2 if z > 0.12 else shoe
        elif z < 1.5 and (ax < 0.2 or z > 1.36):                        # torso
            col = c1
            if outfit == 'saree' and z < 1.2: col = c2 if z < 1.02 else skin   # blouse (c1) + bare midriff + saree
            if outfit in ('shirt', 'office') and abs(x) < 0.012 and y < 0: col = tuple(cc * 0.8 for cc in c1)   # placket
        elif ax >= 0.19 and z >= 0.88:                                  # arms: sleeves
            sleeve = {'tee': 1.28, 'shirt': 1.18, 'office': 0.96, 'hoodie': 0.95, 'kurta': 0.96, 'saree': 1.32, 'salwar': 1.1, 'western': 1.3}[outfit]
            col = c1 if z > sleeve else skin
        if z > 1.53: col = skin
        ca.data[v.index].color = (*col, 1.0)
    return ca
def head_parts(bm, fem, hair_style):
    sphere(bm, (0, -0.005, 1.63), 0.098, (0.92, 1.0, 1.18), 16)                        # head
    sphere(bm, (0, -0.096, 1.62), 0.017, (0.8, 1.0, 1.1), 8)                           # nose
    for s in (-1, 1):
        sphere(bm, (s * 0.034, -0.083, 1.655), 0.0125, (1, 0.6, 0.8), 8)               # eyes
        sphere(bm, (s * 0.09, 0.0, 1.635), 0.022, (0.45, 0.9, 1.2), 8)                 # ears
        sphere(bm, (s * 0.034, -0.088, 1.684), 0.018, (1.2, 0.35, 0.3), 6)             # brows
    if hair_style == 'short': sphere(bm, (0, 0.008, 1.675), 0.103, (0.95, 1.04, 0.78), 16)
    elif hair_style == 'side': sphere(bm, (0.01, 0.006, 1.68), 0.104, (0.97, 1.05, 0.82), 16)
    elif hair_style == 'bun': sphere(bm, (0, 0.012, 1.66), 0.103, (0.96, 1.04, 0.95), 16); sphere(bm, (0, 0.1, 1.64), 0.055, (1, 0.9, 1), 10)
    elif hair_style == 'braid': sphere(bm, (0, 0.012, 1.66), 0.103, (0.96, 1.04, 0.95), 16); cone(bm, (0, 0.085, 1.4), 0.03, 0.04, 0.42, 10)
    elif hair_style == 'long': sphere(bm, (0, 0.015, 1.655), 0.106, (0.98, 1.05, 0.98), 16); cone(bm, (0, 0.05, 1.5), 0.085, 0.1, 0.22, 14, 0.7)

# ---------------- armature
arm_d = bpy.data.armatures.new('HUMAN_RIG'); RIG = bpy.data.objects.new('HUMAN_RIG', arm_d); sc.collection.objects.link(RIG)
bpy.context.view_layer.objects.active = RIG; bpy.ops.object.mode_set(mode='EDIT')
for n, a, b, par in BONES:
    eb = arm_d.edit_bones.new(n); eb.head = J[a]; eb.tail = J[b]
    if par: eb.parent = arm_d.edit_bones[par]
    eb.roll = 0.0
bpy.ops.object.mode_set(mode='OBJECT')

MAT = bpy.data.materials.new('humanVC'); MAT.use_nodes = True; nt = MAT.node_tree; bsdf = nt.nodes['Principled BSDF']
vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.75
meshes = []
for k, (fem, outfit, c1, c2) in enumerate(VARIANTS):
    skin = SKINS[k % len(SKINS)]; shoe = [(0.08, 0.06, 0.05), (0.85, 0.85, 0.85), (0.3, 0.18, 0.1)][k % 3]
    o = body_mesh(f'HMESH_{k}', fem)
    hair_style = ['short', 'side', 'short', 'side', 'short', 'short'][k % 6] if not fem else ['bun', 'braid', 'long', 'bun', 'long', 'braid'][k % 6]
    def extra(bm, fem=fem, outfit=outfit, hair_style=hair_style):
        head_parts(bm, fem, hair_style)
        if outfit == 'saree':
            cone(bm, (0, 0.01, 0.52), 0.25, 0.16, 0.86, 20, 0.8)                       # saree skirt
            for v in cone(bm, (0.05, -0.06, 1.25), 0.11, 0.06, 0.36, 10, 0.25): v.co = Matrix.Rotation(0.5, 4, 'Y') @ (v.co - Vector((0.05, -0.06, 1.25))) + Vector((0.05, -0.07, 1.25))  # pallu
        if outfit == 'kurta': cone(bm, (0, 0.0, 0.78), 0.2, 0.165, 0.42, 18, 0.72)
        if outfit == 'salwar': cone(bm, (0, 0.0, 0.8), 0.21, 0.165, 0.42, 18, 0.72)
        if outfit == 'hoodie': sphere(bm, (0, 0.08, 1.5), 0.1, (1.3, 0.7, 0.5), 10)
    add_part(o, extra)
    ca = paint(o, fem, outfit, c1, c2, skin, shoe)
    # hair/brows/eyes colour: anything above the forehead or outside the skull sphere becomes hair (eyes dark)
    for v in o.data.vertices:
        x, y, z = v.co; d = (Vector((x / 0.92, y + 0.005, (z - 1.63) / 1.18)).length)
        if z > 1.55 and (d > 0.1005 or z > 1.71): ca.data[v.index].color = (*HAIR, 1)
        if z > 1.64 and z < 1.67 and y < -0.075 and abs(x) > 0.02 and abs(x) < 0.05: ca.data[v.index].color = (0.03, 0.025, 0.02, 1)
        if fem and z > 1.2 and z < 1.6 and y > 0.03 and abs(x) < 0.11 and VARIANTS[k][1] != 'saree': ca.data[v.index].color = (*HAIR, 1)
    o.data.materials.append(MAT)
    for p in o.data.polygons: p.use_smooth = True
    meshes.append(o)
# skin all variants to the rig (automatic weights)
for o in meshes:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); RIG.select_set(True); bpy.context.view_layer.objects.active = RIG
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('skinned', len(meshes), flush=True)

# ---------------- clips (rotations in each bone's local frame; X bends a limb forward/back)
pb = RIG.pose.bones
ARM_IN = float(next((a.split('=')[1] for a in sys.argv if a.startswith('--armin=')), '9'))   # degrees toward the body
for b_ in pb: b_.rotation_mode = 'XYZ'
def rest():
    for b_ in pb: b_.rotation_euler = (0, 0, 0); b_.location = (0, 0, 0)
def R_(n, x=0.0, y=0.0, z=0.0): pb[n].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
def arms_down(sw=0.0, elbow=12.0, out=0.0):
    for s, sg in (('L', 1), ('R', -1)):
        R_(f'upper_arm.{s}', -sw * sg if False else 0, 0, 0)
def walk(t, period=1.0):
    rest(); p = (t / period) % 1.0
    for s, ph in (('L', 0.0), ('R', 0.5)):
        q = (p + ph) % 1.0; th = 24 * math.cos(2 * math.pi * q)
        kn = 6 + 12 * math.sin(math.pi * q * 2) if q < 0.5 else 8 + 50 * math.sin(math.pi * (q - 0.5) * 2)
        R_(f'thigh.{s}', -th); R_(f'shin.{s}', kn); R_(f'foot.{s}', -8 * math.sin(2 * math.pi * q))
    for s, ph, sg in (('L', 0.5, 1), ('R', 0.0, -1)):
        q = (p + ph) % 1.0; R_(f'upper_arm.{s}', -18 * math.cos(2 * math.pi * q), 0, sg * ARM_IN); R_(f'forearm.{s}', -14 - 8 * math.cos(2 * math.pi * q))
    R_('spine', -2, 6 * math.cos(2 * math.pi * p)); R_('chest', 0, -8 * math.cos(2 * math.pi * p)); R_('hips', 0, 4 * math.cos(2 * math.pi * p))
    pb['hips'].location = (0, 0.02 * math.cos(4 * math.pi * p), 0)
def idle(t):
    rest(); b = math.sin(t * 2 * math.pi / 3.4)
    for s, sg in (('L', 1), ('R', -1)): R_(f'upper_arm.{s}', 2 + 2 * b, 0, sg * ARM_IN); R_(f'forearm.{s}', -10)
    R_('chest', -1.5 * b); R_('head', 2 * math.sin(t * 0.8), 6 * math.sin(t * 0.5)); R_('thigh.L', 0, 0, 2); R_('thigh.R', 0, 0, -2)
def phone(t):
    idle(t); R_('upper_arm.R', -40, 0, 55); R_('forearm.R', -125, 0, 0); R_('hand.R', 0, 0, 20); R_('head', 4, -10 + 3 * math.sin(t), 8)
def talk(t):
    idle(t); g = math.sin(t * 2 * math.pi / 1.4)
    R_('upper_arm.L', -25 - 10 * g, 0, 10); R_('forearm.L', -55 - 15 * g); R_('upper_arm.R', -20 + 8 * g, 0, -8); R_('forearm.R', -50 + 12 * g); R_('head', 3 * g, 8 * math.sin(t * 0.7))
def clip(name, n, fn):
    act = bpy.data.actions.new(name); act.use_fake_user = True; RIG.animation_data_create(); RIG.animation_data.action = act
    for f in range(0, n + 1, 1 if name == 'Walk' else 2):
        fn(f / 24.0)
        for b_ in pb:
            b_.keyframe_insert('rotation_euler', frame=f)
            if b_.name == 'hips': b_.keyframe_insert('location', frame=f)
    print('clip', name, flush=True)
clip('Walk', 24, walk); clip('Idle', 80, idle); clip('Phone', 72, phone); clip('Talk', 66, talk)

# ---------------- static idle copies for instanced crowds
RIG.animation_data.action = bpy.data.actions['Idle']; sc.frame_set(10)
dg = bpy.context.evaluated_depsgraph_get()
for k, o in enumerate(meshes):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); so = bpy.data.objects.new(f'HSTATIC_{k}', me); sc.collection.objects.link(so)
    dm = so.modifiers.new('dec', 'DECIMATE'); dm.ratio = 0.4                              # crowds: ~40% of the walker's triangles
    bpy.context.view_layer.objects.active = so; bpy.ops.object.modifier_apply(modifier='dec')
    print('static', k, len(o.data.polygons), '->', len(so.data.polygons), flush=True)
    so.location = (0, 0, -100)    # parked out of the way (the game reads the geometry only)
if '--preview' in sys.argv:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1400, 520
    w = bpy.data.worlds.new('W'); sc.world = w; w.color = (0.7, 0.72, 0.75)
    sun = bpy.data.lights.new('S', 'SUN'); sun.energy = 3; so_ = bpy.data.objects.new('S', sun); sc.collection.objects.link(so_); so_.rotation_euler = (0.8, 0.2, -0.6)
    for k, o in enumerate(bpy.data.objects):
        if o.name.startswith('HSTATIC_'): i = int(o.name.split('_')[1]); o.location = (-6.6 + i * 1.2, 0, 0)
    for o in meshes: o.hide_render = True
    cd = bpy.data.cameras.new('C'); cd.lens = 50; cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
    RIG.animation_data.action = bpy.data.actions['Walk']
    for i, f in enumerate((0, 6, 12, 18)):
        sc.frame_set(f); dg2 = bpy.context.evaluated_depsgraph_get(); wm = bpy.data.meshes.new_from_object(meshes[i * 3].evaluated_get(dg2))
        wo = bpy.data.objects.new(f'WALKPV{i}', wm); sc.collection.objects.link(wo); wo.location = (-2.4 + i * 1.6, 3.0, 0); wo.rotation_euler = (0, 0, math.pi / 2)
    cam.location = (0, -15, 1.4); cam.rotation_euler = (math.radians(86), 0, 0)
    sc.render.filepath = str(OUT / 'humans_preview.png'); bpy.ops.render.render(write_still=True)
    for o in list(bpy.data.objects):
        if o.name.startswith('HSTATIC_'): o.location = (0, 0, -100)
        if o.name.startswith('WALKPV'): bpy.data.objects.remove(o, do_unlink=True)
    for o in meshes: o.hide_render = False
RIG.animation_data.action = None; rest()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'humans.blend'))
bpy.ops.export_scene.gltf(filepath=str(OUT / 'humans.glb'), export_format='GLB', export_skins=True, export_animations=True, export_animation_mode='ACTIONS',
                          export_apply=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('humans ok')
