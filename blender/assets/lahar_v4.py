"""Escenas estáticas del lahar. Unidades métricas en el plano de escala."""
import json
from math import cos, sin, pi, atan2
from pathlib import Path
from random import Random

import bmesh
import bpy
from mathutils import Vector, noise
import look

ROOT = Path(__file__).resolve().parents[2]
SHOTS = json.loads((ROOT / 'work/shots_v4.json').read_text())


class Set:
    def __init__(self, scene, number):
        self.scene = scene
        self.rng = Random(1985 + number)
        self.cache = {}
        shot = SHOTS[number - 1]
        scene.render.engine = 'CYCLES'
        scene.render.fps = 30
        scene.frame_start = 1
        scene.frame_end = shot['b'] - shot['a']
        scene.world = bpy.data.worlds.new(shot['id'])
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.013,.045,.078,1)
        look.apply(scene)
        self.mat('Roca', '#245062', bump=.17)
        self.mat('Sombra', '#102f3c', bump=.1)
        self.mat('Lodo', '#805338', bump=.052, rough=.41)
        self.mat('Espuma', '#cb9360', rough=.37)
        self.mat('Tronco', '#39231b', bump=.08)
        self.mat('Tinta', '#211514')
        self.mat('Cal fría', '#d3d6c6', bump=.025)
        self.mat('Teja', '#984e31', bump=.05)
        self.mat('Teja clara', '#bc704e')
        self.mat('Luz', '#ffac48', glow=3.5)
        self.mat('Lluvia', '#84b7c5', glow=.18)

    def mat(self, name, color, glow=0, bump=0, rough=.65):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        tree = mat.node_tree
        bsdf = tree.nodes['Principled BSDF']
        rgba = (*look.linear(color), 1)
        bsdf.inputs[0].default_value = rgba
        bsdf.inputs['Roughness'].default_value = rough
        if glow:
            bsdf.inputs['Emission Color'].default_value = rgba
            bsdf.inputs['Emission Strength'].default_value = glow
        if bump:
            tex = tree.nodes.new('ShaderNodeTexNoise')
            tex.inputs['Scale'].default_value = 32
            tex.inputs['Detail'].default_value = 5
            normal = tree.nodes.new('ShaderNodeBump')
            normal.inputs['Distance'].default_value = bump
            tree.links.new(tex.outputs['Fac'], normal.inputs['Height'])
            tree.links.new(normal.outputs[0], bsdf.inputs['Normal'])
        self.cache[name] = mat
        return mat

    def add(self, name, data, point):
        obj = bpy.data.objects.new(name, data)
        self.scene.collection.objects.link(obj)
        obj.location = point
        return obj

    def shape(self, name, point, size, kind='box', rotation=(0,0,0)):
        key = name, kind
        if key not in self.cache:
            mesh = bpy.data.meshes.new(name)
            bm = bmesh.new()
            if kind == 'box':
                bmesh.ops.create_cube(bm, size=1)
            elif kind == 'disk':
                bmesh.ops.create_cone(bm, cap_ends=True, segments=48,
                                      radius1=.5, radius2=.5, depth=1)
            else:
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5)
                if kind == 'rock':
                    for v in bm.verts:
                        v.co *= self.rng.uniform(.76, 1.24)
                else:
                    for face in bm.faces:
                        face.smooth = True
            bm.to_mesh(mesh)
            bm.free()
            mesh.materials.append(self.cache[name])
            self.cache[key] = mesh
        obj = self.add(name, self.cache[key], point)
        obj.scale = size
        obj.rotation_euler = rotation
        return obj

    def beam(self, name, a, b, width):
        start, end = Vector(a), Vector(b)
        obj = self.shape(name, (start+end)/2, (width,width,(end-start).length))
        obj.rotation_euler = (end-start).to_track_quat('Z','Y').to_euler()

    def grid(self, name, nx, ny, sample):
        verts = [sample(i/nx, j/ny) for j in range(ny+1) for i in range(nx+1)]
        faces = []
        for j in range(ny):
            for i in range(nx):
                k = j*(nx+1)+i
                faces.append((k,k+1,k+nx+2,k+nx+1))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(self.cache[name])
        for face in mesh.polygons:
            face.use_smooth = True
        return self.add(name, mesh, (0,0,0))

    def camera(self, position, target, lens=50, ortho=None):
        data = bpy.data.cameras.new('Cámara')
        data.lens = lens
        if ortho:
            data.type = 'ORTHO'
            data.ortho_scale = ortho
        cam = self.add('Cámara', data, position)
        cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        self.scene.camera = cam

    def light(self, position, target, power, color, size):
        data = bpy.data.lights.new('Área', 'AREA')
        data.shape = 'DISK'
        data.size = size
        data.energy = power
        data.color = look.linear(color)
        lamp = self.add('Área', data, position)
        lamp.rotation_euler = (Vector(target)-lamp.location).to_track_quat('-Z','Y').to_euler()

    def log(self, center, vector, radius):
        c, v = Vector(center), Vector(vector)
        self.beam('Tronco', c-v, c+v, radius)
        self.beam('Tronco', c, c+v*.65+Vector((-.35,.12,.46)), radius*.52)
        self.beam('Tronco', c-v*.4, c-v*.6+Vector((.36,.1,.28)), radius*.37)


