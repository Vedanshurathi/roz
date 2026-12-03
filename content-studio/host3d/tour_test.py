#!/usr/bin/env python3
"""House-tour engine test: Avir STANDS, WALKS, PICKS UP the TV remote and, on "ek click", opens the curtains, switches on
the lights and turns on the big TV (which plays his own reel). Filmed by a handheld "friend" camera, full Cycles render
inside the villa (luxury_villa.py) with the rebuilt Avir rig (avir_mp_rig.py) and the ElevenLabs Mayank voice.

  python3 -I tour_test.py <out_dir> --avir avir_mp_talk.blend --voice line.mp3 --words words.json --tv tv.mp4
         [--w 540] [--samples 16] [--frames a:b] [--still 3.5] [--save]
Procedural animation (no mocap): stand / walk cycle (thigh-shin swing, knee flex, hip bob, arm swing, counter-twist),
2-bone arm IK for reaching, hand-held props, head look-at, audio-driven jaw + word-gated mouth shapes, blinks."""
import json, math, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
a = sys.argv[1:]; OUT = Path(a[0]); OUT.mkdir(parents=True, exist_ok=True)
def opt(k, d): return a[a.index(k) + 1] if k in a else d
AVIR = opt('--avir', ''); VOICE = opt('--voice', ''); WORDS = json.load(open(opt('--words', ''))) if '--words' in a else []
TVMOV = opt('--tv', ''); WID = int(opt('--w', '540')); HGT = WID * 16 // 9; SAMPLES = int(opt('--samples', '16'))
STILL = float(opt('--still', '-1')); FPS = 24

sys.argv = ['luxury_villa.py', '--', str(OUT / '_build'), '--no-render']
ns = {'__file__': str(HERE / 'luxury_villa.py'), '__name__': '__villa__'}
exec(open(HERE / 'luxury_villa.py').read(), ns)
bpy = ns['bpy']; Vector = ns['Vector']; sc = bpy.context.scene; M = ns['M']
from mathutils import Matrix, Quaternion
import numpy as np
for c in ns['COLL'].values(): c.hide_render = False
ns['COLL']['FF'].hide_render = False

