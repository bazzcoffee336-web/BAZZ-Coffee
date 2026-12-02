# Studio + animation for the 3D girl.  usage: python scene.py -- girl.blend OUTDIR MODE(frames list|anim) SAMPLES [SCALE%]
import bpy, sys, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); OUT = A[1]; MODE = A[2]; SAMPLES = int(A[3]); PCT = int(A[4]) if len(A) > 4 else 100
sc = bpy.context.scene
rig = bpy.data.objects['Human.rig']; body = bpy.data.objects['Human']
random.seed(5)
FPS = 30; sc.render.fps = FPS
def F(s): return int(round(s * FPS)) + 1
END = 10.5; sc.frame_start = 1; sc.frame_end = F(END) - 1

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def mat(n, col, rough=.3, metal=0, trans=0, coat=0, emit=0, sss=0):
    m = bpy.data.materials.new(n); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['Coat Weight'].default_value = coat
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = .01
    if emit: b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = emit
    return m
def obj(): return bpy.context.active_object
def smooth(o, sub=2):
    bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = sub; m.render_levels = sub
NAVY = mat('navy', '#041a3d', .6); GOLD = mat('gold', '#e2b06e', .18, 1); CREAM = mat('cream', '#f5efe6', .25, coat=.6)
BLUE = mat('blue', '#7fb2d9', .08, trans=.6, coat=1); FOAM = mat('foam', '#ffffff', .45, sss=.6)
GEL = mat('gel', '#cfe6f5', .05, trans=.7, coat=1); CREAMY = mat('creamy', '#fbf6ee', .35, sss=.5)
SPARK = mat('spark', '#ffd79a', .2, emit=5)

# ---------------------------------------------------------------- set: cyclorama, counter, props
N = 40
verts = [(-4, -5, 0), (4, -5, 0)] + [(x, .9 + math.sin(i / N * math.pi / 2) * 1.2, 1.2 - math.cos(i / N * math.pi / 2) * 1.2) for i in range(N + 1) for x in (-4, 4)] + [(-4, 2.1, 5), (4, 2.1, 5)]
faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(verts) // 2 - 1)]
me = bpy.data.meshes.new('cyc'); me.from_pydata(verts, [], faces); cy = bpy.data.objects.new('cyc', me); sc.collection.objects.link(cy); cy.data.materials.append(NAVY)
for p in me.polygons: p.use_smooth = True
CT = 0.86; CY0, CY1 = -0.17, -0.62
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (CY0 + CY1) / 2, CT / 2 - .015)); ct = obj(); ct.scale = (1.8, CY0 - CY1, CT - .03)
bpy.ops.object.transform_apply(scale=True); ct.data.materials.append(mat('lacq', '#0a1f45', .22, coat=1))
bv = ct.modifiers.new('bv', 'BEVEL'); bv.width = .02; bv.segments = 5; bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, CY1 - .004, CT - .06)); tr = obj(); tr.scale = (1.8, .01, .018); tr.data.materials.append(GOLD)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (CY0 + CY1) / 2 - .01, CT - .015)); tp = obj(); tp.scale = (1.82, CY0 - CY1 + .03, .03)
bpy.ops.object.transform_apply(scale=True); tp.data.materials.append(mat('marble', '#e9e3da', .2, coat=1))
bv = tp.modifiers.new('bv', 'BEVEL'); bv.width = .008; bv.segments = 4; bpy.ops.object.shade_smooth()

