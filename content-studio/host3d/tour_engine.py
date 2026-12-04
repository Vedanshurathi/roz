#!/usr/bin/env python3
"""Avir's house tour: multi-scene engine (16:9). Builds on tour_test.py (same rig maths), driven by tour_scenes.py.

  python3 -I tour_engine.py base  <work> --avir avir_mp_talk.blend --tv tv.mp4      # villa + Avir + props -> <work>/base.blend
  python3 -I tour_engine.py scene <work> NAME --voice voice_full.mp3 --lines voice_lines.json
                                  [--w 960] [--samples 10] [--frames a:b] [--stills 1.0,3.5]
      bakes NAME on top of base.blend -> <work>/NAME/NAME.blend, then renders (resumable: existing PNGs are skipped)
  python3 -I tour_engine.py render <work> NAME [--frames a:b]                         # render more frames of a baked scene

Animation is procedural: walk cycle along waypoint paths, seated pose, 2-bone arm IK for gestures (wave, point, present,
reach, namaste, phone tap, car key, hands on wheel), picked-up props that follow the hand, head look-at, audio-driven lips,
blinks. Smart-home events: light fades, emission fades, door swing, headlight flashes, curtains, TV, jhoola swing, fire."""
import json, math, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
a = sys.argv[1:]; MODE = a[0]; WORK = Path(a[1]); WORK.mkdir(parents=True, exist_ok=True)
def opt(k, d): return a[a.index(k) + 1] if k in a else d
FPS = 24

