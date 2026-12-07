"""Actuación y atmósfera en cuadros locales, a 30 fps."""
from math import sin, pi
from mathutils import Vector


def keys(obj, path, poses):
    for f, value in poses:
        setattr(obj, path, value)
        obj.keyframe_insert(data_path=path, frame=f)


def offset(obj, poses):
    base = obj.location.copy()
    keys(obj, 'location', [(f, base+Vector(delta)) for f,delta in poses])


def tilt(obj, poses):
    base = obj.rotation_euler.copy()
    keys(obj, 'rotation_euler', [(f,(base.x,base.y+a,base.z)) for f,a in poses])


def rig(s, name, parts, pivot, parent=None):
    joint = s.add(name,None,pivot)
    joint.parent = parent
    for part in parts:
        part.parent = joint
        part.location -= Vector(pivot)
    return joint


def blink(eyes, times):
    for eye in eyes:
        size = eye.scale.copy()
        for t in times:
            keys(eye,'scale',[(t-3,size),(t,(size.x,size.y,size.z*.08)),(t+3,size)])


def act(s, number):
    scene = s.scene
    end = scene.frame_end
    camera = scene.camera
    people = s.cast
    if number == 2:
        boy, girl = people
        offset(camera,[(1,(-.26,-.54,.21)),(105,(0,0,.08)),(end,(.12,.66,-.27))])
        tilt(boy.head,[(1,-.32),(58,-.23),(87,-.35),(130,.02),(166,.08),(204,-.09),(end,.02)])
        tilt(girl.head,[(1,.22),(60,.16),(111,-.11),(154,.12),(194,-.06),(end,-.16)])
        blink(boy.eyes,[68,158,217])
        blink(girl.eyes,[40,118,198])
        book = rig(s,'Cuaderno',s.covers,(.03,-.54,2.04))
        beats = [(1,-.04),(121,-.04),(159,.02),(171,-.19),(179,.14),
                 (188,-.14),(196,.09),(206,-.08),(219,.02),(end,0)]
        tilt(book,beats)
        for side,arm in enumerate(boy.arms):
            tilt(arm,[(f,-angle*(.55 if side else .88)) for f,angle in beats])
        tilt(girl.arms[0],[(1,.15),(118,-.12),(160,.04),(194,-.14),(end,.02)])
        for i,flake in enumerate(s.ash):
            if i<80:
                t = 164+i%28
                offset(flake,[(1,(0,0,-.41)),(t-6,(0,0,-.41)),(t+6,(.22*sin(i),0,.38)),
                              (t+28,(.78*sin(i),-.38,-1.1)),(end,(1.1*sin(i),-.5,-3.4))])
            else:
                offset(flake,[(1,(-.42,0,3.1)),(92,(.28*sin(i),0,.75)),
                              (161,(.37*sin(i+2),0,-1.2)),(end,(.46,0,-3.4))])
    elif number == 4:
        boy, dad = people
        offset(camera,[(1,(0,-.38,.05)),(end,(.11,.33,.14))])
        tilt(dad.arms[1],[(1,-.38),(15,-.12),(24,.035),(34,-.24),(46,0),(63,-.18),(end,-.32)])
        tilt(dad.arms[0],[(1,-.31),(39,.02),(62,-.29),(end,-.18)])
        tilt(dad.head,[(1,-.08),(14,.07),(25,-.05),(37,.11),(65,-.12),(end,-.05)])
        offset(dad.head,[(1,(0,0,0)),(12,(0,0,.12)),(19,(0,0,-.04)),
                         (26,(0,0,.105)),(35,(0,0,-.05)),(55,(0,0,.06)),(end,(0,0,0))])
        for lip in dad.lips:
            scale = lip.scale.copy()
            keys(lip,'scale',[(f,(scale.x,scale.y,scale.z*k)) for f,k in
                 [(1,.54),(12,1.2),(20,.64),(28,1.15),(39,.25),(44,.93),(50,.42),
                  (58,1),(64,.46),(73,.94),(82,.31),(end,.45)]])
        tilt(boy.head,[(1,.27),(21,-.03),(54,-.2),(end,.21)])
        blink(boy.eyes,[31,76])
    elif number == 5:
        pulse = [(1,.24),(44,.29),(56,.59),(68,2.2),(76,1.26),(91,1.97),
                 (117,.78),(143,1.08),(end,.46)]
        keys(s.sky_strength,'default_value',[(f,1.28+k*1.16) for f,k in pulse])
        keys(s.flare.data,'energy',[(f,980*k*k) for f,k in pulse])
        for i,ember in enumerate(s.embers):
            t = 50+i%39
            offset(ember,[(1,(0,0,-3)),(t,(0,0,-2.6)),(t+24,(sin(i),0,1.65)),
                          (t+60,(2*sin(i),0,-3.1))])
        offset(camera,[(1,(0,0,0)),(end,(-.13,.76,.11))])
    elif number == 10:
        for i,person in enumerate(people):
            t = 18+i*8
            tilt(person.head,[(1,-.12),(t,-.08),(t+15,.21),(t+38,.045),(end,.18)])
            offset(person.head,[(1,(0,0,0)),(t,(0,0,0)),(t+17,(.13,0,.08)),(end,(.08,0,.02))])
            blink(person.eyes,[t+5,t+74])
        for i,torch in enumerate(s.torches):
            turn = 1 if i else -1
            keys(torch,'rotation_euler',[(f,(x,0,z*turn)) for f,x,z in
                [(1,0,-.31),(32,.035,.34),(64,.36,-.23),(98,.18,-.04),(end,.13,.29)]])
        offset(camera,[(1,(0,-.55,.05)),(end,(.18,.76,.16))])
    elif number == 13:
        boy,girl = people
        tilt(girl.head,[(1,.32),(40,.21),(91,-.05),(end,0)])
        offset(girl.head,[(1,(.4,0,.24)),(39,(.35,0,.18)),(94,(0,0,-.055)),(end,(0,0,0))])
        tilt(boy.head,[(1,-.18),(69,-.13),(109,.13),(end,.04)])
        offset(boy.head,[(1,(0,0,.08)),(64,(0,0,.04)),(125,(.02,0,-.08)),(end,(0,0,-.05))])
        tilt(s.hug,[(1,.53),(46,.43),(92,-.06),(115,.03),(end,0)])
        offset(camera,[(1,(0,.34,-.03)),(end,(0,-.68,.29))])
    if number in (5,10):
        # Cada pasada de lluvia recorre una altura de calle antes de reiniciarse.
        for i,drop in enumerate(s.rain):
            step = 25+i%14
            start = 1-(i*17)%step
            poses = []
            for t in range(start,end+step,step):
                poses.extend([(t,(-.9,0,10)),(t+step-1,(1.2,0,-11))])
            offset(drop,poses)