# cleanser pump bottle (her right side = -x)
BX, BY = -0.20, -0.33
bot = bpy.data.objects.new('bottle', None); sc.collection.objects.link(bot); bot.location = (BX, BY, CT)
bpy.ops.mesh.primitive_cylinder_add(radius=.042, depth=.16, vertices=64, location=(0, 0, .08)); bb = obj(); bb.parent = bot; bb.data.materials.append(BLUE); smooth(bb, 1)
b1 = bb.modifiers.new('bv', 'BEVEL'); b1.width = .015; b1.segments = 6; bb.modifiers.move(1, 0)
bpy.ops.mesh.primitive_cylinder_add(radius=.0425, depth=.055, vertices=64, location=(0, 0, .075)); lb = obj(); lb.parent = bot; lb.data.materials.append(CREAM); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.019, depth=.022, vertices=48, location=(0, 0, .171)); o = obj(); o.parent = bot; o.data.materials.append(GOLD); bpy.ops.object.shade_smooth()
pump = bpy.data.objects.new('pump', None); sc.collection.objects.link(pump); pump.parent = bot; pump.location = (0, 0, .182)
bpy.ops.mesh.primitive_cylinder_add(radius=.006, depth=.04, location=(0, 0, .02)); o = obj(); o.parent = pump; o.data.materials.append(GOLD)
bpy.ops.mesh.primitive_cylinder_add(radius=.016, depth=.013, vertices=48, location=(0, 0, .042)); o = obj(); o.parent = pump; o.data.materials.append(GOLD); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.005, depth=.045, location=(.026, 0, .044), rotation=(0, math.radians(90), 0)); o = obj(); o.parent = pump; o.data.materials.append(GOLD)
PUMP_TOP = Vector((BX, BY, CT + .182 + .049)); NOZZLE = Vector((BX + .05, BY, CT + .182 + .044))

# moisturiser jar (her left side = +x), open, lid lying beside it
JX, JY = 0.21, -0.32
jar = bpy.data.objects.new('jar', None); sc.collection.objects.link(jar); jar.location = (JX, JY, CT)
bpy.ops.mesh.primitive_cylinder_add(radius=.048, depth=.05, vertices=96, location=(0, 0, .025)); jb = obj(); jb.parent = jar; jb.data.materials.append(CREAM); smooth(jb, 1)
b2 = jb.modifiers.new('bv', 'BEVEL'); b2.width = .01; b2.segments = 6; jb.modifiers.move(1, 0)
bpy.ops.mesh.primitive_cylinder_add(radius=.0485, depth=.012, vertices=96, location=(0, 0, .044)); o = obj(); o.parent = jar; o.data.materials.append(GOLD); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=.042, location=(0, 0, .046)); o = obj(); o.scale = (1, 1, .18); o.parent = jar; o.data.materials.append(CREAMY); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=.016, vertices=96, location=(JX + .1, JY + .02, CT + .008)); lo = obj(); lo.data.materials.append(GOLD)
b3 = lo.modifiers.new('bv', 'BEVEL'); b3.width = .004; b3.segments = 4; bpy.ops.object.shade_smooth()
# small decor: a gold-capped serum bottle far right & a rolled towel for depth
bpy.ops.mesh.primitive_cylinder_add(radius=.022, depth=.11, vertices=48, location=(.42, -.42, CT + .055)); o = obj(); o.data.materials.append(mat('amber', '#c98b4a', .08, trans=.7, coat=1)); smooth(o, 1)
bpy.ops.mesh.primitive_cylinder_add(radius=.012, depth=.03, vertices=32, location=(.42, -.42, CT + .125)); o = obj(); o.data.materials.append(GOLD)
bpy.ops.mesh.primitive_torus_add(major_radius=.05, minor_radius=.035, location=(-.45, -.45, CT + .035), rotation=(math.radians(90), 0, math.radians(20))); o = obj(); o.scale = (1, 1, 2.4)
o.data.materials.append(mat('towel', '#f3e6da', .9, sss=.2)); bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- rig controls
pb = rig.pose.bones
def mw(bn): return rig.matrix_world @ pb[bn].matrix
def rest(bn): return rig.matrix_world @ rig.data.bones[bn].matrix_local
def K(o, f, **kw):
    for k, v in kw.items(): setattr(o, k, v); o.keyframe_insert(k, frame=f)
def KB(bn, f, rot=None):
    b = pb[bn]
    if rot is not None: b.rotation_euler = rot
    b.keyframe_insert('rotation_euler', frame=f)

# twist bones only twist
for s in 'LR':
    for bn in (f'upperarm02.{s}', f'lowerarm02.{s}'):
        pb[bn].lock_ik_x = pb[bn].lock_ik_z = True
    pb[f'lowerarm01.{s}'].ik_stiffness_y = .9