# ============================================================== BASE: villa + Avir + shared props
if MODE == 'base':
    sys.argv = ['luxury_villa.py', '--', str(WORK / '_build'), '--no-render']
    ns = {'__file__': str(HERE / 'luxury_villa.py'), '__name__': '__villa__'}
    exec(open(HERE / 'luxury_villa.py').read(), ns)
    bpy = ns['bpy']; Vector = ns['Vector']; sc = bpy.context.scene; M = ns['M']
    from mathutils import Matrix
    for c in ns['COLL'].values(): c.hide_render = False; c.hide_viewport = False
    def mat(name, rgb, rough=0.5, emit=0.0, ecol=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
        if emit: b.inputs['Emission Strength'].default_value = emit; b.inputs['Emission Color'].default_value = (*(ecol or rgb), 1)
        return m
    def box(name, loc, size, m, bevel=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name; o.location = loc; o.scale = size
        if bevel: bm = o.modifiers.new('b', 'BEVEL'); bm.width = bevel; bm.segments = 3
        o.data.materials.append(m); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o
    MARBLE = M.get('marble_w') or mat('mw', (0.9, 0.88, 0.85), 0.2)
    # living room: plinth + TV remote, curtains (open by default), TV screen material with Avir's reel
    box('TVPlinth', (12.05, 14.62, 0.41), (0.38, 0.62, 0.82), MARBLE, 0.01)
    remote = box('Remote', (12.0, 14.62, 0.835), (0.048, 0.17, 0.02), mat('RemoteBlack', (0.02, 0.02, 0.022), 0.35), 0.008)
    btn = box('RemoteBtn', (12.0, 14.57, 0.847), (0.016, 0.016, 0.006), mat('RemoteRed', (0.8, 0.05, 0.04), 0.4), 0.003)
    btn.parent = remote; btn.matrix_parent_inverse = remote.matrix_world.inverted()
    CURT = mat('Curtain', (0.86, 0.8, 0.72), 0.85); CURT.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.15
    for side, (x_edge, sgn) in (('L', (7.0, 1)), ('R', (13.0, -1))):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=2, size=1); o = bpy.context.active_object; o.name = f'Curtain{side}'
        o.data.materials.append(CURT)
        for v in o.data.vertices: v.co.x = (v.co.x + 0.5) * sgn
        o.location = (x_edge, 18.8, 0.05); o.rotation_euler = (math.pi / 2, 0, 0); o.scale = (0.36, 7.0, 1)
        o.data.transform(Matrix.Translation((0, 0.5, 0)))
        w = o.modifiers.new('pleat', 'WAVE'); w.use_normal = False; w.use_y = False; w.height = 0.05; w.width = 0.08; w.narrowness = 1.0; w.speed = 0
        o.modifiers.new('solid', 'SOLIDIFY').thickness = 0.01
    tvm = bpy.data.materials.new('TVScreen'); tvm.use_nodes = True; nt = tvm.node_tree; nt.nodes.clear()
    outn = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.name = 'TVEmit'
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.name = 'TVTex'; mix = nt.nodes.new('ShaderNodeMixShader'); mix.name = 'TVMix'
    dark = nt.nodes.new('ShaderNodeBsdfPrincipled'); dark.inputs['Base Color'].default_value = (0.005, 0.005, 0.006, 1); dark.inputs['Roughness'].default_value = 0.08
    uv = nt.nodes.new('ShaderNodeTexCoord')
    TVMOV = opt('--tv', '')
    if TVMOV:
        img = bpy.data.images.load(str(Path(TVMOV).resolve())); img.source = 'MOVIE'; tex.image = img
        tex.image_user.use_auto_refresh = True; tex.image_user.frame_duration = 100000; tex.extension = 'CLIP'
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); comb = nt.nodes.new('ShaderNodeCombineXYZ')
    mu1 = nt.nodes.new('ShaderNodeMath'); mu1.operation = 'MULTIPLY_ADD'; mu1.inputs[1].default_value = -3.16; mu1.inputs[2].default_value = 0.5 + 0.5 * 3.16
    nt.links.new(uv.outputs['Generated'], sep.inputs['Vector']); nt.links.new(sep.outputs['Y'], mu1.inputs[0])
    nt.links.new(mu1.outputs['Value'], comb.inputs['X']); nt.links.new(sep.outputs['Z'], comb.inputs['Y']); nt.links.new(comb.outputs['Vector'], tex.inputs['Vector'])
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(dark.outputs['BSDF'], mix.inputs[1]); nt.links.new(em.outputs['Emission'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], outn.inputs['Surface']); em.inputs['Strength'].default_value = 3.0; mix.inputs['Fac'].default_value = 0.0
    tv = bpy.data.objects['LivingTV']; tv.data.materials.clear(); tv.data.materials.append(tvm)
    # hand props (hidden = scale 0 until a scene uses them)
    ph = box('Phone', (0, 0, -5), (0.072, 0.155, 0.008), mat('PhoneBody', (0.03, 0.035, 0.05), 0.3), 0.004)
    scr = box('PhoneScreen', (0, 0, -5 + 0.0045), (0.066, 0.146, 0.001), mat('PhoneScreenM', (0.02, 0.04, 0.1), 0.1, emit=1.5, ecol=(0.25, 0.5, 1.0)))
    scr.parent = ph; scr.matrix_parent_inverse = ph.matrix_world.inverted()
    key = box('CarKey', (0, 0, -5), (0.035, 0.065, 0.016), mat('KeyBlack', (0.02, 0.02, 0.02), 0.35), 0.006)
    kl = box('CarKeyLED', (0, 0.018, -5 + 0.009), (0.008, 0.008, 0.003), mat('KeyLED', (0.1, 0.3, 1.0), 0.3, emit=0.0, ecol=(0.2, 0.5, 1.0)))
    kl.parent = key; kl.matrix_parent_inverse = key.matrix_world.inverted()
    for o in (ph, key): o.scale = (0, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.042, depth=0.1, location=(17.0, 12.22, 0.94 + 0.05)); mug = bpy.context.active_object
    mug.name = 'TourMug'; mug.data.materials.append(mat('MugBlue', (0.08, 0.25, 0.75), 0.25))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.028, minor_radius=0.008, location=(17.048, 12.22, 0.99), rotation=(math.pi / 2, 0, 0)); hdl = bpy.context.active_object
    hdl.name = 'TourMugHandle'; hdl.data.materials.append(mug.data.materials[0]); hdl.parent = mug; hdl.matrix_parent_inverse = mug.matrix_world.inverted()
    box('TourBook', (12.6, 10.62, 1.28), (0.17, 0.045, 0.26), mat('BookRed', (0.55, 0.06, 0.05), 0.6), 0.004)
    # smart lock ring by the front door (blue = locked, green = open)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.008, location=(6.3, 8.86, 1.25), rotation=(math.pi / 2, 0, 0))
    ring = bpy.context.active_object; ring.name = 'LockRing'; ring.data.materials.append(mat('LockRingM', (0.1, 0.3, 1), 0.3, emit=6, ecol=(0.15, 0.4, 1.0)))
    box('LockPad', (6.3, 8.88, 1.25), (0.11, 0.02, 0.2), mat('LockPadM', (0.03, 0.03, 0.035), 0.3), 0.01)
    # studio: neon sign + chair
    bpy.ops.object.text_add(location=(10.0, 8.47, 6.05), rotation=(math.pi / 2, 0, 0)); tx = bpy.context.active_object; tx.name = 'NeonSign'
    tx.data.body = 'UNFILTERED AVIR'; tx.data.align_x = 'CENTER'; tx.data.size = 0.36; tx.data.extrude = 0.008
    tx.data.materials.append(mat('NeonM', (0.2, 0.5, 1.0), 0.3, emit=12, ecol=(0.15, 0.45, 1.0)))
    CH = mat('ChairBlack', (0.03, 0.03, 0.035), 0.5)
    box('StudioChairSeat', (10.0, 10.95, 4.38), (0.5, 0.48, 0.08), CH, 0.02); box('StudioChairBack', (10.0, 11.22, 4.75), (0.46, 0.06, 0.6), CH, 0.02)
    box('StudioChairPost', (10.0, 10.95, 4.12), (0.05, 0.05, 0.42), CH)
    # walk-in closet clothes: "sab blue"
    for n in ('WardrobeWClothes', 'WardrobeEClothes'):
        o = bpy.data.objects.get(n)
        if o:
            m = mat(n + 'Blue', (0.06, 0.16, 0.5), 0.8); o.data.materials.clear(); o.data.materials.append(m)
    # jhoola pivot (swing)
    piv = bpy.data.objects.new('JhoolaPivot', None); sc.collection.objects.link(piv); piv.location = (15.6, 20.3, 3.65); bpy.context.view_layer.update()
    for n in ('JhoolaSeat', 'JhoolaCushion', 'JhoolaChains'):
        o = bpy.data.objects.get(n)
        if o: mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
    # front door hinge
    hin = bpy.data.objects.new('DoorHinge', None); sc.collection.objects.link(hin); hin.location = (4.6, 9.03, 0); bpy.context.view_layer.update()
    for n in ('EntryDoor', 'EntryDoorPull'):
        o = bpy.data.objects.get(n)
        if o: mw = o.matrix_world.copy(); o.parent = hin; o.matrix_world = mw
    # Avir
    AVIR = opt('--avir', '')
    with bpy.data.libraries.load(AVIR) as (src, dst): dst.objects = list(src.objects)
    for o in dst.objects: sc.collection.objects.link(o)
    arm = bpy.data.objects['AvatarRoot']; arm.animation_data_clear() if arm.animation_data else None; arm.rotation_mode = 'XYZ'
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    cd = bpy.data.cameras.new('Phone'); cd.lens = 22; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 900
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new('Phone', cd); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.render.fps = FPS
    sc.view_settings.exposure = -0.6; sc.render.use_persistent_data = True; sc.cycles.max_bounces = 6
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / 'base.blend'))
    print('base saved'); sys.exit(0)

# ============================================================== SCENE / RENDER
import bpy
from mathutils import Vector, Matrix, Quaternion
NAME = a[2]; SD = WORK / NAME; SD.mkdir(exist_ok=True)
WID = int(opt('--w', '960')); HGT = WID * 9 // 16; SAMPLES = int(opt('--samples', '10'))

def render(fa, fb, stills=None):
    sc = bpy.context.scene
    sc.render.resolution_x = WID; sc.render.resolution_y = HGT; sc.cycles.samples = SAMPLES
    frames = sorted({int(round(s * FPS)) for s in stills}) if stills else range(fa, fb)
    for f in frames:
        p = SD / (f'still_{f:04d}.png' if stills else f'f_{f:04d}.png')
        if p.exists() and not stills: continue
        sc.frame_set(f); sc.render.filepath = str(p); t1 = time.time(); bpy.ops.render.render(write_still=True)
        print('frame', f, round(time.time() - t1, 1), flush=True)

