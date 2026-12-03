# "Why your knuckles crack" - pro man + cut-away finger joint, 24 fps, Zack-D look (daylight sky, push-ins).
# usage: python scenek.py -- pro.blend OUTDIR MODE(none|t1,t2..|anim:F0-F1) SAMPLES PCT
import bpy, sys, math, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); OUT = A[1]; MODE = A[2]; SAMPLES = int(A[3]); PCT = int(A[4])
bpy.ops.file.find_missing_files(directory=os.path.expanduser('~/mh/data'))
sc = bpy.context.scene; FPS = 24; sc.render.fps = FPS
END = 25.6; sc.frame_start = 1; sc.frame_end = int(END * FPS)
def F(t): return int(round(t * FPS)) + 1
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; pb = rig.pose.bones
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def mat(n, col, rough=.5, alpha=1, emit=0, sss=0):
    m = bpy.data.materials.new(n); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Alpha'].default_value = alpha
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.3, .15, .1)
    if emit: b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = emit
    return m
def obj(kind, name, loc, scale, m, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(location=loc, **kw); o = bpy.context.active_object
    o.name = name; o.scale = scale; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def key(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)

# ---------------------------------------------------------------- pose: right fist raised in front of chest
def aim(bn, d, f):
    bone = rig.data.bones[bn]; p = pb[bn]; p.rotation_mode = 'QUATERNION'
    # parent's posed world matrix so chained bones aim in world space
    bpy.context.view_layer.update()
    par = p.parent
    if par:
        parW = rig.matrix_world.to_3x3() @ par.matrix.to_3x3()
        restRel = bone.parent.matrix_local.to_3x3().inverted() @ bone.matrix_local.to_3x3()
        restW = parW @ restRel
    else:
        restW = rig.matrix_world.to_3x3() @ bone.matrix_local.to_3x3()
    cur = (restW @ Vector((0, 1, 0))).normalized(); rw = cur.rotation_difference(Vector(d).normalized()).to_matrix()
    p.rotation_quaternion = (restW.inverted() @ rw @ restW).to_quaternion(); p.keyframe_insert('rotation_quaternion', frame=f)
CURL = float(os.environ.get('CURL', '70'))
def fist(f, c=1.0):
    for i in range(2, 6):
        for j in range(1, 4):
            bn = f'finger{i}-{j}.R'
            if bn in pb: pb[bn].rotation_mode = 'XYZ'; pb[bn].rotation_euler = (math.radians(CURL * c), 0, 0); pb[bn].keyframe_insert('rotation_euler', frame=f)
for s, sx in (('L', 1),):
    aim(f'upperarm01.{s}', (sx * .18, -.06, -1), 1)
UA = (-.25, -.45, -1); LA = (.55, -.75, .55)
aim('upperarm01.R', UA, 1); aim('lowerarm01.R', LA, 1); fist(1, 1)
# shot 4 (21.9+): tries again, fist squeeze, nothing
fist(F(21.9), 1); fist(F(22.9), .75); fist(F(23.4), 1.05); fist(F(24.0), .8); fist(F(24.6), 1.05)
# body set: blue-sky daylight, man at origin facing -y
w = bpy.data.worlds.new('w'); sc.world = w; nt = w.node_tree
bg = nt.nodes['Background']; grad = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping'); ramp = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value = (0, math.radians(-90), 0)
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], grad.inputs[0])
nt.links.new(grad.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs['Color'], bg.inputs[0])
ramp.color_ramp.elements[0].color = (*lin('#bfe0ff'), 1); ramp.color_ramp.elements[1].color = (*lin('#2f7fe0'), 1)
bg.inputs[1].default_value = 1.0
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4; sun.angle = math.radians(5); sun.color = lin('#fff1dc')
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-35))

