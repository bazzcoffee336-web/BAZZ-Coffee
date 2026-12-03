# Realistic adult man (MPFB), scaled to the reference body height so build2's coordinates fit.
import bpy, sys, os
OUT = sys.argv[1]
bpy.ops.extensions.package_install_files(filepath=sys.argv[2], repo='user_default', enable_on_install=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.extensions.package_install_files(filepath=sys.argv[2], repo='user_default', enable_on_install=True)
def top_z(o):
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); m = ev.to_mesh()
    z = max((o.matrix_world @ v.co).z for v in m.vertices); ev.to_mesh_clear(); return z
ref = HumanService.create_human(macro_detail_dict={"gender": 0.0, "age": 0.42, "muscle": 0.45, "weight": 0.45, "proportions": 0.8,
         "height": 0.45, "cupsize": 0.45, "firmness": 0.6, "race": {"asian": 0.15, "caucasian": 0.7, "african": 0.15}})
REFZ = top_z(ref); bpy.data.objects.remove(ref)
macro = {"gender": 1.0, "age": 0.55, "muscle": 0.5, "weight": 0.5, "proportions": 0.6, "height": 0.5,
         "race": {"asian": 0.1, "caucasian": 0.75, "african": 0.15}}
h = HumanService.create_human(macro_detail_dict=macro)
T = LocationService.get_mpfb_data("targets")
for u in ("mouth-corner-puller", "mouth-upward-retraction", "mouth-elevation", "eye-left-slit", "eye-right-slit",
          "eyebrows-left-inner-up", "eyebrows-right-inner-up", "mouth-parling", "mouth-compression",
          "eye-left-closure", "eye-right-closure", "mouth-open", "eyebrows-left-down", "eyebrows-right-down"):
    p = os.path.join(T, "expression/units/caucasian", u + ".target.gz")
    if os.path.exists(p): TargetService.load_target(h, p, weight=0.0, name="x_" + u)
    else: print("MISSING", u)
rig = HumanService.add_builtin_rig(h, "default")
k = REFZ / top_z(h); print("SCALE", k, REFZ)
rig.scale = (k, k, k)
for o in bpy.context.selected_objects: o.select_set(False)
rig.select_set(True); h.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
print("TOP", top_z(h))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