def mat(name, rgb, rough=0.5, emit=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    return m
def box(name, loc, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name; o.location = loc; o.scale = size
    if bevel: bm = o.modifiers.new('b', 'BEVEL'); bm.width = bevel; bm.segments = 3
    o.data.materials.append(m); return o

# ---------------- props for the scene
MARBLE = M.get('marble_w') or mat('mw', (0.9, 0.88, 0.85), 0.2)
plinth = box('TVPlinth', (12.05, 14.62, 0.41), (0.38, 0.62, 0.82), MARBLE, 0.01)
REM = mat('RemoteBlack', (0.02, 0.02, 0.022), 0.35)
remote = box('Remote', (12.0, 14.62, 0.835), (0.048, 0.17, 0.02), REM, 0.008)
btn = box('RemoteBtn', (12.0, 14.57, 0.847), (0.016, 0.016, 0.006), mat('RemoteRed', (0.8, 0.05, 0.04), 0.4, emit=0), 0.003); btn.parent = remote
btn.matrix_parent_inverse = remote.matrix_world.inverted()
# full-height curtains over the living-room glass wall (closed at the start), pleats from a wave modifier
CURT = mat('Curtain', (0.86, 0.8, 0.72), 0.85); CURT.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.15
curtains = []
for side, (x_edge, sgn) in (('L', (7.0, 1)), ('R', (13.0, -1))):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=2, size=1); o = bpy.context.active_object; o.name = f'Curtain{side}'
    o.data.materials.append(CURT)
    for v in o.data.vertices: v.co.x = (v.co.x + 0.5) * sgn          # origin at the outer edge, panel grows inward
    o.location = (x_edge, 18.8, 0.05); o.rotation_euler = (math.pi / 2, 0, 0); o.scale = (3.0, 7.0, 1)
    o.data.transform(Matrix.Translation((0, 0.5, 0)))                   # bottom edge at the origin
    w = o.modifiers.new('pleat', 'WAVE'); w.use_normal = False; w.use_y = False; w.height = 0.05; w.width = 0.08; w.narrowness = 1.0; w.speed = 0
    w.start_position_object = None
    sd = o.modifiers.new('solid', 'SOLIDIFY'); sd.thickness = 0.01
    curtains.append(o)
# TV screen with Avir's own reel
tvm = bpy.data.materials.new('TVScreen'); tvm.use_nodes = True; nt = tvm.node_tree; nt.nodes.clear()
outn = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tex = nt.nodes.new('ShaderNodeTexImage'); mix = nt.nodes.new('ShaderNodeMixShader')
dark = nt.nodes.new('ShaderNodeBsdfPrincipled'); dark.inputs['Base Color'].default_value = (0.005, 0.005, 0.006, 1); dark.inputs['Roughness'].default_value = 0.08
uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
if TVMOV:
    img = bpy.data.images.load(TVMOV); img.source = 'MOVIE'; tex.image = img
    tex.image_user.use_auto_refresh = True; tex.image_user.frame_duration = 100000; tex.extension = 'CLIP'
# screen = the -x face of the thin TV box: u = (0.5 - y) * 3.16 + 0.5 pillar-boxes the 9:16 reel on the 16:9 panel, v = z
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); comb = nt.nodes.new('ShaderNodeCombineXYZ')
mu1 = nt.nodes.new('ShaderNodeMath'); mu1.operation = 'MULTIPLY_ADD'; mu1.inputs[1].default_value = -3.16; mu1.inputs[2].default_value = 0.5 + 0.5 * 3.16
nt.links.new(uv.outputs['Generated'], sep.inputs['Vector']); nt.links.new(sep.outputs['Y'], mu1.inputs[0])
nt.links.new(mu1.outputs['Value'], comb.inputs['X']); nt.links.new(sep.outputs['Z'], comb.inputs['Y']); nt.links.new(comb.outputs['Vector'], tex.inputs['Vector'])
nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(dark.outputs['BSDF'], mix.inputs[1]); nt.links.new(em.outputs['Emission'], mix.inputs[2])
nt.links.new(mix.outputs['Shader'], outn.inputs['Surface']); em.inputs['Strength'].default_value = 3.0
tv = bpy.data.objects['LivingTV']; tv.data.materials.clear(); tv.data.materials.append(tvm)
# the 16:9 TV shows the vertical reel centred (pillar-box): map the generated coords so the 9:16 video sits in the middle
mp.inputs['Scale'].default_value = (1, 1, 1)

# ---------------- Avir
with bpy.data.libraries.load(AVIR) as (src, dst): dst.objects = list(src.objects)
for o in dst.objects: sc.collection.objects.link(o)
arm = bpy.data.objects['AvatarRoot']; arm.animation_data_clear() if arm.animation_data else None
arm.rotation_mode = 'XYZ'                      # the glTF import uses quaternions; we key a heading in Euler Z
pbs = arm.pose.bones
for pb in pbs: pb.rotation_mode = 'QUATERNION'
HEAD = bpy.data.objects['AvatarHead']; TEETH = bpy.data.objects['AvatarTeethLower']; LASH = bpy.data.objects['AvatarEyelashes']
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
def fingers(side, curl, thumb=0):
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for k in (1, 2, 3): pbs[f'{side}Hand{f}{k}'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(curl))
    for k, s in ((1, 0.5), (2, 1), (3, 1)): pbs[f'{side}HandThumb{k}'].rotation_quaternion = Quaternion((0, 0, 1), math.radians(thumb * s))
    upd()
def L(p, q, t): return Vector(p).lerp(Vector(q), t)
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
LUP = (pbs['RightForeArm'].head - pbs['RightArm'].head).length if False else (arm.data.bones['RightForeArm'].head_local - arm.data.bones['RightArm'].head_local).length
LFO = (arm.data.bones['RightHand'].head_local - arm.data.bones['RightForeArm'].head_local).length
def ik_arm(side, target_local, pole=(0, 0.4, -1)):
    """2-bone IK in armature space: aim the upper arm / forearm so the wrist reaches target_local."""
    s = pbs[f'{side}Arm'].head.copy(); t = Vector(target_local); d = t - s; dist = min(d.length, (LUP + LFO) * 0.999); dn = d.normalized()
    ca = (LUP ** 2 + dist ** 2 - LFO ** 2) / (2 * LUP * dist); al = math.acos(max(-1, min(1, ca)))
    sg = 1 if side == 'Left' else -1; p = Vector((sg * 0.6 * abs(pole[0] or 1), pole[1], pole[2])); p = (p - dn * p.dot(dn)).normalized()
    up = (dn * math.cos(al) + p * math.sin(al)).normalized(); aim(f'{side}Arm', up)
    elbow = pbs[f'{side}ForeArm'].head.copy(); aim(f'{side}ForeArm', (t - elbow).normalized())
    return (t - elbow).normalized()

