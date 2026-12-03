# "What happens if you stay awake for 3 days" - realistic man, bedroom set, 5 shots timed to the voice.
# usage: python scenez.py -- man.blend OUTDIR MODE(none|t1,t2..|anim:F0-F1) SAMPLES PCT
import bpy, sys, math
from mathutils import Vector, Euler
A = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); OUT = A[1]; MODE = A[2]; SAMPLES = int(A[3]); PCT = int(A[4])
sc = bpy.context.scene; FPS = 30; sc.render.fps = FPS
END = 22.2; sc.frame_start = 1; sc.frame_end = int(END * FPS)
def F(t): return int(round(t * FPS)) + 1
rig = bpy.data.objects['Human.rig']; body = bpy.data.objects['Human']
pb = rig.pose.bones
for b in pb: b.rotation_mode = 'XYZ'
kb = body.data.shape_keys.key_blocks if body.data.shape_keys else {}
print('KEYS', [k.name for k in kb])

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def mat(n, col, rough=.5, emit=0, metal=0):
    m = bpy.data.materials.new(n); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = emit
    return m
def box(name, loc, size, m, bev=.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if bev: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bev; bv.segments = 3
    return o

# ---------------------------------------------------------------- set: bedroom (man stands at origin, faces -y)
WALL = mat('wall', '#6f7d8c', .9); FLOOR = mat('floor', '#5a3f2c', .55); WOOD = mat('wood', '#3d2a1d', .5)
SHEET = mat('sheet', '#d9dde3', .85); PILLOW = mat('pillow', '#eef0f2', .85); BLANK = mat('blanket', '#34506e', .9)
box('floor', (0, 0, -.05), (10, 10, .1), FLOOR, 0)
box('backwall', (0, 1.6, 1.5), (10, .1, 3), WALL, 0)
box('leftwall', (-2.6, 0, 1.5), (.1, 10, 3), WALL, 0)
# window on left wall with night sky
box('winframe', (-2.54, .4, 1.55), (.04, 1.3, 1.1), WOOD, .005)
SKY = mat('sky', '#1b2e5a', 1, emit=1.5); box('winsky', (-2.51, .4, 1.55), (.02, 1.2, 1.0), SKY, 0)
# bed (behind-right of the man)
box('bedbase', (1.35, .6, .22), (1.5, 2.1, .44), WOOD)
box('mattress', (1.35, .6, .52), (1.42, 2.0, .2), SHEET, .04)
box('pillow', (1.35, 1.38, .67), (.9, .38, .12), PILLOW, .05)
box('blanket', (1.35, .25, .64), (1.46, 1.2, .06), BLANK, .03)
# nightstand + lamp
box('stand', (-.6, 1.3, .3), (.5, .4, .6), WOOD)
bpy.ops.mesh.primitive_cylinder_add(radius=.12, depth=.22, location=(-.6, 1.3, .79)); lampshade = bpy.context.active_object
LAMPM = mat('lampm', '#ffcf8a', .6, emit=0); lampshade.data.materials.append(LAMPM)
# wall clock: emissive digital panel with text
CLK = mat('clk', '#ff3b30', .4, emit=6)
box('clockbox', (.15, 1.53, 2.05), (.62, .05, .24), mat('clkb', '#111111', .3))
bpy.ops.object.text_add(location=(.15, 1.50, 1.99), rotation=(math.radians(90), 0, 0))
clk = bpy.context.active_object; clk.data.body = '3:00 AM'; clk.data.align_x = 'CENTER'; clk.data.size = .15
clk.data.materials.append(CLK)
# big "day" counter text (changes per shot) floating behind the man
DAYM = mat('daym', '#ffd23f', .4, emit=4)
def daytext(txt, loc, size=.32):
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.data.body = txt; o.data.align_x = 'CENTER'; o.data.size = size; o.data.extrude = .015
    o.data.materials.append(DAYM); return o
def vis(o, spans):  # spans: list of (t0,t1) visible
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
    for a, b in spans:
        o.hide_render = False; o.keyframe_insert('hide_render', frame=F(a))
        o.hide_render = True; o.keyframe_insert('hide_render', frame=F(b))
d1 = daytext('24 HOURS', (0, 1.45, 1.75)); vis(d1, [(3.1, 7.7)])
d2 = daytext('DAY 2', (0, 1.45, 1.85)); vis(d2, [(7.7, 14.6)])
# hallucination shadow figures
SHAD = mat('shad', '#05060a', 1)
figs = []
for i, (x, y) in enumerate([(-.5, 1.0), (.55, 1.1), (-.05, 1.4)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=.18, depth=1.5, location=(x, y, .75)); c = bpy.context.active_object; c.data.materials.append(SHAD)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.15, location=(x, y, 1.65)); hd = bpy.context.active_object; hd.data.materials.append(SHAD)
    e1 = bpy.data.objects.new('ge', None); sc.collection.objects.link(e1); e1.location = (x, y, 0); c.parent = e1; hd.parent = e1
    c.location = (0, 0, .75); hd.location = (0, 0, 1.65)
    figs.append(e1)
for i, e in enumerate(figs):
    e.scale = (1, 1, 0.001); e.keyframe_insert('scale', frame=F(15.0 + i * .5))
    e.scale = (1, 1, 1); e.keyframe_insert('scale', frame=F(15.4 + i * .5))
    e.keyframe_insert('scale', frame=F(17.9)); e.scale = (1, 1, 0.001); e.keyframe_insert('scale', frame=F(18.1))

# ---------------------------------------------------------------- acting
def R(bn, f, x=0, y=0, z=0):
    pb[bn].rotation_euler = (math.radians(x), math.radians(y), math.radians(z)); pb[bn].keyframe_insert('rotation_euler', frame=f)
def SK(n, f, v):
    k = kb.get('x_' + n)
    if k: k.value = v; k.keyframe_insert('value', frame=f)
from mathutils import Matrix
def arms_down(f):
    for s, sx in (('L', 1), ('R', -1)):
        bn = f'upperarm01.{s}'; bone = rig.data.bones[bn]; p = pb[bn]; p.rotation_mode = 'QUATERNION'
        restW = rig.matrix_world.to_3x3() @ bone.matrix_local.to_3x3()
        cur = (restW @ Vector((0, 1, 0))).normalized()
        tgt = Vector((sx * .18, -.06, -1)).normalized()
        rw = cur.rotation_difference(tgt).to_matrix()
        p.rotation_quaternion = (restW.inverted() @ rw @ restW).to_quaternion(); p.keyframe_insert('rotation_quaternion', frame=f)
def eyes(f, closed):
    for s in ('left', 'right'):
        SK(f'eye-{s}-closure', f, closed); SK(f'eye-{s}-slit', f, min(1, closed * 1.6))
def brows(f, up):
    for s in ('left', 'right'): SK(f'eyebrows-{s}-inner-up', f, up)
def head(f, nod=0, tilt=0, turn=0): R('head', f, nod, turn, tilt)
def lean(f, side=0, fwd=0):
    for bn, w in (('spine03', .3), ('spine02', .4), ('spine01', .3)): R(bn, f, fwd * w, 0, side * w)

for f in (1,): arms_down(f); eyes(f, 0); brows(f, 0); head(f); lean(f); SK('mouth-open', f, 0); SK('mouth-corner-puller', f, 0)
# S1 0-3.1 hook: wide eyes, tense brows, tiny breathing
brows(F(.2), .55); eyes(F(.2), 0)
for t in (0.0, 1.0, 2.0, 3.0): head(F(t), nod=-2 if int(t) % 2 else 1, tilt=1)
# S2 3.1-7.7 "legally drunk": sway, droopy eyes, head tilt
for i, t in enumerate([3.1, 3.9, 4.7, 5.5, 6.3, 7.1, 7.69]):
    s = 1 if i % 2 else -1
    lean(F(t), side=6 * s, fwd=4); head(F(t), nod=8, tilt=-9 * s); eyes(F(t), .45 + .1 * (i % 2)); brows(F(t), .1)
# S3 7.7-14.6 microsleeps: nod off, snap awake, stare
lean(F(7.7), 0, 2); head(F(7.7), nod=2); eyes(F(7.7), .3)
head(F(9.9), nod=4); eyes(F(9.9), .55)
head(F(10.9), nod=28); eyes(F(10.6), 1.0)                 # falls asleep on "microsleeps"
head(F(11.6), nod=-6); eyes(F(11.55), 1.0); eyes(F(11.7), 0); brows(F(11.7), .9)   # snaps awake
head(F(12.4), nod=0); brows(F(12.6), .2)
eyes(F(13.0), .1); head(F(13.4), nod=22); eyes(F(13.4), .08)   # head drops, eyes stay open (blank)
head(F(14.2), nod=20); head(F(14.5), nod=0)
# S4 14.6-18.1 hallucinations: look around, scared
eyes(F(14.6), 0); brows(F(14.6), 1); SK('mouth-open', F(14.6), .25)
head(F(15.2), turn=35, nod=-4); head(F(16.0), turn=-40, nod=-4); head(F(16.9), turn=20, nod=6); head(F(17.6), turn=-10)
lean(F(15.0), fwd=-4); lean(F(17.9), fwd=-4)
SK('mouth-open', F(17.9), .25)
# S5 18.1-22.2 sleep in bed (rig moved onto bed), then wake with a smile
eyes(F(18.05), 0)
rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
rig.keyframe_insert('location', frame=F(18.08)); rig.keyframe_insert('rotation_euler', frame=F(18.08))
rig.location = (1.35, -.2, 0.72); rig.rotation_euler = (math.radians(-90), 0, 0)
rig.keyframe_insert('location', frame=F(18.1)); rig.keyframe_insert('rotation_euler', frame=F(18.1))
for f in (F(18.1),):
    lean(f); head(f); eyes(f, 1); brows(f, 0); SK('mouth-open', f, 0); SK('mouth-corner-puller', f, 0)
eyes(F(20.3), 1); eyes(F(20.7), 0); SK('mouth-corner-puller', F(20.5), 0); SK('mouth-corner-puller', F(21.2), .6); brows(F(21.0), .3)
for o in (rig,):
    for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []):
        for kp in fc.keyframe_points:
            if fc.data_path in ('location', 'rotation_euler'): kp.interpolation = 'CONSTANT'
