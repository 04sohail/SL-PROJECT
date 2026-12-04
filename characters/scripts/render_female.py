import bpy
from mathutils import Vector

blend = "characters/female_avatar/female_avatar_styled.blend"

bpy.ops.wm.open_mainfile(filepath=blend)

scene = bpy.context.scene
human = bpy.data.objects.get("Female_Avatar")

if human is None:
    raise Exception("Female_Avatar not found")

# Calculate character bounds
corners = [
    human.matrix_world @ Vector(corner)
    for corner in human.bound_box
]

bottom = min(v.z for v in corners)
top = max(v.z for v in corners)

center_x = sum(v.x for v in corners) / 8
center_y = sum(v.y for v in corners) / 8

# Aim camera at upper body
target = Vector((center_x, center_y, bottom + (top-bottom)*0.68))

# Create camera
bpy.ops.object.camera_add(
    location=(center_x, center_y - 3.0, target.z)
)

camera = bpy.context.object
camera.name = "Presenter_Camera"
camera.rotation_euler = (
    target - camera.location
).to_track_quat('-Z', 'Y').to_euler()

camera.data.lens = 60
scene.camera = camera

# Studio lighting
def add_light(name, location, energy, size):
    bpy.ops.object.light_add(type='AREA', location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = 'DISK'
    light.data.size = size
    light.rotation_euler = (
        target - light.location
    ).to_track_quat('-Z', 'Y').to_euler()

add_light("Key_Light", (center_x-2, center_y-3, target.z+1), 500, 3)
add_light("Fill_Light", (center_x+2, center_y-2, target.z), 250, 3)
add_light("Rim_Light", (center_x, center_y+2, target.z+1), 600, 3)

# Render settings
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "characters/renders/female_presenter_preview.png"

bpy.ops.render.render(write_still=True)

print("Presenter preview rendered successfully.")