# ---------------------------------------------------------------- cut-away finger joint (at x=20)
J = Vector((20, 0, 1))
BONE = mat('bone', '#efe6cf', .45, sss=.15); CART = mat('cart', '#cfe6f2', .25)
CAPS = mat('caps', '#3fa2ff', .1, alpha=.5); SKIN = mat('skinx', '#e07f68', .4, alpha=.3, sss=.3)
BUB = mat('bub', '#ffffff', .05, alpha=.85, emit=1.2)
for m_ in (CAPS, SKIN, BUB): m_.blend_method = 'BLEND' if hasattr(m_, 'blend_method') else None
skin = obj('cylinder', 'skin', J, (.42, .42, 1.8), SKIN, rotation=(0, math.radians(90), 0), vertices=64); skin.modifiers.new('s','SUBSURF').levels=2
ga = bpy.data.objects.new('boneA', None); sc.collection.objects.link(ga); ga.location = J
gb = bpy.data.objects.new('boneB', None); sc.collection.objects.link(gb); gb.location = J
a1 = obj('cylinder', 'a_shaft', J + Vector((-.75, 0, 0)), (.13, .13, .62), BONE, rotation=(0, math.radians(90), 0), vertices=48)
a2 = obj('uv_sphere', 'a_head', J + Vector((-.17, 0, 0)), (.2, .19, .19), BONE, segments=48, ring_count=24)
a3 = obj('uv_sphere', 'a_cart', J + Vector((-.155, 0, 0)), (.2, .19, .19), CART, segments=48, ring_count=24)
b1 = obj('cylinder', 'b_shaft', J + Vector((.72, 0, 0)), (.12, .12, .6), BONE, rotation=(0, math.radians(90), 0), vertices=48)
b2 = obj('cylinder', 'b_base', J + Vector((.12, 0, 0)), (.19, .19, .06), CART, rotation=(0, math.radians(90), 0), vertices=48)
for o in (a1, a2, a3): o.parent = ga; o.location -= J
for o in (b1, b2): o.parent = gb; o.location -= J
caps = obj('uv_sphere', 'capsule', J, (.3, .27, .27), CAPS, segments=48, ring_count=24)
bub = obj('uv_sphere', 'bubble', J + Vector((-.01, -.03, .02)), (.001, .001, .001), BUB, segments=32, ring_count=16)
# joint motion: pull apart 6.8-10.5, pop at 16.4 (snap), bubble shrinks 17.6-21.9
key(gb, 'location', F(6.8), J); key(gb, 'location', F(10.5), J + Vector((.1, 0, 0)))
key(gb, 'location', F(16.3), J + Vector((.11, 0, 0))); key(gb, 'location', F(16.45), J + Vector((.17, 0, 0)))
key(gb, 'location', F(17.0), J + Vector((.15, 0, 0)))
key(caps, 'scale', F(6.8), (.3, .27, .27)); key(caps, 'scale', F(10.5), (.36, .26, .26)); key(caps, 'scale', F(16.3), (.36, .26, .26))
key(caps, 'scale', F(16.45), (.4, .25, .25)); key(caps, 'scale', F(17.0), (.39, .255, .255))
caps.location = J; key(caps, 'location', F(6.8), J); key(caps, 'location', F(10.5), J + Vector((.05, 0, 0)))
key(caps, 'location', F(16.45), J + Vector((.08, 0, 0)))
bub.location = J + Vector((.0, -.03, .02)); bub.keyframe_insert('location', frame=F(12.4))
key(bub, 'scale', F(12.38), (.001, .001, .001)); key(bub, 'scale', F(12.75), (.1, .1, .1)); key(bub, 'scale', F(13.0), (.085, .085, .085))
key(bub, 'scale', F(16.3), (.085, .085, .085)); key(bub, 'scale', F(16.45), (.13, .12, .12)); key(bub, 'scale', F(16.8), (.115, .11, .11))
bub.location = J + Vector((.08, -.03, .02)); bub.keyframe_insert('location', frame=F(16.45))
key(bub, 'scale', F(17.6), (.115, .11, .11)); key(bub, 'scale', F(21.9), (.02, .02, .02))
# "20 MIN" timer text 18.4-21.9
TXT = mat('txt', '#ffffff', .4, emit=2)
bpy.ops.object.text_add(location=J + Vector((0, .1, .62)), rotation=(math.radians(90), 0, 0))
tm = bpy.context.active_object; tm.data.body = '20 MIN'; tm.data.align_x = 'CENTER'; tm.data.size = .16; tm.data.extrude = .01
tm.data.materials.append(TXT)
tm.hide_render = True; tm.keyframe_insert('hide_render', frame=1); tm.hide_render = False; tm.keyframe_insert('hide_render', frame=F(19.3))
tm.hide_render = True; tm.keyframe_insert('hide_render', frame=F(21.9))

# ---------------------------------------------------------------- camera
cam = bpy.data.cameras.new('c'); cam.lens = 50; cam.sensor_width = 36
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
look = bpy.data.objects.new('look', None); sc.collection.objects.link(look)
c = co.constraints.new('TRACK_TO'); c.target = look; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cam.dof.use_dof = True; cam.dof.focus_object = look; cam.dof.aperture_fstop = 4
bpy.context.view_layer.update()
hand = rig.matrix_world @ pb['wrist.R'].head
print('HAND', hand)
H = Vector(hand); HF = H + Vector((.0, -.02, .0))
SHOTS = [  # t0, t1, cam from, cam to, look from, look to
    (0.0, 3.0, (.25, -2.0, 1.45), HF + Vector((.08, -.55, .06)), (0, 0, 1.35), HF),
    (3.0, 17.6, J + Vector((-.25, -3.0, .35)), J + Vector((.02, -1.25, .06)), J + Vector((-.05, 0, 0)), J + Vector((.04, 0, 0))),
    (17.6, 21.9, J + Vector((.1, -1.35, .3)), J + Vector((.06, -1.05, .2)), J + Vector((.05, 0, .1)), J + Vector((.06, 0, .1))),
    (21.9, END, HF + Vector((-.25, -.75, .25)), HF + Vector((-.1, -.5, .12)), HF + Vector((0, 0, .1)), HF + Vector((0, 0, .08))),
]
for t0, t1, a, b, la, lb in SHOTS:
    for f, p, q in ((F(t0), a, la), (F(t1) - 1, b, lb)):
        co.location = p; co.keyframe_insert('location', frame=f); look.location = q; look.keyframe_insert('location', frame=f)
def fcs(idb):
    ad = idb.animation_data
    try: return list(ad.action.fcurves)
    except AttributeError: return [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
for o in (co, look):
    for fc in fcs(o):
        for i, kp in enumerate(fc.keyframe_points):
            kp.interpolation = 'BEZIER' if i % 2 == 0 else 'CONSTANT'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05; sc.render.use_persistent_data = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
if MODE == 'none':
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/scene.blend')
elif MODE.startswith('anim:'):
    a, b = MODE[5:].split('-'); sc.frame_start = int(a); sc.frame_end = int(b)
    sc.render.filepath = OUT + '/f_'; bpy.ops.render.render(animation=True)
else:
    for t in MODE.split(','):
        sc.frame_set(F(float(t))); sc.render.filepath = f'{OUT}/s_{t}.jpg'; bpy.ops.render.render(write_still=True)