if MODE == 'render':
    bpy.ops.wm.open_mainfile(filepath=str(SD / f'{NAME}.blend'))
    sc = bpy.context.scene; fa, fb = (int(x) for x in opt('--frames', f'0:{sc.frame_end + 1}').split(':'))
    render(fa, min(fb, sc.frame_end + 1)); print('render done'); sys.exit(0)

bpy.ops.wm.open_mainfile(filepath=str(WORK / 'base.blend'))
import numpy as np
sc = bpy.context.scene; OB = bpy.data.objects
arm = OB['AvatarRoot']; pbs = arm.pose.bones; cam = sc.camera; cd = cam.data
HEAD = OB['AvatarHead']; TEETH = OB['AvatarTeethLower']; LASH = OB['AvatarEyelashes']
def upd(): bpy.context.view_layer.update()
def reset():
    for pb in pbs: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    upd()
def _apply(pb, R):
    Mx = pb.matrix.copy(); h = Mx.to_translation(); pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ Mx; upd()
def aim(n, d):
    pb = pbs[n]; cur = (pb.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
    _apply(pb, cur.rotation_difference(Vector(d).normalized()).to_matrix().to_4x4())
def turn(n, axis, deg): _apply(pbs[n], Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized()))
def fingers(side, curl, thumb=0, index=None):
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        c = curl if (f != 'Index' or index is None) else index
        for k in (1, 2, 3): pbs[f'{side}Hand{f}{k}'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(c))
    for k, s in ((1, 0.5), (2, 1), (3, 1)): pbs[f'{side}HandThumb{k}'].rotation_quaternion = Quaternion((0, 0, 1), math.radians(thumb * s))
    upd()
def L(p, q, t): return Vector(p).lerp(Vector(q), t)
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def env_w(t, t0, t1, r=0.3): return sm((t - t0) / r) * (1 - sm((t - t1) / r))
B = arm.data.bones
LUP = (B['RightForeArm'].head_local - B['RightArm'].head_local).length; LFO = (B['RightHand'].head_local - B['RightForeArm'].head_local).length
HIP_H = B['Hips'].head_local.z
def ik_arm(side, target_local, pole=(0, 0.4, -1)):
    s = pbs[f'{side}Arm'].head.copy(); t = Vector(target_local); d = t - s; dist = max(0.05, min(d.length, (LUP + LFO) * 0.999)); dn = d.normalized()
    ca = (LUP ** 2 + dist ** 2 - LFO ** 2) / (2 * LUP * dist); al = math.acos(max(-1, min(1, ca)))
    sg = 1 if side == 'Left' else -1; p = Vector((sg * 0.6, pole[1], pole[2])); p = (p - dn * p.dot(dn)).normalized()
    up = (dn * math.cos(al) + p * math.sin(al)).normalized(); aim(f'{side}Arm', up)
    elbow = pbs[f'{side}ForeArm'].head.copy(); aim(f'{side}ForeArm', (t - elbow).normalized())
    return (t - elbow).normalized()
def face_dir(v): return math.atan2(v.x, -v.y)
def angle_lerp(h0, h1, t): d = (h1 - h0 + math.pi) % (2 * math.pi) - math.pi; return h0 + d * t
def C(name):            # world-space bbox centre of an object
    o = OB[name]; cs = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(cs, Vector()) / 8

# ---------------- scene spec
LINES = {l['scene']: l for l in json.load(open(opt('--lines', '')))['lines']}
sys.path.insert(0, str(HERE)); import tour_scenes
line = LINES.get(tour_scenes.LINE_OF.get(NAME, NAME))
LEAD = tour_scenes.LEAD.get(NAME, 0.3)
WORDS = [dict(w, start=w['start'] - line['start'] + LEAD, end=w['end'] - line['start'] + LEAD) for w in line['words']] if line else []
def w(i, d=0.0): return WORDS[i]['start'] + d
SPEC = tour_scenes.build(NAME, w, C, OB)
TOT = SPEC['dur']; NF = int(math.ceil(TOT * FPS))
# voice slice for this scene (lips + the edit)
env = None
if line and opt('--voice', ''):
    st = line['start'] - LEAD
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, st):.3f}', '-t', f'{TOT:.3f}', '-i', opt('--voice', ''), '-ac', '1', '-ar', '48000',
                    *(['-af', f'adelay={int(-st * 1000)}'] if st < 0 else []), str(SD / 'voice.wav')], check=True)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(SD / 'voice.wav'), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; hop = 16000 // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(len(x) // hop + 1)])
    env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1.2)
json.dump({'name': NAME, 'dur': TOT, 'lead': LEAD, 'frames': NF, 'words': WORDS, 'marks': SPEC.get('marks', []), 'cuts': SPEC.get('cuts', [])}, open(SD / 'meta.json', 'w'), ensure_ascii=False, indent=1)

# ---------------- root track: waypoints -> walk runs
KEYS = sorted([(k[0], Vector((k[1][0], k[1][1], k[1][2] if len(k[1]) > 2 else 0.0)), k[2]) for k in SPEC['root']], key=lambda k: k[0])
RUNS = []     # (t0, t1, pts, cum, D, face_start, face_end)
i = 0
while i < len(KEYS) - 1:
    if (KEYS[i + 1][1] - KEYS[i][1]).length > 0.05 and KEYS[i + 1][0] > KEYS[i][0]:
        j = i
        while j < len(KEYS) - 1 and (KEYS[j + 1][1] - KEYS[j][1]).length > 0.05 and KEYS[j + 1][0] > KEYS[j][0]: j += 1
        pts = [KEYS[k][1] for k in range(i, j + 1)]; cum = [0.0]
        for k in range(1, len(pts)): cum.append(cum[-1] + (pts[k] - pts[k - 1]).length)
        RUNS.append((KEYS[i][0], KEYS[j][0], pts, cum, cum[-1], KEYS[i][2], KEYS[j][2])); i = j
    else: i += 1
def poly_at(pts, cum, d):
    d = max(0.0, min(cum[-1], d))
    for k in range(1, len(pts)):
        if d <= cum[k] or k == len(pts) - 1:
            u = (d - cum[k - 1]) / max(1e-6, cum[k] - cum[k - 1]); return L(pts[k - 1], pts[k], u)
