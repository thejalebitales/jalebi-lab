import os, bpy, sys, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chars
from mathutils import Vector, Euler
FPS=30
def box(name,loc,size,rgb,rough=0.6,bevel=0.01,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name
    o.scale=(size[0]/2,size[1]/2,size[2]/2); o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        b=o.modifiers.new('bv','BEVEL'); b.width=bevel; b.segments=2
    o.data.materials.append(chars.mat(name,rgb,rough)); return o
def cyl(name,loc,r,h,rgb,rough=0.5,rot=(0,0,0),verts=24):
    bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=h,vertices=verts); o=bpy.context.object; o.name=name; o.rotation_euler=rot
    o.data.materials.append(chars.mat(name,rgb,rough)); return o
def empty(name,loc):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=loc; e.empty_display_size=0.05; return e
def key(o,f,loc=None,rot=None,interp='BEZIER'):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=f)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=f)
def setinterp(o,mode):
    ad=o.animation_data
    if not ad or not ad.action: return
    act=ad.action
    try: cbs=[act.layers[0].strips[0].channelbag(act.slots[0])]; fcs=cbs[0].fcurves
    except Exception: fcs=act.fcurves
    for fc in fcs:
        for k in fc.keyframe_points: k.interpolation=mode

def make_env(mode):
    sc=bpy.context.scene
    box('floor',(0,0.4,-0.05),(9,12,0.1),(0.42,0.36,0.30),0.9,0)
    box('wall',(-2.6,0.4,1.6),(0.1,12,3.4),(0.86,0.80,0.68),0.95,0)
    box('cub',(-1.5,0.4,0.7),(0.08,7,1.4),(0.35,0.5,0.55),0.9,0.02)   # cubicle panel behind
    box('win',(-2.54,-0.9,1.9),(0.04,1.6,1.1),(0.75,0.9,1.0),0.1,0)
    w=bpy.data.objects['win']; m=w.data.materials[0]; 
    nt=m.node_tree; nt.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(0.8,0.92,1,1); nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.0
    box('winframe',(-2.52,-0.9,1.9),(0.03,1.75,1.25),(0.95,0.95,0.95),0.5,0)
    cyl('clock',(-2.5,1.8,2.2),0.22,0.04,(0.95,0.95,0.92),0.4,rot=(0,math.pi/2,0))
    # chair
    box('seat',(0,0.09,0.47),(0.5,0.5,0.07),(0.12,0.12,0.14),0.7,0.02)
    box('chairback',(0,0.35,0.85),(0.46,0.07,0.6),(0.12,0.12,0.14),0.7,0.02)
    cyl('chairpost',(0,0.09,0.24),0.04,0.45,(0.3,0.3,0.32),0.3)
    box('chairbase',(0,0.09,0.03),(0.55,0.55,0.05),(0.2,0.2,0.22),0.5,0.02)
    # desk
    box('desktop',(0,-0.75,0.74),(1.7,0.9,0.05),(0.55,0.38,0.22),0.45,0.01)
    box('deskleg1',(0.75,-0.75,0.36),(0.06,0.8,0.72),(0.3,0.3,0.32),0.5,0.01)
    box('deskleg2',(-0.75,-0.75,0.36),(0.06,0.8,0.72),(0.3,0.3,0.32),0.5,0.01)
    box('deskback',(0,-1.18,0.5),(1.6,0.04,0.5),(0.3,0.3,0.32),0.5,0.01)
    # props
    kb=box('keyboard',(0,-0.47,0.785),(0.42,0.14,0.02),(0.1,0.1,0.12),0.4,0.004)
    mon=box('monitor',(0,0,0.275),(0.62,0.05,0.38),(0.08,0.08,0.1),0.3,0.01)   # screen
    scr=box('screen',(0.0,0.027,0.275),(0.56,0.01,0.32),(0.2,0.4,0.7),0.2,0)
    s=scr.data.materials[0].node_tree.nodes['Principled BSDF']; s.inputs['Emission Color'].default_value=(0.3,0.55,0.9,1); s.inputs['Emission Strength'].default_value=1.2
    stand=box('mstand',(0,0,0.085),(0.07,0.07,0.1),(0.08,0.08,0.1),0.3,0.005)
    base=box('mbase',(0,0,0.012),(0.22,0.16,0.012),(0.08,0.08,0.1),0.3,0.005)
    mug=cyl('mug',(0.38,-0.5,0.82),0.045,0.1,(0.9,0.25,0.2),0.3)
    st=box('stapler',(-0.5,-0.7,0.79),(0.16,0.04,0.04),(0.7,0.1,0.1),0.4,0.006)
    plant_pot=cyl('pot',(0.0,3.4,0.2),0.18,0.4,(0.6,0.3,0.2),0.7)
    # world / lights
    if mode=='eevee':
        sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True
        bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.55,0.62,0.7,1); bg.inputs[1].default_value=1.0
        bpy.ops.object.light_add(type='SUN'); l=bpy.context.object; l.data.energy=2.5; l.rotation_euler=(math.radians(50),math.radians(15),math.radians(70)); l.data.angle=0.1
        bpy.ops.object.light_add(type='AREA',location=(3,0.5,2.8)); a=bpy.context.object; a.data.energy=250; a.data.size=3; a.rotation_euler=(0,math.radians(60),0)
        bpy.ops.object.light_add(type='AREA',location=(-1.0,-0.5,2.8)); a2=bpy.context.object; a2.data.energy=150; a2.data.size=2; a2.rotation_euler=(0,0,0)
        sc.eevee.use_raytracing=False
    monrig=empty('monrig',(0,-0.78,0.765))
    for o in (mon,scr,stand,base): o.parent=monrig
    chair=empty('chairrig',(0,0,0))
    for n in ('seat','chairback','chairpost','chairbase'): bpy.data.objects[n].parent=chair
    return dict(mug=mug,monrig=monrig,st=st,kb=kb,chair=chair)

def cam(name,loc,target,lens):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object; c.name=name; c.data.lens=lens
    t=empty(name+'_t',target)
    tc=c.constraints.new('TRACK_TO'); tc.target=t; tc.track_axis='TRACK_NEGATIVE_Z'; tc.up_axis='UP_Y'
    return c,t