# ---------------- timeline (seconds) — matches the Mayank line "Welcome to my home! … sab mere ek click pe chalte hain. Chalo!"
W = {w['text'].strip('.,!…—').lower(): w for w in WORDS}
def wt(word, d=0.0): return W[word]['start'] if word in W else d
TOT = (WORDS[-1]['end'] + 1.2) if WORDS else 10.8
CAM = Vector((9.25, 13.45, 1.62))
P0 = Vector((11.45, 13.05, 0)); P1 = Vector((11.5, 13.9, 0)); P2 = Vector((11.55, 14.62, 0))
T_WALK0 = wt('aaj', 1.7) + 0.05; T_WALK1 = T_WALK0 + 1.75
T_REACH0 = T_WALK1 + 0.15; T_GRAB = T_REACH0 + 0.55; T_LIFT = T_GRAB + 0.45
T_TURN0 = T_LIFT + 0.1; T_TURN1 = T_TURN0 + 0.8
T_PRESS = wt('click', 8.08); T_CURT0 = T_PRESS + 0.12; T_CURT1 = T_CURT0 + 1.6; T_LIGHT = T_PRESS + 0.25; T_TV = T_PRESS + 0.5
T_CHALO = wt('chalo', 9.17)
def face_dir(v): return math.atan2(v.x, -v.y)          # heading so that the -Y forward axis points along v
H_CAM0 = face_dir((CAM - P0).normalized()); H_WALK = face_dir((P2 - P0).normalized()); H_PLINTH = face_dir(Vector((1, 0, 0)))
H_CAM1 = face_dir((CAM - P2).normalized())
def angle_lerp(h0, h1, t):
    d = (h1 - h0 + math.pi) % (2 * math.pi) - math.pi; return h0 + d * t

def state(t):
    """root position, heading, walk phase (cycles) and walk weight."""
    if t < T_WALK0 - 0.35: return P0, H_CAM0, 0.0, 0.0
    if t < T_WALK0: return P0, angle_lerp(H_CAM0, H_WALK, sm((t - (T_WALK0 - 0.35)) / 0.35)), 0.0, 0.0
    if t < T_WALK1:
        u = (t - T_WALK0) / (T_WALK1 - T_WALK0); k = sm(u * 3) * (1 - sm((u - 0.7) / 0.3))   # ease in / out of the gait
        s = u * u * (3 - 2 * u)
        pos = L(P0, P1, min(1, s * 2)) if s < 0.5 else L(P1, P2, (s - 0.5) * 2)
        dist = (P2 - P0).length * s; h = angle_lerp(H_WALK, H_PLINTH, sm((u - 0.75) / 0.25))
        return pos, h, dist / 1.24, max(0.25, k) if u < 0.98 else 0.0
    if t < T_TURN0: return P2, H_PLINTH, 0.0, 0.0
    if t < T_TURN1: return P2, angle_lerp(H_PLINTH, H_CAM1, sm((t - T_TURN0) / (T_TURN1 - T_TURN0))), 0.0, 0.0
    return P2, H_CAM1, 0.0, 0.0

A_THIGH = math.radians(22); K_SWING = math.radians(58)
def legs(phase, w):
    for side, sg, off in (('Left', 1, 0.0), ('Right', -1, 0.5)):
        th = 2 * math.pi * (phase + off); a = A_THIGH * math.sin(th) * w
        k = K_SWING * max(0.0, math.cos(th)) ** 1.5 * w + math.radians(4)
        aim(f'{side}UpLeg', (sg * 0.03, -math.sin(a), -math.cos(a)))
        aim(f'{side}Leg', (sg * 0.02, -math.sin(a - k), -math.cos(a - k)))
        toe = 0.35 + 0.25 * max(0.0, math.cos(th)) * w
        aim(f'{side}Foot', (0, -1, -toe)); aim(f'{side}ToeBase', (0, -1, -0.05))
