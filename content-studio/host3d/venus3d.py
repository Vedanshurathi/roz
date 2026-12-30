import bpy, math, sys, os
A = sys.argv[sys.argv.index('--') + 1:]
OUT, SCENE = A[0], A[1]
W, H = 540, 960
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.fps = 24
sc.render.image_settings.file_format = 'PNG'
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    sc.render.engine = 'CYCLES'
if sc.render.engine == 'CYCLES':
    sc.cycles.samples = 14; sc.cycles.use_denoising = True
# world: deep space
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
wn = world.node_tree; wn.nodes.clear()
bg = wn.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (0.008, 0.01, 0.028, 1); bg.inputs[1].default_value = 0.12
wo = wn.nodes.new('ShaderNodeOutputWorld'); wn.links.new(bg.outputs[0], wo.inputs[0])
# stars dome
bpy.ops.mesh.primitive_uv_sphere_add(radius=200, segments=32, ring_count=16)
dome = bpy.context.object; dome.name = 'Stars'
for p in dome.data.polygons: p.use_smooth = True
sm = bpy.data.materials.new('stars'); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.clear()
tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 320; tex.inputs['Detail'].default_value = 2
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.74; cr.color_ramp.elements[1].position = 0.78
cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.6
mo = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tex.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], mo.inputs[0])
dome.data.materials.append(sm)


def venus_mat():
    m = bpy.data.materials.new('venus'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    coord = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 0.22, 1.0)
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.4; n1.inputs['Detail'].default_value = 9; n1.inputs['Roughness'].default_value = 0.72
    nt.links.new(coord.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], n1.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.30; cr.color_ramp.elements[0].color = (0.42, 0.26, 0.09, 1)
    cr.color_ramp.elements[1].position = 0.80; cr.color_ramp.elements[1].color = (0.95, 0.84, 0.55, 1)
    mid = cr.color_ramp.elements.new(0.55); mid.color = (0.80, 0.60, 0.30, 1)
    nt.links.new(n1.outputs['Fac'], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.95
    nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], o.inputs[0])
    return m


def atmo_mat():
    m = bpy.data.materials.new('atmo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.99, 0.86, 0.5, 1); em.inputs[1].default_value = 1.3
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Fresnel'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs[0])
    try: m.blend_method = 'BLEND'
    except Exception: pass
    return m


def make_venus(loc=(0, 0, 0), r=2.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=64, ring_count=48, location=loc)
    v = bpy.context.object; v.name = 'Venus'
    for p in v.data.polygons: p.use_smooth = True
    v.data.materials.append(venus_mat())
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 1.06, segments=48, ring_count=32, location=loc)
    a = bpy.context.object; a.name = 'Atmo'
    for p in a.data.polygons: p.use_smooth = True
    a.data.materials.append(atmo_mat())
    return v, a


sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.4; sun.color = (1.0, 0.95, 0.86)
so = bpy.data.objects.new('Sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(90), 0, math.radians(52))
cam_d = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cam_d); sc.collection.objects.link(cam); sc.camera = cam


def render_anim(n0, n1):
    os.makedirs(OUT, exist_ok=True)
    sc.frame_start = n0; sc.frame_end = n1; sc.render.filepath = OUT + '/f'
    bpy.ops.render.render(animation=True)


if SCENE == 'spin':
    v, a = make_venus((0, 0, 0), 2.3)
    cam.location = (0.35, -10.6, 0.5); cam.rotation_euler = (math.radians(90.5), 0, math.radians(1.6)); cam_d.lens = 52
    for f in range(0, 145):
        ang = math.radians(f * 0.9)
        for ob in (v, a): ob.rotation_euler = (math.radians(177), 0, ang); ob.keyframe_insert('rotation_euler', frame=f)
    render_anim(0, 120)
elif SCENE == 'orbit':
    v, a = make_venus((5.5, 0, 0), 0.8)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.7, location=(0, 0, 0)); s = bpy.context.object; s.name = 'SunBall'
    for p in s.data.polygons: p.use_smooth = True
    sb = bpy.data.materials.new('sunm'); sb.use_nodes = True; nt = sb.node_tree; nt.nodes.clear()
    e2 = nt.nodes.new('ShaderNodeEmission'); e2.inputs[0].default_value = (1.0, 0.72, 0.28, 1); e2.inputs[1].default_value = 7; o2 = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e2.outputs[0], o2.inputs[0]); s.data.materials.append(sb)
    cam.location = (0, -0.2, 15); cam.rotation_euler = (0, 0, 0); cam_d.lens = 40
    for f in range(0, 121):
        ang = math.radians(f * 3.0); v.location = (math.cos(ang) * 5.5, math.sin(ang) * 5.5, 0); v.keyframe_insert('location', frame=f)
        for ob in (v, a): ob.location = (math.cos(ang) * 5.5, math.sin(ang) * 5.5, 0); ob.keyframe_insert('location', frame=f)
    render_anim(0, 120)
elif SCENE == 'retro':
    v, a = make_venus((0, 0, 0), 2.3)
    cam.location = (0, -7.0, 1.4); cam.rotation_euler = (math.radians(79), 0, 0); cam_d.lens = 50
    for f in range(0, 121):
        ang = -math.radians(f * 1.5)
        for ob in (v, a): ob.rotation_euler = (math.radians(177), 0, ang); ob.keyframe_insert('rotation_euler', frame=f)
    render_anim(0, 120)
print('VENUS_DONE', SCENE, sc.render.engine)
