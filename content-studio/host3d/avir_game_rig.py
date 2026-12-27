#!/usr/bin/env python3
"""Avir for the open-world game: adds standing locomotion clips to the seated rig (avir_mp_talk.blend from avir_mp_rig.py)
and exports avir_game.glb. Clips (24 fps, looping unless noted): Idle, Walk, Run, Air (jump/fall pose), Wave (stand),
plus the seated SitIdle / SitTalkBoth kept for benches. Origin: between the feet on the floor, facing -Y in Blender
(+Z in glTF / three.js). The game drives root motion itself, the clips stay in place.
  python3 -I avir_game_rig.py avir_mp_talk.blend out_dir"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector, Quaternion

SRC, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]; pbs = arm.pose.bones
for pb in pbs: pb.rotation_mode = 'QUATERNION'
keep = {'SitIdle', 'SitTalkBoth', 'SitWave'}
for act in list(bpy.data.actions):
    if act.name not in keep: bpy.data.actions.remove(act)
def upd(): bpy.context.view_layer.update()
def reset():
    for pb in pbs: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    upd()
def _apply(pb, R):
    M = pb.matrix.copy(); h = M.to_translation(); pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M; pb.scale = (1, 1, 1); upd()
def aim(n, d):
    pb = pbs[n]; cur = (pb.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
    _apply(pb, cur.rotation_difference(Vector(d).normalized()).to_matrix().to_4x4())
def turn(n, axis, deg): _apply(pbs[n], Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized()))
def shift(n, d): pb = pbs[n]; pb.matrix = Matrix.Translation(Vector(d)) @ pb.matrix; upd()
def fingers(curl):
    for s in ('Left', 'Right'):
        for f in ('Index', 'Middle', 'Ring', 'Pinky'):
            for k in (1, 2, 3): pbs[f'{s}Hand{f}{k}'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(curl))
        for k, a in ((1, 10), (2, 15), (3, 15)): pbs[f'{s}HandThumb{k}'].rotation_quaternion = Quaternion((0, 0, 1), math.radians(a))
    upd()
def sag(theta_deg, side_x=0.0):
    """Direction in the sagittal plane: theta from straight down, positive = forward (-Y)."""
    t = math.radians(theta_deg); return (side_x, -math.sin(t), -math.cos(t))
def leg(s, sg, thigh, knee, foot_pitch=0.0):
    aim(f'{s}UpLeg', sag(thigh, sg * 0.05)); aim(f'{s}Leg', sag(thigh - knee, sg * 0.02))
    aim(f'{s}Foot', sag(90 - foot_pitch + (thigh - knee) * 0.3 + 25))       # foot points forward, slightly down
def arm_(s, sg, swing, elbow, out=0.12):
    aim(f'{s}Arm', (sg * out, -math.sin(math.radians(swing)), -math.cos(math.radians(swing))))
    a = math.radians(swing + elbow); aim(f'{s}ForeArm', (sg * out * 0.6, -math.sin(a), -math.cos(a)))
    aim(f'{s}Hand', (sg * 0.03, -math.sin(a) * 0.9, -math.cos(a)))
def torso(lean=0.0, twist=0.0, breath=0.0, look=0.0):
    turn('Spine', (1, 0, 0), -lean * 0.4); turn('Spine1', (1, 0, 0), -lean * 0.3 - breath); turn('Spine2', (1, 0, 0), -lean * 0.3)
    turn('Spine1', (0, 0, 1), twist); turn('Neck', (1, 0, 0), lean * 0.5); turn('Neck', (0, 0, 1), -twist * 0.6 + look)

def stand_idle(t):
    reset(); b = math.sin(t * 2 * math.pi / 3.6)
    for s, sg in (('Left', 1), ('Right', -1)): leg(s, sg, 2.0, 5.0)
    shift('Hips', (0, 0, -0.012 + 0.004 * b)); torso(lean=1.0, breath=0.8 * b, look=4 * math.sin(t * 0.7))
    for s, sg in (('Left', 1), ('Right', -1)): arm_(s, sg, 2 + 1.5 * b, 12, 0.16)
    fingers(18)
def walk(t, period=1.05):
    reset(); p = (t / period) % 1.0
    for s, sg, ph in (('Left', 1, 0.0), ('Right', -1, 0.5)):
        q = (p + ph) % 1.0; th = 24 * math.cos(2 * math.pi * q)
        kn = 6 + 12 * math.sin(math.pi * q * 2) if q < 0.5 else 8 + 52 * math.sin(math.pi * (q - 0.5) * 2)
        leg(s, sg, th, kn, foot_pitch=10 * math.sin(2 * math.pi * q))
    bob = 0.025 * math.cos(4 * math.pi * p); shift('Hips', (0, 0, -0.03 + bob))
    turn('Hips', (0, 0, 1), 6 * math.cos(2 * math.pi * p))
    torso(lean=3.0, twist=-8 * math.cos(2 * math.pi * p))
    for s, sg, ph in (('Left', 1, 0.5), ('Right', -1, 0.0)):
        q = (p + ph) % 1.0; arm_(s, sg, 18 * math.cos(2 * math.pi * q), 22 + 10 * math.cos(2 * math.pi * q), 0.13)
    fingers(25)
def run(t, period=0.66):
    reset(); p = (t / period) % 1.0
    for s, sg, ph in (('Left', 1, 0.0), ('Right', -1, 0.5)):
        q = (p + ph) % 1.0; th = 38 * math.cos(2 * math.pi * q) + 6
        kn = 18 + 22 * math.sin(math.pi * q * 2) if q < 0.4 else 20 + 95 * math.sin(math.pi * (q - 0.4) / 0.6)
        leg(s, sg, th, kn, foot_pitch=18 * math.sin(2 * math.pi * q))
    bob = 0.05 * abs(math.cos(2 * math.pi * p)); shift('Hips', (0, 0, -0.07 + bob))
    turn('Hips', (0, 0, 1), 9 * math.cos(2 * math.pi * p))
    torso(lean=12.0, twist=-14 * math.cos(2 * math.pi * p))
    for s, sg, ph in (('Left', 1, 0.5), ('Right', -1, 0.0)):
        q = (p + ph) % 1.0; arm_(s, sg, 38 * math.cos(2 * math.pi * q) - 5, 78, 0.12)
    fingers(70)
def air(t):
    reset(); b = math.sin(t * 2 * math.pi / 0.8)
    leg('Left', 1, 35, 70); leg('Right', -1, 8, 40)
    torso(lean=6.0)
    arm_('Left', 1, -25 + 5 * b, 40, 0.35); arm_('Right', -1, 30 - 5 * b, 50, 0.35)
    fingers(30)
def stand_wave(t):
    stand_idle(t); w = math.sin(t * 2 * math.pi * 1.5)
    aim('RightArm', (-0.75, -0.2, 0.2)); aim('RightForeArm', (-0.1 + 0.35 * w, -0.25, 1)); aim('RightHand', (-0.06 + 0.45 * w, -0.25, 1)); fingers(6)

def key_all(f):
    for pb in pbs:
        pb.keyframe_insert('rotation_quaternion', frame=f)
        if pb.name == 'Hips': pb.keyframe_insert('location', frame=f)
def clip(name, n, fn, step=1):
    act = bpy.data.actions.new(name); act.use_fake_user = True; arm.animation_data_create(); arm.animation_data.action = act
    for f in range(0, n + 1, step): fn(f / 24.0); key_all(f)
    print('clip', name, n, flush=True)
def eat(t):            # right hand lifts food to the mouth every ~1.6 s, left hand holds the plate
    stand_idle(t); k = 0.5 - 0.5 * math.cos(t * 2 * math.pi / 1.6)
    aim('RightArm', (-0.18, -0.55 - 0.1 * k, -0.8 + 0.5 * k)); aim('RightForeArm', (0.25 + 0.2 * k, -0.6, 0.35 + 0.6 * k)); aim('RightHand', (0.3, -0.5, 0.6 * k))
    aim('LeftArm', (0.15, -0.35, -0.9)); aim('LeftForeArm', (-0.15, -0.95, 0.1)); aim('LeftHand', (-0.1, -0.95, 0.05))
    turn('Head', (1, 0, 0), -8 * k); fingers(55)
def phone_call(t):     # phone at the right ear, small nods
    stand_idle(t); aim('RightArm', (-0.3, -0.2, -0.75)); aim('RightForeArm', (0.15, -0.35, 0.95)); aim('RightHand', (0.25, -0.2, 0.95))
    turn('Head', (0, 1, 0), -8); turn('Head', (1, 0, 0), 4 * math.sin(t * 2.5)); fingers(60)
def talk_stand(t):     # explaining with both hands
    stand_idle(t); g = math.sin(t * 2 * math.pi / 1.5)
    arm_('Left', 1, 25 + 10 * g, 55, 0.22); arm_('Right', -1, 30 - 10 * g, 50, 0.22); turn('Head', (0, 0, 1), 6 * math.sin(t * 0.9)); fingers(15)
def receive(t):        # both arms forward to take a bag
    stand_idle(t); k = min(1.0, t / 0.6)
    for s, sg in (('Left', 1), ('Right', -1)): arm_(s, sg, 10 + 45 * k, 35, 0.14)
    fingers(45)
def ride(t):           # astride a motorbike: knees forward and out, leaning in, hands on the bars
    reset(); b = math.sin(t * 2 * math.pi / 2.4)
    for s, sg in (('Left', 1), ('Right', -1)): aim(f'{s}UpLeg', (sg * 0.35, -0.82, -0.45)); aim(f'{s}Leg', (sg * 0.12, -0.05, -1.0)); aim(f'{s}Foot', (sg * 0.05, -0.9, -0.35))
    torso(lean=16.0, breath=0.5 * b, look=-6.0)
    for s, sg in (('Left', 1), ('Right', -1)): arm_(s, sg, 62, 18, 0.26)
    fingers(70)
clip('Ride', 48, ride, 2);
clip('Idle', 86, stand_idle, 2); clip('Eat', 38, eat, 2); clip('PhoneCall', 60, phone_call, 2); clip('TalkStand', 36, talk_stand, 2); clip('Receive', 24, receive, 2); clip('Walk', 25, lambda t: walk(t, 26 / 24)); clip('Run', 16, lambda t: run(t, 16 / 24))
clip('Air', 19, air, 2); clip('Wave', 48, stand_wave, 2)

# floor the feet: origin between the feet in the Idle pose
arm.animation_data.action = None; stand_idle(0.0)
toe = min((arm.matrix_world @ pbs[n].head).z for n in ('LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot'))
heel = min((arm.matrix_world @ pbs[n].head).z for n in ('LeftFoot', 'RightFoot'))
arm.location.z -= (toe - 0.03)
reset(); arm.location.y = 0.0; upd()
hz = (arm.matrix_world @ arm.data.bones['Hips'].head_local).z
print('hips height', round(hz, 3), 'toe', round(toe, 3), 'heel', round(heel, 3))
if '--preview' in sys.argv:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 360, 480
    if not sc.world: sc.world = bpy.data.worlds.new('W')
    sc.world.color = (0.6, 0.6, 0.62)
    cd = bpy.data.cameras.new('PC'); cam = bpy.data.objects.new('PC', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (-2.6, -2.6, 1.1); cam.rotation_euler = (math.radians(86), 0, math.radians(-45))
    for name, fn, ts in (('Walk', walk, (0, 0.26, 0.52, 0.78)), ('Run', run, (0, 0.16, 0.33, 0.5)), ('Idle', stand_idle, (0,)), ('Air', air, (0,))):
        for k, t in enumerate(ts):
            fn(t); sc.render.filepath = str(OUT / f'pv_{name}_{k}.png'); bpy.ops.render.render(write_still=True)
    reset()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'avir_game.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=str(OUT / 'avir_game.glb'), export_format='GLB', export_skins=True, export_morph=True, export_morph_normal=False,
                          export_animations=True, export_animation_mode='ACTIONS', export_image_format='AUTO', export_extras=True)
bpy.ops.export_scene.gltf(filepath=str(OUT / 'avir_game_lite.glb'), export_format='GLB', export_skins=True, export_morph=False,
                          export_animations=True, export_animation_mode='ACTIONS', export_image_format='JPEG', export_image_quality=80, export_extras=False)
print('exported avir_game.glb + avir_game_lite.glb (no face shapes, JPEG textures: for phones)')
