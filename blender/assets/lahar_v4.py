"""Escenas estáticas del lahar. Unidades métricas en el plano de escala."""
import json
from math import cos, sin, pi, atan2, exp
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
        self.movers = []
        shot = SHOTS[number - 1]
        scene.render.engine = 'CYCLES'
        scene.render.fps = 30
        scene.frame_start = 1
        scene.frame_end = shot['b'] - shot['a']
        scene.world = bpy.data.worlds.new(shot['id'])
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.004,.017,.029,1)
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
        self.mat('Luz', '#ffac48', glow=6)
        self.mat('Lluvia', '#84b7c5', glow=.19)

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
        self.movers.append(obj)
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


def wet_earth(s):
    """Variación continua de limo y arcilla sobre la geometría deformada."""
    tree = s.cache['Lodo'].node_tree
    bsdf = tree.nodes['Principled BSDF']
    coord = tree.nodes.new('ShaderNodeTexCoord')
    tex = tree.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = .87
    tex.inputs['Detail'].default_value = 5
    tex.inputs['Distortion'].default_value = 1.3
    tree.links.new(coord.outputs['Object'], tex.inputs['Vector'])
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    stops = ramp.color_ramp.elements
    stops[0].position = .21
    stops[0].color = (*look.linear('#31221e'),1)
    stops[1].position = .81
    stops[1].color = (*look.linear('#a78058'),1)
    stops.new(.52).color = (*look.linear('#68503c'),1)
    tree.links.new(tex.outputs[0], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], bsdf.inputs[0])
    bsdf.inputs['Roughness'].default_value = .32


def mist(s, point, size, density):
    mat = bpy.data.materials.new('Bruma azul')
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.remove(tree.nodes['Principled BSDF'])
    volume = tree.nodes.new('ShaderNodeVolumeScatter')
    volume.inputs['Density'].default_value = density
    volume.inputs['Color'].default_value = (.46,.71,.85,1)
    volume.inputs['Anisotropy'].default_value = .32
    tree.links.new(volume.outputs[0],tree.nodes['Material Output'].inputs['Volume'])
    s.cache['Bruma'] = mat
    s.shape('Bruma',point,size)


def tower_scale(s):
    # Las franjas y los balcones se repiten cada tres metros.
    s.mat('Espectro','#345561',glow=.42)
    s.mat('Trazo','#a8e3ee',glow=.88)
    s.mat('Galería','#508b9c',glow=.52)
    s.shape('Espectro',(6.1,1.6,15),(7.2,3,30))
    for level in range(10):
        z = 3*level
        s.shape('Galería',(6.1,0,z+.12),(7.4,.16,.17))
        for x in (3.65,5.5,6.7,8.55):
            s.shape('Trazo',(x,-.02,z+1.51),(1.08,.12,1.64))
            s.shape('Espectro',(x,-.1,z+1.51),(.94,.08,1.48))
            s.shape('Galería',(x,-.16,z+1.51),(.056,.03,1.45))
        s.shape('Galería',(6.1,-.46,z+.34),(3.56,.99,.22))
        for x in (4.43,5.26,6.1,6.94,7.77):
            s.shape('Trazo',(x,-.94,z+.82),(.05,.06,.86))
        s.shape('Trazo',(6.1,-.94,z+1.24),(3.46,.08,.08))
    for x in (2.5,9.7):
        s.shape('Trazo',(x,-.04,15),(.11,.09,30))
    s.shape('Trazo',(6.1,0,30),(7.4,.17,.16))
    s.shape('Galería',(5.5,1,30.39),(2.7,1.8,.76))


def frame(s, t):
    return 1 + round(t*(s.scene.frame_end-1))


def pose(s, obj, t, position, size=None):
    obj.location = position
    obj.keyframe_insert('location', frame=frame(s,t))
    if size is not None:
        obj.scale = size
        obj.keyframe_insert('scale', frame=frame(s,t))