ctrl = {}
for s, sx in (('L', 1), ('R', -1)):
    t = bpy.data.objects.new('ik_' + s, None); sc.collection.objects.link(t); t.rotation_mode = 'QUATERNION'
    pole = bpy.data.objects.new('pole_' + s, None); sc.collection.objects.link(pole); pole.location = (sx * .45, .25, .85)
    c = pb[f'lowerarm02.{s}'].constraints.new('IK'); c.target = t; c.chain_count = 4; c.pole_target = pole; c.pole_angle = math.radians(-90)
    c.use_tail = True
    cr = pb[f'wrist.{s}'].constraints.new('COPY_ROTATION'); cr.target = t
    ctrl[s] = (t, pole, c)
look = bpy.data.objects.new('look', None); sc.collection.objects.link(look)
for s in 'LR':
    c = pb[f'eye.{s}'].constraints.new('DAMPED_TRACK'); c.target = look; c.track_axis = 'TRACK_Y'

# hand geometry measured at rest (wrist-local)
def hand_info(s):
    W = rest(f'wrist.{s}'); Wi = W.inverted()
    wr = W.translation
    idx = rest(f'finger2-1.{s}').translation; pk = rest(f'finger5-1.{s}').translation
    th = rest(f'finger1-2.{s}').translation
    n = (idx - wr).cross(pk - wr).normalized()
    if n.dot(th - (idx + pk) / 2) < 0: n = -n          # palm side = thumb side of the knuckle plane
    mid = rest(f'finger3-1.{s}').translation
    hl = (Wi.to_3x3() @ (mid - wr)).normalized(); nl = (Wi.to_3x3() @ n).normalized()
    return hl, nl
HI = {s: hand_info(s) for s in 'LR'}
def frame(a, b):
    a = a.normalized(); b = (b - a * b.dot(a)).normalized(); c = a.cross(b)
    return Matrix((a, b, c)).transposed()
def hand_rot(s, fdir, ndir):
    hl, nl = HI[s]
    R = frame(Vector(fdir), Vector(ndir)) @ frame(hl, nl).transposed()
    return R
# finger poses: curl angles (rad) per finger [thumb, index, middle, ring, pinky] for joints 1..3
POSES = {
    'relax': [(.1, .2, .2), (.15, .25, .2), (.2, .3, .2), (.25, .35, .25), (.3, .4, .3)],
    'flat': [(0, .05, .05), (.02, .05, .05), (.02, .05, .05), (.02, .05, .05), (.02, .05, .05)],
    'tips': [(.1, .15, .1), (.12, .15, .1), (.12, .15, .1), (.15, .2, .12), (.2, .25, .15)],
    'pat': [(.15, .2, .15), (.25, .3, .2), (.25, .3, .2), (.35, .4, .25), (.4, .45, .3)],
    'cup': [(.2, .2, .1), (.35, .3, .2), (.35, .3, .2), (.4, .35, .2), (.45, .35, .2)],
    'grip': [(.3, .4, .3), (.6, .6, .4), (.65, .6, .4), (.7, .6, .4), (.75, .6, .4)],
    'point': [(.5, .6, .4), (0, .02, .02), (1.3, 1.3, .9), (1.35, 1.3, .9), (1.4, 1.3, .9)],
    'press': [(.15, .2, .15), (.1, .15, .1), (.15, .2, .15), (.2, .25, .15), (.25, .3, .2)],
}
CURL_SIGN = float(A[5]) if len(A) > 5 else 1.0
def set_fingers(s, pose, f):
    for fi, joints in enumerate(POSES[pose]):
        for j, ang in enumerate(joints):
            bn = f'finger{fi + 1}-{j + 1}.{s}'
            if bn in pb:
                pb[bn].rotation_euler = (CURL_SIGN * ang, 0, 0); pb[bn].keyframe_insert('rotation_euler', frame=f)

def pose_wrist_for_tip(s, tip_world, R, finger='finger3-3'):
    """wrist position so that the given fingertip (bone tail) lands on tip_world, given orientation R
    (uses the current finger pose)."""
    bpy.context.view_layer.update()
    W = mw(f'wrist.{s}'); tip = (rig.matrix_world @ pb[f'{finger}.{s}'].tail)
    local = W.inverted() @ tip
    return Vector(tip_world) - R @ local

