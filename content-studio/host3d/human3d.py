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

def body_mesh(name, fem, heavy=False):
    me = bpy.data.meshes.new(name); names = list(BODY)
    verts = [BODY[n][0] for n in names]; edges = [(names.index(a), names.index(b)) for a, b in EDGES]
    me.from_pydata(verts, edges, []); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    sk = o.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True; sk.branch_smoothing = 0.6
    for i, n in enumerate(names):
        rx, ry = BODY[n][1]; f_ = 1.2 if n in ('pelvis', 'waist', 'chest', 'upchest') else (1.0 if n.startswith(('neck', 'ha', 'to', 'he')) else 1.32); rx *= f_; ry *= f_
        if heavy and n in ('waist', 'chest', 'pelvis'): rx *= 1.14; ry *= 1.22
        if fem:
            if n in ('chest', 'upchest'): rx *= 0.9; ry *= 1.08
            if n in ('pelvis', 'hpL', 'hpR'): rx *= 1.1
            if n.startswith(('sh', 'el', 'wr')): rx *= 0.9; ry *= 0.9
        me.skin_vertices[0].data[i].radius = (rx, ry)
    me.skin_vertices[0].data[names.index('pelvis')].use_root = True
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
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

SKINS = [(0.55, 0.37, 0.25), (0.45, 0.29, 0.19), (0.66, 0.47, 0.33), (0.36, 0.23, 0.15), (0.6, 0.42, 0.3), (0.5, 0.33, 0.22)]
HAIR = (0.025, 0.02, 0.018); WHITE_HAIR = (0.78, 0.77, 0.74); GOLD = (0.85, 0.62, 0.15)
def V(fem, outfit, c1, c2, **kw): return dict(fem=fem, outfit=outfit, c1=c1, c2=c2, **kw)
VARIANTS = [   # v9: 18 everyday people + the RozBazaar delivery rider (last)
    V(0, 'shirt', (0.35, 0.5, 0.85), (0.35, 0.36, 0.38), pat='check', hair='side', stache=1),
    V(0, 'tee', (0.85, 0.15, 0.12), (0.15, 0.25, 0.45), pat='stripe', hair='short', cap=(0.12, 0.2, 0.5)),
    V(0, 'kurta', (0.96, 0.95, 0.9), (0.96, 0.95, 0.9), hair='elder', glasses=1, stache=1, hcol=WHITE_HAIR, shoe='sandal'),
    V(0, 'office', (0.62, 0.76, 0.92), (0.08, 0.08, 0.1), hair='side', glasses=1),
    V(0, 'hoodie', (0.32, 0.34, 0.38), (0.2, 0.2, 0.22), hair='short', bag=(0.75, 0.2, 0.15)),
    V(0, 'tee', (0.98, 0.78, 0.12), (0.15, 0.25, 0.45), hair='quiff', beard=1),
    V(0, 'shirt', (0.35, 0.6, 0.38), (0.42, 0.35, 0.26), pat='check', hair='bald', stache=1, heavy=1),
    V(0, 'kurta', (0.95, 0.55, 0.12), (0.96, 0.95, 0.9), hair='side', beard=1, shoe='sandal'),
    V(0, 'tee', (0.1, 0.1, 0.12), (0.15, 0.25, 0.45), hair='quiff', bag=(0.15, 0.45, 0.75)),
    V(1, 'saree', (0.75, 0.05, 0.35), (0.85, 0.12, 0.4), border=GOLD, hair='bun', gajra=1, bindi=1, bangles=(0.85, 0.1, 0.1)),
    V(1, 'saree', (0.05, 0.42, 0.45), (0.08, 0.5, 0.5), border=(0.95, 0.88, 0.62), hair='braid', bindi=1, bangles=GOLD),
    V(1, 'salwar', (0.98, 0.55, 0.1), (0.95, 0.92, 0.85), pat='print', dupatta=(0.95, 0.25, 0.35), hair='long', earrings=1),
    V(1, 'salwar', (0.42, 0.25, 0.65), (0.2, 0.18, 0.28), pat='print', dupatta=(0.95, 0.8, 0.3), hair='braid', bangles=GOLD),
    V(1, 'western', (0.96, 0.96, 0.96), (0.15, 0.25, 0.45), hair='long', purse=(0.55, 0.3, 0.15), earrings=1),
    V(1, 'kurti', (0.2, 0.45, 0.8), (0.12, 0.12, 0.15), pat='print', hair='bun', glasses=1),
    V(1, 'saree', (0.93, 0.9, 0.8), (0.95, 0.92, 0.82), border=(0.75, 0.1, 0.1), hair='bun', hcol=WHITE_HAIR, glasses=1, bindi=1),
    V(1, 'tee', (0.95, 0.5, 0.65), (0.15, 0.25, 0.45), hair='pony', bag=(0.2, 0.2, 0.25)),
    V(1, 'salwar', (0.25, 0.6, 0.35), (0.95, 0.92, 0.85), pat='print', dupatta=(0.98, 0.95, 0.9), hair='braid', bindi=1),
    V(0, 'rider', (0.18, 0.62, 0.32), (0.55, 0.48, 0.32), hair='short', cap=(0.18, 0.62, 0.32), stache=1),
]
def h01(*a): return (math.sin(sum(x * k for x, k in zip(a, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0
def fabric(c, pat, x, y, z):
    """Cloth patterns in vertex colour: checks, stripes, small block-print flowers."""
    if pat == 'check':
        a = int(math.floor(x * 26)) % 2; b = int(math.floor(z * 26)) % 2; k = 1.0 - 0.18 * a - 0.18 * b
        return tuple(min(1, cc * k + (0.06 if a and b else 0)) for cc in c)
    if pat == 'stripe': return c if int(math.floor(z * 22)) % 2 else (0.95, 0.95, 0.95)
    if pat == 'print':
        cell = (math.floor(x * 30), math.floor(z * 30)); r = h01(cell[0], cell[1], math.floor(y * 30))
        return (0.98, 0.92, 0.7) if r > 0.8 else ((0.75, 0.15, 0.2) if r > 0.72 else c)
    return c
def paint(o, v, nbody):
    """Vertex colours of the body (first nbody verts) by region; arms are found from the armature weights."""
    fem, outfit, c1, c2, skin, shoe = v['fem'], v['outfit'], v['c1'], v['c2'], v['skin'], v['shoecol']; pat = v.get('pat')
    me = o.data; ca = me.color_attributes['Col']; armg = {o.vertex_groups[n].index for n in ('upper_arm.L', 'forearm.L', 'hand.L', 'upper_arm.R', 'forearm.R', 'hand.R') if n in o.vertex_groups}
    for vt in me.vertices:
        if vt.index >= nbody: continue
        x, y, z = vt.co; ax = abs(x); col = skin; isarm = sum(g.weight for g in vt.groups if g.group in armg) > 0.72 and ax > 0.155
        if z < 0.11: col = shoe if v.get('shoe') != 'sandal' or z < 0.03 or (0.05 < z < 0.07) else skin
        elif z < 0.92 and not isarm:                                  # legs
            col = c2
            if outfit in ('kurta', 'kurti') and z > 0.55: col = fabric(c1, pat, x, y, z)
            if outfit == 'salwar' and z > 0.55: col = fabric(c1, pat, x, y, z)
            if outfit == 'saree': col = c2
            if outfit in ('tee', 'western', 'rider', 'hoodie') and c2[2] > 0.4 and 0.45 < z < 0.55: col = tuple(cc * 1.18 for cc in c2)   # faded jeans knee
        elif z < 1.5 and not isarm:                                     # torso
            col = fabric(c1, pat, x, y, z)
            if outfit == 'saree' and z < 1.2: col = c2 if z < 1.02 else skin
            if outfit == 'saree' and 1.0 < z < 1.47:                                      # pallu: diagonal drape from the left shoulder
                d = x * 1.0 - (z - 1.22) * 0.85
                if -0.07 < d < 0.09: col = v.get('border', c2) if d > 0.065 or d < -0.05 else c2
            if outfit in ('shirt', 'office') and abs(x) < 0.008 and y < -0.05: col = tuple(cc * 0.82 for cc in c1)    # placket
            if outfit == 'rider' and 1.25 < z < 1.31: col = (0.98, 0.98, 0.98)                             # uniform stripe
            if outfit in ('shirt', 'office', 'rider', 'tee', 'kurta') and 1.44 < z < 1.5 and y < -0.02: col = tuple(cc * 0.85 for cc in c1)  # collar
        elif isarm:                                                     # arms: sleeves
            sleeve = {'tee': 1.28, 'shirt': 1.18, 'office': 0.96, 'hoodie': 0.95, 'kurta': 0.96, 'kurti': 1.1, 'saree': 1.32, 'salwar': 1.1, 'western': 1.3, 'rider': 1.28}[outfit]
            col = fabric(c1, pat, x, y, z) if z > sleeve else skin
        if outfit == 'saree' and v.get('border') and 0.1 < z < 0.2: col = v['border']
        if z > 1.53: col = skin
        ca.data[vt.index].color = (*col, 1.0)
    return ca
def box(bm, c, size, rot=None):
    res = bmesh.ops.create_cube(bm, size=1.0)
    for vt in res['verts']:
        p = Vector((vt.co.x * size[0], vt.co.y * size[1], vt.co.z * size[2]))
        if rot: p = rot @ p
        vt.co = p + Vector(c)
    return res['verts']
def head_parts(bm, P, v):
    fem, skin = v['fem'], v['skin']; hc = v.get('hcol', HAIR); lip = (skin[0] * 0.78 + 0.08, skin[1] * 0.55, skin[2] * 0.55)
    P(sphere(bm, (0, -0.005, 1.63), 0.098, (0.92, 1.0, 1.18), 22), skin)                                   # head
    P(sphere(bm, (0, -0.097, 1.622), 0.016, (0.85, 1.0, 1.15), 10), tuple(c * 0.93 for c in skin))         # nose
    P(sphere(bm, (0, -0.085, 1.637), 0.011, (0.8, 1.0, 1.4), 8), tuple(c * 0.95 for c in skin))           # nose bridge
    P(sphere(bm, (0, -0.088, 1.586), 0.021, (1.35, 0.45, 0.42), 10), lip)                                  # lips
    for sx in (-1, 1):
        P(sphere(bm, (sx * 0.035, -0.082, 1.655), 0.0165, (1.05, 0.55, 0.78), 10), (0.96, 0.95, 0.92))      # eye white
        P(sphere(bm, (sx * 0.035, -0.0905, 1.655), 0.0098, (1, 0.45, 1), 10), (0.1, 0.06, 0.035))           # iris
        P(sphere(bm, (sx * 0.035, -0.0925, 1.6575), 0.0045, (1, 0.4, 1), 6), (0.01, 0.01, 0.01))           # pupil
        P(sphere(bm, (sx * 0.035, -0.084, 1.667), 0.0175, (1.08, 0.5, 0.28), 8), skin)                       # upper eyelid
        P(sphere(bm, (sx * 0.036, -0.088, 1.685), 0.019, (1.3, 0.4, 0.3 if fem else 0.42), 8), hc if v.get('hcol') else (0.05, 0.035, 0.03))   # brows
        P(sphere(bm, (sx * 0.091, 0.0, 1.635), 0.023, (0.45, 0.9, 1.2), 8), skin)                           # ears
        if v.get('earrings') or (fem and v['outfit'] in ('saree', 'salwar')): P(sphere(bm, (sx * 0.092, -0.005, 1.595), 0.008, (1, 1, 1.3), 8), GOLD)
    if v.get('stache'): P(sphere(bm, (0, -0.093, 1.603), 0.024, (1.55, 0.42, 0.32), 10), hc)
    if v.get('beard'):
        P(sphere(bm, (0, -0.04, 1.565), 0.08, (1.08, 0.82, 0.58), 14), hc); P(sphere(bm, (0, -0.093, 1.603), 0.023, (1.5, 0.42, 0.3), 10), hc)
    if v.get('bindi'): P(sphere(bm, (0, -0.093, 1.694), 0.0055, (1, 0.5, 1), 6), (0.8, 0.02, 0.05))
    if v.get('glasses'):
        fr = (0.06, 0.05, 0.05)
        for sx in (-1, 1):
            cx = sx * 0.036
            P(box(bm, (cx, -0.103, 1.672), (0.034, 0.004, 0.004)), fr); P(box(bm, (cx, -0.103, 1.642), (0.034, 0.004, 0.004)), fr)
            P(box(bm, (cx + 0.017, -0.103, 1.657), (0.004, 0.004, 0.03)), fr); P(box(bm, (cx - 0.017, -0.103, 1.657), (0.004, 0.004, 0.03)), fr)
            P(box(bm, (sx * 0.088, -0.05, 1.665), (0.004, 0.105, 0.004)), fr)
        P(box(bm, (0, -0.103, 1.664), (0.02, 0.004, 0.004)), fr)
    hs = v['hair']
    if hs == 'short': P(sphere(bm, (0, 0.008, 1.675), 0.103, (0.95, 1.04, 0.78), 18), hc)
    elif hs == 'side': P(sphere(bm, (0.01, 0.006, 1.68), 0.104, (0.97, 1.05, 0.82), 18), hc); P(sphere(bm, (-0.03, -0.06, 1.715), 0.045, (1.5, 0.8, 0.5), 10), hc)
    elif hs == 'quiff': P(sphere(bm, (0, 0.01, 1.675), 0.102, (0.95, 1.03, 0.76), 18), hc); P(sphere(bm, (0, -0.055, 1.735), 0.05, (1.4, 0.9, 0.55), 12), hc)
    elif hs == 'elder': P(sphere(bm, (0, 0.025, 1.66), 0.1, (0.97, 0.95, 0.7), 18), hc)
    elif hs == 'bald':
        for sx in (-1, 1): P(sphere(bm, (sx * 0.08, 0.02, 1.64), 0.045, (0.5, 1.2, 0.8), 10), hc)
        P(sphere(bm, (0, 0.07, 1.63), 0.06, (1.4, 0.5, 0.8), 10), hc)
    elif hs in ('bun', 'braid', 'long', 'pony'):
        P(sphere(bm, (0, 0.012, 1.665), 0.104, (0.97, 1.05, 0.96), 18), hc); P(sphere(bm, (0.028, -0.055, 1.735), 0.045, (1.05, 0.55, 0.32), 10), hc); P(sphere(bm, (-0.028, -0.055, 1.735), 0.045, (1.05, 0.55, 0.32), 10), hc)   # centre-parted front
        if hs == 'bun':
            P(sphere(bm, (0, 0.1, 1.64), 0.056, (1, 0.9, 1), 12), hc)
            if v.get('gajra'):
                for a in range(10): t = a / 10 * 2 * math.pi; P(sphere(bm, (math.cos(t) * 0.062, 0.1 + math.sin(t) * 0.01, 1.64 + math.sin(t) * 0.055), 0.011, (1, 1, 1), 6), (0.98, 0.98, 0.95))
        if hs == 'braid':
            for a in range(7): P(sphere(bm, (0, 0.09 + a * 0.004, 1.55 - a * 0.055), 0.03 - a * 0.002, (1, 0.9, 1.2), 8), hc)
        if hs == 'long': P(cone(bm, (0, 0.06, 1.47), 0.09, 0.11, 0.3, 16, 0.6), hc)
        if hs == 'pony': P(cone(bm, (0, 0.11, 1.55), 0.02, 0.04, 0.24, 10, 1.0), hc)
    if v.get('cap'):
        P(sphere(bm, (0, 0.005, 1.69), 0.107, (0.96, 1.04, 0.7), 18), v['cap']); P(box(bm, (0, -0.12, 1.705), (0.15, 0.09, 0.012), Matrix.Rotation(-0.12, 3, 'X')), v['cap'])
def outfit_parts(bm, P, v):
    o = v['outfit']
    if o == 'saree':
        v['skirt'] += P(cone(bm, (0, 0.01, 0.52), 0.25, 0.16, 0.86, 22, 0.8), v['c2'])
        v['skirt'] += P(cone(bm, (0, 0.01, 0.135), 0.252, 0.245, 0.07, 22, 0.8), v.get('border', v['c2']))           # border at the hem
    if o == 'kurta': v['skirt'] += P(cone(bm, (0, 0.0, 0.78), 0.2, 0.165, 0.42, 20, 0.72), v['c1'])
    if o == 'kurti': v['skirt'] += P(cone(bm, (0, 0.0, 0.8), 0.19, 0.16, 0.36, 20, 0.72), v['c1'])
    if o == 'salwar':
        v['skirt'] += P(cone(bm, (0, 0.0, 0.8), 0.21, 0.165, 0.42, 20, 0.72), v['c1'])
        if v.get('dupatta'):
            for sx in (-1, 1): P(box(bm, (sx * 0.075, -0.115, 1.25), (0.11, 0.012, 0.42), Matrix.Rotation(-sx * 0.32, 3, 'Y')), v['dupatta'])     # V-drape on the chest
            P(box(bm, (0, 0.105, 1.3), (0.32, 0.015, 0.3), Matrix.Rotation(0.1, 3, 'X')), v['dupatta'])                                          # falling down the back
    if o == 'hoodie': P(sphere(bm, (0, 0.08, 1.5), 0.1, (1.3, 0.7, 0.5), 10), v['c1'])
    if v.get('bag'):
        P(box(bm, (0, 0.17, 1.22), (0.26, 0.12, 0.34)), v['bag']); P(box(bm, (0, 0.235, 1.15), (0.2, 0.03, 0.14)), tuple(c * 0.8 for c in v['bag']))
        for sx in (-1, 1): P(box(bm, (sx * 0.09, -0.06, 1.3), (0.03, 0.012, 0.26)), (0.1, 0.1, 0.1))
    if v.get('purse'): P(box(bm, (0.2, 0.02, 0.95), (0.05, 0.2, 0.16)), v['purse']); P(box(bm, (0.1, -0.02, 1.2), (0.01, 0.01, 0.5), Matrix.Rotation(0.4, 3, 'Y')), v['purse'])
    if v.get('bangles'):
        for sx in (-1, 1):
            for k in range(3): P(cone(bm, (sx * 0.252, -0.022, 0.925 + k * 0.012), 0.038, 0.038, 0.008, 12), v['bangles'])
    if o == 'rider': P(box(bm, (0, 0.17, 1.2), (0.3, 0.2, 0.34)), (0.18, 0.62, 0.32)); P(box(bm, (0, 0.272, 1.2), (0.18, 0.005, 0.12)), (0.98, 0.98, 0.98))   # delivery bag
    if o == 'kurta' or v.get('shoe') == 'sandal': pass

# ---------------- armature
arm_d = bpy.data.armatures.new('HUMAN_RIG'); RIG = bpy.data.objects.new('HUMAN_RIG', arm_d); sc.collection.objects.link(RIG)
bpy.context.view_layer.objects.active = RIG; bpy.ops.object.mode_set(mode='EDIT')
for n, a, b, par in BONES:
    eb = arm_d.edit_bones.new(n); eb.head = J[a]; eb.tail = J[b]
    if par: eb.parent = arm_d.edit_bones[par]
    eb.roll = 0.0
bpy.ops.object.mode_set(mode='OBJECT')

MAT = bpy.data.materials.new('humanVC'); MAT.use_nodes = True; nt = MAT.node_tree; bsdf = nt.nodes['Principled BSDF']
vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.72
meshes = []
for k, v in enumerate(VARIANTS):
    v['skin'] = SKINS[k % len(SKINS)]; v['shoecol'] = [(0.08, 0.06, 0.05), (0.88, 0.88, 0.88), (0.32, 0.18, 0.1)][k % 3] if v.get('shoe') != 'sandal' else (0.35, 0.2, 0.1)
    o = body_mesh(f'HMESH_{k}', v['fem'], bool(v.get('heavy'))); v['nbody'] = len(o.data.vertices)
    o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.float_color.get('Col')
    def P(vs, col, lay=lay):
        for vt in vs: vt[lay] = (*col, 1.0)
        return list(vs)
    v['skirt'] = []
    head_parts(bm, P, v); outfit_parts(bm, P, v)
    bm.verts.index_update(); v['skirt_idx'] = [vt.index for vt in v['skirt']]; del v['skirt']
    bm.to_mesh(o.data); bm.free()
    o.data.materials.append(MAT)
    for p in o.data.polygons: p.use_smooth = True
    meshes.append(o); print('variant', k, v['outfit'], len(o.data.vertices), flush=True)
# skin all variants to the rig (automatic weights)
for o in meshes:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); RIG.select_set(True); bpy.context.view_layer.objects.active = RIG
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
def fix_weights(o):
    # automatic (heat) weights can fail on tiny detached parts (glasses, earrings, bangles): any vertex left without
    # weights is bound to its nearest bone, so every variant stays a proper skinned mesh
    segs = [(n, Vector(J[a]), Vector(J[b])) for n, a, b, _ in BONES]
    for n, _, _ in segs:
        if n not in o.vertex_groups: o.vertex_groups.new(name=n)
    bad = 0
    for vt in o.data.vertices:
        if sum(g.weight for g in vt.groups) > 0.01: continue
        p = vt.co; ds = []
        for n, a, b in segs:
            if n == 'hips' and p.z < 0.85: continue
            ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); ds.append(((a + ab * t - p).length, n))
        ds.sort(); bad += 1
        if p.z > 1.53 and abs(p.x) < 0.14: o.vertex_groups['head'].add([vt.index], 1.0, 'REPLACE'); continue
        (d0, n0), (d1, n1) = ds[0], ds[1]; w0, w1 = 1 / (d0 + 0.01) ** 4, 1 / (d1 + 0.01) ** 4; t0 = w0 / (w0 + w1)
        if d1 - d0 > 0.06: t0 = 1.0                       # only blend where two bones are about equally close (joints)
        o.vertex_groups[n0].add([vt.index], t0, 'REPLACE')
        if t0 < 1.0: o.vertex_groups[n1].add([vt.index], 1 - t0, 'REPLACE')
    return bad
for o in meshes:
    nb = fix_weights(o)
    if not any(m.type == 'ARMATURE' for m in o.modifiers): md = o.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
    if o.parent != RIG: o.parent = RIG
    print('weights', o.name, 'fixed', nb, flush=True)
def skirt_weights(o, idx):
    # skirts hang from the hips and sway between both thighs instead of sticking to one leg
    gs = {n: o.vertex_groups[n] for n in ('hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R')}
    for i in idx:
        vt = o.data.vertices[i]; x, z = vt.co.x, vt.co.z
        for g in list(o.vertex_groups): g.remove([i])
        h = max(0.0, min(1.0, (z - 0.25) / 0.65)); wh = 0.4 + 0.6 * h; side = max(0.0, min(1.0, 0.5 + x / 0.24)); rest = 1 - wh
        gs['hips'].add([i], wh, 'REPLACE'); gs['thigh.L'].add([i], rest * side, 'REPLACE'); gs['thigh.R'].add([i], rest * (1 - side), 'REPLACE')
for o, v in zip(meshes, VARIANTS):
    if v.get('skirt_idx'): skirt_weights(o, v['skirt_idx'])
for o, v in zip(meshes, VARIANTS): paint(o, v, v['nbody'])
print('skinned + painted', len(meshes), flush=True)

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
    dm = so.modifiers.new('dec', 'DECIMATE'); dm.ratio = 0.16                             # crowds: ~16% of the (now finer) walker mesh
    bpy.context.view_layer.objects.active = so; bpy.ops.object.modifier_apply(modifier='dec')
    print('static', k, len(o.data.polygons), '->', len(so.data.polygons), flush=True)
    so.location = (0, 0, -100)    # parked out of the way (the game reads the geometry only)
if '--preview' in sys.argv:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 2000, 560
    w = bpy.data.worlds.new('W'); sc.world = w; w.color = (0.7, 0.72, 0.75)
    sun = bpy.data.lights.new('S', 'SUN'); sun.energy = 3; so_ = bpy.data.objects.new('S', sun); sc.collection.objects.link(so_); so_.rotation_euler = (0.8, 0.2, -0.6)
    for k, o in enumerate(bpy.data.objects):
        if o.name.startswith('HSTATIC_'): i = int(o.name.split('_')[1]); o.location = (-10.8 + i * 1.2, 0, 0)
    for o in meshes: o.hide_render = True
    cd = bpy.data.cameras.new('C'); cd.lens = 50; cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
    RIG.animation_data.action = bpy.data.actions['Walk']
    for i, f in enumerate((0, 6, 12, 18)):
        sc.frame_set(f); dg2 = bpy.context.evaluated_depsgraph_get(); wm = bpy.data.meshes.new_from_object(meshes[i * 3].evaluated_get(dg2))
        wo = bpy.data.objects.new(f'WALKPV{i}', wm); sc.collection.objects.link(wo); wo.location = (-2.4 + i * 1.6, 3.0, 0); wo.rotation_euler = (0, 0, math.pi / 2)
    cam.location = (0, -20, 1.4); cam.rotation_euler = (math.radians(86), 0, 0)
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
