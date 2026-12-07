"""Recortes de tinta en escenarios tridimensionales para el segundo bloque."""
from math import pi, sin, cos
from mathutils import Vector
import bpy
import bmesh

import look
from actuacion_v4 import act, rig
from lahar_v4 import Set, tower, turbulence
from mapa_radio_v4 import plate, radio, box, aim


def materials(s):
    for name, color in {
        'Piel':'#ffd5a1', 'Canela':'#c58054', 'Pelo negro':'#1b1419',
        'Mechón':'#412220', 'Mostaza Andrés':'#f5a400', 'Rosa':'#f66b85',
        'Azul papá':'#85c8d7', 'Oliva':'#839149', 'Marino':'#23405b',
        'Hilo':'#87442c', 'Marfil papel':'#ffe4ad', 'Gris':'#85786a',
        'Añil':'#305e6a', 'Pátina':'#758788', 'Campana':'#b58947'
    }.items():
        mat = s.mat(name,color)
        if name in ('Mostaza Andrés','Rosa','Azul papá','Piel','Canela'):
            look.toon(mat,look.linear(color))
    s.mat('Marco','#58341e',bump=.022)
    s.mat('Madera','#975334',bump=.015)
    s.mat('Piso','#795941',bump=.035,rough=.4)
    s.mat('Piedra','#334852',bump=.15,rough=.22)
    s.mat('Pasto','#49674d',bump=.13)
    s.mat('Fango','#6e6860',bump=.08,rough=.31)
    s.mat('Ceniza','#bfb6a8',glow=.18)
    s.mat('Lámpara','#ffdda6',glow=7)