def arms_idle(t, swing_phase=None, w=0.0, hold_right=False):
    for side, sg, off in (('Left', 1, 0.5), ('Right', -1, 0.0)):
        if side == 'Right' and hold_right: continue
        s = 0.0 if swing_phase is None else math.radians(16) * math.sin(2 * math.pi * (swing_phase + off)) * w
        br = 0.01 * math.sin(t * 1.5)
        aim(f'{side}Arm', (sg * 0.2, -math.sin(s) + br, -math.cos(s)))
        aim(f'{side}ForeArm', (sg * 0.08, -math.sin(s + 0.22), -math.cos(s + 0.22)))
        aim(f'{side}Hand', (sg * 0.04, -math.sin(s + 0.3), -math.cos(s + 0.3)))
        fingers(side, 18)

blinks = [1.2, 3.9, 6.3, 8.9, 10.4]
env = None
if VOICE:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VOICE, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; hop = 16000 // FPS
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(len(x) // hop + 1)]); env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1.2)
SK = HEAD.data.shape_keys.key_blocks
def face(t, f):
    vals = {k: 0.0 for k in ('jawOpen', 'mouthFunnel', 'mouthPucker', 'mouthSmileLeft', 'mouthSmileRight', 'eyeBlinkLeft', 'eyeBlinkRight', 'mouthClose', 'browInnerUp', 'mouthStretchLeft', 'mouthStretchRight')}
    e = float(env[f]) if env is not None and f < len(env) else 0.0
    cur = next((w for w in WORDS if w['start'] - 0.03 <= t <= w['end'] + 0.02 and not w['text'].startswith('[')), None)
    if cur:
        txt = cur['text'].lower(); vals['jawOpen'] = 0.12 + 0.55 * e
        if any(c in txt for c in 'ou'): vals['mouthFunnel'] = 0.35 * e; vals['mouthPucker'] = 0.2 * e
        if any(c in txt for c in 'ie'): vals['mouthStretchLeft'] = vals['mouthStretchRight'] = 0.25 * e
        if txt[:1] in 'mbp' and t - cur['start'] < 0.06: vals['jawOpen'] = 0.0; vals['mouthClose'] = 0.6
    sm_ = 0.32 + 0.25 * sm((t - T_TV) / 0.4); vals['mouthSmileLeft'] = vals['mouthSmileRight'] = sm_
    vals['browInnerUp'] = 0.25 * sm((t - T_TV) / 0.3) * (1 - sm((t - T_TV - 1.2) / 0.5)) + 0.1 * e
    bl = max([1 - min(1, abs(t - b) / 0.08) for b in blinks] + [0]); vals['eyeBlinkLeft'] = vals['eyeBlinkRight'] = bl
    for ob in (HEAD, LASH, TEETH):
        kb = ob.data.shape_keys.key_blocks
        for k, v in vals.items():
            if k in kb: kb[k].value = v; kb[k].keyframe_insert('value', frame=f)

# ---------------- camera: a friend filming handheld (phone, vertical)
cd = bpy.data.cameras.new('Phone'); cd.lens = 22; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = 0.05
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.2
cam = bpy.data.objects.new('Phone', cd); sc.collection.objects.link(cam); sc.camera = cam
def shake(t, s=1.0):
    return Vector((0.012 * math.sin(t * 1.7) + 0.006 * math.sin(t * 4.3 + 1), 0.01 * math.sin(t * 1.3 + 2) + 0.005 * math.sin(t * 3.7), 0.014 * math.sin(t * 2.1 + 0.5) + 0.006 * math.sin(t * 5.3))) * s

remote_off = None; prev_tgt = None
plinth_top = Vector((12.0, 14.62, 0.835))
LIVINGFILL = bpy.data.objects.get('LivingFill'); WALLWASH = bpy.data.objects.get('LivingWallWash')
chandelier_lights = [o for o in sc.objects if o.type == 'LIGHT' and o.name.startswith('Chandelier')]
E_FILL = LIVINGFILL.data.energy if LIVINGFILL else 0; E_WASH = WALLWASH.data.energy if WALLWASH else 0
E_CH = {o.name: o.data.energy for o in chandelier_lights}

def pose_frame(f):
    global remote_off, prev_tgt
    t = f / FPS
    pos, h, phase, ww = state(t)
    reset()
    bob = (0.018 * math.cos(4 * math.pi * phase) - 0.012) * ww
    arm.location = (pos.x, pos.y, bob); arm.rotation_euler = (0, 0, h)
    upd()
    # spine / hips counter-motion while walking
    turn('Hips', (0, 0, 1), 5 * math.sin(2 * math.pi * phase) * ww); turn('Spine1', (0, 0, 1), -7 * math.sin(2 * math.pi * phase) * ww)
    turn('Spine', (1, 0, 0), 2 * ww)
    legs(phase, ww)
    # reach to the remote: bend a little and use IK; afterwards hold it in front of the chest
    reach = sm((t - T_REACH0) / (T_GRAB - T_REACH0)) * (1 - sm((t - T_GRAB) / (T_LIFT - T_GRAB)))
    if reach > 0: turn('Spine1', (1, 0, 0), -14 * reach)    # sign checked visually
    holding = t >= T_GRAB
    arms_idle(t, phase, ww, hold_right=(reach > 0 or holding))
    loc_in = arm.matrix_world.inverted()
    if reach > 0 or holding:
        if not holding:
            tgt = loc_in @ (plinth_top + Vector((0, 0, 0.04)))
            rest = pbs['RightArm'].head + Vector((-0.15, -0.05, -0.55))
            ik_arm('Right', L(rest, tgt, reach)); aim('RightHand', (0.0, -0.6, -1)); fingers('Right', 25 - 10 * reach, 10)
        else:
            # hold the remote in front of the chest; raise and point it at the TV when pressing
            pr = sm((t - (T_PRESS - 0.45)) / 0.3) * (1 - sm((t - (T_PRESS + 1.0)) / 0.4))
            chest = pbs['Spine2'].head + Vector((-0.12, -0.32, -0.05)); point = pbs['RightArm'].head + Vector((0.05, -0.52, 0.05))
            lift = sm((t - T_GRAB) / (T_LIFT - T_GRAB))
            g = L(pbs['RightArm'].head + Vector((-0.1, -0.25, -0.5)), chest, lift)
            d = ik_arm('Right', L(g, point, pr)); aim('RightHand', d + Vector((0, 0, 0.15))); fingers('Right', 62, 25 + 20 * math.exp(-((t - T_PRESS) / 0.08) ** 2))
    # "Chalo!" — left arm sweeps toward the room
    ch = sm((t - (T_CHALO - 0.25)) / 0.3)
    if ch > 0:
        tgtL = pbs['LeftArm'].head + Vector((0.45, -0.35, 0.05)); ik_arm('Left', L(pbs['LeftArm'].head + Vector((0.1, -0.05, -0.55)), tgtL, ch))
        aim('LeftHand', (0.6, -0.6, 0.2)); fingers('Left', 8)
    # wave on "Welcome"
    wv = sm((t - 0.05) / 0.3) * (1 - sm((t - 1.45) / 0.3))
    if wv > 0 and not holding:
        sw = math.sin(t * 2 * math.pi * 1.8) * 0.18
        tgtR = pbs['RightArm'].head + Vector((-0.28 + sw * 0.4, -0.12, 0.28)); ik_arm('Right', L(pbs['RightArm'].head + Vector((-0.1, -0.05, -0.55)), tgtR, wv))
        aim('RightHand', (-0.1 + sw, -0.2, 1)); fingers('Right', 6)
    # head look-at (camera, or the TV once it is on)
    look_w = Vector(cam.location) + Vector((0, 0, -0.05))
    if t > T_TV + 0.1 and t < T_CHALO - 0.4: look_w = L(look_w, Vector((12.6, 16.8, 1.85)), sm((t - T_TV - 0.1) / 0.4))
    if T_REACH0 <= t < T_LIFT: look_w = plinth_top
    lt = loc_in @ look_w; hd = pbs['Head'].head
    v = (lt - hd).normalized(); yaw = math.degrees(math.atan2(v.x, -v.y)); pitch = math.degrees(math.asin(max(-1, min(1, v.z))))
    yaw = max(-60, min(60, yaw)); turn('Neck', (0, 0, 1), yaw * 0.45); turn('Head', (0, 0, 1), yaw * 0.45); turn('Head', (1, 0, 0), -pitch * 0.6)
    for pb in pbs:
        pb.keyframe_insert('rotation_quaternion', frame=f)
    arm.keyframe_insert('location', frame=f); arm.keyframe_insert('rotation_euler', frame=f)
    # remote follows the hand after the grab
    hand_w = arm.matrix_world @ pbs['RightHand'].matrix
    if holding:
        if remote_off is None: remote_off = hand_w.inverted() @ remote.matrix_world
        remote.matrix_world = hand_w @ remote_off
    remote.keyframe_insert('location', frame=f); remote.keyframe_insert('rotation_euler', frame=f)
    face(t, f)
    # camera: follows Avir's head, a few steps forward when he walks away, handheld shake
    head_w = arm.matrix_world @ pbs['Head'].head
    base = L(CAM, CAM + Vector((0.55, 0.45, 0)), sm((t - T_WALK0) / (T_WALK1 - T_WALK0)))
    cam.location = base + shake(t)
    tgt = head_w + Vector((0, 0, -0.18))
    if T_CURT0 < t < T_CURT1 + 0.6: tgt = L(tgt, Vector((10.6, 18.0, 2.2)), 0.35 * sm((t - T_CURT0) / 0.6) * (1 - sm((t - T_CURT1) / 0.6)))
    prev_tgt = tgt if prev_tgt is None else prev_tgt.lerp(tgt, 0.18)
    cam.rotation_euler = (prev_tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cd.dof.focus_distance = (head_w - cam.location).length
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.dof.keyframe_insert('focus_distance', frame=f)
    # smart home: curtains slide open, lights fade up, TV powers on
    oc = sm((t - T_CURT0) / (T_CURT1 - T_CURT0))
    for o in curtains: o.scale.x = 3.0 * (1 - 0.88 * oc); o.keyframe_insert('scale', frame=f)
    li = sm((t - T_LIGHT) / 0.5)
    if LIVINGFILL: LIVINGFILL.data.energy = E_FILL * (0.12 + 0.88 * li); LIVINGFILL.data.keyframe_insert('energy', frame=f)
    if WALLWASH: WALLWASH.data.energy = E_WASH * (0.1 + 0.9 * li); WALLWASH.data.keyframe_insert('energy', frame=f)
    for o in chandelier_lights: o.data.energy = E_CH[o.name] * (0.05 + 0.95 * li); o.data.keyframe_insert('energy', frame=f)
    tvon = sm((t - T_TV) / 0.25); mix.inputs['Fac'].default_value = tvon; mix.inputs['Fac'].keyframe_insert('default_value', frame=f)
    em.inputs['Strength'].default_value = 3.0 + 5.0 * math.exp(-((t - T_TV - 0.1) / 0.08) ** 2); em.inputs['Strength'].keyframe_insert('default_value', frame=f)
    btn_m = btn.active_material.node_tree.nodes['Principled BSDF']
    btn_m.inputs['Emission Strength'].default_value = 6.0 * math.exp(-((t - T_PRESS) / 0.1) ** 2); btn_m.inputs['Emission Color'].default_value = (1, 0.1, 0.05, 1)
    btn_m.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

NF = int(math.ceil(TOT * FPS))
if TVMOV: tex.image_user.frame_start = int(T_TV * FPS); tex.image_user.frame_offset = 0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = WID; sc.render.resolution_y = HGT; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = NF - 1
sc.view_settings.exposure = -0.6; sc.render.use_persistent_data = True; sc.cycles.max_bounces = 6
sc.render.image_settings.file_format = 'PNG'
fa, fb = (int(x) for x in opt('--frames', f'0:{NF}').split(':'))
if STILL >= 0: fa = fb = int(STILL * FPS); fb += 1
t0 = time.time()
for f in range(0, fb): pose_frame(f)
print('baked', fb, 'frames in', round(time.time() - t0), 's', flush=True)
if '--save' in a: bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'tour_test.blend'))
for f in range(fa, fb):
    p = OUT / f'f_{f:04d}.png'
    if p.exists(): continue
    sc.frame_set(f); sc.render.filepath = str(p); t1 = time.time(); bpy.ops.render.render(write_still=True)
    print('frame', f, round(time.time() - t1, 1), flush=True)
print('tour test done')
