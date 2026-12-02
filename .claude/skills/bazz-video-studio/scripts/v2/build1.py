import bpy, sys, os
OUT = sys.argv[1]
bpy.ops.extensions.package_install_files(filepath=sys.argv[2], repo='user_default', enable_on_install=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.extensions.package_install_files(filepath=sys.argv[2], repo='user_default', enable_on_install=True)
macro = {"gender": 0.0, "age": 0.42, "muscle": 0.45, "weight": 0.45, "proportions": 0.8,
         "height": 0.45, "cupsize": 0.45, "firmness": 0.6,
         "race": {"asian": 0.15, "caucasian": 0.7, "african": 0.15}}
h = HumanService.create_human(macro_detail_dict=macro)
T = LocationService.get_mpfb_data("targets")
def tg(rel, w):
    p = os.path.join(T, rel + ".target.gz")
    if not os.path.exists(p):
        print("MISSING", rel); return
    TargetService.load_target(h, p, weight=w)
# stylised, friendly face (Pixar-ish): bigger eyes, small nose, round soft face, smile corners
for s in ("l", "r"):
    tg(f"eyes/{s}-eye-scale-incr", 0.95)
    tg(f"eyes/{s}-eye-height2-incr", 0.5)
    tg(f"eyes/{s}-eye-trans-out", 0.1)
tg("head/head-round", 0.85)
tg("head/head-age-decr", 0.75)
tg("nose/nose-scale-horiz-decr", 0.55)
tg("nose/nose-point-width-decr", 0.4)
tg("nose/nose-nostrils-width-decr", 0.35)
tg("nose/nose-scale-vert-decr", 0.5)
tg("nose/nose-scale-depth-decr", 0.45)
tg("nose/nose-point-up", 0.55)
tg("mouth/mouth-angles-up", 0.55)
tg("mouth/mouth-scale-horiz-decr", 0.4)
tg("mouth/mouth-lowerlip-volume-decr", 0.55)
tg("mouth/mouth-upperlip-volume-decr", 0.4)
tg("hip/hip-scale-horiz-decr", 0.35)
tg("stomach/stomach-pregnant-decr", 0.4)
tg("neck/neck-scale-horiz-decr", 0.55)
tg("neck/neck-scale-depth-decr", 0.3)
tg("neck/neck-scale-vert-decr", 0.35)
tg("mouth/mouth-cupidsbow-incr", 0.3)
tg("chin/chin-prominent-decr", 0.4)
tg("chin/chin-width-decr", 0.3)
tg("chin/chin-height-decr", 0.25)
tg("cheek/l-cheek-volume-incr", 0.6)
tg("cheek/r-cheek-volume-incr", 0.6)
for u in ("mouth-corner-puller", "mouth-upward-retraction", "mouth-elevation", "eye-left-slit", "eye-right-slit",
          "eyebrows-left-inner-up", "eyebrows-right-inner-up", "mouth-parling", "mouth-compression"):
    TargetService.load_target(h, os.path.join(T, "expression/units/caucasian", u + ".target.gz"), weight=0.0, name="x_" + u)
for u, w in (("eye-left-opened-up", .12), ("eye-right-opened-up", .12)):
    TargetService.load_target(h, os.path.join(T, "expression/units/caucasian", u + ".target.gz"), weight=w, name="b_" + u)
rig = HumanService.add_builtin_rig(h, "default")
print("HUMAN", h.name, "RIG", rig.name, len(rig.data.bones))
print("VGROUPS", [g.name for g in h.vertex_groups if not g.name.startswith(("helper", "joint"))][:200])
print("BONES", [b.name for b in rig.data.bones])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