def stroke(s, mat, points, radius, parent=None):
    data = bpy.data.curves.new(mat,'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = radius
    data.bevel_resolution = 3
    data.use_fill_caps = True
    spline = data.splines.new('BEZIER')
    spline.bezier_points.add(len(points)-1)
    for point, xyz in zip(spline.bezier_points,points):
        point.co = xyz
        point.handle_left_type = point.handle_right_type = 'AUTO'
    data.materials.append(s.cache[mat])
    obj = s.add(mat,data,(0,0,0))
    obj.parent = parent
    return obj


class Puppet:
    """Las coordenadas del dibujo se expresan en radios de cabeza."""
    def __init__(self, s, name, base, size, shirt, lean=0, tilt=0, gaze=1,
                 hands=None, seated=False, back=False):
        s.cast.append(self)
        self.eyes = []
        self.arms = []
        self.s = s
        self.root = s.add(name,None,base)
        self.root.scale = (size,)*3
        self.parent = self.root
        self.skin = 'Canela' if name.startswith('Vecino') else 'Piel'
        girl = name == 'Sofía'
        father = name == 'Papá'
        adult = father or name.startswith('Vecino')
        neck = (3.85 if adult else 3.16) if not seated else 1.35
        hip = (1.82 if adult else 1.48) if not seated else .31
        width = .81 if adult else .53
        if not seated:
            for sign in (-1,1):
                self.line('Tinta',[(sign*.24,hip+.29),(sign*.34,hip*.57),(sign*.4,.16)],.082,.07)
                self.oval('Tinta',sign*.42,.13,.24,.13,.04)
                self.oval('Tronco',sign*.42,.16,.21,.082,-.015)
        else:
            self.oval('Marino',.36,.29,.62,.27,.1)
        self.oval('Tinta',lean*.46,(neck+hip)/2,width+.066,(neck-hip)/2+.25,0,lean*.45)
        self.oval(shirt,lean*.46,(neck+hip)/2,width,(neck-hip)/2+.19,-.055,lean*.45)
        if not back:
            for i in range(3):
                self.oval('Tronco',lean*(.28+i*.18),hip+.25+i*.37,.054,.054,-.124)
            if adult:
                for sign in (-1,1):
                    self.line('Cal fría',[(lean+sign*.49,neck-.09),(lean+sign*.23,neck-.43),
                                          (lean,neck-.12)],.071,-.14)
        for sign in (-1,1):
            arm_start = len(s.movers)
            hand = hands[(sign+1)//2] if hands else (lean+sign*(width+.29),hip+.1)
            shoulder = (lean+sign*width*.69,neck-.31)
            elbow = ((hand[0]+shoulder[0])*.5+sign*.10,(hand[1]+shoulder[1])*.5-.19)
            self.line('Tinta',[shoulder,elbow,hand],.074,-.17)
            if adult:
                self.line(shirt,[shoulder,elbow,hand],.044,-.201)
            self.oval('Tinta',*hand,.139,.13,-.215)
            if adult:
                self.oval(self.skin,*hand,.098,.092,-.27)
            pivot = (shoulder[0],0,shoulder[1])
            self.arms.append(rig(s,name+' · brazo',s.movers[arm_start:],pivot,self.root))
        if father:
            fingers = len(s.movers)
            for dx in (-.145,-.046,.055,.145):
                tip = (1.11+dx,4.86-abs(dx)*.52)
                base = (1.11+dx*.55,4.55)
                self.line('Tinta',[base,tip],.055,-.251)
                self.line(self.skin,[base,tip],.031,-.30)
            for finger in s.movers[fingers:]:
                finger.parent = self.arms[1]
                finger.location -= self.arms[1].location
        self.parent = s.add(name+' · cabeza',None,(lean,0,neck+.76))
        self.head = self.parent
        self.parent.parent = self.root
        self.parent.rotation_euler.y = tilt
        if girl:
            self.oval('Tinta',0,-.1,1.07,1.06,-.18)
            for sign in (-1,1):
                self.oval('Pelo negro',sign*.71,-.33,.39,.69,-.24,sign*-.18)
        self.oval('Tinta',0,0,1.04,1.06,-.25)
        self.oval('Mechón' if back else self.skin,0,0,.974,.993,-.307)
        if back:
            for sign in (-1,1):
                self.oval('Tinta',sign*.96,-.12,.25,.31,-.2)
                self.oval(self.skin,sign*.96,-.12,.19,.25,-.24)
        if not back:
            self.hair(girl,adult)
            self.expression(gaze,father)
        if girl:
            for sign in (-1,1):
                self.oval('Rosa',.57+sign*.15,.78,.18,.117,-.65,sign*-.55)
            self.oval('Rosa',.57,.78,.105,.1,-.70)
        if name == 'Vecino 1':
            self.oval('Marco',0,.92,.84,.39,-.63)
            self.oval('Mostaza Andrés',0,.79,1.14,.115,-.7)

    def oval(self, mat, x, z, rx, rz, depth, tilt=0):
        key = (mat, 'recorte')
        if key not in self.s.cache:
            mesh = bpy.data.meshes.new('Óvalo de tinta')
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=.5)
            bm.to_mesh(mesh)
            bm.free()
            for face in mesh.polygons:
                face.use_smooth = True
            mesh.materials.append(self.s.cache[mat])
            self.s.cache[key] = mesh
        obj = self.s.add(mat,self.s.cache[key],(x,depth,z))
        obj.scale = (rx*2,.083,rz*2)
        obj.rotation_euler.y = tilt
        obj.parent = self.parent
        return obj

    def line(self, mat, xz, radius, depth):
        return stroke(self.s,mat,[(x,depth,z) for x,z in xz],radius,self.parent)

    def hair(self, girl, adult):
        color = 'Mechón' if adult else 'Pelo negro'
        self.oval(color,0,.54,.916,.497,-.37)
        self.oval(color,.21,.52,.76,.39,-.414,.32)
        self.oval(color,-.63,.44,.35,.535,-.415,.43)
        self.line('Hilo',[(-.45,.44),(-.08,.32),(.37,.39),(.59,.56)],.012,-.47)
        if girl:
            self.oval(color,.79,.02,.198,.68,-.41,-.19)

    def expression(self, gaze, father):
        for sign in (-1,1):
            x = sign*.295+.125*gaze
            if father:
                self.line('Tinta',[(x-.12,-.17),(x,-.064),(x+.12,-.17)],.032,-.5)
                ring = [(x+.294*cos(i*pi/10),-.147+.29*sin(i*pi/10)) for i in range(21)]
                self.line('Tinta',ring,.027,-.54)
            else:
                start = len(self.s.movers)
                self.oval('Tinta',x,-.22,.076,.112,-.462,-.08)
                self.oval('Marfil papel',x-.017,-.179,.018,.022,-.508)
                self.eyes.extend(self.s.movers[start:])
            self.line('Tinta',[(x-sign*.14,.043),(x,.001),(x+sign*.14,-.012)],.035,-.49)
        if father:
            start = len(self.s.movers)
            self.oval('Tinta',0,-.55,.28,.193,-.46)
            self.oval('Rosa',0,-.645,.14,.057,-.52)
            self.oval('Marfil papel',0,-.49,.204,.06,-.514)
            self.lips = self.s.movers[start:]
            for sign in (-1,1):
                self.oval('Tinta',sign*.156,-.376,.212,.094,-.565,sign*.24)
        else:
            x = gaze*.117
            self.line('Tinta',[(x-.115,-.57),(x,-.514),(x+.121,-.57)],.032,-.485)


def timber(s, at, size, color='Marco'):
    return box(s.scene,s.cache[color],at,size,.018)


def table(s, x, y, z, width):
    timber(s,(x,y,z),(width,1.48,.14),'Madera')
    for dx in (-width/2+.14,width/2-.14):
        for dy in (-.59,.59):
            timber(s,(x+dx,y+dy,z/2),(.135,.135,z))


def porch(s):
    s.camera((.28,-11,5.02),(.01,0,3.04),lens=60)
    s.light((-5,-4,7),(0,0,3),940,'#ffcf89',5)
    s.light((4,-3,5),(0,0,3),370,'#ffe5c6',4)
    s.light((-2,3,6),(-1,0,2),1000,'#ffbd70',3)
    timber(s,(0,0,-.1),(12,7,.2),'Piso')
    for x in (-2.65,.24,2.49):
        timber(s,(x,2,3.5),(.17,.19,7))
    timber(s,(0,2,6.5),(9,.23,.21))
    for i in range(-6,7):
        timber(s,(i*.61,0,6.9),(.14,6,.19))
    timber(s,(0,0,7.08),(12,8,.22))
    for x in range(-9,10):
        timber(s,(x*.41,2,1.03),(.055,.065,2))
    timber(s,(0,2,2),(9,.13,.135))
    plate(s.scene,'Cielo','p02.png',(0,16,8),27,12,
          [(0,.716),(.20,.716),(.20,.88),(0,.88)],True)
    for i in range(-3,4):
        x=i*3.15
        timber(s,(x,9,1.83),(3.13,3,3.66),'Cal fría')
        timber(s,(x-.8,7.46,1.17),(.7,.07,2.34))
        timber(s,(x+.56,7.46,1.8),(.94,.07,1.18),'Sombra')
        for j in range(5):
            timber(s,(x+.2+j*.18,7.4,1.8),(.04,.055,1.28))
        for j in range(21):
            s.beam('Teja' if j%3 else 'Teja clara',(x-1.56+j*.155,7.14,3.65),
                   (x-1.56+j*.155,9,4.43),.17)
    boy = Puppet(s,'Andrés',(-1.21,0,0),.97,'Mostaza Andrés',lean=.61,tilt=.34,
           hands=((.91,2.21),(1.48,2.41)))
    girl = Puppet(s,'Sofía',(1.09,.18,.03),.717,'Rosa',lean=-.12,tilt=-.26,gaze=-1,
           hands=((-1,2.84),(.31,2.7)))
    s.mat('Reflejo miel','#ffd388',glow=.47)
    s.mat('Rubor','#e99471')
    for child in (boy,girl):
        child.line('Reflejo miel',[(-.92,.33),(-.78,.61),(-.5,.83),(-.2,.941)],.021,-.498)
        for side in (-1,1):
            child.oval('Rubor',side*.515,-.385,.115,.04,-.461)
    girl.oval('Marfil papel',-.36,-.311,.042,.027,-.527)
    boy.parent = boy.root
    boy.line('Hilo',[(.02,1.48),(.2,1.83),(.32,2.18),(.45,2.72)],.016,-.113)
    boy.line('Tronco',[(.02,2.97),(.34,2.73),(.73,2.82)],.047,-.15)
    boy.line('Mostaza Andrés',[(.02,3),(.34,2.78),(.73,2.87)],.034,-.186)
    table(s,.99,-.96,1.72,2.9)
    s.mat('Lápiz','#c33b2f')
    s.mat('Hoja verde','#627039')
    for x in (-1.95,1.92):
        timber(s,(x,1.77,2.22),(.56,.49,.47),'Teja')
        timber(s,(x,1.77,2.45),(.62,.55,.09),'Teja clara')
        for j in range(20):
            angle = j*2.4
            tip = (x+.44*cos(angle),1.7+.27*sin(angle),2.59+.47*sin(j*.8)**2)
            s.beam('Hoja verde',(x,1.77,2.35),tip,.025)
            s.shape('Hoja verde',tip,(.21,.09,.42),'ball',(.16,cos(angle)*1.3,0))
    for i in range(5):
        timber(s,(.94,-1.64+i*.291,1.795),(2.75,.009,.006),'Marco')
    s.beam('Lápiz',(.63,-1.33,1.83),(1.32,-1.03,1.83),.062)
    s.beam('Marfil papel',(.54,-1.37,1.83),(.63,-1.33,1.83),.04)
    for j in range(35):
        x,y = s.rng.uniform(-.44,1.7),s.rng.uniform(-1.64,-.48)
        s.shape('Gris',(x,y,1.81),(.032,.038,.014),'rock')
    s.light((-2.6,1.25,4.7),(-.68,0,3.3),395,'#ffb356',1.8)
    s.covers = []
    for i in range(2):
        cover = timber(s,(.03,-.54,2.04+i*.036),(1.09,.76,.055),'Rosa' if not i else 'Marfil papel')
        s.covers.append(cover)
        cover.rotation_euler = (.49,-.13,.09)
    for i in range(6):
        line = timber(s,(0,0,0),(.88,.013,.005),'Pátina')
        line.parent = cover
        line.location = (0,-.26+i*.097,.032)
    stroke(s,'Lápiz',[(-.28,-.19,.045),(-.28,.09,.045),(-.05,.24,.045),
                       (.19,.09,.045),(.19,-.19,.045),(-.28,-.19,.045)],.013,cover)
    stroke(s,'Añil',[(-.09,-.19,.048),(-.09,-.04,.048),(.02,-.04,.048),(.02,-.19,.048)],.013,cover)
    for i in range(9):
        coil = timber(s,(0,0,0),(.023,.114,.046),'Tronco')
        coil.parent = cover
        coil.location = (-.44+i*.11,.354,.025)
    ash_start = len(s.movers)
    for i in range(250):
        x,y,z = s.rng.uniform(-3,3),s.rng.uniform(-2.35,2),s.rng.uniform(0,6.5)
        if i<80:
            x,y,z = s.rng.gauss(.05,.32),s.rng.uniform(-1.35,-.85),s.rng.gauss(2.49,.34)
        d = s.rng.uniform(.012,.053)
        flake = s.shape('Ceniza' if i%3 else 'Gris',(x,y,z),(d,d*.5,d*.8),'rock')
        if i>=80:
            s.falling.append(flake)

    s.ash = s.movers[ash_start:]


def family(s):
    before = set(s.scene.objects)
    radio(s.scene,False)
    base = s.add('Radio · mesa',None,(0,-.48,1.413))
    for obj in set(s.scene.objects)-before-{base}:
        if not obj.parent:
            obj.parent = base

    s.camera((0,-12,4.37),(0,0,3),lens=53)
    s.light((-4,-3,5),(0,0,2),730,'#ffbf7a',3)
    s.light((2,-4,5),(0,0,3),310,'#ffe3c7',4)
    s.light((-3,2,5),(-1,0,2),670,'#ffac48',2)
    timber(s,(0,0,-.1),(12,10,.2),'Piso')
    timber(s,(0,3.4,3),(12,.15,10),'Piso')
    timber(s,(-2,3.25,4),(3,.08,5),'Lámpara')
    for x in (-3,-2.25,-1.5,-.75,-.46):
        timber(s,(x,3.14,4),(.073,.095,5.24))
    for z in (1.51,2.69,3.9,5.1,6.5):
        timber(s,(-2,3.12,z),(3.26,.14,.088))
    timber(s,(1.51,3.18,3.1),(3.45,.65,.14))
    for i in range(12):
        h = s.rng.uniform(.41,1.1)
        timber(s,(.22+i*.21,3,3.17+h/2),(.195,.22,h),s.rng.choice(['Teja','Pátina','Marco']))
    Puppet(s,'Andrés',(-1.12,.12,0),.89,'Mostaza Andrés',lean=.04,tilt=-.14,
           hands=((- .5,1.92),(.94,2.14)))
    Puppet(s,'Papá',(.88,.48,0),.977,'Azul papá',gaze=0,
           hands=((-1.19,2.57),(1.11,4.54)))
    table(s,1,-.84,1.32,2.64)


def build(scene, number):
    global LAST
    stage = Set(scene, number)
    stage.cast = []
    stage.torches = []
    LAST = stage
    stage.falling = []
    materials(stage)
    if number == 2:
        porch(stage)
    elif number == 4:
        family(stage)
    elif number == 5:
        storm(stage)
    elif number == 10:
        neighbors(stage)
    elif number == 13:
        morning(stage)
    act(stage, number)
    return stage


def street(s):
    r = s.rng
    timber(s,(0,9,-.21),(34,72,.30),'Piedra')
    for row in range(-11,51):
        for col in range(-5,6):
            at = (col*.61+.3*(row%2),row*.44,r.uniform(-.061,-.053))
            paver = box(s.scene,s.cache['Piedra'],at,(.595,.428,.111),.029)
            paver.rotation_euler.y = r.uniform(-.009,.009)
    for side in (-1,1):
        for i in range(8):
            y = i*4.3-1
            x = side*4.61
            h = r.uniform(3.8,6.1)
            timber(s,(x,y,h/2),(3.8,4.27,h),'Pátina' if i%3 else 'Cal fría')
            timber(s,(side*2.66,y,.45),(.14,4.26,.91),'Añil')
            timber(s,(side*2.67,y-.98,1.35),(.15,1.1,2.7))
            for off in (.41,1.4):
                timber(s,(side*2.66,y+off,2.08),(.18,.92,1.72))
                timber(s,(side*2.55,y+off,2.08),(.042,.76,1.54),'Luz' if i%3!=1 else 'Sombra')
                for z in (1.61,2.12,2.58):
                    timber(s,(side*2.48,y+off,z),(.1,.87,.05))
                timber(s,(side*2.48,y+off,2.08),(.07,.054,1.67))
            if i%3!=1:
                s.light((side*2.25,y+.87,2.19),(side*.5,y,0),41,'#ff9d42',1.6)
            for j in range(24):
                s.beam('Teja' if j%3 else 'Teja clara',(side*2.27,y-2.1+j*.18,h-.22),
                       (side*4.7,y-2.1+j*.18,h+.81),.19)
            timber(s,(side*2.39,y,h-.28),(.16,4.28,.21))
    for i in range(3):
        y=6+i*4.6
        stroke(s,'Tinta',[(-3,y,5.1+i*.31),(0,y+.8,4.18+i*.3),(3,y+1,5.6)],.024)


def rain(s, count, spread):
    r = s.rng
    first_drop = len(s.movers)
    for i in range(count):
        x,y,z = r.uniform(-5,5),r.uniform(-3,spread),r.uniform(.16,10)
        s.beam('Lluvia',(x,y,z),(x+.074,y,z+r.uniform(.15,.49)),.006)
        s.falling.append(s.movers[-1])

    s.rain = s.movers[first_drop:]


def storm(s):
    s.camera((.55,-5.2,1.58),(0,9,3.69),lens=31)
    street(s)
    # Únicamente el cielo y la cordillera lejana de la guía.
    sky = plate(s.scene,'Resplandor del Ruiz','p07.png',(0,35,15.6),39,38,
                [(.30,.558),(.705,.558),(.705,.97),(.30,.97)],True)
    shader = sky.data.materials[0].node_tree.nodes['Principled BSDF']
    s.sky_strength = shader.inputs['Emission Strength']
    # El resplandor atraviesa la nube justo por encima del perfil del Ruiz.
    s.mat('Rescoldo','#ff7026',glow=4.2)
    # Cono del Ruiz estrecho: entra completo en el hueco de la calle.
    def ridge(u,v):
        x = 16*u-8
        top = 1.4+8.4*max(0,1-abs(x+.55)/3.3)+.12*sin(x*2.5)
        return x,34,top*v
    s.grid('Sombra',140,4,ridge)
    first_ember = len(s.movers)
    for i in range(90):
        x = s.rng.gauss(-.55,.35+i*.006)
        z = 9.5+s.rng.random()**2*4.2
        d = s.rng.uniform(.03,.13)
        s.shape('Rescoldo',(x,30.7,z),(d,d,d*1.5),'ball')
    s.embers = s.movers[first_ember:]
    s.light((-1,33,10.2),(0,38,14),2600,'#ff6a1c',3)
    s.flare = s.movers[-1]
    s.light((-2,4,11),(0,2,0),1150,'#72c5df',6)
    s.light((0,24,7),(0,13,0),1200,'#ff8239',4)
    s.light((2,-4,6),(0,2,0),370,'#77b0cc',3)
    s.light((0,2,8),(0,-1,0),340,'#82c5e9',3)
    for x,z in [(-1.8,5.54),(1.62,5.36)]:
        s.beam('Tinta',(x*1.55,2,z+.28),(x,2,z),.055)
        s.shape('Lámpara',(x,2,z),(.35,.32,.14),'ball')
        s.light((x,2,z-.11),(x,2,0),92,'#ffb059',.52)
    rain(s,870,15)


def flashlight(s, pt, target):
    vec = Vector(target)-Vector(pt)
    handle = s.shape('Marino',pt,(.19,.19,.44),'disk')
    handle.rotation_euler = vec.to_track_quat('Z','Y').to_euler()
    start = Vector(pt)+vec.normalized()*.244
    lens = s.shape('Lámpara',start,(.177,.177,.05),'disk')
    lens.rotation_euler = handle.rotation_euler
    data = bpy.data.lights.new('Linterna','SPOT')
    data.energy = 1650
    data.spot_size = .48
    data.spot_blend = .72
    data.color = look.linear('#ffcf88')
    lamp = s.add('Linterna',data,start+vec.normalized()*.08)
    aim(lamp,target)
    s.torches.append(rig(s,"Haz móvil",[handle,lens,lamp],pt))


def neighbors(s):
    from lahar_v4 import mist
    s.camera((.83,-12,3.27),(.1,.8,2.8),lens=40)
    timber(s,(0,2,-.15),(28,18,.29),'Piedra')
    timber(s,(0,4.55,3.44),(22,.31,7),'Añil')
    for x in (-2.64,.82,4.18):
        timber(s,(x,4.34,1.99),(2.07,.24,4.06))
        timber(s,(x,4.19,1.92),(1.75,.075,3.86),'Tronco')
        for i in range(7):
            timber(s,(x-.78+i*.26,4.10,1.89),(.025,.05,3.8),'Marco')
        timber(s,(x,4.12,4.61),(1.78,.075,.71),'Sombra')
        for i in range(6):
            timber(s,(x-.75+i*.3,4,4.61),(.052,.12,.73))
    for i in range(57):
        x = i*.21-6
        s.beam('Teja',(x,3.11,5.46),(x,5.85,6.76),.22)
    timber(s,(0,3.19,5.32),(12,.21,.28))
    timber(s,(0,4.7,7.4),(24,1.8,3.9),'Sombra')
    mist(s,(0,1.7,3.5),(16,10,11),.037)
    s.light((-4,-5,6),(0,.6,2),540,'#7eaacc',5)
    s.light((2,2,5),(0,0,3),220,'#8fcee6',4)
    s.light((-1,-3,1.4),(-.54,0,3.5),92,'#ffd790',2)
    Puppet(s,'Vecino 1',(-2.31,1,0),.813,'Oliva',lean=.06,tilt=.12,
           hands=((-1,1.7),(.98,2.31)))
    Puppet(s,'Andrés',(-.56,-.63,0),.761,'Mostaza Andrés',tilt=.09,
           hands=((- .81,2.03),(.62,1.64)))
    Puppet(s,'Vecino 2',(.96,1.22,0),.796,'Marino',lean=.12,tilt=.13,
           hands=((-1,1.86),(1.07,2.39)))
    Puppet(s,'Vecino 3',(2.81,2.8,0),.72,'Hilo',tilt=-.105,gaze=1)
    flashlight(s,(-1.51,.68,1.86),(-.27,-3.41,.05))
    flashlight(s,(1.81,.93,1.9),(2.35,-3.42,.12))
    rain(s,780,4)


def morning(s):
    from lahar_v4 import mist
    s.camera((0,-10,4.07),(0,.2,2.26),lens=45)
    plate(s.scene,'Horizonte del Ruiz','p12.png',(-9.6,52,5.7),55,24,
          [(0,.681),(1,.681),(1,.96),(0,.96)],True)
    s.light((-5,8,7),(0,0,1),3100,'#ffca90',6)
    s.mat('Sol pálido','#ffdd9d',glow=3)
    s.mat('Hilo de sol','#ffc683',glow=.53)
    s.mat('Sombra de pelo','#443233')
    s.mat('Cieno','#514237')
    s.mat('Hierba seca','#b29057')
    s.mat('Lápiz','#c33b2f')
    s.shape('Sol pálido',(-6.8,46,9.18),(2.1,.09,2.1),'ball')
    s.light((-7,42,9),(-6,50,8),4200,'#ffac56',7)
    s.light((4,-5,8),(0,0,1),1090,'#c5dae9',9)
    s.light((0,22,15),(0,18,-3),4200,'#ffeece',12)
    mist(s,(0,25,1),(52,35,14),.018)
    def hill(u,v):
        x,y = u*22-11,v*18-13
        return x,y,.045*turbulence(2*x,1.5*y)-.37*max(0,y-.26)**2-.038*x*x
    s.grid('Pasto',92,72,hill)
    def plain(u,v):
        x,y = u*66-33,v*55
        return x,y,-3.2+.21*turbulence(.65*x,.45*y)
    s.grid('Fango',126,135,plain)
    idx = len(s.movers)
    tower(s,0,0)
    from lahar_v4 import group
    church = group(s,'Torre entre el lodo',s.movers[idx:])
    church.location = (-3.34,18,-3.75)
    church.scale = (.71,)*3
    for i in range(55):
        x,y = s.rng.uniform(-16,16),s.rng.uniform(5,43)
        if i%4:
            s.log((x,y,-3.04),(.52,.34,.06),.092)
        else:
            for side in (-1,1):
                roof = timber(s,(x+side*.57,y,-3.09),(1.42,2.13,.14),'Teja')
                roof.rotation_euler.y = side*.56
                for j in range(10):
                    s.beam('Tronco',(x,y-.98+j*.21,-2.67),(x+side*1.23,y-.98+j*.21,-3.42),.061)
    for x in (-.54,.61):
        s.shape('Sombra',(x,-.53,.011),(1.13,.69,.065),'ball')
    for i in range(210):
        x,y = s.rng.choice((-1,1))*s.rng.uniform(1.37,3.36),s.rng.uniform(-3,.98)
        z = -.038*x*x
        h = s.rng.uniform(.07,.52)
        stem = 'Pasto' if i%4 else 'Hierba seca'
        stroke(s,stem,[(x,y,z-.1),(x+.04,y,z+h*.53),(x+.18*sin(i),y,z+h)],.013)
    for i in range(41):
        x,y = s.rng.uniform(-2.1,2.1),s.rng.uniform(-2.7,-1.17)
        d = s.rng.uniform(.05,.21)
        s.shape('Cieno',(x,y,.011-.038*x*x),(d*1.49,d,d*.49),'rock')
    s.beam('Lápiz',(-1.18,-1.63,.056),(-.63,-1.83,.056),.063)
    s.beam('Marfil papel',(-.63,-1.83,.056),(-.54,-1.86,.056),.044)
    boy = Puppet(s,'Andrés',(-.48,-.55,-.103),.87,'Mostaza Andrés',lean=.014,
                 tilt=.16,seated=True,back=True,hands=((- .71,.18),(.84,.81)))
    girl = Puppet(s,'Sofía',(.54,-.74,-.098),.668,'Rosa',lean=-.115,
                  tilt=-.27,seated=True,back=True,hands=((- .93,.64),(.79,.27)))
    for child in (boy,girl):
        child.line('Hilo de sol',[(-.953,.16),(-.812,.54),(-.477,.84),(-.12,.982)],.019,-.38)
        child.line('Sombra de pelo',[(-.81,.33),(-.62,.6),(-.44,.69)],.022,-.387)
        child.parent = child.root
        for k in range(16):
            x,z = s.rng.uniform(-.37,.37), s.rng.uniform(.21,.58)
            d = s.rng.uniform(.014,.074)
            child.oval('Cieno',x,z,d,d*1.36,-.107)
    boy.line('Hilo',[(-.37,1.13),(-.33,.84),(.11,.66),(.39,.99)],.041,-.123)
    # El brazo sigue la curva de la espalda de Sofía.
    stroke(s,'Tinta',[(-.24,-1.02,.86),(.14,-1.16,.62),(.62,-1.19,.55),(.92,-1.16,.66)],.071)
    stroke(s,'Mostaza Andrés',[(-.24,-1.075,.86),(.14,-1.22,.62),(.59,-1.25,.55),(.79,-1.22,.601)],.043)
    s.shape('Tinta',(.916,-1.17,.643),(.18,.135,.15),'ball')
    s.hug = rig(s,"Abrazo",s.movers[-3:],(-.24,-1.02,.86))
