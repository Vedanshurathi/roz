"""Render a 1080p thumbnail plate from a baked tour scene: new camera framed on Avir's head, original camera (dist 0), or an RGBA cutout of Avir (cut).
  blender-python: python3 tour_hero_still.py <scene.blend> <frame> <dist> <side> <up> <lens> <out.png> [samples] [width] [lookdown] [cut]"""
# python3 hero.py blend frame dist side up lens out [samples] [w] [lookdown]
import bpy, sys, time
from mathutils import Vector
blend, f, dist, side, up, lens, out = sys.argv[1], int(sys.argv[2]), *map(float, sys.argv[3:7]), sys.argv[7]
samples = int(sys.argv[8]) if len(sys.argv) > 8 else 48; W = int(sys.argv[9]) if len(sys.argv) > 9 else 1920
lookdown = float(sys.argv[10]) if len(sys.argv) > 10 else 0.12
bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene; sc.frame_set(f)
arm = bpy.data.objects['AvatarRoot']; head = arm.matrix_world @ arm.pose.bones['Head'].head
oc = sc.camera.matrix_world.translation.copy()
fwd = (oc - head); fwd.z = 0; fwd.normalize(); right = fwd.cross(Vector((0, 0, 1)))
pos = head + fwd * dist + right * side + Vector((0, 0, up))
CUT = 'cut' in sys.argv
if CUT:
    def in_av(o):
        while o:
            if o.name == 'AvatarRoot': return True
            o = o.parent
        return False
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE', 'FONT') and not in_av(o): o.is_holdout = True
    sc.render.film_transparent = True
if dist <= 0:
    sc.render.resolution_x = W; sc.render.resolution_y = W * 9 // 16; sc.cycles.samples = samples; sc.render.filepath = out
    bpy.ops.render.render(write_still=True); print('done', out); sys.exit(0)
cd = bpy.data.cameras.new('ThumbCam'); cd.lens = lens; cd.clip_start = 0.05
cam = bpy.data.objects.new('ThumbCam', cd); sc.collection.objects.link(cam); cam.location = pos
tgt = head + right * side * 0.55 - Vector((0, 0, lookdown))
cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
sc.render.resolution_x = W; sc.render.resolution_y = W * 9 // 16; sc.render.resolution_percentage = 100
sc.cycles.samples = samples; sc.render.filepath = out; t = time.time()
bpy.ops.render.render(write_still=True); print('done', out, round(time.time() - t, 1))