def group(s, name, parts, pivot=(0,0,0)):
    parent = s.add(name, None, pivot)
    for obj in parts:
        obj.location -= Vector(pivot)
        obj.parent = parent
    return parent


def ripple(s, surfaces, motion, strength):
    # Coordenadas compartidas para que la cresta y el frente permanezcan unidos.
    origin = s.add('Corriente', None, (0,0,0))
    origin.parent = surfaces[0].parent
    tex = bpy.data.textures.new('Remolinos', type='CLOUDS')
    tex.noise_scale = .86
    tex.noise_depth = 2
    for surface in surfaces:
        modifier = surface.modifiers.new('Oleaje', 'DISPLACE')
        modifier.texture = tex
        modifier.texture_coords = 'OBJECT'
        modifier.texture_coords_object = origin
        modifier.direction = 'Y' if motion[2] else 'Z'
        modifier.strength = strength
    for k in range(6):
        pose(s, origin, k/5, Vector(motion)*(k/5))


def scale(s):
    r = s.rng
    s.camera((-.7,-44,1.7),(.1,0,14.7),38)
    s.light((-10,-9,32),(-4,0,11),8000,'#ffce8a',10)
    s.light((8,-11,26),(6,0,14),3100,'#82c7ed',13)
    s.light((-3,-1,37),(-4,-5,24),6800,'#ffdea4',8)
    s.light((0,-8,3),(0,-12,0),900,'#ffbd64',3)
    mist(s,(0,6,16),(44,31,42),.011)
    tower_scale(s)
    for side in (-1,1):
        def cliff(u,v):
            y,z = u*49-24,v*53-3
            x = 10.8+.23*y+1.55*sin(.24*y+.12*z)+turbulence(y*.45,z*.115)*2.4
            return side*(x+1.6),y,z
        s.grid('Roca',98,86,cliff)
        for i in range(48):
            y = r.uniform(-25,-10)
            x = side*(11.7+y*.25+r.uniform(-1.5,1.4))
            s.shape('Sombra',(x,y,.15),(r.uniform(2,5),4,r.uniform(1,6)),'rock')
    def ground(u,v):
        x,y = u*40-20,v*45-34
        return x,y,.09*turbulence(x*1.5,y*2)
    s.grid('Lodo',130,145,ground)
    def front(u,v):
        x = -14+16.45*u
        crest = 29.2+1.8*sin(5*u)+.85*sin(17*u)+.31*sin(49*u)
        z = crest*v
        y = -.7-8*(1-v)**5-3.4*v**10+1.24*turbulence(x*.45,z*.18)
        y += .32*sin(4*x+.6*z+sin(x+z))+.48*sin(2*x+.3*z)
        return x,y,z
    s.movers.clear()
    wall = s.grid('Lodo',175,182,front)
    # La cresta se pliega sobre el frente en una lámina continua.
    def curl(u,v):
        x,y,z = front(u,1)
        a = pi*v
        depth = 1.1+.47*sin(21*u)+.23*sin(43*u)
        return x,y-depth*(1-cos(a)),z+depth*sin(a)-v**6*(1+sin(33*u))
    crest = s.grid('Lodo',175,24,curl)
    spray_start = len(s.movers)
    for i in range(380):
        u = r.random()
        x,y,z = curl(u,r.random())
        d = r.uniform(.03,.22)
        s.shape('Espuma' if i%4==0 else 'Lodo',(x,y-r.random()*2,z+r.random()**3*2),
                (d,d,d*1.35),'ball')
    spray = s.movers[spray_start:]
    for i in range(78):
        x,y,z = front(r.random(),r.random()**2)
        d = r.uniform(.14,1.95)
        s.shape('Tronco' if i%3 else 'Roca',(x,y-.35,z),(d,d,d*.79),'rock',(r.random(),r.random(),0))
    wave = s.movers.copy()
    for i in range(70):
        x,y = r.uniform(-9,8),r.uniform(-11,-5)
        d = r.uniform(.12,2.3)
        s.shape('Lodo' if i%3 else 'Tronco',(x,y,.16),(d*1.5,d,d*.8),'rock')
    s.movers.clear()
    s.log((-4,-3.3,12),(1.4,.2,-2.1),.49)
    s.log((-7,-3.6,23),(-1.65,.2,-1.2),.37)
    logs = s.movers.copy()
    rise = group(s, 'Frente de treinta metros', wave)
    for t, height, depth in [(0,.26,4),(.32,.56,2.8),(.69,.93,.65),(.83,1,0),(1,.98,-.72)]:
        pose(s, rise, t, (0,depth,0), (1,1,height))
    ripple(s, [wall, crest], (0,0,-8), .44)
    for i, obj in enumerate(spray):
        base = obj.location.copy()
        phase = i * 2.39996
        for k in range(13):
            t = k/12
            a = phase+t*(13+i%7)
            pose(s, obj, t, base+Vector((.19*sin(a),.42*cos(a),.66*sin(a))))
    for i in range(2):
        parts = logs[3*i:3*i+3]
        pivot = parts[0].location.copy()
        drift = group(s, 'Árbol arrastrado', parts, pivot)
        drift.parent = rise
        for t in (0,.32,.66,1):
            pose(s, drift, t, pivot+Vector((sin(t*4+i),-.65*t,5-7*t)))
            drift.rotation_euler.y = (1 if i else -1)*(t-.7)*1.7
            drift.keyframe_insert('rotation_euler',frame=frame(s,t))
    s.mat('Mostaza v4','#f5a400',glow=.32)
    s.shape('Tinta',(0,-13,1.47),(.5,.46,.47),'ball')
    s.shape('Mostaza v4',(0,-13,.99),(.46,.32,.67),'ball')
    for side in (-1,1):
        s.beam('Tinta',(side*.1,-13,.76),(side*.2,-13,.02),.12)
        s.beam('Tinta',(side*.18,-13,1.17),(side*.34,-13,.76),.09)