def const_all(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return
    try:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    except AttributeError:
        for l in ad.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# blanket over him in S5
bl = bpy.data.objects['blanket']; bl.location = (0, 0, 0); bl.keyframe_insert('location', frame=F(18.08))
bl.location = (0, -.15, .1); bl.keyframe_insert('location', frame=F(18.1)); const_all(bl)
for e in figs: pass

# ---------------------------------------------------------------- lights per shot (keyed energies, constant)
tgt = bpy.data.objects.new('ltg', None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 1.4)
def AL(name, loc, col, size, target=None):
    l = bpy.data.lights.new(name, 'AREA'); l.color = lin(col); l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    t = o.constraints.new('TRACK_TO'); t.target = target or tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    return l
screen = AL('screen', (0, -.7, 1.45), '#dfe8ff', .35)
key = AL('key', (-.9, -1.1, 1.9), '#ffd2a6', .9)     # laptop/phone glow on the face (night)
moon = AL('moon', (-2.3, .4, 1.8), '#7f9cff', 1.0)
lamp = AL('lamp', (-.6, 1.25, 1.05), '#ffb766', .25)
rim = AL('rim', (.9, 1.3, 2.2), '#c9d6ff', .8)
morn = AL('morning', (-2.3, .2, 1.6), '#ffd9a8', 1.4, target=None)
def EN(l, spans):
    l.energy = 0; l.keyframe_insert('energy', frame=1)
    for t, e in spans: l.energy = e; l.keyframe_insert('energy', frame=F(t))
EN(screen, [(0, 18), (3.1, 6), (7.7, 14), (14.6, 9), (18.1, 0)])
EN(key, [(0, 35), (3.1, 45), (7.7, 35), (14.6, 18), (18.1, 0)])
EN(moon, [(0, 60), (3.1, 70), (14.6, 40), (18.1, 0)])
EN(lamp, [(0, 12), (3.1, 25), (7.7, 18), (14.6, 4), (18.1, 0)])
EN(rim, [(0, 45), (3.1, 50), (14.6, 30), (18.1, 20)])
EN(morn, [(0, 0), (18.1, 160)])
SKY.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.5
skyc = SKY.node_tree.nodes['Principled BSDF'].inputs['Emission Color']
skyc.default_value = (*lin('#1b2e5a'), 1); skyc.keyframe_insert('default_value', frame=1)
skyc.default_value = (*lin('#ffe2b0'), 1); skyc.keyframe_insert('default_value', frame=F(18.1))
le = LAMPM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
le.default_value = 2; le.keyframe_insert('default_value', frame=1); le.default_value = 0; le.keyframe_insert('default_value', frame=F(18.1))
for idb in (key, screen, moon, lamp, rim, morn, SKY.node_tree, LAMPM.node_tree): const_all(idb)
w = bpy.data.worlds.new('w'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#0a0f1c'), 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .3

# ---------------------------------------------------------------- camera: one lens, one eased move per shot, hard cuts
cam = bpy.data.cameras.new('c'); cam.lens = 50; cam.sensor_width = 36
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
look = bpy.data.objects.new('look', None); sc.collection.objects.link(look)
c = co.constraints.new('TRACK_TO'); c.target = look; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cam.dof.use_dof = True; cam.dof.focus_object = look; cam.dof.aperture_fstop = 5.6
SHOTS = [  # t0, t1, cam from, cam to, look from, look to
    (0.0, 3.1, (.08, -.75, 1.42), (.05, -.55, 1.42), (0, -.04, 1.41), (0, -.04, 1.41)),
    (3.1, 7.7, (-.5, -2.7, 1.15), (.4, -2.5, 1.2), (0, 0, 1.0), (0, 0, 1.05)),
    (7.7, 14.6, (.35, -.95, 1.45), (.15, -.7, 1.43), (0, -.03, 1.38), (0, -.03, 1.36)),
    (14.6, 18.1, (1.0, -2.2, 1.6), (-.3, -2.4, 1.45), (0, .2, 1.25), (0, .2, 1.3)),
    (18.1, 22.2, (.55, .55, 1.75), (.75, .75, 1.55), (1.35, 1.25, .8), (1.35, 1.3, .82)),
]
for t0, t1, a, b, la, lb in SHOTS:
    for f, p, q in ((F(t0), a, la), (F(t1) - 1, b, lb)):
        co.location = p; co.keyframe_insert('location', frame=f); look.location = q; look.keyframe_insert('location', frame=f)
def set_interp(idb):
    ad = idb.animation_data
    def fcs():
        try: return list(ad.action.fcurves)
        except AttributeError: return [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs():
        kps = fc.keyframe_points
        for i, kp in enumerate(kps):
            kp.interpolation = 'BEZIER' if i % 2 == 0 else 'CONSTANT'; kp.easing = 'AUTO'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
set_interp(co); set_interp(look)
# rig: hard cut location (already constant via const on rig loc/rot only)
ad = rig.animation_data
try: fcl = list(ad.action.fcurves)
except AttributeError: fcl = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
for fc in fcl:
    if fc.data_path in ('location', 'rotation_euler'):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .05; sc.render.use_persistent_data = True
import os
if os.environ.get('ENG'): sc.render.engine = os.environ['ENG']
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