def run_eval(R, t):
    t0, t1, pts, cum, D, _, _ = R; T = t1 - t0; r = min(0.45, T / 3); vmax = D / (T - r); tau = t - t0
    if tau < r: d = vmax * tau * tau / (2 * r); v = vmax * tau / r
    elif tau < T - r: d = vmax * (r / 2 + tau - r); v = vmax
    else: t2 = T - tau; d = D - vmax * t2 * t2 / (2 * r); v = vmax * t2 / r
    return d, v, vmax
def face_eval(f, pos, campos, default):
    if f == 'cam': return face_dir(campos - pos)
    if f in (None, 'move'): return default
    if isinstance(f, (int, float)): return math.radians(f)
    return face_dir(Vector((f[0], f[1], 0)) - Vector((pos.x, pos.y, 0)))
def root_pos(t):
    for R in RUNS:
        if R[0] <= t < R[1]:
            d, v, vm = run_eval(R, t); return poly_at(R[2], R[3], d), R
    k = max([i for i, K in enumerate(KEYS) if K[0] <= t] or [0]); return KEYS[k][1], None
def root_state(t, campos):
    pos, R = root_pos(t)
    if R:
        t0, t1, pts, cum, D, f0, f1 = R; d, v, vm = run_eval(R, t)
        a_ = poly_at(pts, cum, d); b_ = poly_at(pts, cum, min(D, d + 0.35))
        if (b_ - a_).length < 0.02: b_ = pts[-1]; a_ = pts[-2] if len(pts) > 1 else pts[-1] - Vector((0, 0.01, 0))
        hm = face_dir(b_ - a_)
        h0 = face_eval(f0, pts[0], campos, hm); h1 = face_eval(f1, pts[-1], campos, hm)
        h = angle_lerp(h0, hm, sm((t - t0) / 0.4)); h = angle_lerp(h, h1, sm((t - (t1 - 0.45)) / 0.45))
        return pos, h, d / 1.24, min(1.0, v / vm) * 0.85 + 0.15 * (0 < d < D)
    k = max([i for i, K in enumerate(KEYS) if K[0] <= t] or [0])
    dflt = 0.0
    for j in range(k, 0, -1):
        if (KEYS[j][1] - KEYS[j - 1][1]).length > 0.05: dflt = face_dir(KEYS[j][1] - KEYS[j - 1][1]); break
    h = face_eval(KEYS[k][2], pos, campos, dflt)
    if k + 1 < len(KEYS) and (KEYS[k + 1][1] - KEYS[k][1]).length <= 0.05 and KEYS[k + 1][0] > KEYS[k][0]:
        tn = KEYS[k + 1][0]; dt = min(0.6, tn - KEYS[k][0])
        h = angle_lerp(h, face_eval(KEYS[k + 1][2], pos, campos, h), sm((t - (tn - dt)) / dt))
    return pos, h, 0.0, 0.0
SITS = SPEC.get('sit', [])
def sit_at(t): return next((s for s in SITS if s['t0'] <= t < s['t1']), None)

# ---------------- camera
CK = SPEC['cam']
CUTS = sorted({CK[i]['t'] for i in range(1, len(CK)) if CK[i]['t'] == CK[i - 1]['t']} | {s['t0'] for s in SITS} | set(SPEC.get('cuts', [])))
def ckey(t):
    i = max([k for k, K in enumerate(CK) if K['t'] <= t] or [0]); return i
def cpos(K, root):
    p = K['pos']
    if p[0] == 'rel': return Vector((root.x + p[1], root.y + p[2], p[3]))
    return Vector(p)
def cam_pos(t, root):
    i = ckey(t); K = CK[i]
    if i + 1 >= len(CK) or CK[i + 1]['t'] == K['t']: return cpos(K, root), i, None, 0
    N = CK[i + 1]; u = (t - K['t']) / (N['t'] - K['t']); u = sm(u) if K.get('ease', 'smooth') == 'smooth' else u
    return L(cpos(K, root), cpos(N, root), u), i, N, u
def ctgt(K, head):
    g = K['tgt']
    if g == 'avir': return head + Vector((0, 0, -0.15))
    if isinstance(g, tuple) and g and g[0] == 'avir': return head + Vector((0, 0, g[1]))
    return Vector(g)
def shake(t, s=1.0):
    return Vector((0.012 * math.sin(t * 1.7) + 0.006 * math.sin(t * 4.3 + 1), 0.01 * math.sin(t * 1.3 + 2) + 0.005 * math.sin(t * 3.7),
                   0.014 * math.sin(t * 2.1 + 0.5) + 0.006 * math.sin(t * 5.3))) * s

# ---------------- events (lights / emission / transforms)
def resolve(names):
    out = []
    for n in names:
        if n.startswith('~'):        # substring match
            out += [o for o in OB if n[1:] in o.name]; continue
        if n.endswith('*'): out += [o for o in OB if o.name.startswith(n[:-1])]
        elif n in OB: out.append(OB[n])
    return out
LIGHT_EV = {}; EMIT_EV = {}; EMIT_FLASH = {}; OTHER = []
for e in SPEC.get('ev', []):
    k = e[0]
    if k == 'light':         # ('light', [names], t, dur, m0, m1[, stagger_per_m, origin])
        _, names, T, dur, m0, m1, *rest = e
        for o in resolve(names):
            if o.type != 'LIGHT': continue
            dl = rest[0] * (o.matrix_world.translation - Vector(rest[1])).length if rest else 0.0
            LIGHT_EV.setdefault(o.name, []).append((T + dl, dur, m0, m1))
    elif k == 'emit':        # ('emit', [names], t, dur, m0, m1[, stagger_per_m, origin])
        _, names, T, dur, m0, m1, *rest = e
        for o in resolve(names):
            if o.type not in ('MESH', 'FONT') or not o.data.materials: continue
            dl = rest[0] * (o.matrix_world.translation - Vector(rest[1])).length if rest else 0.0
            EMIT_EV.setdefault(o.name, []).append((T + dl, dur, m0, m1))
    elif k == 'emitflash':   # ('emitflash', [names], [times], gain)
        for o in resolve(e[1]):
            if o.type in ('MESH', 'FONT') and o.data.materials: EMIT_EV.setdefault(o.name, []).append((0, 1, 1, 1)); EMIT_FLASH[o.name] = (e[2], e[3])
    else: OTHER.append(e)
