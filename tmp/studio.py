import bpy, math, sys, random
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
MODE=args[0];D='/tmp/claude-0/-home-user/2f9a4547-1c81-5109-be86-89062f4f2e11/scratchpad/b3d/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def lin(h):
  h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c)
def mat(n,col,rough=.3,metal=0,trans=0,coat=0,emit=0):
  m=bpy.data.materials.new(n);b=m.node_tree.nodes['Principled BSDF']
  b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
  b.inputs['Transmission Weight'].default_value=trans;b.inputs['Coat Weight'].default_value=coat
  if emit: b.inputs['Emission Color'].default_value=(*lin(col),1);b.inputs['Emission Strength'].default_value=emit
  return m
NAVY=mat('navy','#041a3d',.6);GOLD=mat('gold','#e2b06e',.18,1);CREAM=mat('cream','#f5efe6',.25,coat=.6)
BLUE=mat('blue','#7fb2d9',.08,trans=.6,coat=1);FOAM=mat('foam','#ffffff',.5);SPARK=mat('spark','#ffd79a',.2,emit=12)
LABEL=mat('label','#021630',.4)
def obj(): return bpy.context.active_object
def smooth(o,sub=2):
  bpy.ops.object.shade_smooth();m=o.modifiers.new('s','SUBSURF');m.levels=sub;m.render_levels=sub
# cyclorama backdrop
bpy.ops.mesh.primitive_plane_add(size=1);bd=obj();bd.data.materials.append(NAVY)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
bm=bmesh.new()
for i in range(40):
  pass
bpy.data.objects.remove(bd)
verts=[];faces=[];N=40
for i in range(N+1):
  t=i/N;a=t*math.pi/2
  y=-2+ (math.sin(a)*1.5 if t<1 else 1.5);z=1.5-math.cos(a)*1.5
  pts=[(-6,y if True else 0,z),(6,y,z)]
  verts+= [(-6,y,z),(6,y,z)]
