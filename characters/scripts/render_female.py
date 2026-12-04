import bpy
from mathutils import Vector

blend = "/var/www/development/SL-PROJECT/characters/female_avatar_skin.blend"

bpy.ops.wm.open_mainfile(filepath=blend)

scene = bpy.context.scene
human = bpy.data.objects.get("Female_Avatar")

if human is None:
    raise Exception("Female_Avatar not found")

# Character dimensions and center
center = human.location + Vector((0, 0, human.dimensions.z / 2))

# Create camera
bpy.ops.object.camera_add(
    location=(center.x, center.y - 3.5, center.z)
)
camera = bpy.context.object
camera.name = "Preview_Camera"
camera.rotation_euler = (Vector(center) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.lens = 50
scene.camera = camera

# Create studio lights
def add_light(name, location, energy, size):
    bpy.ops.object.light_add(type='AREA', location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = 'DISK'
    light.data.size = size
    light.rotation_euler = (Vector(center) - light.location).to_track_quat('-Z', 'Y').to_euler()

add_light("Key_Light", (center.x - 3, center.y - 3, center.z + 2), 500, 4)
add_light("Fill_Light", (center.x + 3, center.y - 2, center.z), 250, 4)
add_light("Rim_Light", (center.x, center.y + 2, center.z + 2), 600, 3)

# Render
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "/tmp/female_avatar_preview.png"

bpy.ops.render.render(write_still=True)