def key_hand(s, f, pos, R, interp=None):
    t = ctrl[s][0]; t.location = pos; t.rotation_quaternion = R.to_quaternion()
    t.keyframe_insert('location', frame=f); t.keyframe_insert('rotation_quaternion', frame=f)

def palm_wrist(s, contact, R, lift=.013):
    hl, nl = HI[s]
    return Vector(contact) - (R @ hl) * .05 - (R @ nl) * lift

# face surface (rest) for contact points
dg = bpy.context.evaluated_depsgraph_get()
hm = body.evaluated_get(dg).to_mesh()
fbvh = BVHTree.FromPolygons([v.co.copy() for v in hm.vertices], [list(p.vertices) for p in hm.polygons])
def skin_pt(p):
    loc, n, _, _ = fbvh.find_nearest(Vector(p)); return loc, n
HEAD_REST_INV = rest('head').inverted()
def head_now(p_rest, f):
    sc.frame_set(f); return mw('head') @ HEAD_REST_INV @ Vector(p_rest)
def head_rot_now(f):
    sc.frame_set(f); return (mw('head') @ HEAD_REST_INV).to_3x3()

# ---------------------------------------------------------------- body / head animation (FK)
for bn in ('spine01', 'spine02', 'spine03', 'spine04', 'neck01', 'neck02', 'head', 'clavicle.L', 'clavicle.R'):
    pb[bn].rotation_euler = (0, 0, 0)
pb['head'].scale = (1.06, 1.06, 1.06)
def head(f, nod=0, tilt=0, turn=0):
    pb['head'].rotation_euler = (math.radians(nod), math.radians(turn), math.radians(tilt)); pb['head'].keyframe_insert('rotation_euler', frame=f)
def neck(f, nod=0, tilt=0, turn=0):
    pb['neck02'].rotation_euler = (math.radians(nod), math.radians(turn), math.radians(tilt)); pb['neck02'].keyframe_insert('rotation_euler', frame=f)
def lean(f, fwd=0, side=0, twist=0):
    for bn, w in (('spine03', .35), ('spine02', .35), ('spine01', .3)):
        pb[bn].rotation_euler = (math.radians(fwd * w), math.radians(twist * w), math.radians(side * w)); pb[bn].keyframe_insert('rotation_euler', frame=f)

# head: idle tilt, attentive while working, smile+nod at end
for t, n_, ti, tu in ((0, 0, 0, 0), (.45, 1, 6, -3), (1.0, 2, 3, 0), (1.5, 13, 0, -6), (2.3, 13, 0, -5), (2.8, 2, 0, 0),
                      (3.3, 3, -3, 0), (3.9, 3, 3, 2), (4.5, 3, -3, -2), (5.1, 3, 2, 0), (5.6, 2, 0, 0),
                      (6.0, 13, 0, 7), (6.7, 4, -4, 4), (7.4, 2, 3, 0), (7.8, 3, 0, 0),
                      (8.4, 3, 2, 0), (9.0, 2, 0, 0), (9.35, 0, 4, 0), (9.65, 7, 4, 0), (9.95, -1, 4, 0), (10.25, 5, 3, 0), (10.5, 1, 3, 0)):
    head(F(t), n_, ti, tu)
for t, fw, sd in ((0, 0, 0), (1.0, 0, 0), (1.5, 5, -3), (2.3, 5, -3), (2.8, 1, 0), (5.6, 1, 0), (6.1, 5, 3), (6.6, 2, 1), (7.6, 2, 1), (7.9, 4, 2), (8.2, 1, 0), (10.5, 1, 0)):
    lean(F(t), fw, sd)
# breathing on top (spine04 / clavicles), additive layer via spine04 only
for i in range(0, F(END) + 10, 10):
    tt = i / FPS; v = math.sin(tt * 2 * math.pi / 3.6)
    pb['spine04'].rotation_euler = (math.radians(-1.2 * v), 0, 0); pb['spine04'].keyframe_insert('rotation_euler', frame=i + 1)
    for s, sx in (('L', 1), ('R', -1)):
        pb[f'clavicle.{s}'].rotation_euler = (0, 0, math.radians(sx * 1.2 * v)); pb[f'clavicle.{s}'].keyframe_insert('rotation_euler', frame=i + 1)

