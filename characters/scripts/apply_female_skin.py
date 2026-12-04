import bpy
import os

blend_file = "/var/www/development/SL-PROJECT/characters/female_avatar.blend"

skin_file = (
    "/home/ubuntu/.config/blender/5.3/extensions/.user/"
    "blender_org/mpfb/data/skins/young_asian_female/"
    "young_asian_female.mhmat"
)

bpy.ops.wm.open_mainfile(filepath=blend_file)

human = bpy.data.objects.get("Female_Avatar")

if human is None:
    raise Exception("Female_Avatar not found")

bpy.context.view_layer.objects.active = human
human.select_set(True)

result = bpy.ops.mpfb.load_library_material(filepath=skin_file)

print("SKIN APPLICATION RESULT:", result)
print("MATERIALS:", list(human.data.materials))

output = "/var/www/development/SL-PROJECT/characters/female_avatar_skin.blend"
bpy.ops.wm.save_as_mainfile(filepath=output)

print("SAVED:", output)
