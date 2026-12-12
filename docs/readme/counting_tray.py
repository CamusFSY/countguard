"""Render the S3 explanatory still with Blender 4.3 Cycles, using the Q1 public record."""
from pathlib import Path
from math import cos, sin, pi, radians
import json
import os
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = json.loads((ROOT / "docs/readme/console-record.json").read_text())["requests"][0]["rows"]
women = [row for row in PUBLIC if row["group"][0] == 8532]
assert women[0]["count"] == 12 and women[1]["status"] == "suppressed"
assert "count" not in women[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.getenv("TRAY_SAMPLES", "72"))
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 8
scene.render.resolution_x = int(os.getenv("TRAY_WIDTH", "1960"))
scene.render.resolution_y = round(scene.render.resolution_x * 0.72)
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new('Daylight')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.87, 0.92, 1, 1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value = .56
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = True
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = os.getenv("TRAY_OUTPUT", str(ROOT / "docs/project/assets/counting-tray.png"))


def surface(name, rgb, roughness, metallic=0, coat=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    inputs = mat.node_tree.nodes.get('Principled BSDF').inputs
    inputs['Base Color'].default_value = (*rgb, 1)
    inputs['Roughness'].default_value = roughness
    inputs['Metallic'].default_value = metallic
    inputs['Coat Weight'].default_value = coat
    inputs['Coat Roughness'].default_value = .15
    return mat


def rounded(name, center, dims, corner, mat, bevel=.025):
    # Model the rounded plan separately from the small, polished edge bevel.
    x, y, z = center
    w, h, depth = dims
    outline = []
    for j, (u, v) in enumerate([(1,1), (-1,1), (-1,-1), (1,-1)]):
        for idx in range(13):
            angle = (j + idx/12) * pi/2
            outline.append((u*(w/2-corner)+corner*cos(angle), v*(h/2-corner)+corner*sin(angle)))
    n = len(outline)
    verts = [(a, b, dz) for dz in (-depth/2, depth/2) for a,b in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, n*2))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i,j,j+n,i+n))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (x,y,z)
    obj.data.materials.append(mat)
    for face in mesh.polygons:
        face.use_smooth = True
    edge = obj.modifiers.new('Machined edges', 'BEVEL')
    edge.width = bevel
    edge.segments = 5
    obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj


def light(xyz, size, strength, tint, depth):
    bpy.ops.object.light_add(type="AREA", location=xyz)
    lamp = bpy.context.object
    lamp.rotation_euler = (-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    lamp.data.energy = strength
    lamp.data.shape = 'RECTANGLE'
    lamp.data.size = size
    lamp.data.size_y = depth
    lamp.data.color = tint


porcelain = surface("Porcelain", (.89,.87,.79),.27,.11,.2)
rim = surface("Satin aluminium",(.4,.47,.43),.28,.8)
liner = surface("Celadon",(.50,.65,.60),.37,.13,.13)
enamel = surface("Teal glass enamel",(.004,.138,.122),.17,.39,.65)
copper = surface("Copper oxide",(.42,.088,.026),.3,.42)
brass = surface("Copper",(.83,.265,.095),.29,.62,.12)
light_gold = surface("Raised type",(.98,.69,.38),.23,.45,.22)

for x in [-2.15,2.15]:
    rounded("Base", (x,0,.21),(3.99,3.36,.42),.38,porcelain,.10)
    rounded("Gasket", (x,0,.38),(3.985,3.355,.054),.37,rim,.016)
    rounded("Rim", (x,0,.485),(3.995,3.365,.17),.38,porcelain,.048)

rounded("Inlay",(-2.15,0,.56),(3.67,3.035,.057),.277,liner,.022)
for i in range(women[0]['count']):
    x = -2.15 + (.865*(i%4-1.5))
    y = .914*(i//4-1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.408,depth=.054,location=(x,y,.597))
    seat = bpy.context.object
    seat.data.materials.append(rim)
    edge = seat.modifiers.new("Lip","BEVEL")
    edge.width = .024
    edge.segments = 5
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=28,radius=.39, location=(x,y,.84))
    counter = bpy.context.object
    counter.data.materials.append(enamel)
    bpy.ops.object.shade_smooth()

# The second tray has a single opaque surface. Its geometry is independent of the hidden count.
rounded("Opaque cover",(2.15,0,.61),(3.71,3.08,.18),.275,brass,.055)
rounded("Recess",(2.15,0,.705),(3.54,2.91,.04),.2,copper,.015)
for j in range(41):
    x = 2.15 + (j-20)*.085
    extent = 2.86 - max(abs(j-20)-18, 0)**2*.047
    rounded("Reeded copper",(x,0,.735),(.06,extent,.056),.029,brass,.022)
rounded("Inscription plate",(2.15,0,.775),(1.17,1.40,.09),.22,copper,.04)
bpy.ops.object.text_add(location=(2.15,0,.819))
glyph = bpy.context.object
glyph.data.body = "?"
glyph.data.font = bpy.data.fonts.load(str(ROOT/'video/public/fonts/InterDisplay-SemiBold.otf'))
glyph.data.align_x = 'CENTER'
glyph.data.align_y = 'CENTER'
glyph.data.size = 1.55
glyph.data.extrude = .018
glyph.data.bevel_depth = .01
glyph.data.materials.append(light_gold)

bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0))
floor = bpy.context.object
floor.is_shadow_catcher = True
floor.data.materials.append(porcelain)
light((-4,4,8),4,1050,(1,.91,.8),3.1)
light((5,1,7),3,425,(.77,.89,1),.52)
light((-2,-4,5),3,185,(1,.99,.92),1.35)
bpy.ops.object.camera_add(location=(2.4,-7.5,11.5))
camera = bpy.context.object
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 9.98
camera.rotation_euler = (Vector((.05,-.18,.42))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera = camera
bpy.ops.render.render(write_still=True)