# ---------------------------------------------------------------- shape keys (smile etc.)
kb = body.data.shape_keys.key_blocks
def SK(name, f, v):
    kb['x_' + name].value = v; kb['x_' + name].keyframe_insert('value', frame=f)
for t, sm, sl, br in ((0, .35, .1, 0), (1.0, .3, .1, 0), (2.8, .2, .1, .2), (3.2, .15, .45, .3), (5.2, .2, .45, .3), (5.7, .35, .1, 0),
                      (6.6, .75, .25, .3), (7.4, .6, .2, .1), (8.0, .4, .35, 0), (8.9, .45, .3, 0), (9.3, .85, .4, .25), (10.5, .85, .4, .2)):
    f = F(t); SK('mouth-corner-puller', f, sm); SK('mouth-upward-retraction', f, 0)
    SK('eye-left-slit', f, sl); SK('eye-right-slit', f, sl); SK('eyebrows-left-inner-up', f, br); SK('eyebrows-right-inner-up', f, br)

# gaze
CAMP = Vector((0, -2.05, 1.24))
for t, p in ((0, CAMP), (1.1, Vector((-.25, -1.0, 1.12))), (2.4, Vector((-.25, -1.0, 1.12))), (2.7, CAMP), (5.6, CAMP), (5.9, Vector((.25, -1.0, 1.12))),
             (6.4, Vector((.1, -1.0, 1.2))), (6.75, CAMP), (10.5, CAMP)):
    K(look, F(t), location=p)

# ---------------------------------------------------------------- hand keyframes
sc.frame_set(1)
HDOWN = Vector((0, 0, -1))
def rest_pose(s, f):
    sx = 1 if s == 'L' else -1
    R = hand_rot(s, Vector((sx * -.3, -1, -.15)), HDOWN)
    key_hand(s, f, palm_wrist(s, (sx * .17, -.215, CT + .004), R, .016), R); set_fingers(s, 'relax', f)

TIPOFF = {}
CONTACT = {'tips': ('finger3-2', 'head'), 'pat': ('finger3-3', 'tail')}
def tip_offset(s, pose):
    if (s, pose) not in TIPOFF:
        set_fingers(s, pose, 5000); sc.frame_set(5000)
        W = mw(f'wrist.{s}'); bn_, end_ = CONTACT[pose]; tipw = rig.matrix_world @ getattr(pb[f'{bn_}.{s}'], end_)
        TIPOFF[(s, pose)] = W.inverted() @ tipw
        for fi in range(1, 6):
            for j in range(1, 4):
                bn = f'finger{fi}-{j}.{s}'
                if bn in pb: pb[bn].keyframe_delete('rotation_euler', frame=5000)
    return TIPOFF[(s, pose)]
def tip_key(s, f, tip, fdir, ndir, pose):
    R = hand_rot(s, fdir, ndir)
    off = tip_offset(s, pose)
    set_fingers(s, pose, f)
    key_hand(s, f, Vector(tip) - R @ off, R)

# 0 - 1.0 idle on the counter
for t in (0, 1.0): rest_pose('L', F(t)); rest_pose('R', F(t))
rest_pose('L', F(.5)); rest_pose('R', F(.5))
# 1.0 - 2.4 right hand pumps, left hand cups under the nozzle
Rp = hand_rot('R', Vector((.25, -1, -.25)), HDOWN)
for t, dz in ((1.45, .02), (1.6, 0), (1.75, -.016), (1.95, 0), (2.1, -.016), (2.3, 0), (2.45, .03)):
    key_hand('R', F(t), palm_wrist('R', PUMP_TOP + Vector((0, 0, dz)), Rp, .012), Rp); set_fingers('R', 'press', F(t))
for t, dz in ((1.6, 0), (1.75, -.016), (1.95, 0), (2.1, -.016), (2.3, 0)):
    K(pump, F(t), location=(0, 0, .182 + dz))