def turbulence(x, y):
    return noise.fractal(Vector((x,y,.37)), .9, 2.1, 4, noise_basis='PERLIN_NEW')


def scale(s):
    r = s.rng
    s.camera((0,-45,1.4), (0,0,14), 39)
    s.light((-8,-12,35), (-4,0,12), 10800, '#ffcf88', 12)
    s.light((9,-12,22), (5,0,14), 7600, '#8acfff', 12)
    s.light((0,-10,4), (0,-11,0), 1050, '#ffbb59', 4)
    s.shape('Lodo', (0,0,-.18), (140,140,.35))
    for side in (-1,1):
        for i in range(22):
            x = side*r.uniform(14,19)
            s.shape('Roca' if i%3 else 'Sombra', (x,r.uniform(-7,18),r.uniform(5,32)),
                    (r.uniform(7,10),12,r.uniform(18,41)), 'rock', (0,r.uniform(-.18,.18),0))
    s.mat('Espectro', '#52879a', glow=.52)
    s.mat('Trazo', '#b9f5ff', glow=1.35)
    s.shape('Espectro', (6.1,1.6,15), (7.2,3,30))
    for level in range(10):
        z = 3*level
        s.shape('Trazo', (6.1,0,z+.10), (7.34,.08,.085))
        for x in (3.9,6.1,8.3):
            s.shape('Trazo', (x,-.02,z+1.52), (1.36,.12,1.68))
            s.shape('Espectro', (x,-.1,z+1.52), (1.16,.08,1.48))
            s.shape('Trazo', (x,-.16,z+1.52), (.045,.03,1.45))
    for x in (2.5,9.7):
        s.shape('Trazo', (x,-.04,15), (.11,.09,30))
    s.shape('Trazo', (6.1,0,30), (7.4,.17,.16))

    def front(u,v):
        x = -13+14.9*u
        z = 30*v + v**4*(1.1*sin(9*u)+.54*sin(23*u))
        y = -.7-4.2*(1-v)**6-1.6*v**9 + turbulence(x*.46,z*.095)*1.7
        return x,y,z
    s.grid('Lodo', 112,148,front)
    for i in range(330):
        u = r.random()
        v = r.choice([r.random()**4, 1-r.random()**6])
        x,y,z = front(u,v)
        d = r.uniform(.06,.78)
        s.shape('Espuma' if i%6==0 else 'Lodo', (x,y-r.random()*1.4,z+r.uniform(0,1)),
                (d,d,d*r.uniform(.65,1.4)), 'ball')
    for i in range(48):
        x,y,z = front(r.random(),r.random())
        d = r.uniform(.24,1.65)
        s.shape('Tronco', (x,y-.52,z), (d,d,d*.83), 'rock')
    s.log((-4,-3.3,12), (1.4,.2,-2.1), .49)
    s.log((-7,-3.6,23), (-1.65,.2,-1.2), .37)
    # Silueta humana de 1,70 m en la base de la comparación.
    s.mat('Mostaza v4','#f5a400', glow=.45)
    s.shape('Tinta', (0,-12,1.47), (.48,.45,.46), 'ball')
    s.shape('Mostaza v4', (0,-12,.99), (.46,.32,.67), 'ball')
    for side in (-1,1):
        s.beam('Tinta', (side*.10,-12,.76), (side*.2,-12,.02), .12)
        s.beam('Tinta', (side*.18,-12,1.17), (side*.34,-12,.76), .09)


def aerial(s):
    r = s.rng
    s.camera((0,-24,53), (0,0,0), ortho=43)
    s.light((-8,-2,21), (0,1,0), 4900, '#93d6ff', 14)
    s.light((5,15,14), (0,3,0), 2900, '#ffca86', 8)
    s.shape('Sombra', (0,0,-.4), (55,70,.8))
    for side in (-1,1):
        for i in range(48):
            y = r.uniform(4,26)
            x = side*(3.4+max(0,13-y)*1.1+r.uniform(0,8))
            s.shape('Roca' if i%3 else 'Sombra',(x,y,1),(5,7,r.uniform(5,14)),'rock')
    def fan(u,v):
        t = 2*u-1
        width = 2.3+9*(1-v)**2
        x = t*width+.65*sin(10*v)
        y = -7+v*32+(1-v)**5*(4*t*t+.64*sin(31*t)+.49*sin(54*t))
        z = .24+(1-t*t)*(.45+.18*sin(26*v+5*t*t))+.27*turbulence(x*.63,y*.58)
        return x,y,z
    s.grid('Lodo',160,168,fan)
    for i in range(95):
        x,y,z = fan(r.random(),r.uniform(.01,.68))
        d = r.uniform(.1,.52)
        s.shape('Tronco',(x,y,z),(d,d*1.4,d),'rock')
    s.log((1,.2,1),(.31,1.6,.04),.23)
    for row in range(8):
        for col in range(13):
            x = (col-6)*2.15
            y = -10-row*1.86+.26*x
            if row%3==2 or col%4==3:
                continue
            s.shape('Roca',(x,y,.39),(1.7,1.35,.78), rotation=(0,0,.25))
            for side in (-1,1):
                s.shape('Teja',(x-side*.09,y+side*.36,.97),(1.84,.86,.13),
                        rotation=(-side*.47,0,.25))
            for side in (-1,1):
                s.shape('Luz',(x+side*.56,y-.83,.61),(.29,.29,.18),'ball')
            if col%4==1 and row%3==0:
                s.light((x,y-1,2.2),(x,y-1,0),240,'#ffa338',2)


