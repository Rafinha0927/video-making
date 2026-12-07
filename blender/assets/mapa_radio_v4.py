"""Primer bloque v4. Una escena vacía por plano, tiempos locales desde 1."""
import json
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
import look

ROOT = Path(__file__).resolve().parents[2]
SHOTS = json.loads((ROOT / "work/shots_v4.json").read_text())


def add(scene, name, data, location):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def light(scene, position, target, watts, color, size):
    data = bpy.data.lights.new("Luz", "AREA")
    data.energy = watts
    data.color = look.linear(color)
    data.shape = "DISK"
    data.size = size
    aim(add(scene, "Luz", data, position), target)
    return data


# Cuadro local del plano 09 en que se dice "luz" (43,60 s): ahí se apaga todo.
APAGON = 14


def _corte(datablock, path, antes, despues, index=-1):
    """Cambio seco de `antes` a `despues` en el cuadro APAGON."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
    for frame, value in ((APAGON - 1, antes), (APAGON, despues)):
        if index >= 0:
            getattr(datablock, path)[index] = value
        else:
            setattr(datablock, path, value)
        datablock.keyframe_insert(path, index=index, frame=frame)


def surface(name, color, relief=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    shader.inputs[0].default_value = (*look.linear(color), 1)
    if relief:
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 42
        noise.inputs["Detail"].default_value = 6
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = relief
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    return mat


def box(scene, mat, center, size, bevel=0.01):
    x, y, z = (s / 2 for s in size)
    vertices = [(a, b, c) for c in (-z, z) for a, b in [(-x,-y),(x,-y),(x,y),(-x,y)]]
    mesh = bpy.data.meshes.new(mat.name)
    mesh.from_pydata(vertices, [], [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.materials.append(mat)
    obj = add(scene, mat.name, mesh, center)
    edge = obj.modifiers.new("Canto", "BEVEL")
    edge.width = bevel
    edge.segments = 3
    return obj


def plate(scene, name, ref, center, width, height, uv, sky=False):
    mat = surface(name, "#ffffff")
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(ROOT / "referencias/storyboard_v4" / ref), check_existing=True)
    tree.links.new(tex.outputs[0], shader.inputs[0])
    if sky:
        tree.links.new(tex.outputs[0], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = .64
    x, z = width / 2, height / 2
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-x,0,-z),(x,0,-z),(x,0,z),(-x,0,z)], [], [(0,1,2,3)])
    layer = mesh.uv_layers.new()
    for loop, coords in zip(layer.data, uv):
        loop.uv = coords
    mesh.materials.append(mat)
    return add(scene, name, mesh, center)


def paper(scene, center, width):
    # Rectificación de las cuatro esquinas de la ilustración de p01.
    obj = plate(scene, "Mapa", "p01.png", center, width, width * 1.79,
                [(0.002,.266),(.516,.315),(.517,.791),(.002,.838)])
    obj.modifiers.new("Papel", "SOLIDIFY").thickness = .003
    return obj


def opening(scene):
    wall = surface("Encalado", "#d1bfaa", .025)
    wood = surface("Madera", "#593522", .008)
    box(scene, wall, (-1.45,.1,1.6), (3.5,.2,6))
    box(scene, wall, (1.5,.1,-.88), (2.4,.2,3))
    paper(scene, (-.34,-.035,1.63), 1.14).rotation_euler.y = .035
    for x in (.32, 1.57):
        box(scene, wood, (x,-.05,1.96), (.11,.21,2.75))
    for z in (.65,3.3):
        box(scene, wood, (.95,-.06,z), (1.46,.32,.14))
    for x in (.56,1.26):
        box(scene, wood, (x,-.04,1.97), (.035,.04,2.6))
    for z in (1.32,2.45):
        box(scene, wood, (.95,-.04,z), (1.26,.04,.035))
    plate(scene, "Ruiz", "p12.png", (-.12,2,1.86), 4.8, 4.7,
          [(.39,.53),(.999,.53),(.999,1),(.39,1)], True)
    light(scene, (-1.9,-2.6,3.5), (0,0,1.4), 185, "#ffcd8b", 2)
    light(scene, (1,-.6,1.6), (0,0,1), 45, "#88b9ef", 1.5)
    return (1.25,-5.2,1.95), (.04,0,1.55), 53


def radio(scene, dark):
    with bpy.data.libraries.load(str(ROOT / "blender/assets/radio-v3.blend")) as (src, dst):
        dst.scenes = [src.scenes[0]]
    source = dst.scenes[0]
    objects = list(source.objects)
    first = objects.index(source.objects["Tinta.022"])
    last = objects.index(source.objects["Dial.041"])
    for obj in objects[first:last+1]:
        scene.collection.objects.link(obj)
        if dark and obj.active_material and obj.active_material.name.startswith("Dial"):
            shader = obj.active_material.node_tree.nodes["Principled BSDF"]
            emit = shader.inputs["Emission Strength"]
            base = shader.inputs[0]
            if dark == "corte":
                if "apagado" not in obj.active_material:
                    obj.active_material["apagado"] = 1
                    _corte(emit, "default_value", emit.default_value, 0)
                    _corte(base, "default_value", base.default_value[0], .11, 0)
                    _corte(base, "default_value", base.default_value[1], .14, 1)
                    _corte(base, "default_value", base.default_value[2], .17, 2)
            else:
                emit.default_value = 0
                base.default_value = (.11,.14,.17,1)
    bpy.data.scenes.remove(source)


def detail(scene, dark):
    # El 09 empieza con la luz del 03 y se apaga en la palabra "luz".
    radio(scene, "corte" if dark else False)
    box(scene, surface("Mesa", "#713720", .006), (.8,0,-.09), (5,3,.18))
    box(scene, surface("Pared", "#786357", .014), (.8,2,1), (6,.2,6))
    a = light(scene, (-1,-1.6,2.7), (.9,0,.6), 240, "#ffb453", 1.6)
    b = light(scene, (2.4,-1.8,1.8), (1,0,.65), 90, "#ffe2ba", 1)
    if dark:
        for data, watts, color in ((a, 85, "#6dbfff"), (b, 42, "#609ce9")):
            _corte(data, "energy", data.energy, watts)
            new = look.linear(color)
            for i in range(3):
                _corte(data, "color", data.color[i], new[i], i)
    return (1.62,-3.06,1.07), (1.12,-.61,.65), 55


def clump(scene, mud, rng, position, radius):
    mesh = bpy.data.meshes.new("Barro")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    for vertex in bm.verts:
        vertex.co *= rng.uniform(.78,1.15)
    bm.to_mesh(mesh)
    bm.free()
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(mud)
    obj = add(scene, "Barro", mesh, position)
    obj.scale = (1.4, .85, .49)
    obj.rotation_euler.z = rng.uniform(-2,2)


def closing(scene):
    radio(scene, True)
    mud = surface("Lodo", "#554942", .06)
    mud.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .32
    box(scene, mud, (0,0,-.14), (16,18,.64))
    sheet = paper(scene, (.37,-1.53,.203), .97)
    sheet.rotation_euler = (-1.57,0,-.47)
    rng = random.Random(1985)
    for i in range(115):
        x, y = rng.uniform(-1,2), rng.uniform(-3,.3)
        if abs(x-.37) < .39 and abs(y+1.53) < .56:
            continue
        r = rng.uniform(.035,.22)
        clump(scene, mud, rng, (x,y,.155), r)
    for i in range(32):
        clump(scene, mud, rng, (rng.uniform(.15,1.63),-.72,.19), rng.uniform(.06,.18))
    for i in range(18):
        clump(scene, mud, rng, (rng.uniform(-.45,.35),-2.27,.19), rng.uniform(.08,.21))
    light(scene, (-2,1,4), (0,-1,0), 610, "#ffe4c6", 3)
    light(scene, (2,-3,4), (0,0,0), 310, "#abc7df", 4)
    return (-.35,-4.65,3.42), (.68,-1.02,.46), 44


def build(scene, number):
    shot = SHOTS[number-1]
    scene.render.engine = "CYCLES"
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 1, shot["b"] - shot["a"]
    scene.world = bpy.data.worlds.new(shot["id"])
    scene.world.color = (.008,.018,.035)
    if number == 1:
        view = opening(scene)
    elif number == 14:
        view = closing(scene)
    else:
        view = detail(scene, number == 9)
    position, target, lens = view
    camera = add(scene, shot["id"], bpy.data.cameras.new(shot["id"]), position)
    camera.data.lens = lens
    aim(camera, target)
    scene.camera = camera
    look.apply(scene)