L0 = {n: OB[n].data.energy for n in LIGHT_EV}
for n in LIGHT_EV: OB[n].data = OB[n].data.copy()
EMIT_SOCK = {}
for n in EMIT_EV:
    o = OB[n]; socks = []
    for si, slot in enumerate(o.material_slots):
        if not slot.material: continue
        m = slot.material.copy(); slot.material = m
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED': socks.append((nd.inputs['Emission Strength'], nd.inputs['Emission Strength'].default_value))
            elif nd.type == 'EMISSION': socks.append((nd.inputs['Strength'], nd.inputs['Strength'].default_value))
    EMIT_SOCK[n] = socks
def mult(evs, t):
    m = 1.0
    for T, dur, m0, m1 in evs: m *= m0 + (m1 - m0) * sm((t - T) / max(1e-3, dur))
    return m
TVM = OB['LivingTV'].active_material.node_tree.nodes; TVMIX = TVM['TVMix']; TVEM = TVM['TVEmit']; TVTEX = TVM['TVTex']
BTN = OB['RemoteBtn'].active_material.node_tree.nodes['Principled BSDF']
KEYLED = OB['CarKeyLED'].active_material.node_tree.nodes['Principled BSDF']
PHSCR = OB['PhoneScreen'].active_material.node_tree.nodes['Principled BSDF']
RING = OB['LockRing'].active_material.node_tree.nodes['Principled BSDF']
WORLD_BG = sc.world.node_tree.nodes.get('Background'); WB0 = WORLD_BG.inputs['Strength'].default_value if WORLD_BG else 1
SUN = OB.get('Sun'); SUN0 = SUN.data.energy if SUN else 0
CURTS = [OB['CurtainL'], OB['CurtainR']]
tv_on_t = next((e[1] for e in OTHER if e[0] == 'tv'), None)
if tv_on_t is not None and TVTEX.image:
    TVTEX.image_user.frame_start = int(tv_on_t * FPS); TVTEX.image_user.frame_offset = next((e[2] for e in OTHER if e[0] == 'tv'), 0)
SCALE0 = {}
def events(t, f):
    for n, evs in LIGHT_EV.items():
        o = OB[n]; mm = mult(evs, t)
        if any(e[0] == 'fire' for e in OTHER) and n.startswith('FireTable'): mm *= 1 + 0.18 * math.sin(t * 23) * math.sin(t * 7.3 + 1)
        o.data.energy = L0[n] * mm; o.data.keyframe_insert('energy', frame=f)
    for n, evs in EMIT_EV.items():
        mm = mult(evs, t)
        if n in EMIT_FLASH: mm *= 1 + EMIT_FLASH[n][1] * sum(env_w(t, p, p + 0.22, 0.05) for p in EMIT_FLASH[n][0])
        for s, v0 in EMIT_SOCK[n]: s.default_value = v0 * mm; s.keyframe_insert('default_value', frame=f)
    for e in OTHER:
        k = e[0]
        if k == 'tv':            # ('tv', t_on, frame_offset)
            on = sm((t - e[1]) / 0.25); TVMIX.inputs['Fac'].default_value = on; TVMIX.inputs['Fac'].keyframe_insert('default_value', frame=f)
            TVEM.inputs['Strength'].default_value = 3.0 + 5.0 * math.exp(-((t - e[1] - 0.1) / 0.08) ** 2); TVEM.inputs['Strength'].keyframe_insert('default_value', frame=f)
        elif k == 'curtains':    # ('curtains', t_open, dur)  closed before
            oc = sm((t - e[1]) / e[2])
            for o in CURTS: o.scale.x = 3.0 * (1 - 0.88 * oc); o.keyframe_insert('scale', frame=f)
        elif k == 'press':       # ('press', [times]) remote button glow
            v = sum(math.exp(-((t - p) / 0.1) ** 2) for p in e[1]); BTN.inputs['Emission Strength'].default_value = 6.0 * v
            BTN.inputs['Emission Color'].default_value = (1, 0.1, 0.05, 1); BTN.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
        elif k == 'keypress':    # ('keypress', [times])
            v = sum(math.exp(-((t - p) / 0.12) ** 2) for p in e[1]); KEYLED.inputs['Emission Strength'].default_value = 25.0 * v
            KEYLED.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
        elif k == 'phonetap':    # ('phonetap', [times]) screen brightens
            v = sum(math.exp(-((t - p) / 0.15) ** 2) for p in e[1]); PHSCR.inputs['Emission Strength'].default_value = 1.5 + 6 * v
            PHSCR.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
        elif k == 'flash':       # ('flash', [light/obj names], [times], gain)  blink headlights
            v = sum(env_w(t, p, p + 0.22, 0.05) for p in e[2])
            for o in resolve(e[1]):
                if o.type == 'LIGHT':
                    if '_e0' not in o: o['_e0'] = o.data.energy; o.data = o.data.copy()
                    o.data.energy = o['_e0'] * (0.15 + e[3] * v); o.data.keyframe_insert('energy', frame=f)
        elif k == 'door':        # ('door', t, dur, deg)
            h = OB['DoorHinge']; h.rotation_euler = (0, 0, math.radians(e[3]) * sm((t - e[1]) / e[2])); h.keyframe_insert('rotation_euler', frame=f)
        elif k == 'ring':        # ('ring', t)  lock ring blue -> green
            g = sm((t - e[1]) / 0.25); RING.inputs['Emission Color'].default_value = (0.15 * (1 - g) + 0.1 * g, 0.4 * (1 - g) + 1.0 * g, 1.0 * (1 - g) + 0.3 * g, 1)
            RING.inputs['Emission Color'].keyframe_insert('default_value', frame=f)
        elif k == 'swing':       # ('swing', t0, amp_deg, period)
            th = math.radians(e[2]) * sm((t - e[1]) / 1.0) * math.sin(2 * math.pi * (t - e[1]) / e[3])
            OB['JhoolaPivot'].rotation_euler = (th, 0, 0); OB['JhoolaPivot'].keyframe_insert('rotation_euler', frame=f)
        elif k == 'scale':       # ('scale', name, t, dur, s0, s1)
            o = OB[e[1]]
            if o.name not in SCALE0: SCALE0[o.name] = (o.matrix_world.copy(), C(o.name) - Vector((0, 0, o.dimensions.z / 2)))   # scale about the base centre
            M0, c = SCALE0[o.name]; s = max(1e-4, e[4] + (e[5] - e[4]) * sm((t - e[2]) / e[3]))
            o.matrix_world = Matrix.Translation(c) @ Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-c) @ M0
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        elif k == 'world':       # ('world', t, dur, m0, m1)
            mm = e[3] + (e[4] - e[3]) * sm((t - e[1]) / e[2])
            if WORLD_BG: WORLD_BG.inputs['Strength'].default_value = WB0 * mm; WORLD_BG.inputs['Strength'].keyframe_insert('default_value', frame=f)
            if SUN: SUN.data.energy = SUN0 * mm; SUN.data.keyframe_insert('energy', frame=f)