Rc = hand_rot('L', Vector((-.35, -1, .1)), Vector((0, 0, 1)))
cup = NOZZLE + Vector((.02, -.01, -.075))
for t in (1.5, 2.35): key_hand('L', F(t), palm_wrist('L', cup, Rc, .012), Rc); set_fingers('L', 'cup', F(t))
rest_pose('L', F(1.0))
# 2.6 - 3.0 rub palms together at chest
RL = hand_rot('L', Vector((-.15, -.5, 1)), Vector((-1, -.1, 0))); RR = hand_rot('R', Vector((.15, -.5, 1)), Vector((1, -.1, 0)))
for i, t in enumerate((2.65, 2.8, 2.95)):
    dz = (.012 if i % 2 == 0 else -.012)
    key_hand('L', F(t), palm_wrist('L', (.006, -.25, 1.08 + dz), RL, .012), RL); set_fingers('L', 'flat', F(t))
    key_hand('R', F(t), palm_wrist('R', (-.006, -.25, 1.08 - dz), RR, .012), RR); set_fingers('R', 'flat', F(t))
# 3.1 - 5.3 palms rub the cheeks in gentle circles (positions follow the head)
for s, sx in (('L', 1), ('R', -1)):
    C0, Nc = skin_pt((sx * .066, -.108, 1.34))
    for k in range(0, 23):
        t = 3.15 + k * .095
        ang = sx * k * (2 * math.pi / 10) + (0 if s == 'L' else math.pi)
        f = F(t)
        up = Vector((0, 0, 1)); side = Nc.cross(up).normalized()
        p = C0 + (up * math.sin(ang) + side * math.cos(ang)) * .01
        p, n = skin_pt(p)
        Rh = head_rot_now(f)
        R = hand_rot(s, Rh @ Vector((sx * .7, .35, 1)), Rh @ -n)
        key_hand(s, f, palm_wrist(s, head_now(p + n * .004, f), R, .013), R); set_fingers(s, 'flat', f)
# 5.3 - 5.75 back to counter
for s in 'LR': rest_pose(s, F(5.75))
# 5.75 - 7.6 left hand picks the jar (side grip), presents it; right hand points at it
Rg = hand_rot('L', Vector((-.25, -1, -.2)), Vector((-1, .05, 0)))
grab = Vector((JX + .052, JY + .005, CT + .03))
key_hand('L', F(6.05), palm_wrist('L', grab + Vector((.02, 0, .03)), Rg, .012), Rg); set_fingers('L', 'relax', F(6.05))
key_hand('L', F(6.25), palm_wrist('L', grab, Rg, .012), Rg); set_fingers('L', 'grip', F(6.25))
PRES = Vector((.11, -.33, 1.04))
Rg2 = hand_rot('L', Vector((-.35, -1, .25)), Vector((-1, .1, .15)))
key_hand('L', F(6.8), palm_wrist('L', PRES, Rg2, .012), Rg2); set_fingers('L', 'grip', F(6.8))
key_hand('L', F(7.35), palm_wrist('L', PRES + Vector((0, -.01, .01)), Rg2, .012), Rg2); set_fingers('L', 'grip', F(7.35))
key_hand('L', F(7.85), palm_wrist('L', grab + Vector((0, 0, .004)), Rg, .012), Rg); set_fingers('L', 'grip', F(7.85))
key_hand('L', F(8.0), palm_wrist('L', grab + Vector((.025, 0, .02)), Rg, .012), Rg); set_fingers('L', 'relax', F(8.0))
rest_pose('R', F(6.3))
Rpt = hand_rot('R', Vector((.8, -.35, .05)), Vector((0, .2, -1)))
for t, dx in ((6.75, 0), (7.05, .012), (7.35, 0)):
    key_hand('R', F(t), palm_wrist('R', PRES + Vector((-.15 + dx, -.04, .005)), Rpt, .012), Rpt); set_fingers('R', 'point', F(t))
# 7.6 - 9.0 pat cream on both cheeks with fingertips
for s, sx in (('L', 1), ('R', -1)):
    C0, Nc = skin_pt((sx * .048, -.122, 1.37))
    t0 = 8.15 if s == 'L' else 7.85
    seq = [(t0 + i * .2, (.0075 if i % 2 else .03)) for i in range(7 if s == 'R' else 5)]
    for t, gap in seq:
        f = F(t); Rh = head_rot_now(f)
        p = C0 + Vector((0, 0, .004 * math.sin(t * 7)))
        p, n = skin_pt(p)
        tip_key(s, f, head_now(p + n * gap, f), Rh @ Vector((sx * .35, .3, 1)), Rh @ -n, 'pat')
