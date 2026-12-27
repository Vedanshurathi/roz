#!/usr/bin/env python3
"""Avir World Phase 2: "Cyber City" business district east of the villa society, on the metro line (bpy).
  Boulevard (main street continued) x 470-820 at y -5.6 · avenue x 640 from the boulevard south to the railway halt.
  Six office towers with walk-in ground-floor lobbies (reception, sofas, lifts, company logo), a market street of open shops
  along the avenue, a gateway arch, lamps, trees, benches, bus stop. Also builds the NPC templates (auto rickshaw, cars,
  bus, pedestrians) into npc.glb for the game's traffic and walkers.
  python3 -I district.py <tex_dir> <out_dir>      -> district.blend (collection District), npc.glb"""
import math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

TEX, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(21)
COL = bpy.data.collections.new('District'); sc.collection.children.link(COL)
NPC = bpy.data.collections.new('NPC'); sc.collection.children.link(NPC)
CUR = [COL]
MATS = {}
def mat(name, col, rough=0.5, metal=0.0, emit=None, es=0.0, alpha=1.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    MATS[name] = m; return m
def img(name, file, emit=0.6):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(TEX / file))
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); nt.links.new(ti.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit; b.inputs['Roughness'].default_value = 0.5; MATS[name] = m; return m
def _mk(n, bm, loc, rot, m, uv=False):
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); CUR[0].objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if m: me.materials.append(m)
    return o
def box(n, loc, size, m, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts); return _mk(n, bm, loc, rot, m)
def cyl(n, loc, r, d, m, rot=(0, 0, 0), v=16, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r if r2 is None else r2, depth=d)
    o = _mk(n, bm, loc, rot, m); o.data.polygons.foreach_set('use_smooth', [v >= 12] * len(o.data.polygons)); return o
