# Pro realistic MPFB character with CC0 MakeHuman assets (photo skin, real eyes, brows, lashes, hair, clothes).
# usage: python buildpro.py OUT.blend MPFBZIP DATADIR SKIN SUIT HAIR SHOES [PREVIEW_PREFIX]
import bpy, sys, os, math
OUT, ZIP, D, SKIN, SUIT, HAIR, SHOES = sys.argv[1:8]; PV = sys.argv[8] if len(sys.argv) > 8 else None
bpy.ops.extensions.package_install_files(filepath=ZIP, repo='user_default', enable_on_install=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.extensions.package_install_files(filepath=ZIP, repo='user_default', enable_on_install=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
macro = {"gender": 1.0, "age": 0.5, "muscle": 0.55, "weight": 0.5, "proportions": 0.7, "height": 0.55,
         "race": {"asian": 0.05, "caucasian": 0.9, "african": 0.05}}
h = HumanService.create_human(macro_detail_dict=macro)
T = LocationService.get_mpfb_data("targets")
for u in ("mouth-corner-puller", "eye-left-closure", "eye-right-closure", "eye-left-slit", "eye-right-slit",
          "eyebrows-left-inner-up", "eyebrows-right-inner-up", "eyebrows-left-down", "eyebrows-right-down",
          "mouth-open", "mouth-compression", "mouth-parling"):
    p = os.path.join(T, "expression/units/caucasian", u + ".target.gz")
    if os.path.exists(p): TargetService.load_target(h, p, weight=0.0, name="x_" + u)
rig = HumanService.add_builtin_rig(h, "default")
def J(*a): return os.path.join(D, *a)
def add(path, kind):
    try:
        HumanService.add_mhclo_asset(path, h, asset_type=kind, subdiv_levels=1, material_type="MAKESKIN")
        print("ADDED", kind, os.path.basename(path))
    except Exception as e: print("FAIL", kind, path, e)
add(J("eyes/high-poly/high-poly.mhclo"), "Eyes")
add(J("eyebrows/eyebrow010/eyebrow010.mhclo"), "Eyebrows")
add(J("eyelashes/eyelashes02/eyelashes02.mhclo"), "Eyelashes")
add(J("teeth/teeth_base/teeth_base.mhclo") if os.path.exists(J("teeth/teeth_base")) else "", "Teeth")
add(J("hair", HAIR, HAIR + ".mhclo"), "Hair")
add(J("clothes", SUIT, SUIT + ".mhclo"), "Clothes")
add(J("clothes", SHOES, SHOES + ".mhclo"), "Clothes")
HumanService.set_character_skin(J("skins", SKIN, SKIN + ".mhmat"), h, skin_type="ENHANCED_SSS")
# eye material: brown
try:
    from bl_ext.user_default.mpfb.services.materialservice import MaterialService
except Exception as e: print("no matservice", e)
for o in bpy.data.objects: print("OBJ", o.name, o.type, [m.name for m in getattr(o.data, 'materials', [])][:3])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
if PV:
    sc = bpy.context.scene
    sky = bpy.data.worlds.new('w'); sc.world = sky; bg = sky.node_tree.nodes['Background']; bg.inputs[0].default_value = (.35, .6, 1, 1); bg.inputs[1].default_value = 1.2
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(4); so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(-35))
    zt = max((h.matrix_world @ v.co).z for v in h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices)
    tg = bpy.data.objects.new('tg', None); sc.collection.objects.link(tg)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    c = co.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True
    sc.render.resolution_x = 540; sc.render.resolution_y = 960
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    for name, loc, t, lens in (('face', (0.12, -0.75, zt - .1), (0, 0, zt - .13), 85), ('body', (0.5, -4.2, zt * .55), (0, 0, zt * .52), 50)):
        co.location = loc; tg.location = t; cam.lens = lens; sc.render.filepath = PV + name + '.jpg'
        sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
