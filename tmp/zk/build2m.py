# Turns the MPFB human (human1.blend) into the finished character: skin, eyes, brows,
# lashes, curve hair, top and trousers.  Saves girl.blend.
import bpy, bmesh, sys, math, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

IN, OUT = sys.argv[sys.argv.index('--') + 1:][:2] if '--' in sys.argv else sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
rig = bpy.data.objects['Human.rig']
h = bpy.data.objects['Human']
random.seed(7); np.random.seed(7)

def lin(hx):
    hx = hx.lstrip('#'); c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

# ---------------------------------------------------------------- bake shape keys
bpy.context.view_layer.objects.active = h
for o in bpy.context.selected_objects: o.select_set(False)
h.select_set(True)
kb = h.data.shape_keys.key_blocks
nv = len(h.data.vertices)
def kco(k):
    a = np.zeros(nv * 3, dtype=np.float32); k.data.foreach_get('co', a); return a
basis = kco(kb['Basis'])
xdel = {k.name: kco(k) - basis for k in kb if k.name.startswith('x_')}
for k in kb:
    if k.name.startswith('x_'): k.value = 0
bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
mixed = np.zeros(nv * 3, dtype=np.float32); h.data.vertices.foreach_get('co', mixed)
h.shape_key_add(name='Basis', from_mix=False)
for n_, d_ in xdel.items():
    k = h.shape_key_add(name=n_, from_mix=False); k.data.foreach_set('co', mixed + d_); k.value = 0
print('expr keys', list(xdel))
h.active_shape_key_index = 0
me = h.data
vg = {g.name: g.index for g in h.vertex_groups}

def group_verts(name, thr=.5):
    i = vg[name]
    return [v.index for v in me.vertices if any(g.group == i and g.weight > thr for g in v.groups)]

# eyeball fit from helper geometry
eyes = {}
for side in ('l', 'r'):
    idx = group_verts(f'helper-{side}-eye')
    P = np.array([tuple(me.vertices[i].co) for i in idx])
    c = P.mean(0); r = np.linalg.norm(P - c, axis=1).mean()
    eyes[side] = (Vector(c), r)
    print('EYE', side, c, r)

# delete helper geometry (everything not in 'body')
body_i = vg['body']
bm = bmesh.new(); bm.from_mesh(me)
dl = bm.verts.layers.deform.active
kill = [v for v in bm.verts if v[dl].get(body_i, 0) < .5]
bmesh.ops.delete(bm, geom=kill, context='VERTS')
bm.to_mesh(me); bm.free()
for m in list(h.modifiers):
    if m.type == 'MASK': h.modifiers.remove(m)
me.update()
print('body verts', len(me.vertices))

# ---------------------------------------------------------------- skin
def principled(name):
    m = bpy.data.materials.new(name); return m, m.node_tree.nodes['Principled BSDF'], m.node_tree

# per-vertex colour attribute for lips / blush / nails
col = me.color_attributes.new('skinmask', 'FLOAT_COLOR', 'POINT')
lips_i, nails_i = vg['lips'], vg['fingernails']
cheekL = Vector((0.045, -0.115, 1.372)); cheekR = Vector((-0.045, -0.115, 1.372))
for v in me.vertices:
    lw = nw = 0
    for g in v.groups:
        if g.group == lips_i: lw = g.weight
        if g.group == nails_i: nw = g.weight
    d = min((v.co - cheekL).length, (v.co - cheekR).length)
    bl = 0.15 * max(0, 1 - d / 0.03) ** 1.5
    sw = 0
    for g in v.groups:
        if g.group == vg['scalp']: sw = max(sw, g.weight)
    c_ = v.co
    if (c_.z > 1.47 and c_.y > -0.1) or (c_.z > 1.42 and c_.y > -0.06) or (c_.z > 1.37 and c_.y > -0.03) or (c_.z > 1.33 and c_.y > 0.01): sw = 1
    col.data[v.index].color = (lw, bl, nw, sw)