# 9.2 - 10.5 hands back down, rest
for s in 'LR':
    rest_pose(s, F(9.45)); rest_pose(s, F(10.5))
rest_pose('L', F(5.75))

# pole targets: elbows out & down, a bit higher when hands at the face
for s, sx in (('L', 1), ('R', -1)):
    pole = ctrl[s][1]
    for t, p in ((0, (sx * .5, .3, .7)), (2.5, (sx * .5, .3, .7)), (3.0, (sx * .45, .15, .75)), (5.4, (sx * .45, .15, .75)), (5.9, (sx * .5, .3, .7)),
                 (7.7, (sx * .5, .3, .7)), (8.0, (sx * .45, .15, .75)), (9.1, (sx * .45, .15, .75)), (9.5, (sx * .5, .3, .7))):
        K(pole, F(t), location=p)

# ---------------------------------------------------------------- props driven by hands
# gel blob in the left palm, foam on cheeks, cream dots
def blob(name, m, r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0)); o = obj(); o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
gel = blob('gel', GEL, .012)
sc.frame_set(F(2.2))
cupc = mw('wrist.L') @ (Matrix.Translation(Vector()) @ Vector((0, 0, 0)))
gel.parent = rig; gel.parent_type = 'BONE'; gel.parent_bone = 'finger3-1.L'
gel.matrix_world = Matrix.Translation(palm_wrist('L', cup, Rc, .012) + (Rc @ HI['L'][0]) * .055 + (Rc @ HI['L'][1]) * .02)
K(gel, 1, scale=(0, 0, 0)); K(gel, F(1.65), scale=(0, 0, 0)); K(gel, F(1.85), scale=(.6, .6, .35)); K(gel, F(2.2), scale=(1, 1, .45)); K(gel, F(2.6), scale=(1, 1, .45)); K(gel, F(2.85), scale=(0, 0, 0))
fh = bpy.data.objects['follow_head']
foams = []; creams = []
for s, sx in (('L', 1), ('R', -1)):
    for i in range(14):
        a = random.uniform(0, 6.28); rr = random.uniform(0, .016)
        p, n = skin_pt((sx * .05 + math.cos(a) * rr * .8, -.125, 1.362 + math.sin(a) * rr))
        fo = blob('foam', FOAM, random.uniform(.003, .006)); fo.parent = fh; fo.location = p + n * .001
        st = 3.3 + random.uniform(0, 1.3)
        K(fo, 1, scale=(0, 0, 0)); K(fo, F(st), scale=(0, 0, 0)); K(fo, F(st + .4), scale=(1, 1, .6)); K(fo, F(5.25), scale=(1, 1, .6)); K(fo, F(5.6), scale=(0, 0, 0))
    p, n = skin_pt((sx * .048, -.122, 1.37))
    for i in range(3):
        cr = blob('cream', CREAMY, .0045 - i * .001); cr.parent = fh; cr.location = p + n * .0012 + Vector((sx * .006 * i, 0, -.004 * i))
        t0 = (7.85 if s == 'R' else 8.15) + .1
        K(cr, 1, scale=(0, 0, 0)); K(cr, F(t0), scale=(0, 0, 0)); K(cr, F(t0 + .1), scale=(1, 1, .5)); K(cr, F(t0 + .6), scale=(.6, .6, .3)); K(cr, F(t0 + 1.0), scale=(0, 0, 0))

# sparkles
sparks = []
for i in range(0):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=.003 + random.random() * .004, subdivisions=1, location=(random.uniform(-.8, .8), random.uniform(.5, 1.0), random.uniform(1.0, 1.9)))
    s_ = obj(); s_.data.materials.append(SPARK); sparks.append(s_)
for s_ in sparks:
    z0 = s_.location.z; ph = random.random() * 6
    for i in range(0, F(END) + 20, 20):
        t = i / FPS; s_.location.z = z0 + t * .02; s_.scale = [.3 + .7 * abs(math.sin(t * 2 + ph))] * 3
        s_.keyframe_insert('location', frame=i + 1); s_.keyframe_insert('scale', frame=i + 1)