def build(scene, number):
    stage = Set(scene, number)
    if number == 7:
        scale(stage)
    elif number == 8:
        aerial(stage)
    elif number == 12:
        roofs(stage)


def house(s, x, y, height):
    s.shape('Cal fría', (x,y,height-1.55), (4,4.8,3.1))
    for sign in (-1,1):
        for offset in (-1.45,0,1.45):
            s.shape('Sombra', (x+sign*2.01,y+offset,height-.81), (.05,.76,1.18))
        s.shape('Teja', (x+sign*1.1,y,height+.5), (2.46,5,.13),
                rotation=(0,sign*atan2(1,2.2),0))
        for k in range(24):
            row = y-2.45+k*.21
            s.beam('Teja clara' if k%4 else 'Teja', (x,row,height+1.07),
                   (x+sign*2.2,row,height+.07), .083)
        for k in range(1,7):
            s.shape('Tronco', (x+sign*k*.315,y,height+1.07-k*.143), (.036,5,.034))
    s.shape('Teja clara',(x,y,height+1.12),(.18,5,.18))


def tower(s, x, y):
    s.shape('Cal fría',(x,y,4.3),(2.85,2.85,9))
    for z in (5.8,8.85):
        s.shape('Cal fría',(x,y,z),(3.1,3.1,.21))
    for side in (-1,1):
        s.shape('Sombra',(x+side*1.433,y,7.36),(.06,1.04,1.85))
        s.shape('Sombra',(x,y+side*1.433,7.36),(1.04,.06,1.85))
        s.shape('Sombra',(x,y+side*1.433,8.23),(1.04,.06,1.04),'ball')
    for color, radius, depth in [('Sombra',1.85,1.45),('Cal fría',1.59,1.51)]:
        s.shape(color, (x,y-depth,4.42),(radius,radius,.1),'disk',(pi/2,0,0))
    for i in range(12):
        angle = i*pi/6
        s.shape('Tinta',(x+.65*sin(angle),y-1.58,4.42+.65*cos(angle)),
                (.06,.04,.15),rotation=(0,angle,0))
    for dx,dz in [(-.25,.36),(.06,.59)]:
        s.beam('Tinta',(x,y-1.62,4.42),(x+dx,y-1.62,4.42+dz),.075)
    for i in range(15):
        w = 3.42*(1-i/15)
        s.shape('Teja',(x,y,9+i*.125),(w,w,.16))
    s.beam('Tronco',(x,y,10.74),(x,y,11.7),.09)
    s.beam('Tronco',(x-.32,y,11.38),(x+.32,y,11.38),.09)
    s.shape('Roca',(x-3.6,y+2,4),(5.2,5.2,5.8),'ball')


def roofs(s):
    r = s.rng
    s.camera((9,-20,14),(0,1,2.4),lens=40)
    s.light((-6,14,13),(0,0,0),6500,'#b4e4ff',7)
    s.light((6,-6,14),(-2,3,4),3600,'#9ed8ff',9)
    s.light((-7,-4,8),(-4,1,1),950,'#ffc183',5)
    s.cache['Lodo'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .21
    def flood(u,v):
        x,y = u*36-18,v*50-18
        return x,y,.17*turbulence(x*1.4,y*.78)+.055*sin(8*x+2*y)
    s.grid('Lodo',208,266,flood)
    for row in range(-3,6):
        for side in (-1,1):
            if row == 2 and side == -1:
                continue
            house(s,side*5.15,row*5, r.uniform(.36,1.23))
    tower(s,-2.6,9.5)
    for i in range(52):
        x = r.uniform(-2.9,2.9)
        y = r.uniform(-10,16)
        if i%6 == 0:
            s.log((x,y,.18),(r.uniform(-.7,.7),1,.08),.16)
        else:
            d = r.uniform(.08,.46)
            s.shape('Tronco',(x,y,.09),(d,d*1.6,d*.62),'rock')
    for i in range(65):
        s.shape('Sombra',(r.uniform(-19,18),r.uniform(17,26),0),
                (5,7,r.uniform(8,21)),'rock')
    for i in range(1150):
        x,y,z = r.uniform(-12,12),r.uniform(-10,16),r.uniform(0,13)
        s.beam('Lluvia',(x,y,z),(x+.085,y,z+r.uniform(.26,.68)),.012)