# ---------------- body
A_THIGH = math.radians(22); K_SWING = math.radians(58)
def legs(phase, w_):
    for side, sg, off in (('Left', 1, 0.0), ('Right', -1, 0.5)):
        th = 2 * math.pi * (phase + off); a_ = A_THIGH * math.sin(th) * w_
        k = K_SWING * max(0.0, math.cos(th)) ** 1.5 * w_ + math.radians(4)
        aim(f'{side}UpLeg', (sg * 0.03, -math.sin(a_), -math.cos(a_))); aim(f'{side}Leg', (sg * 0.02, -math.sin(a_ - k), -math.cos(a_ - k)))
        toe = 0.35 + 0.25 * max(0.0, math.cos(th)) * w_
        aim(f'{side}Foot', (0, -1, -toe)); aim(f'{side}ToeBase', (0, -1, -0.05))
def legs_sit():
    for side, sg in (('Left', 1), ('Right', -1)):
        aim(f'{side}UpLeg', (sg * 0.1, -1, -0.08)); aim(f'{side}Leg', (sg * 0.03, -0.22, -1)); aim(f'{side}Foot', (0, -1, -0.25)); aim(f'{side}ToeBase', (0, -1, -0.05))
def arms_idle(t, swing_phase=None, w_=0.0):
    for side, sg, off in (('Left', 1, 0.5), ('Right', -1, 0.0)):
        s = 0.0 if swing_phase is None else math.radians(16) * math.sin(2 * math.pi * (swing_phase + off)) * w_
        br = 0.01 * math.sin(t * 1.5)
        aim(f'{side}Arm', (sg * 0.2, -math.sin(s) + br, -math.cos(s))); aim(f'{side}ForeArm', (sg * 0.08, -math.sin(s + 0.22), -math.cos(s + 0.22)))
        aim(f'{side}Hand', (sg * 0.04, -math.sin(s + 0.3), -math.cos(s + 0.3))); fingers(side, 18)
def arms_lap():
    for side, sg in (('Left', 1), ('Right', -1)):
        ik_arm(side, pbs['Hips'].head + Vector((sg * 0.16, -0.36, 0.02))); aim(f'{side}Hand', (sg * 0.05, -1, -0.35)); fingers(side, 22)

ACTS = []
for ac in SPEC.get('acts', []):
    if ac.get('side') == 'Both': ACTS += [dict(ac, side='Left'), dict(ac, side='Right')]
    else: ACTS.append(dict(ac, side=ac.get('side', 'Right')))
HOLDS = {}            # obj name -> {'off': Matrix}
def to_arm(p): return arm.matrix_world.inverted() @ Vector(p)
def act_target(ac, t, idle_wrist):
    """returns (weight, wrist target (armature space), hand dir, curl, thumb, index)"""
    side = ac['side']; sg = 1 if side == 'Left' else -1; k = ac['kind']; sh = pbs[f'{side}Arm'].head.copy(); ch = pbs['Spine2'].head.copy()
    t0 = ac.get('t0', 0); t1 = ac.get('t1', 1e9); r = ac.get('r', 0.3); W_ = env_w(t, t0, t1, r)
    if k == 'wave':
        sw = math.sin(t * 2 * math.pi * 1.8) * 0.18
        return W_, sh + Vector((sg * 0.28 + sw * 0.4, -0.12, 0.28)), Vector((sg * 0.1 + sw, -0.2, 1)), 6, 0, None
    if k == 'point':
        d = (to_arm(ac['at']) - sh).normalized(); return W_, sh + d * 0.53, d, 75, 30, 4
    if k == 'present':
        return W_, sh + Vector((sg * 0.42, -0.36, 0.02)), Vector((sg * 0.6, -0.6, 0.15)), 8, 5, None
    if k == 'reach':
        T = to_arm(ac['at']); tap = sum(0.03 * math.exp(-((t - p) / 0.07) ** 2) for p in ac.get('taps', []))
        return W_, T + Vector((0, 0, 0.05 + tap)), ((T - sh).normalized() + Vector((0, 0, -0.5))), 20, 10, None
    if k == 'namaste':
        return W_, ch + Vector((sg * 0.035, -0.27, 0.02)), Vector((-sg * 0.15, -0.3, 1)), 0, 0, None
    if k == 'phone':
        tap = sum(math.exp(-((t - p) / 0.08) ** 2) for p in ac.get('taps', []))
        return W_, ch + Vector((sg * 0.1, -0.34, 0.02 + 0.015 * tap)), Vector((-sg * 0.2, -0.5, 0.8)), 55, 20 + 25 * tap, None
    if k == 'key':
        d = (to_arm(ac['at']) - sh).normalized(); press = sum(math.exp(-((t - p) / 0.08) ** 2) for p in ac.get('taps', []))
        return W_, sh + d * 0.5, d, 65, 20 + 30 * press, None
    if k == 'wheel':
        T = to_arm(ac['at'][0 if side == 'Left' else 1]); return W_, T, (T - sh).normalized() + Vector((0, 0, 0.6)), 55, 10, None
    if k == 'hold':
        tg = ac['tg']; Wr = sm((t - t0) / max(0.05, tg - t0))
        if t < tg:
            T = to_arm(C(ac['obj']) if 'at' not in ac else ac['at']); return Wr, T + Vector((0, 0, 0.04)), Vector((0, -0.6, -1)), 25, 10, None
        pose = ac.get('pose', 'chest')
        P = ch + (Vector((sg * 0.12, -0.32, -0.05)) if pose == 'chest' else Vector((sg * 0.14, -0.42, 0.22)))
        for p in ac.get('press', []):
            P = L(P, sh + Vector((sg * 0.05, -0.52, 0.05)), sm((t - (p - 0.45)) / 0.3) * (1 - sm((t - (p + 1.0)) / 0.4)))
        g = ac.get('_grab_arm') or P; u = sm((t - tg) / 0.5)
        th = 25 + 20 * sum(math.exp(-((t - p) / 0.08) ** 2) for p in ac.get('press', []))
        return 1.0 * (1 - sm((t - t1) / r)), L(g, P, u), Vector((0, -0.6, 0.3)), 62, th, None
    return 0, idle_wrist, Vector((0, -1, -1)), 18, 0, None