def sph(n, loc, r, m, scale=(1, 1, 1), seg=10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=r); bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = _mk(n, bm, loc, (0, 0, 0), m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def sign(n, loc, w, h, m, rotz=0.0, two=False):
    """Image plane facing local -y (rotz turns it)."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops: lp[uv].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
    o = _mk(n, bm, loc, (math.pi / 2, 0, rotz), m)
    if two: sign(n + 'B', loc, w, h, m, rotz + math.pi)
    return o

# ---------------- materials (names keep their kind for the game's procedural textures)
asph = mat('asphalt', (0.08, 0.085, 0.09), 0.85); side = mat('paving', (0.45, 0.43, 0.4), 0.85); kerb = mat('kerb', (0.7, 0.7, 0.68), 0.8)
white = mat('dPaint', (0.9, 0.9, 0.88), 0.5); steel = mat('dSteel', (0.6, 0.62, 0.65), 0.3, 1.0); dark = mat('dDark', (0.05, 0.05, 0.06), 0.5)
marble = mat('pfTiles', (0.86, 0.85, 0.82), 0.15); wood = mat('dWood', (0.45, 0.28, 0.15), 0.5); plantm = mat('dLeaf', (0.15, 0.4, 0.15), 0.8)
glass = mat('dGlassLobby', (0.75, 0.85, 0.9), 0.04, alpha=0.25); light = mat('dCeilLight', (1, 1, 1), 0.5, 0, (1.0, 0.97, 0.9), 3.0)
sofa_m = mat('dSofa', (0.2, 0.25, 0.35), 0.9)

# ---------------- roads, sidewalks, gateway
box('BoulevardRoad', (645, -5.6, -0.17), (350, 10.0, 0.06), asph)
for k in range(0, 350, 8): box(f'Dash{k}', (472 + k, -5.6, -0.135), (3.0, 0.15, 0.01), white)
box('SidewalkN', (645, 1.4, -0.08), (350, 4.0, 0.2), side)
for x0, x1 in ((470, 590.5), (608, 820)): box(f'SidewalkS{x0}', ((x0 + x1) / 2, -12.6, -0.08), (x1 - x0, 4.0, 0.2), side)
box('SidewalkS_strip', (599.25, -14.3, -0.08), (17.5, 0.6, 0.2), side)
box('AvenueRoad', (640, -73.0, -0.17), (9.0, 126.0, 0.06), asph)
for sx in (-1, 1): box(f'AvenueWalk{sx}', (640 + sx * 6.5, -73.0, -0.08), (4.0, 118.0, 0.2), side)
box('HaltRamp', (640, -135.1, 0.62), (8.0, 4.2, 0.12), side, (math.atan2(1.33, 4.0) * -1, 0, 0))
box('PlazaN', (645, 10.2, -0.1), (350, 13.6, 0.12), side); box('PlazaS', (645, -22.3, -0.1), (350, 15.4, 0.12), side)
for sx in (-1, 1): box(f'GatePillar{sx}', (474, -5.6 + sx * 7.5, 4.0), (1.2, 1.2, 8.0), mat('gateStone', (0.3, 0.32, 0.36), 0.6))
box('GateBeam', (474, -5.6, 8.6), (1.4, 16.0, 1.4), mat('gateStone', (0.3, 0.32, 0.36), 0.6))
sign('GateSign', (473.2, -5.6, 8.6), 14.0, 3.5, img('dGateSign', 'district_gate.png', 1.2), rotz=-math.pi / 2, two=True)

# ---------------- office towers with walk-in lobbies
def tower(key, cx, cy, w, d, h, face, logo, accent, glass_tint):
    """face = +1: entrance on the -y side (faces the boulevard from the north); -1: on the +y side."""
    LH = 6.0; fy = cy - face * d / 2   # front wall y
    gm = mat(f'officeGlass_{key}', glass_tint, 0.15, 0.4); acc = mat(f'officeAcc_{key}', accent, 0.4, 0.2)
    box(f'{key}Tower', (cx, cy, LH + (h - LH) / 2), (w, d, h - LH), gm)
    box(f'{key}Crown', (cx, cy, h + 0.8), (w + 0.6, d + 0.6, 1.6), acc)
    for sx in (-1, 1): box(f'{key}Fin{sx}', (cx + sx * (w / 2 - 0.4), fy - face * 0.25, h / 2), (0.8, 0.5, h), acc)
    sign(f'{key}Logo', (cx, fy - face * 0.55, h - 5.0), 16.0, 6.0, img(f'dLogo_{key}', f'co_{key}.png', 2.0), rotz=0 if face > 0 else math.pi)
    # lobby: back + side walls, glass front with a 3 m doorway, slab floor, ceiling lights
    box(f'{key}LobbyFloor', (cx, cy, 0.02), (w - 0.6, d - 0.6, 0.06), marble)
    by = cy + face * d / 2
    box(f'{key}LobbyBack', (cx, by - face * 0.15, LH / 2), (w, 0.3, LH), mat(f'lobbyWall_{key}', (0.88, 0.87, 0.84), 0.6))
    for sx in (-1, 1): box(f'{key}LobbySide{sx}', (cx + sx * (w / 2 - 0.15), cy, LH / 2), (0.3, d, LH), mat(f'lobbyWall_{key}', (0.88, 0.87, 0.84), 0.6))
    seg = (w - 3.0) / 2
    for sx in (-1, 1): box(f'{key}LobbyGlass{sx}', (cx + sx * (1.5 + seg / 2), fy + face * 0.1, LH / 2), (seg, 0.06, LH), glass)
    box(f'{key}LobbyHeader', (cx, fy + face * 0.1, LH - 0.6), (3.2, 0.3, 1.2), acc)
    for k in range(3):
        box(f'{key}CeilL{k}', (cx, cy - d / 4 + k * d / 4, LH - 0.05), (w * 0.6, 0.3, 0.04), light)
    # reception + logo wall + lifts + sofas + plants
    box(f'{key}Desk', (cx, by - face * 4.0, 0.55), (5.0, 1.0, 1.1), acc)
    box(f'{key}DeskTop', (cx, by - face * 4.0, 1.12), (5.2, 1.2, 0.06), marble)
    sign(f'{key}WallLogo', (cx, by - face * 0.32, 3.4), 6.0, 2.25, img(f'dLogo_{key}', f'co_{key}.png', 2.0), rotz=math.pi if face > 0 else 0)
    for k, lx in enumerate((-w / 2 + 2.2, -w / 2 + 4.6, w / 2 - 4.6, w / 2 - 2.2)):
        box(f'{key}Lift{k}', (cx + lx, by - face * 0.32, 1.25), (1.6, 0.05, 2.5), steel)
    for sx in (-1, 1):
        box(f'{key}Sofa{sx}', (cx + sx * (w / 2 - 3.0), cy - face * 1.0, 0.25), (1.0, 2.8, 0.5), sofa_m)
        box(f'{key}SofaB{sx}', (cx + sx * (w / 2 - 2.55), cy - face * 1.0, 0.65), (0.25, 2.8, 0.8), sofa_m)
        cyl(f'{key}Pot{sx}', (cx + sx * (w / 2 - 1.2), fy + face * 1.2, 0.35), 0.35, 0.7, dark)
        sph(f'{key}Plant{sx}', (cx + sx * (w / 2 - 1.2), fy + face * 1.2, 1.3), 0.7, plantm, (1, 1, 1.3))
    box(f'{key}Canopy', (cx, fy - face * 1.6, LH - 0.4), (8.0, 3.2, 0.25), acc)
    return (cx, fy - face * 2.5)
DOORS = {}
DOORS['roz'] = tower('roz', 520, 28, 26, 22, 62, 1, 'co_roz', (1.0, 0.48, 0.0), (0.35, 0.42, 0.5))
DOORS['unf'] = tower('unf', 575, 28, 24, 22, 48, 1, 'co_unf', (0.85, 0.12, 0.1), (0.12, 0.13, 0.15))
DOORS['nova'] = tower('nova', 705, 30, 26, 24, 86, 1, 'co_nova', (0.95, 0.75, 0.3), (0.2, 0.3, 0.45))
DOORS['bai'] = tower('bai', 765, 28, 24, 22, 70, 1, 'co_bai', (0.1, 0.55, 0.55), (0.3, 0.5, 0.52))
DOORS['sky'] = tower('sky', 530, -42, 30, 24, 54, -1, 'co_sky', (0.15, 0.4, 0.85), (0.35, 0.45, 0.6))
DOORS['ganga'] = tower('ganga', 760, -42, 28, 24, 28, -1, 'co_ganga', (0.1, 0.4, 0.2), (0.4, 0.45, 0.42))
for k in range(3):     # EV showroom cars in the Ganga Motors lobby
    cx_ = 752 + k * 8; col = [(0.8, 0.1, 0.1), (0.95, 0.95, 0.95), (0.1, 0.3, 0.7)][k]
    box(f'EVBody{k}', (cx_, -44, 0.6), (2.0, 4.3, 0.8), mat(f'evPaint{k}', col, 0.25, 0.6)); box(f'EVTop{k}', (cx_, -44.3, 1.25), (1.7, 2.2, 0.6), mat('evGlass', (0.05, 0.07, 0.09), 0.05, 0.3))
    for wx in (-0.95, 0.95):
        for wy in (-1.4, 1.4): cyl(f'EVWheel{k}{wx}{wy}', (cx_ + wx, -44 + wy, 0.33), 0.33, 0.25, dark, (0, math.pi / 2, 0))

# ---------------- market street: open shops on both sides of the avenue
SHOPS = ['kirana', 'mithai', 'mobile', 'dawai', 'chai', 'paan', 'saree', 'books']
shopwall = mat('shopWall', (0.85, 0.78, 0.62), 0.8)
for k, s_ in enumerate(SHOPS):
    side_x = -1 if k % 2 == 0 else 1; row = k // 2
    cy = -30 - row * 9.0; cx = 640 + side_x * 12.5; front = 640 + side_x * 8.5      # shop box 8 deep, 7.5 wide
    for dy in (-3.75, 3.75): box(f'Shop{k}Wall{dy}', (cx, cy + dy, 2.0), (8.0, 0.25, 4.0), shopwall)
    box(f'Shop{k}Back', (640 + side_x * 16.5, cy, 2.0), (0.25, 7.5, 4.0), shopwall)
    box(f'Shop{k}Roof', (cx, cy, 4.1), (8.4, 7.8, 0.25), shopwall)
    box(f'Shop{k}Upper', (cx, cy, 6.6), (8.0, 7.5, 4.8), mat(f'bldShop{k % 3}', [(0.78, 0.45, 0.36), (0.75, 0.66, 0.42), (0.42, 0.62, 0.58)][k % 3], 0.8))
    box(f'Shop{k}Floor', (cx, cy, 0.04), (8.0, 7.5, 0.08), marble)
    sign(f'Shop{k}Sign', (front + side_x * -0.15, cy, 3.5), 7.0, 1.75, img(f'dShop_{s_}', f'shop_{s_}.png', 0.8), rotz=math.pi / 2 if side_x < 0 else -math.pi / 2)
    box(f'Shop{k}Counter', (front + side_x * 1.4, cy, 0.5), (0.8, 5.5, 1.0), wood)
    for sh in range(3):
        box(f'Shop{k}Shelf{sh}', (640 + side_x * 16.1, cy, 0.8 + sh * 0.9), (0.6, 6.5, 0.06), wood)
        for it in range(8):
            c = (R.random(), R.random() * 0.8, R.random() * 0.6)
            box(f'Shop{k}Item{sh}{it}', (640 + side_x * 16.1, cy - 2.8 + it * 0.8, 1.0 + sh * 0.9), (0.35, 0.5, 0.35), mat(f'item{(k * 3 + sh + it) % 9}', c, 0.6))
    box(f'Shop{k}Awning', (front - side_x * 0.9, cy, 3.0), (1.8, 7.4, 0.08), mat(f'awn{k % 4}', [(0.9, 0.2, 0.1), (0.1, 0.5, 0.3), (0.95, 0.7, 0.1), (0.2, 0.3, 0.8)][k % 4], 0.7), (0, side_x * 0.3, 0))
    box(f'Shop{k}Light', (cx, cy, 3.95), (4.0, 0.25, 0.04), light)

# ---------------- street furniture: lamps, trees, benches, bus stop
for k, x in enumerate(range(480, 820, 24)):
    for sy, yy in ((1, 2.6), (-1, -13.8)):
        if 590 < x < 609 and sy < 0: continue
        cyl(f'Lamp{k}{sy}', (x, yy, 3.0), 0.08, 6.0, dark, v=8); box(f'LampArm{k}{sy}', (x, yy - sy * 0.6, 5.95), (0.08, 1.2, 0.08), dark)
        box(f'LampHead{k}{sy}', (x, yy - sy * 1.1, 5.88), (0.25, 0.5, 0.08), mat('lampBulb', (1, 1, 1), 0.5, 0, (1.0, 0.85, 0.6), 4.0))
for k, x in enumerate(range(486, 820, 16)):
    cyl(f'Tree{k}', (x, 1.9, 1.4), 0.15, 2.8, wood, v=8); sph(f'TreeC{k}', (x, 1.9, 3.8), 1.8, plantm, (1, 1, 0.85))
for k, x in enumerate((500, 560, 680, 740)):
    box(f'BenchS{k}', (x, 0.7, 0.42), (2.0, 0.5, 0.06), wood); box(f'BenchB{k}', (x, 0.95, 0.75), (2.0, 0.06, 0.5), wood)
box('BusStopRoof', (660, 1.6, 2.7), (6.0, 2.2, 0.12), mat('busStopRoof', (0.1, 0.35, 0.7), 0.4))
for sx in (-2.8, 2.8): box(f'BusStopPost{sx}', (660 + sx, 2.4, 1.35), (0.1, 0.1, 2.7), steel)
box('BusStopBack', (660, 2.6, 1.4), (5.8, 0.05, 1.8), glass)

# ---------------- Gurugram-style background skyline: dense high-rises framing Cyber City (visual density, far from the
# walkable street so they never block play). 'bld' material prefix -> the game's runtime window-facade shader applies.
SKY = random.Random(77)
_SKY_TINTS = [(0.34, 0.44, 0.58), (0.3, 0.5, 0.52), (0.4, 0.42, 0.48), (0.26, 0.36, 0.5), (0.46, 0.41, 0.38), (0.33, 0.47, 0.55)]
SKY_MATS = [mat(f'bldtwr{k}', t, 0.35, 0.25) for k, t in enumerate(_SKY_TINTS)]          # shared -> the game batches them
SKY_CAPS = [mat(f'bldtwrC{k}', tuple(c * 0.7 for c in t), 0.5) for k, t in enumerate(_SKY_TINTS)]
def bgtower(i, x, y, w, h):
    k = i % 6
    box(f'SkyTwr{i}', (x, y, h / 2), (w, w * 0.9, h), SKY_MATS[k])
    box(f'SkyTwrCap{i}', (x, y, h + 0.6), (w + 0.6, w * 0.9 + 0.6, 1.2), SKY_CAPS[k])
    if SKY.random() < 0.5: cyl(f'SkyTwrMast{i}', (x, y, h + 3.2), 0.12, 4.0, dark, v=6)
_i = 0
for band_y in (62, 86, 112, 142):                 # four receding bands north of the boulevard
    for x in range(438, 930, 25):
        if SKY.random() < 0.12: continue
        bgtower(_i, x + SKY.uniform(-6, 6), band_y + SKY.uniform(-9, 9), SKY.uniform(10, 20), SKY.uniform(32, 112)); _i += 1
for y in range(-48, 150, 22):                      # an eastern cluster beyond Cyber City, so the city reads bigger
    for x in (876, 912, 950, 988):
        if SKY.random() < 0.22: continue
        bgtower(_i, x + SKY.uniform(-5, 5), y + SKY.uniform(-6, 6), SKY.uniform(12, 22), SKY.uniform(40, 120)); _i += 1
print('skyline towers', _i, flush=True)

# ---------------- NPC templates (exported separately as npc.glb, placed at the origin)
CUR[0] = NPC
def auto_rickshaw():
    """Indian CNG auto rickshaw (front = -y): green tub + cowl, yellow canopy, windscreen, headlamp, handlebar, rear bench, 3 rimmed wheels."""
    g = []; yel = mat('autoYellow', (0.95, 0.72, 0.04), 0.35, 0.05); grn = mat('autoGreen', (0.03, 0.36, 0.13), 0.28, 0.1); blk = mat('autoBlack', (0.04, 0.04, 0.04), 0.6)
    seat = mat('autoSeat', (0.09, 0.07, 0.06), 0.65); gl = mat('carGlass', (0.04, 0.06, 0.08), 0.03, 0.3); chrome = mat('carChrome', (0.85, 0.85, 0.85), 0.1, 1.0)
    rim = mat('carRim', (0.75, 0.76, 0.78), 0.25, 1.0); lamp = mat('carLamp', (1.0, 0.97, 0.85), 0.1, 0.0, (1.0, 0.95, 0.8), 3.0)
    red = mat('carTail', (0.7, 0.02, 0.02), 0.2, 0.0, (1.0, 0.05, 0.02), 1.5); plate = mat('autoPlate', (0.95, 0.85, 0.2), 0.5)
    g.append(bevel_(box('a_tub', (0, 0.3, 0.5), (1.3, 1.8, 0.36), grn), 0.1))
    g.append(bevel_(box('a_back', (0, 1.13, 0.98), (1.3, 0.16, 0.95), grn), 0.06))
    for sx in (-1, 1): g.append(bevel_(box('a_side', (sx * 0.62, 0.66, 0.84), (0.06, 1.05, 0.36), grn), 0.02))
    g.append(bevel_(box('a_band', (0, 1.13, 1.5), (1.32, 0.17, 0.16), yel), 0.04))
    cowl = box('a_cowl', (0, -0.92, 0.92), (0.98, 0.74, 0.78), grn)
    bm = bmesh.new(); bm.from_mesh(cowl.data)
    for v in bm.verts:
        if v.co.y < 0: v.co.x *= 0.72
        if v.co.z > 0: v.co.x *= 0.9; v.co.y += 0.08
    bm.to_mesh(cowl.data); bm.free(); g.append(bevel_(cowl, 0.15, 4))
    g.append(box('a_ws', (0, -0.62, 1.62), (1.08, 0.04, 0.62), gl, (math.radians(-10), 0, 0)))
    for sx in (-1, 1): g.append(cyl('a_pil', (sx * 0.56, -0.6, 1.6), 0.025, 0.82, blk))
    roof = box('a_roof', (0, 0.28, 2.0), (1.44, 2.05, 0.1), yel); g.append(bevel_(roof, 0.05))
    sph('a_dome', (0, 0.3, 2.02), 0.7, yel, (1.0, 1.42, 0.13), 20); g.append(bpy.data.objects['a_dome'])
    for sx in (-1, 1): g.append(box('a_flap', (sx * 0.69, 0.92, 1.52), (0.03, 0.55, 0.84), blk))
    g.append(bevel_(box('a_seat', (0, 0.82, 0.69), (1.12, 0.48, 0.14), seat), 0.05)); g.append(bevel_(box('a_rest', (0, 1.04, 1.06), (1.12, 0.1, 0.6), seat), 0.04))
    g.append(bevel_(box('a_dseat', (0, -0.12, 0.88), (0.46, 0.38, 0.12), seat), 0.04))
    g.append(cyl('a_col', (0, -0.72, 0.98), 0.03, 0.42, blk, (math.radians(-25), 0, 0)))
    g.append(cyl('a_bar', (0, -0.6, 1.17), 0.022, 0.78, chrome, (0, math.pi / 2, 0)))
    g.append(cyl('a_hl', (0, -1.27, 1.05), 0.1, 0.06, lamp, (math.pi / 2, 0, 0), 16)); g.append(cyl('a_hlr', (0, -1.25, 1.05), 0.125, 0.04, chrome, (math.pi / 2, 0, 0), 16))
    for sx in (-1, 1): g.append(box('a_tl', (sx * 0.5, 1.22, 0.72), (0.14, 0.03, 0.08), red)); g.append(box('a_ind', (sx * 0.3, -1.2, 0.72), (0.08, 0.03, 0.05), mat('carInd', (1, 0.5, 0.05), 0.3, 0, (1, 0.5, 0.05), 1.0)))
    g.append(box('a_plate', (0, -1.24, 0.5), (0.3, 0.02, 0.12), plate)); g.append(box('a_plate2', (0, 1.22, 0.55), (0.32, 0.02, 0.13), plate))
    for sx in (-1, 1): g.append(cyl('a_grab', (sx * 0.64, 0.25, 1.4), 0.018, 1.0, chrome))
    for x, y in ((0, -1.0), (-0.64, 0.78), (0.64, 0.78)):
        g.append(cyl('aw', (x, y, 0.26), 0.26, 0.16, blk, (0, math.pi / 2, 0), 18)); g.append(cyl('awr', (x, y, 0.26), 0.15, 0.17, rim, (0, math.pi / 2, 0), 14))
    g.append(bevel_(box('a_mud', (0, -1.0, 0.56), (0.22, 0.5, 0.05), grn), 0.02)); g.append(cyl('a_fork', (0, -1.0, 0.45), 0.02, 0.4, chrome))
    return g
def motorbike():
    """Commuter motorbike (front = -y): two spoked wheels, tank, long seat, headlamp, bars, mirrors, exhaust, mudguards."""
    g = []; red = mat('bikeRed', (0.62, 0.03, 0.04), 0.2, 0.4); blk = mat('autoBlack', (0.04, 0.04, 0.04), 0.6); chrome = mat('carChrome', (0.85, 0.85, 0.85), 0.1, 1.0)
    rim = mat('carRim', (0.75, 0.76, 0.78), 0.25, 1.0); seat = mat('autoSeat', (0.09, 0.07, 0.06), 0.65); lamp = mat('carLamp', (1.0, 0.97, 0.85), 0.1, 0.0, (1.0, 0.95, 0.8), 3.0)
    eng = mat('bikeEngine', (0.3, 0.31, 0.33), 0.35, 0.8); red2 = mat('carTail', (0.7, 0.02, 0.02), 0.2, 0.0, (1.0, 0.05, 0.02), 1.5)
    for y in (-0.66, 0.66):
        g.append(cyl('bw', (0, y, 0.32), 0.32, 0.1, blk, (0, math.pi / 2, 0), 20)); g.append(cyl('bwr', (0, y, 0.32), 0.25, 0.06, rim, (0, math.pi / 2, 0), 16))
        g.append(cyl('bhub', (0, y, 0.32), 0.06, 0.14, chrome, (0, math.pi / 2, 0), 10))
        g.append(bevel_(box('bmud', (0, y, 0.67), (0.14, 0.5, 0.03), red), 0.01))
    g.append(bevel_(box('btank', (0, -0.18, 0.86), (0.3, 0.5, 0.22), red), 0.09, 4))
    g.append(bevel_(box('bseat', (0, 0.3, 0.84), (0.26, 0.62, 0.1), seat), 0.05))
    g.append(bevel_(box('bside', (0, 0.3, 0.7), (0.24, 0.6, 0.16), red), 0.05))
    g.append(bevel_(box('beng', (0, -0.05, 0.45), (0.26, 0.42, 0.3), eng), 0.05))
    g.append(cyl('bexh', (0.17, 0.3, 0.42), 0.045, 0.75, chrome, (math.pi / 2 - 0.12, 0, 0), 10))
    g.append(cyl('bfork', (0, -0.6, 0.62), 0.03, 0.62, chrome, (0.35, 0, 0), 8))
    g.append(cyl('bbar', (0, -0.52, 1.0), 0.02, 0.7, blk, (0, math.pi / 2, 0), 8))
    for sx in (-1, 1): g.append(cyl('bgrip', (sx * 0.31, -0.52, 1.0), 0.03, 0.12, blk, (0, math.pi / 2, 0), 8)); g.append(cyl('bmir', (sx * 0.22, -0.5, 1.2), 0.045, 0.02, chrome, (math.pi / 2, 0, 0), 10))
    g.append(cyl('bhl', (0, -0.76, 0.92), 0.08, 0.08, lamp, (math.pi / 2, 0, 0), 14)); g.append(cyl('bhlr', (0, -0.73, 0.92), 0.1, 0.06, chrome, (math.pi / 2, 0, 0), 14))
    g.append(box('btl', (0, 0.74, 0.74), (0.12, 0.03, 0.05), red2)); g.append(box('bplate', (0, 0.78, 0.6), (0.2, 0.02, 0.1), mat('autoPlate', (0.95, 0.85, 0.2), 0.5)))
    return g
def bevel_(o, w=0.08, seg=3):
    md = o.modifiers.new('B', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def car(name, col):
    """Compact hatchback / sedan: bevelled body, tapered glass cabin, bumpers, lamps, wheels with rims (front = -y)."""
    g = []; p = mat(f'carPaint_{name}', col, 0.22, 0.55); gl = mat('carGlass', (0.04, 0.06, 0.08), 0.03, 0.3); blk = mat('autoBlack', (0.04, 0.04, 0.04), 0.6)
    rim = mat('carRim', (0.75, 0.76, 0.78), 0.25, 1.0); chrome = mat('carChrome', (0.85, 0.85, 0.85), 0.1, 1.0)
    g.append(bevel_(box('c1', (0, 0, 0.62), (1.76, 4.15, 0.62), p), 0.16))
    cab = box('c2', (0, 0.25, 1.12), (1.58, 2.3, 0.56), gl)
    bm = bmesh.new(); bm.from_mesh(cab.data)
    for v in bm.verts:
        if v.co.z > 0: v.co.x *= 0.86; v.co.y = v.co.y * 0.72 + (0.12 if v.co.y > 0 else 0.0)
    bm.to_mesh(cab.data); bm.free(); g.append(bevel_(cab, 0.07))
    g.append(bevel_(box('c3', (0, 0.32, 1.415), (1.34, 1.55, 0.06), p), 0.03))
    for y, h in ((-2.09, 0.22), (2.09, 0.22)): g.append(bevel_(box('bmp', (0, y, 0.42), (1.8, 0.14, h), blk), 0.04))
    g.append(box('grl', (0, -2.1, 0.66), (1.0, 0.04, 0.16), chrome))
    for x in (-0.62, 0.62):
        g.append(box('hl', (x, -2.07, 0.74), (0.36, 0.05, 0.13), mat('carHead', (1, 1, 1), 0.3, 0, (1, 0.95, 0.85), 3.0)))
        g.append(box('tl', (x, 2.08, 0.76), (0.34, 0.05, 0.12), mat('carTail', (0.8, 0.05, 0.03), 0.3, 0, (1, 0.1, 0.05), 2.0)))
        for y in (-1.32, 1.32):
            g.append(cyl('cw', (x * 1.32, y, 0.33), 0.33, 0.24, blk, (0, math.pi / 2, 0), 20)); g.append(cyl('cr', (x * 1.32 + (0.125 if x > 0 else -0.125), y, 0.33), 0.2, 0.02, rim, (0, math.pi / 2, 0), 16))
    for sx in (-1, 1): g.append(box('mir', (sx * 0.95, -0.55, 1.0), (0.12, 0.18, 0.1), p))
    g.append(box('plate', (0, -2.17, 0.45), (0.5, 0.02, 0.12), mat('plateW', (0.95, 0.95, 0.9), 0.5)))
    return g
def bus():
    g = []; b_ = mat('busRed', (0.75, 0.12, 0.1), 0.4); gl = mat('carGlass', (0.05, 0.07, 0.09), 0.05, 0.3); blk = mat('autoBlack', (0.04, 0.04, 0.04), 0.6)
    g.append(box('b1', (0, 0, 1.75), (2.5, 11.0, 2.9), b_)); g.append(box('b2', (0, 0, 2.2), (2.52, 10.4, 1.0), gl)); g.append(box('b3', (0, -5.51, 2.2), (2.3, 0.05, 1.3), gl))
    g.append(box('b4', (0, 0, 3.25), (2.4, 10.6, 0.15), mat('busRoof', (0.85, 0.85, 0.85), 0.5)))
    for x in (-1.1, 1.1):
        for y in (-3.6, 3.6): g.append(cyl('bw', (x, y, 0.5), 0.5, 0.3, blk, (0, math.pi / 2, 0), 12))
    return g
def person(i):
    skin = mat(f'pSkin{i % 4}', [(0.5, 0.32, 0.21), (0.4, 0.25, 0.16), (0.6, 0.41, 0.28), (0.33, 0.21, 0.14)][i % 4], 0.5)
    tops = [(0.7, 0.1, 0.12), (0.12, 0.28, 0.6), (0.9, 0.88, 0.82), (0.12, 0.42, 0.28), (0.95, 0.55, 0.08), (0.45, 0.16, 0.5), (0.25, 0.55, 0.72), (0.88, 0.32, 0.45)]
    bots = [(0.09, 0.13, 0.26), (0.06, 0.06, 0.07), (0.3, 0.3, 0.32), (0.5, 0.44, 0.34)]
    top = mat(f'pTop{i}', tops[i % 8], 0.7); bot = mat(f'pBot{i % 4}', bots[i % 4], 0.8); hair = mat('pHair', (0.02, 0.018, 0.016), 0.55)
    fem = i % 3 == 1; g = []
    for sx in (-0.1, 0.1): g.append(cyl('l', (sx, 0, 0.45), 0.08, 0.82, bot, v=8)); g.append(box('sh', (sx, -0.04, 0.035), (0.1, 0.25, 0.07), dark))
    if fem: g.append(cyl('k', (0, 0, 1.02), 0.2, 0.78, top, v=12))
    else: g.append(cyl('t', (0, 0, 1.12), 0.22, 0.56, top, v=12))
    for sx in (-1, 1): g.append(cyl('a', (sx * 0.29, 0, 1.13), 0.05, 0.56, top, v=8)); g.append(sph('hd', (sx * 0.3, 0, 0.82), 0.05, skin, seg=6))
    g.append(cyl('n', (0, 0, 1.44), 0.05, 0.1, skin, v=8)); g.append(sph('h', (0, 0, 1.57), 0.105, skin, (0.95, 1.0, 1.15), 12))
    g.append(sph('hr', (0, 0.015, 1.61), 0.11, hair, (1.0, 1.05, 1.05 if fem else 0.95), 12))
    if fem: g.append(sph('bun', (0, 0.11, 1.57), 0.06, hair, seg=8))
    return g
def join_named(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name
    bpy.context.scene.cursor.location = (0, 0, 0); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')   # origin on the ground, not at the first part
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)                          # no leftover rotation from the first part
    return o
join_named(auto_rickshaw(), 'NPC_Auto')
for nm, col in (('A', (0.85, 0.85, 0.86)), ('B', (0.7, 0.08, 0.08)), ('C', (0.1, 0.2, 0.45)), ('D', (0.15, 0.15, 0.16))): join_named(car(nm, col), f'NPC_Car{nm}')
join_named(bus(), 'NPC_Bus')
join_named(motorbike(), 'NPC_Bike')
for i in range(8): join_named(person(i), f'NPC_Ped{i}')
for o in NPC.objects: o.location = (0, 0, 0)

for m in bpy.data.materials: m.use_backface_culling = False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'district.blend'))
# export NPC templates on their own
for o in sc.objects: o.select_set(o.name in NPC.objects)
bpy.ops.export_scene.gltf(filepath=str(OUT / 'npc.glb'), export_format='GLB', use_selection=True, export_apply=True, export_animations=False, export_lights=False, export_cameras=False)
print('district ok', len(COL.objects), 'objects; npc', len(NPC.objects), 'doors', {k: tuple(round(v, 1) for v in d) for k, d in DOORS.items()})
