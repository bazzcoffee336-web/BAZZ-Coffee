import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); OUT = a[1]; shots = a[2].split(',')
sc = bpy.context.scene
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
tg = bpy.data.objects.new('tg', None); sc.collection.objects.link(tg)
def L(loc, e, col, size):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = lin(col); l.size = size
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    t = o.constraints.new('TRACK_TO'); t.target = tg; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
L((-1.2, -1.6, 2.0), 120, '#fff1e4', 1.6)
L((1.4, -1.0, 1.5), 45, '#cfe0ff', 1.2)
L((0.4, 1.2, 2.0), 160, '#e2b06e', .8)
w = bpy.data.worlds.new('w'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#0b2247'), 1)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
c = co.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(a[3]) if len(a) > 3 else 16; sc.cycles.use_denoising = True
sc.render.resolution_x = 540; sc.render.resolution_y = 960
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
V = {'face': ((0.05, -0.55, 1.40), (0, -0.05, 1.39), 85), 'body': ((0.2, -2.6, 1.0), (0, 0, 0.82), 42),
     'half': ((0.1, -1.5, 1.2), (0, 0, 1.15), 45), 'side': ((-1.2, -1.0, 1.3), (0, 0, 1.2), 50),
     'back': ((0.6, 1.8, 1.3), (0, 0, 1.15), 45), 'fac3': ((-0.35, -0.5, 1.42), (0, -0.05, 1.39), 75)}
for s in shots:
    loc, t, lens = V[s]; co.location = loc; tg.location = t; cam.lens = lens
    sc.render.filepath = OUT + s + '.png'; bpy.ops.render.render(write_still=True)