verts=[(-6,-6,0),(6,-6,0)]+[(x, 1+math.sin(i/N*math.pi/2)*1.5, 1.5-math.cos(i/N*math.pi/2)*1.5) for i in range(N+1) for x in (-6,6)]+[(-6,2.5,6),(6,2.5,6)]
for i in range(len(verts)//2-1): faces.append((2*i,2*i+1,2*i+3,2*i+2))
me=bpy.data.meshes.new('cyc');me.from_pydata(verts,[],faces);cy=bpy.data.objects.new('cyc',me);sc.collection.objects.link(cy);cy.data.materials.append(NAVY)
for p in me.polygons: p.use_smooth=True
# girl as a cut-out card (alpha)
gm=bpy.data.materials.new('girl');nt=gm.node_tree;b=nt.nodes['Principled BSDF']
tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(D+'girl.png')
nt.links.new(tx.outputs['Color'],b.inputs['Base Color']);nt.links.new(tx.outputs['Alpha'],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.8
b.inputs['Emission Color'].default_value=(1,1,1,1);nt.links.new(tx.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.35
H=1.95;Wd=H*640/838
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0));g=obj();g.scale=(Wd,H,1);bpy.ops.object.transform_apply(scale=True)
g.rotation_euler=(math.radians(90),0,0);piv=bpy.data.objects.new('gpiv',None);sc.collection.objects.link(piv);piv.location=(-.42,-.05,0)
g.parent=piv;g.location=(0,0,H/2);g.data.materials.append(gm)
# vanity counter in front (hides the cut at her knees)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.45,.21));ct=obj();ct.scale=(3.4,.55,.42);bpy.ops.object.transform_apply(scale=True);ct.data.materials.append(mat('lacq','#0a1f45',.22,coat=1))
bv0=ct.modifiers.new('bv','BEVEL');bv0.width=.03;bv0.segments=5;bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.725,.4));tr=obj();tr.scale=(3.4,.012,.025);tr.data.materials.append(GOLD)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.45,.43));tp=obj();tp.scale=(3.42,.57,.03);bpy.ops.object.transform_apply(scale=True);tp.data.materials.append(mat('marble','#fbf7f0',.15,coat=1))
# 3D cleanser pump bottle
bot=bpy.data.objects.new('bottle',None);sc.collection.objects.link(bot);bot.location=(.45,-.45,.445)
bpy.ops.mesh.primitive_cylinder_add(radius=.11,depth=.42,vertices=64,location=(0,0,.21));bb=obj();bb.parent=bot;bb.data.materials.append(BLUE);smooth(bb,1)
bv=bb.modifiers.new('bv','BEVEL');bv.width=.04;bv.segments=6;bb.modifiers.move(1,0)
bpy.ops.mesh.primitive_cylinder_add(radius=.112,depth=.14,vertices=64,location=(0,0,.2));lb=obj();lb.parent=bot;lb.data.materials.append(CREAM);bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.05,depth=.06,vertices=48,location=(0,0,.45));obj().parent=bot;obj().data.materials.append(GOLD)
pump=bpy.data.objects.new('pump',None);sc.collection.objects.link(pump);pump.parent=bot;pump.location=(0,0,.48)
bpy.ops.mesh.primitive_cylinder_add(radius=.018,depth=.12,location=(0,0,.06));obj().parent=pump;obj().data.materials.append(GOLD)
bpy.ops.mesh.primitive_cylinder_add(radius=.04,depth=.035,vertices=48,location=(0,0,.12));obj().parent=pump;obj().data.materials.append(GOLD);bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.014,depth=.13,location=(-.07,0,.125),rotation=(0,math.radians(90),0));obj().parent=pump;obj().data.materials.append(GOLD)
# 3D cream jar (hidden first)
jar=bpy.data.objects.new('jar',None);sc.collection.objects.link(jar);jar.location=(.55,-.45,.445);jar.scale=(1.5,1.5,1.5)
bpy.ops.mesh.primitive_cylinder_add(radius=.15,depth=.15,vertices=96,location=(0,0,.075));jb=obj();jb.parent=jar;jb.data.materials.append(CREAM);smooth(jb,1)
b2=jb.modifiers.new('bv','BEVEL');b2.width=.03;b2.segments=6;jb.modifiers.move(1,0)
bpy.ops.mesh.primitive_cylinder_add(radius=.13,depth=.02,vertices=96,location=(0,0,.15));obj().parent=jar;obj().data.materials.append(FOAM);smooth(obj(),1)
lid=bpy.data.objects.new('lid',None);sc.collection.objects.link(lid);lid.parent=jar;lid.location=(0,0,.16)
bpy.ops.mesh.primitive_cylinder_add(radius=.158,depth=.06,vertices=96,location=(0,0,.03));lo=obj();lo.parent=lid;lo.data.materials.append(GOLD)
b3=lo.modifiers.new('bv','BEVEL');b3.width=.01;b3.segments=4;bpy.ops.object.shade_smooth()
for k in range(36):
  a=k/36*6.283;bpy.ops.mesh.primitive_cube_add(size=1,location=(math.cos(a)*.159,math.sin(a)*.159,.03));r=obj();r.scale=(.004,.01,.05);r.rotation_euler=(0,0,a);r.parent=lid;r.data.materials.append(GOLD)
# foam blobs & sparkles
random.seed(5);foams=[];sparks=[]
for i in range(16):
  bpy.ops.mesh.primitive_uv_sphere_add(radius=.02+random.random()*.03,location=(0,0,0));f=obj();f.data.materials.append(FOAM);bpy.ops.object.shade_smooth();foams.append(f)
for i in range(40):
  bpy.ops.mesh.primitive_ico_sphere_add(radius=.006+random.random()*.008,subdivisions=1,location=(random.uniform(-1.4,1.4),random.uniform(-.8,.8),random.uniform(.3,2.2)));s=obj();s.data.materials.append(SPARK);sparks.append(s)
# ---------- animation ----------
FPS=30;sc.render.fps=FPS;T=lambda s:int(s*FPS)+1;END=10.5;sc.frame_start=1;sc.frame_end=T(END)
def K(o,f,**kw):
  for k,v in kw.items(): setattr(o,k,v);o.keyframe_insert(k,frame=f)
# girl: breathe + sway
for i in range(0,T(END)+15,10):
  t=i/FPS;K(piv,i+1,rotation_euler=(0,0,math.radians(4*math.sin(t*.8))),scale=(1,1,1+.006*math.sin(t*2.2)))
# bottle intro: rise & spin, then pump twice
K(bot,1,location=(.45,-.45,-.4),rotation_euler=(0,0,math.radians(-90)));K(bot,T(1.2),location=(.45,-.45,.445),rotation_euler=(0,0,math.radians(15)))
for st in (1.8,2.8,3.8):
  K(pump,T(st),location=(0,0,.48));K(pump,T(st+.2),location=(0,0,.43));K(pump,T(st+.45),location=(0,0,.48))