blinks = []
_tb = 0.9
while _tb < TOT: blinks.append(_tb); _tb += 2.6 + 1.3 * ((_tb * 7.31) % 1)
SK = HEAD.data.shape_keys.key_blocks
FX = SPEC.get('face', {})
def face(t, f):
    vals = {k: 0.0 for k in ('jawOpen', 'mouthFunnel', 'mouthPucker', 'mouthSmileLeft', 'mouthSmileRight', 'eyeBlinkLeft', 'eyeBlinkRight', 'mouthClose',
                             'browInnerUp', 'mouthStretchLeft', 'mouthStretchRight', 'eyeWideLeft', 'eyeWideRight')}
    f_ = int(round(t * FPS)); e = float(env[f_]) if env is not None and f_ < len(env) else 0.0
    cur = next((wd for wd in WORDS if wd['start'] - 0.03 <= t <= wd['end'] + 0.02), None)
    if cur:
        txt = cur['text'].lower(); vals['jawOpen'] = 0.12 + 0.55 * e
        if any(c in txt for c in 'ouोौू'): vals['mouthFunnel'] = 0.35 * e; vals['mouthPucker'] = 0.2 * e
        if any(c in txt for c in 'ieीे'): vals['mouthStretchLeft'] = vals['mouthStretchRight'] = 0.25 * e
        if txt[:1] in 'mbpमबप' and t - cur['start'] < 0.06: vals['jawOpen'] = 0.0; vals['mouthClose'] = 0.6
    smile = 0.32 + sum(0.3 * env_w(t, a_, b_, 0.25) for a_, b_ in FX.get('smile', []))
    vals['mouthSmileLeft'] = vals['mouthSmileRight'] = min(0.85, smile)
    sur = sum(env_w(t, a_, b_, 0.2) for a_, b_ in FX.get('surprise', []))
    vals['browInnerUp'] = 0.1 * e + 0.45 * sur; vals['eyeWideLeft'] = vals['eyeWideRight'] = 0.4 * sur
    bl = max([1 - min(1, abs(t - b) / 0.08) for b in blinks] + [0]); vals['eyeBlinkLeft'] = vals['eyeBlinkRight'] = bl
    for ob in (HEAD, LASH, TEETH):
        kb = ob.data.shape_keys.key_blocks
        for k, v in vals.items():
            if k in kb: kb[k].value = v; kb[k].keyframe_insert('value', frame=f)

