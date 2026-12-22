import bpy, math, sys, time, os, random
W,H=int(sys.argv[1]),int(sys.argv[2]); frames=[int(x) for x in sys.argv[3].split(',')] if sys.argv[3]!='all' else None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=W,H; sc.render.resolution_percentage=100
sc.render.fps=12; sc.frame_start=1; sc.frame_end=180
def mat(c):
    m=bpy.data.materials.new("m"); m.diffuse_color=c; m.use_nodes=True
    m.node_tree.nodes["Principled BSDF"].inputs[0].default_value=c; return m
def prim(kind,loc,scale,color,parent=None):
    if kind=='sphere': bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
    elif kind=='cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=20,location=loc)
    elif kind=='box': bpy.ops.mesh.primitive_cube_add(location=loc,size=1)
    else: bpy.ops.mesh.primitive_plane_add(location=loc,size=1)
    o=bpy.context.object; o.scale=scale; bpy.ops.object.shade_smooth() if kind!='box' else None
    o.data.materials.append(mat(color))
    if parent: o.parent=parent
    return o
def empty(loc,parent=None):
    e=bpy.data.objects.new("e",None); bpy.context.collection.objects.link(e); e.location=loc
    if parent: e.parent=parent
    return e
def key(o,f,**kw):
    for k,v in kw.items():
        setattr(o,k,v); o.keyframe_insert(k,frame=f)
SKIN=(0.8,0.6,0.45,1)
def person(y,z0,col,seated):
    root=empty((0,y,z0)); 
    prim('cyl',(0,0,1.3),(0.35,0.25,0.5),col,root)
    head=empty((0,0,2.1),root)
    prim('sphere',(0,0,0),(0.3,0.3,0.32),SKIN,head); prim('sphere',(0,0,0.2),(0.33,0.3,0.2),(0.1,0.05,0.05,1),head)
    for s in (-1,1):
        prim('sphere',(s*0.1,-0.25,0.05),(0.07,0.04,0.07),(1,1,1,1),head)
        prim('sphere',(s*0.1,-0.285,0.05),(0.03,0.02,0.03),(0,0,0,1),head)
    arms=[];legs=[]
    for s in (-1,1):
        a=empty((s*0.42,0,1.7),root); prim('cyl',(0,0,-0.35),(0.08,0.08,0.35),SKIN,a); arms.append(a)
        l=empty((s*0.15,0,0.85),root); prim('cyl',(0,0,-0.4),(0.1,0.1,0.42),col,l); legs.append(l)
        if seated: l.rotation_euler.x=-math.pi/2
    return root,head,arms,legs
# set: desk at screen right (y negative), camera looks +x
desk=empty((0,-1.5,0))
prim('box',(0,0,1.0),(1.2,1.4,0.08),(0.55,0.35,0.2,1),desk)
for (dx,dy) in ((-0.5,-0.55),(0.5,-0.55),(-0.5,0.55),(0.5,0.55)): prim('box',(dx,dy,0.5),(0.08,0.08,1.0),(0.35,0.2,0.1,1),desk)
mon=empty((0,-1.95,1.04)); prim('box',(0,0,0.35),(0.9,0.08,0.6),(0.1,0.1,0.15,1),mon); prim('box',(0,0,0.03),(0.3,0.25,0.06),(0.2,0.2,0.2,1),mon)
mug=empty((0,-1.2,1.04)); prim('cyl',(0,0,0.1),(0.1,0.1,0.1),(0.9,0.9,0.9,1),mug)
stap=empty((0.35,-1.4,1.04)); prim('box',(0,0,0.03),(0.12,0.3,0.06),(0.8,0.1,0.1,1),stap)
chair=empty((0,0.25,0)); prim('box',(0,0,0.5),(0.8,0.6,0.08),(0.2,0.2,0.2,1),chair); prim('box',(0,0.28,0.9),(0.7,0.08,0.8),(0.2,0.2,0.2,1),chair)
prim('plane',(0,0,0),(14,14,1),(0.75,0.7,0.6,1))
prim('box',(4,0,2),(0.1,14,4),(0.85,0.85,0.8,1))  # back wall (+x)
worker,whead,warms,wlegs=person(0.2,-0.35,(0.2,0.45,0.75,1),True)
boss,bhead,barms,blegs=person(6,0,(0.1,0.1,0.1,1),False)
fly=prim('sphere',(0,3,3),(0.085,0.085,0.085),(0,0,0,1))
# --- animation ---
SW=[(48,54,62,1),(72,78,86,0),(96,102,114,1)]
def armang(f,i):
    ang=-70+math.sin(f*1.7+i*2)*7
    for (f0,hit,f1,arm) in SW:
        if arm==i and f0<=f<=f1:
            if f<hit: ang=-70+(-95)*((f-f0)/(hit-f0))      # wind up high
            else: ang=-165+(70)*min(1,(f-hit)/2.0) + (0 if f-hit<2 else (-25+25*min(1,(f-hit-2)/(f1-hit-2+1e-6)))*0)
            if f>=hit+2: ang=-95+25*((f-hit-2)/max(1,(f1-hit-2)))
    return math.radians(ang)