for i,f in enumerate(foams):
  st=1.95+i*.11;a=i*2.4;home=Vector((.45-.07,-.45,1.04))
  tgt=Vector((-.42+math.cos(a)*.17,-.1,1.68+math.sin(a)*.12))
  K(f,1,scale=(0,0,0),location=home);K(f,T(st),scale=(0,0,0),location=home);K(f,T(st+.15),scale=(1,1,1),location=home)
  K(f,T(st+.9),scale=(1,1,1),location=tgt);K(f,T(4.9),scale=(1,1,1),location=tgt);K(f,T(5.3),scale=(0,0,0),location=tgt+Vector((0,0,.1)))
K(bot,T(4.8),location=(.45,-.45,.445),rotation_euler=(0,0,math.radians(15)));K(bot,T(5.5),location=(.45,-.45,-.4),rotation_euler=(0,0,math.radians(120)))
# jar: rises, lid unscrews and floats
K(jar,1,location=(.55,-.45,-.5));K(jar,T(5.4),location=(.55,-.45,-.5),rotation_euler=(0,0,0));K(jar,T(6.4),location=(.55,-.45,.445),rotation_euler=(0,0,math.radians(30)))
K(lid,T(6.6),location=(0,0,.16),rotation_euler=(0,0,0));K(lid,T(7.6),location=(0,0,.24),rotation_euler=(0,0,math.radians(-540)))
K(lid,T(8.4),location=(.12,.04,.42),rotation_euler=(math.radians(-35),math.radians(20),math.radians(-600)))
for s in sparks:
  z0=s.location.z;ph=random.random()*6
  for i in range(0,T(END)+20,20):
    t=i/FPS;s.location.z=z0+t*.05;s.scale=[.4+.6*abs(math.sin(t*2+ph))]*3;s.keyframe_insert('location',frame=i+1);s.keyframe_insert('scale',frame=i+1)
# camera: slow dolly + slight arc, focus on girl then jar
cam=bpy.data.cameras.new('c');cam.lens=42;cam.dof.use_dof=True;cam.dof.aperture_fstop=2.2;co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
tg=bpy.data.objects.new('tg',None);sc.collection.objects.link(tg);tc=co.constraints.new('TRACK_TO');tc.target=tg;tc.track_axis='TRACK_NEGATIVE_Z';tc.up_axis='UP_Y';cam.dof.focus_object=tg
K(co,1,location=(-.45,-4.0,1.75));K(co,T(5),location=(0,-3.7,1.7));K(co,T(END),location=(.05,-3.55,1.65))
K(tg,1,location=(-.1,0,1.2));K(tg,T(5),location=(.05,-.1,1.15));K(tg,T(7),location=(.02,-.2,1.1));K(tg,T(END),location=(0,-.2,1.1))
for o in bpy.data.objects:
  ad=o.animation_data
  if ad and ad.action:
    try:
      for fc in ad.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation='BEZIER'
    except Exception: pass
# lights
def L(kind,loc,e,col='#ffffff',size=1):
  l=bpy.data.lights.new(kind,kind);l.energy=e;l.color=lin(col)
  if kind=='AREA': l.size=size
  o=bpy.data.objects.new(kind,l);sc.collection.objects.link(o);o.location=loc;t=o.constraints.new('TRACK_TO');t.target=tg;t.track_axis='TRACK_NEGATIVE_Z';t.up_axis='UP_Y'
L('AREA',(-2.2,-2.6,2.8),300,'#fff4e8',2.5)
L('AREA',(2.4,-1.4,1.6),140,'#bcd6ff',1.5)
L('AREA',(.6,1.6,2.6),520,'#e2b06e',1)
L('AREA',(0,-1,4),30,'#ffffff',3)
w=bpy.data.worlds.new('w');sc.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(*lin('#020c20'),1)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(args[2]);sc.cycles.use_denoising=True;sc.cycles.max_bounces=6
sc.render.resolution_x=540;sc.render.resolution_y=960;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.film_transparent=False
if MODE=='still':
  for f in [int(a) for a in args[1].split(',')]:
    sc.frame_set(f);sc.render.filepath=D+f'ss_{f}.png';bpy.ops.render.render(write_still=True)
else:
  sc.render.filepath=D+'sfr/';bpy.ops.render.render(animation=True)