def village(s):
    r = s.rng
    angle = .31
    def town(x,y,z):
        return x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle)-13,z
    for row in range(-5,4):
        for col in range(-9,10):
            x = col*1.42+(col//3)*.7
            y = row*1.21+(row//2)*.51
            if y>2 and abs(x)>8 or r.random()<.07:
                continue
            h = r.uniform(.44,.92)
            w = r.uniform(.94,1.33)
            s.shape('Roca',town(x,y,h/2),(w,.98,h),rotation=(0,0,angle))
            for side in (-1,1):
                s.shape('Teja' if (col+row)%3 else 'Tronco',town(x,y+side*.26,h+.13),
                        (w+.08,.62,.09),rotation=(-side*.46,0,angle))
                if r.random()<.7:
                    s.shape('Luz',town(x+side*.29,y-.502,h*.49),(.15,.04,.19),rotation=(0,0,angle))
            if col%3==0 and row%2==0:
                s.shape('Luz',town(x-.97,y-.82,.65),(.14,.14,.16),'ball')
                s.light(town(x-.97,y-.82,1.26),town(x-.97,y-.82,0),75,'#ff983e',.85)
    for x in (-4.7,5.5):
        s.shape('Cal fría',town(x,3,1.12),(.82,.87,2.24),rotation=(0,0,angle))
        for k in range(6):
            w = 1-.15*k
            s.shape('Teja',town(x,3,2.27+.12*k),(w,w,.14),rotation=(0,0,angle))


def aerial(s):
    r = s.rng
    s.camera((0,-29,49),(0,0,0),ortho=42)
    s.light((-13,9,17),(0,1,0),3900,'#77b8da',11)
    s.light((3,18,12),(0,0,0),2700,'#ffe0ac',6)
    s.light((7,-12,16),(0,-11,0),950,'#86bce6',10)
    mist(s,(0,16,5),(45,18,14),.014)
    s.shape('Sombra',(0,0,-.4),(55,70,.8))
    for side in (-1,1):
        def slope(u,v):
            y = v*34-5
            rim = 2.5+max(0,14-y)**1.26*.49+sin(y*.55)*.55
            x = rim+u*12
            height = (1-exp(-u*7))*(5+.19*y)+1.92*turbulence(x*.47,y*.39)
            return side*x,y,max(.04,height)
        s.grid('Roca',94,116,slope)
        for i in range(160):
            y = r.uniform(2,22)
            x = side*(3.1+max(0,14-y)**1.26*.49+r.uniform(0,4))
            d = r.uniform(.34,1.8)
            s.shape('Sombra',(x,y,.43),(d,d*1.4,d*2.4),'rock')
    def fan(u,v):
        t = 2*u-1
        width = 2.3+9.6*(1-v)**2-.92*exp(-v*39)
        x = t*width+1.28*sin(9*v)+.26*sin(17*v+4*t)
        fingers = 1.12*sin(12*t+.5)+.35*sin(21*t)+.11*sin(39*t)
        y = -7.45+v*33+(1-v)**6*(4.7*t*t+fingers+1.3*t**12)
        eddy = sin(6*y/5+3*t+sin(x*.91))+.5*sin(x*2-y)
        z = .14+(1-t*t)*(.52+.22*eddy)+.12*turbulence(x*.97,y*.77)
        z += .085*sin(23*t+eddy*2+2*turbulence(x*.3,y*.26))+.36*exp(-v*47)
        return x,y,z
    s.movers.clear()
    current = s.grid('Lodo',196,205,fan)
    def lip(u,v):
        x,y,z = fan(u,0)
        return x,y-.41*sin(v*pi*.88),z*(1-v**1.8)
    leading = s.grid('Lodo',196,9,lip)
    for i in range(135):
        x,y,z = fan(r.random(),r.uniform(.01,.75))
        d = r.uniform(.09,.65)
        s.shape('Tronco',(x,y,z),(d,d*1.4,d*.77),'rock')
    for i in range(9):
        x,y,z = fan(r.uniform(.1,.9),r.uniform(.04,.55))
        s.log((x,y,z+.1),(r.uniform(-.6,.6),r.uniform(.41,1.28),.05),.13)
    stream = group(s, 'Salida del cañón', s.movers.copy())
    for t, width, advance in [(0,.32,14),(.35,.55,8.4),(.72,.84,3.3),(1,1,0)]:
        pose(s, stream, t, (0,advance,0), (width,1,1))
    ripple(s, [current, leading], (0,-5,0), .24)
    village(s)


def build(scene, number):
    stage = Set(scene, number)
    wet_earth(stage)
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
    for dx in (-1.35,1.35):
        for dy in (-1.35,1.35):
            s.shape('Pátina',(x+dx,y+dy,4.4),(.24,.24,8.82))
            for z in (5.57,8.64):
                s.shape('Cal fría',(x+dx,y+dy,z),(.39,.39,.27))
    for z in (3.13,5.8,8.85):
        s.shape('Cal fría',(x,y,z),(3.1,3.1,.21))
    for side in (-1,1):
        s.shape('Sombra',(x+side*1.433,y,7.36),(.06,1.04,1.85))
        s.shape('Sombra',(x,y+side*1.433,7.36),(1.04,.06,1.85))
        s.shape('Sombra',(x,y+side*1.433,8.23),(1.04,.06,1.04),'ball')
    for i in range(16):
        a = i*pi/15
        s.shape('Pátina',(x+.59*cos(a),y-1.49,8.14+.59*sin(a)),
                (.16,.14,.15),rotation=(0,-a,0))
    s.shape('Campana',(x,y-1.49,7.45),(.54,.17,.74),'ball')
    s.shape('Campana',(x,y-1.52,7.18),(.79,.21,.11))
    s.shape('Campana',(x,y-1.54,7.06),(.13,.13,.18),'ball')
    s.beam('Tronco',(x,y-1.5,7.7),(x,y-1.5,8.38),.08)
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
    s.shape('Pátina',(x-3.6,y+2,4),(5.2,5.2,5.8),'ball')
    s.shape('Cal fría',(x-3.6,y+2,2),(5.3,5.3,4.4),'disk')
    for i in range(12):
        a = i*pi/6
        for j in range(8):
            def rib(t):
                return (x-3.6+2.63*cos(a)*cos(t),y+2+2.63*sin(a)*cos(t),4+2.95*sin(t))
            s.beam('Sombra',rib(j*pi/16),rib((j+1)*pi/16),.065)
    s.shape('Pátina',(x-3.6,y+2,7),(.48,.48,.64),'disk')


def roofs(s):
    r = s.rng
    s.camera((10,-20,13.5),(0,1,2.35),lens=41)
    mist(s,(0,15,5),(44,23,21),.029)
    s.light((-3,18,11),(-3,8,5),910,'#91c8eb',7)
    s.light((.5,4,6),(-2.6,9.5,5),325,'#e6f4ff',3)
    s.mat('Follaje','#224438',bump=.34)
    s.mat('Pátina','#82989a',bump=.03)
    s.mat('Campana','#9b713c',rough=.35)
    s.light((-6,14,13),(0,0,0),2650,'#a6d4eb',5)
    s.light((6,-6,14),(-2,3,4),1300,'#92bddb',9)
    s.light((-7,-4,8),(-4,1,1),285,'#ffc183',5)
    s.cache['Lodo'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .21
    def flood(u,v):
        x,y = u*36-18,v*50-18
        return x,y,.17*turbulence(x*1.4,y*.78)+.055*sin(8*x+2*y)
    surface = s.grid('Lodo',208,266,flood)
    ripple(s, [surface], (0,-9,0), .23)
    for row in range(-3,6):
        for side in (-1,1):
            if row == 2 and side == -1:
                continue
            house(s,side*5.15,row*5, r.uniform(.36,1.23))
    tower(s,-2.6,9.5)
    s.movers.clear()
    for i in range(52):
        x = r.uniform(-2.9,2.9)
        y = r.uniform(-10,16)
        if i%6 == 0:
            s.log((x,y,.18),(r.uniform(-.7,.7),1,.08),.16)
        else:
            d = r.uniform(.08,.46)
            s.shape('Tronco',(x,y,.09),(d,d*1.6,d*.62),'rock')
    drift = group(s, 'Restos flotantes', s.movers.copy())
    for t,z in [(0,-1.42),(.4,-.41),(.68,0),(1,.88)]:
        pose(s, surface, t, (0,0,z))
        pose(s, drift, t, (0,6-10*t,z))
    for i in range(95):
        x,y = r.uniform(-22,21),r.uniform(17,31)
        h = r.uniform(4,10)
        s.shape('Sombra',(x,y,0),(7,8,h),'ball')
        for j in range(4):
            s.shape('Follaje',(x+r.uniform(-2,2),y,h*.49),(3.5,3.5,4),'rock')
    for i in range(22):
        x,y = r.choice([-1,1])*r.uniform(7.7,12),r.uniform(-6,17)
        house(s,x,y,r.uniform(.8,2.7))
    for x,y in [(-2.68,-4),(-2.89,4.3),(2.92,2.42),(-4.45,7.65),(2.7,13)]:
        for i in range(16):
            d = r.uniform(.33,1.32)
            s.shape('Follaje',(x+r.uniform(-.64,.64),y+r.uniform(-.56,.56),r.uniform(0,.95)),
                    (d,d,d),'rock')
    s.movers.clear()
    for i in range(2400):
        x,y,z = r.uniform(-12,12),r.uniform(-10,16),r.uniform(-4,47)
        s.beam('Lluvia',(x,y,z),(x+.085,y,z+r.uniform(.23,.56)),.010)

    rain = group(s, 'Lluvia inclinada', s.movers.copy())
    for k in range(11):
        pose(s, rain, k/10, (-.55*k,0,-3.1*k))