LOOKS = SPEC.get('look', [])
PROPS_PERFRAME = {'phone': OB['Phone'], 'key': OB['CarKey']}
prev_tgt = [None]
def pose_frame(f):
    t = f / FPS
    st = sit_at(t)
    pos0, _ = root_pos(t)
    if st: pos0 = Vector(st['seat'])
    campos, ci, cn, cu = cam_pos(t, pos0)
    if st:
        pos = Vector(st['seat']); h = face_eval(st['face'], pos, campos, 0.0); phase = 0.0; ww = 0.0
    else:
        pos, h, phase, ww = root_state(t, campos)
    reset()
    if st:
        z = pos.z + 0.1 - HIP_H; loc = Vector((pos.x, pos.y, z))
        sw = next((e for e in OTHER if e[0] == 'swing'), None)
        if sw and st.get('swing'):
            th = math.radians(sw[2]) * sm((t - sw[1]) / 1.0) * math.sin(2 * math.pi * (t - sw[1]) / sw[3]); pv = Vector((15.6, 20.3, 3.65))
            loc = pv + Matrix.Rotation(th, 3, 'X') @ (loc - pv)
        arm.location = loc
    else:
        bob = (0.018 * math.cos(4 * math.pi * phase) - 0.012) * ww
        arm.location = (pos.x, pos.y, pos.z + bob)
    arm.rotation_euler = (0, 0, h); upd()
    turn('Hips', (0, 0, 1), 5 * math.sin(2 * math.pi * phase) * ww); turn('Spine1', (0, 0, 1), -7 * math.sin(2 * math.pi * phase) * ww)
    turn('Spine', (1, 0, 0), 2 * ww)
    if st: legs_sit()
    else: legs(phase, ww)
    bend = max([ac.get('bend', 0) * env_w(t, ac.get('t0', 0), ac.get('tg', ac.get('t1', 0)) + 0.1, 0.35) for ac in ACTS] + [0])
    if bend: turn('Spine1', (1, 0, 0), -bend)
    if st: arms_lap()
    else: arms_idle(t, phase, ww)
    # arm acts: per side the strongest act wins, blended from the idle wrist
    for side in ('Left', 'Right'):
        idle = pbs[f'{side}Hand'].head.copy(); idle_dir = (pbs[f'{side}Hand'].matrix.to_3x3() @ Vector((0, 1, 0))).normalized(); best = None
        for ac in ACTS:
            if ac['side'] != side: continue
            r_ = act_target(ac, t, idle)
            if r_[0] > 0.001 and (best is None or r_[0] > best[0]): best = r_ + (ac,)
        if best:
            Wt, T, hd, curl, thumb, idx, ac = best
            d = ik_arm(side, L(idle, T, Wt)); aim(f'{side}Hand', L(idle_dir, Vector(hd).normalized(), Wt))
            fingers(side, curl * Wt + 18 * (1 - Wt), thumb * Wt, None if idx is None else idx * Wt + 18 * (1 - Wt))
    # head look-at
    look_w = campos + Vector((0, 0, -0.05))
    for (a_, b_, tgt) in LOOKS:
        k = env_w(t, a_, b_, 0.3)
        if k > 0: look_w = L(look_w, Vector(tgt), k)
    lt = arm.matrix_world.inverted() @ look_w; hd_ = pbs['Head'].head
    v = (lt - hd_).normalized(); yaw = math.degrees(math.atan2(v.x, -v.y)); pitch = math.degrees(math.asin(max(-1, min(1, v.z))))
    yaw = max(-70, min(70, yaw)); turn('Spine2', (0, 0, 1), yaw * 0.15); turn('Neck', (0, 0, 1), yaw * 0.4); turn('Head', (0, 0, 1), yaw * 0.4)
    turn('Head', (1, 0, 0), -max(-40, min(35, pitch)) * 0.65)
    for pb in pbs: pb.keyframe_insert('rotation_quaternion', frame=f)
    arm.keyframe_insert('location', frame=f); arm.keyframe_insert('rotation_euler', frame=f)
    # held props
    for ac in ACTS:
        if ac['kind'] == 'hold':
            o = OB[ac['obj']]; hw = arm.matrix_world @ pbs[f"{ac['side']}Hand"].matrix
            if t >= ac['tg']:
                if ac['obj'] not in HOLDS:
                    HOLDS[ac['obj']] = hw.inverted() @ o.matrix_world
                mw = hw @ HOLDS[ac['obj']]
                if ac.get('upright'):       # cup-like: sits in the palm, stays level
                    yv = hw.col[1].xyz.normalized(); p_ = hw.translation + yv * 0.07 + Vector((0, 0, -0.03))
                    mw = Matrix.Translation(p_) @ Matrix.Diagonal((*o.matrix_world.to_scale(), 1))
                if ac.get('palm'):          # remote-like: lies along the fingers, buttons up
                    yv = hw.col[1].xyz.normalized(); p_ = hw.translation + yv * 0.08
                    n_ = Vector((0, 0, 1)); n_ = (n_ - yv * n_.dot(yv)).normalized(); x_ = yv.cross(n_)
                    mw = Matrix(((x_.x, yv.x, n_.x, p_.x), (x_.y, yv.y, n_.y, p_.y), (x_.z, yv.z, n_.z, p_.z), (0, 0, 0, 1))) @ Matrix.Diagonal((*o.matrix_world.to_scale(), 1))
                o.matrix_world = mw
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
            if t < ac['tg'] and ac.get('_grab_arm') is None and t + 1 / FPS >= ac['tg']:
                ac['_grab_arm'] = pbs[f"{ac['side']}Hand"].head.copy()
    head_w = arm.matrix_world @ pbs['Head'].head
    for kind, o in PROPS_PERFRAME.items():
        vis = max([env_w(t, ac['t0'], ac['t1'], 0.2) for ac in ACTS if ac['kind'] == kind] + [0])
        if vis > 0:
            hw = arm.matrix_world @ pbs['RightHand'].matrix; y = hw.col[1].xyz.normalized(); p = hw.translation + y * 0.085
            n = (head_w - p) if kind == 'phone' else Vector((0, 0, 1)); n = (n - y * n.dot(y)).normalized(); x = y.cross(n)
            o.matrix_world = Matrix(((x.x, y.x, n.x, p.x), (x.y, y.y, n.y, p.y), (x.z, y.z, n.z, p.z), (0, 0, 0, 1))) @ Matrix.Diagonal((vis, vis, vis, 1))
            o.scale = (vis, vis, vis)
        else: o.scale = (0, 0, 0)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
    face(t, f)
    # camera
    K = CK[ci]; tgt = ctgt(K, head_w)
    if cn is not None: tgt = L(tgt, ctgt(cn, head_w), cu)
    is_cut = any(abs(t - c) < 0.5 / FPS for c in CUTS) or f == 0
    prev_tgt[0] = tgt if (prev_tgt[0] is None or is_cut) else prev_tgt[0].lerp(tgt, SPEC.get('lag', 0.22))
    sh_amt = K.get('shake', SPEC.get('shake', 1.0))
    cam.location = campos + shake(t, sh_amt)
    cam.rotation_euler = (prev_tgt[0] - cam.location).to_track_quat('-Z', 'Y').to_euler()
    lens = K.get('lens', SPEC.get('lens', 22))
    if cn is not None and 'lens' in cn: lens = lens + (cn['lens'] - lens) * cu
    cd.lens = lens; cd.dof.focus_distance = (head_w - cam.location).length
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cd.keyframe_insert('lens', frame=f); cd.dof.keyframe_insert('focus_distance', frame=f)
    events(t, f)

for i_, (fp, fe, ft) in enumerate(SPEC.get('fill', [])):       # soft key light on Avir: (pos, watts, aim point)
    ld = bpy.data.lights.new(f'AvirFill{i_}', 'AREA'); ld.energy = fe; ld.size = 1.2; ld.color = (1.0, 0.92, 0.85)
    lo = bpy.data.objects.new(f'AvirFill{i_}', ld); sc.collection.objects.link(lo); lo.location = fp
    lo.rotation_euler = (Vector(ft) - Vector(fp)).to_track_quat('-Z', 'Y').to_euler()
for n in SPEC.get('hide', []):
    for o in resolve([n]): o.hide_render = True
sc.frame_start = 0; sc.frame_end = NF - 1
t0 = time.time()
for f in range(NF): pose_frame(f)
# constant interpolation on camera at cuts would be ideal; linear keys every frame are fine
print('baked', NF, 'frames in', round(time.time() - t0), 's', flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SD / f'{NAME}.blend'))
stills = [TOT * q for q in (0.1, 0.37, 0.63, 0.9)] if opt('--stills', '') == 'AUTO' else [float(x) for x in opt('--stills', '').split(',') if x]
if stills: render(0, 0, stills)
elif '--frames' in a:
    fa, fb = (int(x) for x in opt('--frames', '0:0').split(':')); render(fa, min(fb, NF))
print('scene done', NAME, NF, 'frames', round(TOT, 2), 's')