for f in range(1,181):
    for i,a in enumerate(warms):
        a.rotation_euler.x=armang(f,i); a.keyframe_insert("rotation_euler",frame=f)
# fly path
def flypos(f):
    if f<24: return (0.0,4.0-f*0.01,3.2)
    t=f/12
    base=(0.25,0.2,2.5+0.2*math.sin(t*3))
    r=0.8+0.3*math.sin(t*1.3)
    return (base[0]+0.5*math.sin(t*5),base[1]+r*math.cos(t*4.3),base[2]+0.35*math.sin(t*6.1))
for f in range(1,181):
    p=flypos(f)
    key(fly,f,location=p)
# boss enters frame 140-165 walking from y=6 to y=2.2 ; fly lands on his head at 166
for f in range(1,181):
    by=5 if f<130 else (5-(f-130)*(3.4/30) if f<160 else 1.6)
    key(boss,f,location=(0.0,by,0.0)); 
    lw=math.sin(f*1.2)*0.5 if 130<=f<160 else 0
    key(blegs[0],f,rotation_euler=(lw,0,0)); key(blegs[1],f,rotation_euler=(-lw,0,0))
# fly lands on boss head late
for f in range(150,181):
    p0=flypos(150); k=min(1,(f-150)/12)
    key(fly,f,location=(p0[0]*(1-k),p0[1]*(1-k)+1.6*k,p0[2]*(1-k)+(2.68+0.03*math.sin(f))*k))
# swat 1 at 48-60: monitor wobble ; swat 2 at 72-84: mug flies ; swat 3 at 96-112: stapler + monitor falls
# worker lean/stand during swats
key(worker,1,location=(0,0.2,-0.35)); key(worker,90,location=(0,0.2,-0.35)); key(worker,96,location=(0,-0.1,0.4)); key(worker,115,location=(0,-0.1,0.4)); key(worker,125,location=(0,0.2,-0.35))
key(whead,1,rotation_euler=(0,0,0))
for f in range(24,130,3):
    t=f/12; key(whead,f,rotation_euler=(0.15*math.sin(t*6),0,0.4*math.sin(t*4.3)))
for f in range(130,181,6): key(whead,f,rotation_euler=(0,0,0))
# monitor: wobble after 54, falls at 102
key(mon,1,rotation_euler=(0,0,0),location=(0,-1.95,1.04))
for i,f in enumerate(range(54,72,3)): key(mon,f,rotation_euler=(0.35*(0.7**i)*(-1)**i,0,0))
key(mon,72,rotation_euler=(0,0,0)); key(mon,102,rotation_euler=(0,0,0),location=(0,-1.95,1.04)); key(mon,108,rotation_euler=(1.0,0,0),location=(0,-2.2,0.9)); key(mon,112,rotation_euler=(1.57,0,0),location=(0,-2.5,0.05))
# mug flies at 78
key(mug,1,location=(0,-1.2,1.04)); key(mug,78,location=(0,-1.2,1.04)); key(mug,84,location=(0.2,-0.6,1.9),rotation_euler=(2,0,0)); key(mug,90,location=(0.6,0.6,0.5),rotation_euler=(4,0,1)); key(mug,93,location=(0.8,0.9,0.1),rotation_euler=(6,0,2))
# stapler launches at 102
key(stap,1,location=(0.35,-1.4,1.04)); key(stap,102,location=(0.35,-1.4,1.04)); key(stap,108,location=(0.9,-0.2,2.2),rotation_euler=(0,3,0)); key(stap,113,location=(1.4,0.8,0.05),rotation_euler=(0,6,0))
# camera
bpy.ops.object.camera_add(location=(-5.2,-0.3,1.35),rotation=(math.radians(88),0,math.radians(-90))); sc.camera=bpy.context.object
sc.camera.data.lens=18
# camera shake on impacts
bpy.ops.object.light_add(type='SUN',location=(-3,3,6)); bpy.context.object.data.energy=3
sc.world=bpy.data.worlds.new("w"); sc.world.color=(0.7,0.8,0.95)
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
sc.render.image_settings.file_format='PNG'
out=os.path.join(os.getcwd(),'out'); os.makedirs(out,exist_ok=True)
fl=frames if frames else range(1,181)
t0=time.time()
for f in fl:
    sc.frame_set(f); sc.render.filepath=os.path.join(out,f"f{f:04d}.png"); bpy.ops.render.render(write_still=True)
print("DONE",len(list(fl)),"frames",round(time.time()-t0,1),"s")