skin, b, nt = principled('skin')
b.inputs['Base Color'].default_value = (*lin('#c48a6a'), 1)
b.inputs['Roughness'].default_value = .52
b.inputs['Subsurface Weight'].default_value = .35
b.inputs['Subsurface Radius'].default_value = (1.0, .42, .24)
b.inputs['Subsurface Scale'].default_value = .006
b.inputs['Specular IOR Level'].default_value = .4
b.inputs['Coat Weight'].default_value = .05
at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'skinmask'
sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(at.outputs['Color'], sp.inputs[0])
mx1 = nt.nodes.new('ShaderNodeMix'); mx1.data_type = 'RGBA'
mx1.inputs['A'].default_value = (*lin('#c98f6e'), 1); mx1.inputs['B'].default_value = (*lin('#c08068'), 1)
nt.links.new(sp.outputs['Green'], mx1.inputs['Factor'])
fb = nt.nodes.new('ShaderNodeMath'); fb.operation = 'MULTIPLY'; fb.inputs[1].default_value = .55
nt.links.new(sp.outputs['Green'], fb.inputs[0]); nt.links.new(fb.outputs[0], mx1.inputs['Factor'])
mx2 = nt.nodes.new('ShaderNodeMix'); mx2.data_type = 'RGBA'
nt.links.new(mx1.outputs['Result'], mx2.inputs['A']); mx2.inputs['B'].default_value = (*lin('#a8705f'), 1)
nt.links.new(sp.outputs['Red'], mx2.inputs['Factor'])
mx3 = nt.nodes.new('ShaderNodeMix'); mx3.data_type = 'RGBA'
nt.links.new(mx2.outputs['Result'], mx3.inputs['A']); mx3.inputs['B'].default_value = (*lin('#e3c3b5'), 1)
nt.links.new(sp.outputs['Blue'], mx3.inputs['Factor'])
mx4 = nt.nodes.new('ShaderNodeMix'); mx4.data_type = 'RGBA'
nt.links.new(mx3.outputs['Result'], mx4.inputs['A']); mx4.inputs['B'].default_value = (*lin('#2a1d16'), 1)
nt.links.new(at.outputs['Alpha'], mx4.inputs['Factor'])
nt.links.new(mx4.outputs['Result'], b.inputs['Base Color'])
# lips a bit glossier
rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .48; rr.inputs['To Max'].default_value = .42
nt.links.new(sp.outputs['Red'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
_n = nt.nodes.new('ShaderNodeTexNoise'); _n.inputs['Scale'].default_value = 900; _n.inputs['Detail'].default_value = 6
_v = nt.nodes.new('ShaderNodeTexVoronoi'); _v.inputs['Scale'].default_value = 1400
_m = nt.nodes.new('ShaderNodeMath'); _m.operation = 'ADD'; nt.links.new(_n.outputs['Fac'], _m.inputs[0]); nt.links.new(_v.outputs['Distance'], _m.inputs[1])
_b = nt.nodes.new('ShaderNodeBump'); _b.inputs['Strength'].default_value = .18; _b.inputs['Distance'].default_value = .0003
nt.links.new(_m.outputs[0], _b.inputs['Height']); nt.links.new(_b.outputs['Normal'], b.inputs['Normal'])
_c = nt.nodes.new('ShaderNodeTexNoise'); _c.inputs['Scale'].default_value = 60
_cm = nt.nodes.new('ShaderNodeMix'); _cm.data_type = 'RGBA'; _cm.inputs['Factor'].default_value = .12
nt.links.new(mx4.outputs['Result'], _cm.inputs['A']); nt.links.new(_c.outputs['Color'], _cm.inputs['B']); nt.links.new(_cm.outputs['Result'], b.inputs['Base Color'])
me.materials.clear(); me.materials.append(skin)
for p in me.polygons: p.use_smooth = True
sd = h.modifiers.new('subd', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2

# ---------------------------------------------------------------- eyes
def eye_mats():
    m, b, nt = principled('eye')
    b.inputs['Roughness'].default_value = .25
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sxyz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sxyz.inputs[0])
    # distance from forward axis (local Z) normalised by radius (object scale = radius)
    l2 = nt.nodes.new('ShaderNodeVectorMath'); l2.operation = 'LENGTH'
    cxy = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(sxyz.outputs['X'], cxy.inputs['X']); nt.links.new(sxyz.outputs['Y'], cxy.inputs['Y'])
    nt.links.new(cxy.outputs[0], l2.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp; e.interpolation = 'EASE'
    e.elements[0].position = .0; e.elements[0].color = (0.004, 0.003, 0.002, 1)
    e.elements[1].position = 1.0; e.elements[1].color = (*lin('#e4dbd2'), 1)
    for pos, c in ((.22, '#050302'), (.25, '#3a2112'), (.38, '#7a4a22'), (.52, '#4a2a14'), (.57, '#22130a'), (.62, '#d9d0c6')):
        el = e.elements.new(pos); el.color = (*lin(c), 1)
    nt.links.new(l2.outputs['Value'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    m2, b2, _ = principled('cornea')
    b2.inputs['Transmission Weight'].default_value = 1; b2.inputs['Roughness'].default_value = 0
    b2.inputs['IOR'].default_value = 1.376; b2.inputs['Base Color'].default_value = (1, 1, 1, 1)
    return m, m2
EYE, CORNEA = eye_mats()
for side, bone in (('l', 'eye.L'), ('r', 'eye.R')):
    c, r = eyes[side]
    r *= 0.98
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1, location=c, rotation=(math.pi / 2, 0, 0))
    e = bpy.context.active_object; e.name = 'eye_' + side; e.scale = (r, r, r)
    e.data.materials.append(EYE); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0, location=c, rotation=(math.pi / 2, 0, 0))
    k = bpy.context.active_object; k.name = 'cornea_' + side; k.scale = (r * 1.03, r * 1.03, r * 1.03)
    k.data.materials.append(CORNEA); bpy.ops.object.shade_smooth()
    k.visible_shadow = False
    for o in (e, k):
        mw = o.matrix_world.copy()
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
        o.matrix_world = mw

# ---------------------------------------------------------------- helpers for curves
# evaluated body at rest for collision
dg = bpy.context.evaluated_depsgraph_get()
heval = h.evaluated_get(dg)
_m = heval.to_mesh()
bvh = BVHTree.FromPolygons([v.co.copy() for v in _m.vertices], [list(p.vertices) for p in _m.polygons])
heval.to_mesh_clear()
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()

def make_curves(name, strands, radius_root, radius_tip, mat, attrs=None):
    """strands: list of (N,3) arrays (all same N)."""
    n = len(strands); npts = len(strands[0])
    cv = bpy.data.hair_curves.new(name) if hasattr(bpy.data, 'hair_curves') else bpy.data.curves.new(name, 'CURVES')
    cv.add_curves([npts] * n)
    pos = np.concatenate(strands).astype(np.float32)
    cv.attributes['position'].data.foreach_set('vector', pos.ravel())
    t = np.tile(np.linspace(0, 1, npts), n)
    rad = (radius_root + (radius_tip - radius_root) * t ** 1.5).astype(np.float32)
    if 'radius' not in cv.attributes: cv.attributes.new('radius', 'FLOAT', 'POINT')
    cv.attributes['radius'].data.foreach_set('value', rad)
    for an, arr in (attrs or {}).items():
        a = cv.attributes.new(an, 'FLOAT', 'POINT'); a.data.foreach_set('value', arr.astype(np.float32))
    o = bpy.data.objects.new(name, cv); sc.collection.objects.link(o)
    cv.materials.append(mat)
    return o

def hair_mat(name, base, melanin=None, rough=.32, red=.5, tip=.78):
    m = bpy.data.materials.new(name); nt = m.node_tree
    for nn in list(nt.nodes): nt.nodes.remove(nn)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    hb = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    hb.parametrization = 'MELANIN'
    hb.inputs['Melanin'].default_value = melanin
    hb.inputs['Melanin Redness'].default_value = red
    hb.inputs['Roughness'].default_value = rough
    hb.inputs['Radial Roughness'].default_value = .4
    hb.inputs['Coat'].default_value = .15
    hb.inputs['Random Roughness'].default_value = .15
    hb.inputs['Random Color'].default_value = .12
    # lighter, sun-kissed tips like the reference
    hi = nt.nodes.new('ShaderNodeHairInfo')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = melanin; mr.inputs['To Max'].default_value = melanin * tip
    nt.links.new(hi.outputs['Intercept'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], hb.inputs['Melanin'])
    nt.links.new(hb.outputs[0], out.inputs['Surface'])
    return m

HAIR = hair_mat('hair', '#3b2a1e', melanin=.86, red=.4, tip=.9)
BROW = hair_mat('brow', '#3a2416', melanin=.85, rough=.45, red=.4, tip=1)
LASH = bpy.data.materials.new('lash'); LASH.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.01, .007, .005, 1)

def surf_normal(p):
    loc, n, i, d = bvh.find_nearest(p)
    return loc, n

# ---------------------------------------------------------------- eyebrows
brows = []
for sx in (1, -1):
    c, r = eyes['l' if sx > 0 else 'r']
    for k in range(420):
        t = random.random()                              # 0 inner -> 1 outer
        x = sx * (0.010 + t * 0.044)
        z = c.z + r * 1.55 + 0.010 * math.sin(t * math.pi * .9) - 0.004 * t ** 2 + random.uniform(-1, 1) * (.0024 * (1 - t) ** 1.3 + .0006)
        p = Vector((x, c.y - .02, z))
        # project onto skin from the front
        hit = bvh.ray_cast(Vector((x, c.y - .08, z)), Vector((0, 1, 0)))
        if hit[0] is None: continue
        p0 = hit[0] + hit[1] * .0006
        n = hit[1]
        d = Vector((sx * (.85 if t > .15 else .3), 0, .5 if t < .25 else .12)).normalized()
        d = (d - n * d.dot(n)).normalized()
        L = .0045 + random.uniform(0, .002)
        pts = [p0 + d * (L * i / 4) + n * (.0004 * (i / 4) ** 2) for i in range(5)]
        brows.append(np.array([tuple(q) for q in pts]))
bro = make_curves('brows', brows, .00017, .00006, BROW)

# ---------------------------------------------------------------- lashes from eye-hole boundary
lashes = []
LIDS = {}
for side, sx in (('l', 1), ('r', -1)):
    c, r = eyes[side]
    vs = []; lid = []
    for k in range(-28, 29):
        x = c.x + k / 28 * r * .95
        prev = None
        for j in range(0, 80):
            z = c.z - r * .3 + j * r * .02
            hit = bvh.ray_cast(Vector((x, c.y - .08, z)), Vector((0, 1, 0)))
            if hit[0] is not None and hit[0].y < c.y - r * .2:
                if j > 0: vs.append(hit[0]); lid.append((x, z))
                break
    LIDS[side] = lid
    print('lid', side, len(vs), [round(z - c.z, 4) for x, z in lid[::7]])
    for v in vs:
        base = v.copy()
        out = (base - c); out.y = 0; out = out.normalized()
        fwd = Vector((0, -1, 0))
        tt = abs(base.x - c.x) / (r * 1.1)
        if abs(base.x - c.x) > r * .85: continue
        for j in range(2):
            jitter = Vector((random.uniform(-.0004, .0004), 0, random.uniform(-.0002, .0002)))
            L = (.0028 + random.uniform(0, .0008)) * (1.15 - .45 * tt ** 2)
            pts = []
            for i in range(5):
                s = i / 4
                d = (fwd * (1.2 - s) + Vector((0, 0, 1)) * (.1 + s * 1.3) + out * .4 * s).normalized()
                pts.append(base + jitter + d * L * s + Vector((0, -.0006, 0)))
            lashes.append(np.array([tuple(q) for q in pts]))
lso = make_curves('lashes', lashes, .00016, .00004, LASH)
print('lashes', len(lashes), 'brows', len(brows))
for o in (bro, lso):
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'head'
    o.matrix_parent_inverse = (rig.matrix_world @ rig.pose.bones['head'].matrix @ Matrix.Translation((0, rig.data.bones['head'].length, 0))).inverted()

# ---------------------------------------------------------------- clothes from the body
def cloth_from_body(name, keep, push, smooth_iter=6):
    """keep(co, weights)->bool ; push(co)->offset distance"""
    new = h.copy(); new.data = h.data.copy(); new.name = name; sc.collection.objects.link(new)
    new.parent = rig
    for m in list(new.modifiers):
        if m.type == 'SUBSURF': new.modifiers.remove(m)
    bmc = bmesh.new(); bmc.from_mesh(new.data)
    kill = [v for v in bmc.verts if not keep(v.co)]
    bmesh.ops.delete(bmc, geom=kill, context='VERTS')
    # remove small islands
    bmc.verts.ensure_lookup_table()
    seen = set(); islands = []
    for v in bmc.verts:
        if v in seen: continue
        st = [v]; isl = []; seen.add(v)
        while st:
            x = st.pop(); isl.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o not in seen: seen.add(o); st.append(o)
        islands.append(isl)
    islands.sort(key=len)
    for isl in islands[:-1]:
        if len(isl) < 200: bmesh.ops.delete(bmc, geom=isl, context='VERTS')
    # smooth the cut edges so necklines / hems / cuffs are clean curves
    for it in range(25):
        newco = {}
        for v in bmc.verts:
            if not v.is_boundary: continue
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                newco[v] = v.co.lerp((nb[0].co + nb[1].co) / 2, .6)
        for v, c in newco.items(): v.co = c
    # drop tiny islands / dangling
    bmc.verts.ensure_lookup_table()
    # smooth away body detail
    for it in range(smooth_iter):
        newco = {}
        for v in bmc.verts:
            if v.is_boundary or not v.link_edges: continue
            avg = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
            newco[v] = v.co.lerp(avg, .5)
        for v, c in newco.items(): v.co = c
    # push outside the body
    for v in bmc.verts:
        loc, nn, _, _ = bvh.find_nearest(v.co)
        off = push(v.co)
        if loc is not None:
            v.co = loc + nn * off if (v.co - loc).dot(nn) < off else v.co
    bmc.to_mesh(new.data); bmc.free()
    new.data.materials.clear()
    return new

def W(co_idx_unused): pass

# --- top: off-shoulder, 3/4 sleeves, loose hem
shL = Vector((0.145, -0.018, 1.176)); wrL = Vector((0.398, -0.152, 0.903))
def arm_t(co):
    a = shL.copy(); a.x = math.copysign(a.x, co.x); w = wrL.copy(); w.x = math.copysign(w.x, co.x)
    ax = w - a; return (co - a).dot(ax) / ax.length_squared, ax
def is_arm(co):
    t, ax = arm_t(co)
    a = shL.copy(); a.x = math.copysign(a.x, co.x)
    closest = a + ax * max(0, min(1, t))
    return t > 0.0 and (co - closest).length < 0.06 and abs(co.x) > 0.13
def keep_top(co):
    if co.z < 0.80 or co.z > 1.25: return False
    if abs(co.x) > 0.13 or (is_arm(co)):
        if abs(co.x) > 0.13 and co.z < 0.95 and not is_arm(co): return False   # hands etc
        t, _ = arm_t(co)
        if is_arm(co): return t < 0.30
        return co.z < 1.235
    neck = 1.225 - 0.035 * math.exp(-(co.x / 0.075) ** 2) * (1 if co.y < -0.01 else .35)
    return co.z < neck
def push_top(co):
    base = 0.006
    if is_arm(co):
        t, _ = arm_t(co); return base + .002 + .006 * max(0, t - .4)
    return base + 0.022 * max(0, min(1, (1.02 - co.z) / 0.2))
top = cloth_from_body('top', keep_top, push_top, smooth_iter=16)

# drape the torso: below the bust the top hangs straight
bmt = bmesh.new(); bmt.from_mesh(top.data)
cen = Vector((0, -0.012, 0))
band = [v for v in bmt.verts if 1.03 < v.co.z < 1.09 and abs(v.co.x) < .13]
NB = 48; rmax = [0] * NB
def ang(co): return int(((math.atan2(co.y - cen.y, co.x) + math.pi) / (2 * math.pi)) * NB) % NB
for v in band:
    r = math.hypot(v.co.x, v.co.y - cen.y); k = ang(v.co); rmax[k] = max(rmax[k], r)
for k in range(NB):
    if rmax[k] == 0: rmax[k] = max(rmax[(k - 1) % NB], rmax[(k + 1) % NB])
for v in bmt.verts:
    if v.co.z < 1.06 and abs(v.co.x) < .16 and not is_arm(v.co):
        k = ang(v.co); r = math.hypot(v.co.x, v.co.y - cen.y)
        tgt = rmax[k] * (0.97 + 0.08 * max(0, (1.0 - v.co.z) / .2)) + .006
        fall = min(1, (1.06 - v.co.z) / .06)
        if r < tgt:
            s_ = (r + (tgt - r) * fall) / max(r, 1e-6)
            v.co.x *= s_; v.co.y = cen.y + (v.co.y - cen.y) * s_
bmt.to_mesh(top.data); bmt.free()
sol = top.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = .004; sol.offset = 1; top.modifiers.move(len(top.modifiers) - 1, 0)
ss = top.modifiers.new('subd', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2

def fabric(name, hexc, sheen=.6, rough=.8, bump=.35, scale=900):
    m, b, nt = principled(name)
    b.inputs['Base Color'].default_value = (*lin(hexc), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45
    b.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    b.inputs['Specular IOR Level'].default_value = .25
    tx = nt.nodes.new('ShaderNodeTexWave'); tx.inputs['Scale'].default_value = scale; tx.inputs['Distortion'].default_value = 2
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], tx.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .0005
    nt.links.new(tx.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def folds(ob, strength, sz):
    e = bpy.data.objects.new(ob.name + '_fold', None); sc.collection.objects.link(e); e.scale = sz
    tx = bpy.data.textures.new(ob.name + '_fold', 'CLOUDS'); tx.noise_scale = .035; tx.noise_depth = 1
    d = ob.modifiers.new('folds', 'DISPLACE'); d.texture = tx; d.texture_coords = 'OBJECT'; d.texture_coords_object = e
    d.strength = strength; d.mid_level = .5
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
folds(top, .006, (1, 1, 5))
top.data.materials.append(fabric('top', '#5d6b7a'))
for p in top.data.polygons: p.use_smooth = True

# --- trousers
def keep_pants(co):
    if co.z > 0.86 or co.z < 0.07: return False
    if abs(co.x) > 0.2: return False     # hands
    return True
def push_pants(co):
    return .006 + .012 * max(0, min(1, (0.55 - co.z) / 0.4))
pants = cloth_from_body('pants', keep_pants, push_pants, smooth_iter=6)
sol = pants.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = .004; sol.offset = 1; pants.modifiers.move(len(pants.modifiers) - 1, 0)
ss = pants.modifiers.new('subd', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
folds(pants, .004, (1, 1, 4))
pants.data.materials.append(fabric('pants', '#2b3442', sheen=.3, rough=.75, scale=1400))
for p in pants.data.polygons: p.use_smooth = True

# shoes (simple soft flats, hidden by counter anyway)
# ---------------------------------------------------------------- scalp hair (guides with collision, then clumped children)
scalp_i = vg['scalp']
scalp_faces = [f for f in bm.faces if all(v[bm.verts.layers.deform.active].get(scalp_i, 0) > .3 for v in f.verts)]
# extend coverage slightly: faces whose centre is above the hairline
ears_i = vg['ears']
dlay = bm.verts.layers.deform.active
def on_head(c):
    if c.z > 1.455 and c.y > -0.115: return True                       # forehead hairline / top
    if c.z > 1.405 and c.y > -0.075: return True                       # temples
    if c.z > 1.36 and c.y > -0.035: return True                        # above / behind ears
    if c.z > 1.325 and c.y > 0.005: return True                        # nape
    return False
hairline_extra = [f for f in bm.faces if f not in scalp_faces and on_head(f.calc_center_median())
                  and not any(v[dlay].get(ears_i, 0) > .2 for v in f.verts)]
print('scalp faces', len(scalp_faces), 'extra', len(hairline_extra))
roots_faces = scalp_faces + hairline_extra
areas = np.array([f.calc_area() for f in roots_faces]); areas /= areas.sum()
cum = np.cumsum(areas)

def sample_root():
    f = roots_faces[int(np.searchsorted(cum, random.random()))]
    vs = [v.co for v in f.verts]
    a, b2 = random.random(), random.random()
    if a + b2 > 1: a, b2 = 1 - a, 1 - b2
    p = vs[0] + (vs[1] - vs[0]) * a + (vs[2] - vs[0]) * b2
    return p, f.normal.copy()

PART_X = 0.012     # side parting
# collide with the body AND the top
_dg = bpy.context.evaluated_depsgraph_get()
_V = []; _F = []
for ob in (h, top):
    ev = ob.evaluated_get(_dg); mm = ev.to_mesh()
    off = len(_V); _V += [ob.matrix_world @ v.co for v in mm.vertices]; _F += [[off + i for i in p.vertices] for p in mm.polygons]
    ev.to_mesh_clear()
bvh = BVHTree.FromPolygons(_V, _F)
HEAD_C = Vector((0, -0.03, 1.43))
NSEG = 5
SEG = 0.008
def grow(p, n, cap):
    part_side = 1 if p.x >= PART_X else -1
    side = Vector((part_side, 0, 0))
    frontness = max(0, min(1, (-0.03 - p.y) / 0.08))     # 0 back .. 1 front hairline
    backness = max(0, min(1, (p.y + 0.055) / 0.05))
    d = side * (0.75 * (1 - backness)) + Vector((0, .25 + .55 * frontness, -.35 - .6 * backness))
    d = (d - n * d.dot(n)).normalized()
    pts = [p.copy()]
    q = p + n * 0.001
    v = d; trav = 0
    for i in range(NSEG):
        g = Vector((0, 0.0, -1)) * (0.10 + 0.025 * i)
        if q.z < 1.30 and q.y < 0.04 and abs(q.x) > 0.06: g += Vector((0, 1.3, 0))  # fall behind the shoulders
        v = (v + g).normalized()
        q = q + v * SEG; trav += SEG
        if q.z < 1.17 and abs(q.x) > 0.125 and q.y > 0.0:                                 # keep clear of the arms
            q.x = math.copysign(0.125 + (abs(q.x) - 0.125) * .6, q.x)
        off = min(cap, 0.0012 + 0.065 * trav)
        for _ in range(2):
            loc, nn, _, dist = bvh.find_nearest(q)
            if loc is None: break
            if (q - loc).dot(nn) < off:
                q = loc + nn * off
                v = (v - nn * min(0, v.dot(nn))).normalized()
        pts.append(q.copy())
    return np.array([tuple(a) for a in pts])

guides = []; groots = []; gside = []
NG = 2500
for k in range(NG):
    p, n = sample_root()
    cap = random.uniform(.004, .009)
    g = grow(p, n, cap)
    guides.append(g); groots.append(np.array(tuple(p))); gside.append(p.x >= PART_X)
guides = np.array(guides); groots = np.array(groots)
print('guides done')

# waves: travelling sine along the strand, perpendicular to strand & body normal
def wave(g, phase, amp):
    out = g.copy()
    s = np.arange(len(g)) * SEG
    w = np.clip((s - 0.17) / 0.12, 0, 1) * amp
    for i in range(1, len(g) - 1):
        t = g[i + 1] - g[i - 1]; t /= np.linalg.norm(t) + 1e-9
        rad = g[i] - np.array([0, -0.01, g[i][2]]); rad[2] = 0
        rad /= np.linalg.norm(rad) + 1e-9
        perp = np.cross(t, rad); perp /= np.linalg.norm(perp) + 1e-9
        out[i] += (perp * math.sin(s[i] / 0.11 * 2 * math.pi + phase) + rad * .45 * math.cos(s[i] / 0.11 * 2 * math.pi + phase)) * w[i]
    out[-1] += out[-2] - g[-2]
    return out
gw = np.array([wave(g, 40 * r[0] + 25 * r[1] + random.uniform(0, .8), random.uniform(.0005, .001)) for g, r in zip(guides, groots)])

# children
kds = {}
for sd_ in (True, False):
    kd_ = KDTree(len(groots))
    for i, r in enumerate(groots):
        if gside[i] == sd_: kd_.insert(r, i)
    kd_.balance(); kds[sd_] = kd_
kd_ = KDTree(len(groots))
for i, r in enumerate(groots): kd_.insert(r, i)
kd_.balance(); kds['all'] = kd_
NCH = 60000
children = []; wts = []
s = np.arange(NSEG + 1) * SEG
for k in range(NCH):
    p, n = sample_root()
    near = (kds[p.x >= PART_X] if p.y < -0.035 else kds['all']).find_n(p, 3)
    i0 = near[0][1]
    wsum = 0; shape = np.zeros_like(gw[0])
    for co, idx, dist in near:
        ww = 1 / (dist + .002); wsum += ww
        shape += (gw[idx] - groots[idx]) * ww
    shape /= wsum
    # clump toward the nearest guide toward the tips
    clump = np.clip(s / 0.06, 0, 1)[:, None] * .35
    child = np.array(tuple(p)) + shape
    child = child * (1 - clump) + (gw[i0] + (np.array(tuple(p)) - groots[i0]) * .25) * clump
    child += np.random.normal(0, .0007, child.shape) * np.clip(s / .3, 0, 1)[:, None]
    # random length
    L = random.uniform(.6, 1.0)
    cut = int(NSEG * L)
    child[cut:] = child[cut - 1] + (child[cut:] - child[cut - 1]) * .08
    children.append(child)
# weight for head(1) -> chest(0) follow
w_head = np.ones_like(s)
allstrands = list(gw) + children
W = np.tile(w_head, len(allstrands))
hair = make_curves('hair', allstrands, .00024, .0001, HAIR, {'whead': W})
print('hair strands', len(allstrands))

# head / chest follower empties: identity at rest, bone-parented
def follower(name, bone):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e)
    e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = bone
    pb = rig.pose.bones[bone]
    e.matrix_parent_inverse = (rig.matrix_world @ pb.matrix @ Matrix.Translation((0, rig.data.bones[bone].length, 0))).inverted()
    e.location = (0, 0, 0)
    return e
fh = follower('follow_head', 'head'); fc = follower('follow_chest', 'spine01')

def follow_nodes(obj, ehead, echest):
    ng = bpy.data.node_groups.new('follow', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    oh = N.new('GeometryNodeObjectInfo'); oh.inputs['Object'].default_value = ehead; oh.transform_space = 'RELATIVE'
    oc = N.new('GeometryNodeObjectInfo'); oc.inputs['Object'].default_value = echest; oc.transform_space = 'RELATIVE'
    pos = N.new('GeometryNodeInputPosition')
    th = N.new('FunctionNodeTransformPoint'); tc = N.new('FunctionNodeTransformPoint')
    Lk.new(pos.outputs[0], th.inputs['Vector']); Lk.new(oh.outputs['Transform'], th.inputs['Transform'])
    Lk.new(pos.outputs[0], tc.inputs['Vector']); Lk.new(oc.outputs['Transform'], tc.inputs['Transform'])
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'whead'
    sm = N.new('ShaderNodeMath'); sm.operation = 'SMOOTH_MIN'
    mix = N.new('ShaderNodeMix'); mix.data_type = 'VECTOR'
    Lk.new(na.outputs['Attribute'], mix.inputs['Factor'])
    Lk.new(tc.outputs['Vector'], mix.inputs['A']); Lk.new(th.outputs['Vector'], mix.inputs['B'])
    sp_ = N.new('GeometryNodeSetPosition')
    Lk.new(gi.outputs[0], sp_.inputs['Geometry']); Lk.new(mix.outputs['Result'], sp_.inputs['Position'])
    Lk.new(sp_.outputs[0], go.inputs[0])
    md = obj.modifiers.new('follow', 'NODES'); md.node_group = ng
follow_nodes(hair, fh, fc)

bm.free()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