# smooth interpolation everywhere
for ob in [rig, look, pump, gel] + [ctrl[s][0] for s in 'LR'] + [ctrl[s][1] for s in 'LR'] + [body.data.shape_keys]:
    ad = ob.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, 'fcurves', []):
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.easing = 'AUTO'

# jar follows the left hand while held: bake per frame
sc.frame_set(F(6.25)); Wg = mw('wrist.L'); jar_off = Wg.inverted() @ jar.matrix_world
for f in range(F(6.25), F(7.85) + 1):
    sc.frame_set(f); m = mw('wrist.L') @ jar_off
    jar.matrix_world = m; jar.keyframe_insert('location', frame=f); jar.keyframe_insert('rotation_euler', frame=f)
jar.location = (JX, JY, CT); jar.rotation_euler = (0, 0, 0)
jar.keyframe_insert('location', frame=F(6.25) - 1); jar.keyframe_insert('rotation_euler', frame=F(6.25) - 1)
sc.frame_set(F(7.85)); m = jar.matrix_world.copy()
for f in (F(7.85) + 1, F(END) + 1):
    jar.matrix_world = Matrix.Translation((JX, JY, CT)); jar.keyframe_insert('location', frame=f); jar.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- camera & lights
tg = bpy.data.objects.new('tg', None); sc.collection.objects.link(tg)
cam = bpy.data.cameras.new('c'); cam.lens = 82; cam.dof.use_dof = True; cam.dof.aperture_fstop = 2.8
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
c = co.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
foc = bpy.data.objects.new('focus', None); sc.collection.objects.link(foc); cam.dof.focus_object = foc
K(co, 1, location=(-.22, -2.3, 1.33)); K(co, F(5.5), location=(-.08, -2.18, 1.32)); K(co, F(END), location=(.04, -2.05, 1.31))
K(tg, 1, location=(0, -.1, 1.23)); K(tg, F(5.5), location=(0, -.12, 1.22)); K(tg, F(END), location=(0, -.12, 1.24))
K(foc, 1, location=(0, -.12, 1.35)); K(foc, F(5.7), location=(0, -.12, 1.33)); K(foc, F(6.6), location=(.08, -.3, 1.1)); K(foc, F(7.5), location=(.08, -.3, 1.1)); K(foc, F(8.0), location=(0, -.12, 1.35))
def L(loc, e, col, size, target=(0, -.1, 1.25)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = lin(col); l.size = size
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    t = bpy.data.objects.new('lt', None); sc.collection.objects.link(t); t.location = target
    c = o.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return l
L((-1.3, -1.9, 2.1), 80, '#fff1e2', 1.8)          # key: big soft box, front-left
L((.12, -1.75, 1.62), 26, '#fff6ee', 1.0, (0, -.1, 1.4))   # beauty dish by camera: eye catchlights
L((0, .55, 2.35), 70, '#ffe0bc', .7, (0, 0, 1.45))   # top-back hair light
L((1.5, -1.5, 1.4), 22, '#d7e6ff', 1.6)            # fill
L((.7, .9, 2.0), 175, '#ffd3a0', .7)               # warm rim / hair light
L((-.8, .9, 1.9), 140, '#ffd3a0', .6)              # second rim
L((0, -1.2, 2.6), 10, '#ffffff', 2.5, (0, -.35, CT))  # top soft on counter
L((0, 1.6, .6), 120, '#2a5aa8', 2.5, (0, 2, 1.2))  # backdrop glow
w = bpy.data.worlds.new('w'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#020c20'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x = 720; sc.render.resolution_y = 1280; sc.render.resolution_percentage = PCT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.35
sc.render.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUT + 'scene.blend')
if MODE == 'anim':
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = OUT + 'fr/'
    bpy.ops.render.render(animation=True)
elif MODE != 'none':
    for f in [int(x) for x in MODE.split(',')]:
        sc.frame_set(f); sc.render.filepath = OUT + f'st_{f:04d}.png'; bpy.ops.render.render(write_still=True)
