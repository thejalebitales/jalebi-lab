import os, bpy, sys, math, random, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chars, scene as S
from mathutils import Vector
random.seed(4)
args=sys.argv[sys.argv.index('--')+1:]
MODE=args[0]            # eevee | workbench
FRAMES=args[1]          # all | 10,120,...
RES=(int(args[2]),int(args[3]))
STEP=int(args[4]) if len(args)>4 else 1
OUT=args[5] if len(args)>5 else '/home/claude/q/out/f'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.fps=30; sc.frame_start=1; sc.frame_end=450
chars.load_library()
P=S.make_env(MODE)
# ---- characters
W,wparts=chars.build('male',hair='Hair_SimpleParted',eyebrows='Eyebrows_Regular',beard=None,shirt=(0.55,0.70,0.88),pants=(0.16,0.18,0.25),hair_rgb=(0.12,0.1,0.09),tag='W')
B,bparts=chars.build('female',hair='Hair_Long',eyebrows='Eyebrows_Female',shirt=(0.55,0.12,0.2),pants=(0.1,0.1,0.12),hair_rgb=(0.2,0.12,0.1),tag='B')
W.location=(0,-0.25,0)
# worker animation: sitting loop, stand-up at 400
chars.play(W,'Sitting_Idle_Loop',1,12.5,'base')
# boss: walks f285-366 toward -y, then stands, turns to face worker (+x)
B.location=(-0.95,3.4,0)
chars.play(B,'Walk_Loop',285,2.53,'walk','NOTHING')
st=chars.play(B,'Idle_Loop',366,10,'idle','HOLD'); st.blend_in=4
S.key(B,285,loc=(-0.95,3.4,0)); S.key(B,366,loc=(-0.95,0.1,0))
S.setinterp(B,'LINEAR')
B.rotation_euler=(0,0,0); B.keyframe_insert('rotation_euler',frame=366)
B.rotation_euler=(0,0,0); B.keyframe_insert('rotation_euler',frame=370)
B.rotation_euler=(0,0,math.radians(90)); B.keyframe_insert('rotation_euler',frame=388)

for o in [B]+[x for x in bparts]:
    o.hide_render=True; o.keyframe_insert('hide_render',frame=1)
    o.hide_render=False; o.keyframe_insert('hide_render',frame=283)
# ---------- props animation ----------
mug=P['mug']; mr=P['monrig']; chair=P['chair']
# worker scoots forward (with chair) for the bigger swats, back at 300
def scoot(f,y):
    W.location=(0,-0.25+y,0); W.keyframe_insert('location',frame=f)
    chair.location=(0,y,0); chair.keyframe_insert('location',frame=f)
for f,y in [(1,0),(125,0),(140,-0.12),(190,-0.12),(210,-0.22),(236,-0.27),(250,-0.27),(300,0),(399,0)]: scoot(f,y)
# mug: hit at 150, flies to floor, bounces, rolls
mug.location=(0.38,-0.5,0.82); mug.keyframe_insert('location',frame=1)
mug.keyframe_insert('location',frame=149)
mug.rotation_euler=(0,0,0); mug.keyframe_insert('rotation_euler',frame=149)
for f in range(150,200):
    t=(f-150)/30.0
    x=0.38+0.9*t*0.5; y=-0.5-2.2*t; z=0.82+2.6*t-4.9*t*t
    if z<0.05:
        # bounce
        tb=(0.82+2.6*0 - 0)  # unused
        z=0.05+abs(math.sin((f-176)*0.35))*0.12*max(0,1-(f-176)/22.0) if f>=176 else 0.05
    mug.location=(x,y,z); mug.keyframe_insert('location',frame=f)
    mug.rotation_euler=(t*9,t*5,0); mug.keyframe_insert('rotation_euler',frame=f)
mug.location=(1.05,-2.2,0.05); mug.keyframe_insert('location',frame=200)
S.setinterp(mug,'LINEAR')
# monitor: wobble at 232, topples, crashes ~266
mr.rotation_euler=(0,0,0); mr.location=(0,-0.78,0.765)
for f,th,loc in [(1,0,(0,-0.78,0.765)),(231,0,(0,-0.78,0.765)),(236,0.05,None),(240,-0.04,None),(246,0.5,None),(252,1.35,(0,-1.0,0.765)),
                 (256,1.6,(0,-1.25,0.64)),(262,1.6,(0,-1.45,0.12)),(264,1.35,(0,-1.5,0.1)),(267,1.6,(0,-1.55,0.1)),(300,1.6,(0,-1.55,0.1))]:
    mr.rotation_euler=(th,0,0); mr.keyframe_insert('rotation_euler',frame=f)
    if loc: mr.location=loc; mr.keyframe_insert('location',frame=f)
S.setinterp(mr,'BEZIER')
# keyboard hop on first swat
kb=P['kb']; kb.location=(0,-0.47,0.785); kb.keyframe_insert('location',frame=84)
kb.location=(0,-0.47,0.84); kb.keyframe_insert('location',frame=88)
kb.location=(0,-0.47,0.785); kb.keyframe_insert('location',frame=92)

# ---------- IK arms ----------
def ik(bone,tname,pole_loc,tloc):
    t=S.empty(tname,tloc); p=S.empty(tname+'_pole',pole_loc)
    pb=W.pose.bones[bone]
    c=pb.constraints.new('IK'); c.target=t; c.pole_target=p; c.chain_count=2; c.pole_angle=math.radians(-90 if 'l' == bone[-1] else -90)
    return t,p,c
tl,pl,cl=ik('lowerarm_l','handL',(0.9,0.3,1.0),(0.12,-0.45,0.84))
tr,pr,cr=ik('lowerarm_r','handR',(-0.9,0.3,1.0),(-0.12,-0.45,0.84))
# typing bobs (both hands) 1..58
def typing(t,xc,f0,f1,ph):
    f=f0
    while f<f1:
        S.key(t,f,loc=(xc+random.uniform(-0.03,0.03),-0.46+random.uniform(-0.03,0.03),0.84 if (f//4+ph)%2 else 0.815),interp='LINEAR'); f+=4
typing(tl,0.14,1,50,0); typing(tr,-0.14,1,50,1)
# fly flight path (anchors) -> world
anch=[(1,(0.3,3.2,1.9)),(20,(0.4,1.8,1.9)),(40,(0.45,0.4,1.7)),(55,(0.45,-0.35,1.55)),(70,(0.4,-0.15,1.45)),(78,(0.3,-0.2,1.43)),(82,(0.28,-0.25,1.43)),
 (86,(0.5,0.5,1.95)),(100,(0.45,-0.3,1.7)),(120,(0.35,-0.4,1.2)),(133,(0.38,-0.5,0.89)),(148,(0.38,-0.5,0.89)),(152,(0.3,-0.3,1.5)),
 (170,(0.45,-0.1,1.8)),(195,(0.2,-0.5,1.5)),(212,(0.02,-0.76,1.3)),(228,(0.02,-0.78,1.31)),(233,(0.2,-0.5,1.75)),(245,(0.25,-1.0,1.8)),
 (262,(0.3,-1.2,1.9)),(275,(0.4,1.2,1.9)),(285,(0.3,2.2,1.8)),(300,(-0.1,1.4,2.0)),(330,(0.0,0.7,2.0))]
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def flypos(f):
    for (fa,pa),(fb,pb) in zip(anch,anch[1:]):
        if fa<=f<=fb:
            t=(f-fa)/(fb-fa); t=t*t*(3-2*t); return lerp(pa,pb,t)
    return anch[-1][1]
fly=S.empty('fly',(0,0,0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03,location=(0,0,0),segments=12,ring_count=8); fb=bpy.context.object; fb.name='flybody'; fb.scale=(1,1.6,1)
fb.data.materials.append(chars.mat('fly',(0.02,0.02,0.02),0.3)); fb.parent=fly; fb.location=(0,0,0)
for sgn in (-1,1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03,location=(0,0,0)); w=bpy.context.object; w.scale=(1,0.3,0.1); w.name='wing'; w.parent=fly; w.location=(sgn*0.035,0,0.03)
    w.data.materials.append(chars.mat('wing',(0.8,0.85,0.9),0.1))
# boss head eval for landing
sc.frame_set(1)
def key_fly():
    for f in range(1,451,2):
        p=flypos(f)
        buzz=0.0 if (148>=f>=134 or 228>=f>=213) else 1.0
        # forehead landing on boss from 380
        if f>=380:
            sc.frame_set(f); hp=B.matrix_world@B.pose.bones['Head'].tail
            tgt=Vector((hp.x+0.07,hp.y,hp.z+0.02))
            if f<400:
                t=(f-380)/20.0; t=t*t*(3-2*t); p=lerp(flypos(330),tuple(tgt),t); buzz=1
            else: p=tuple(tgt); buzz=0
        n=0.05*buzz
        fly.location=(p[0]+random.uniform(-n,n),p[1]+random.uniform(-n,n),p[2]+random.uniform(-n,n)); fly.keyframe_insert('location',frame=f)
        fly.rotation_euler=(random.uniform(-.4,.4)*buzz,0,random.uniform(-1,1)*buzz); fly.keyframe_insert('rotation_euler',frame=f)
# swat targets (left hand = near arm)  [frame, world pos]
sw=[(50,(0.14,-0.46,0.84)),(62,(0.34,0.0,1.5)),(77,(0.3,-0.2,1.44)),(80,(0.27,-0.28,1.43)),(86,(0.25,-0.5,1.2)),(100,(0.14,-0.46,0.84)),
    (118,(0.14,-0.46,0.84)),(128,(0.38,-0.05,1.3)),(145,(0.38,-0.3,1.05)),(150,(0.38,-0.5,0.9)),(156,(0.3,-0.4,1.1)),(172,(0.14,-0.46,0.84)),
    (196,(0.14,-0.46,0.84)),(212,(0.12,-0.3,1.35)),(228,(0.05,-0.55,1.3)),(232,(0.02,-0.78,1.25)),(240,(0.1,-0.7,1.1)),(262,(0.2,-0.6,0.95)),(290,(0.14,-0.46,0.84)),(300,(0.14,-0.46,0.84))]
for f,p in sw: S.key(tl,f,loc=p)
S.setinterp(tl,'BEZIER')
# right (far) hand rests on mouse then rises at the end toward boss forehead
for f,p in [(50,(-0.14,-0.46,0.84)),(300,(-0.14,-0.46,0.84)),(398,(-0.14,-0.46,0.84)),(415,(-0.3,-0.1,1.25)),(440,(-0.45,0.0,1.5)),(450,(-0.48,0.0,1.52))]:
    S.key(tr,f,loc=p)
# left hand IK off after stand-up begins
# elbow pole moves outward for high reach
S.key(pr,398,loc=(-0.9,0.3,1.0)); S.key(pr,440,loc=(-0.9,0.4,1.5))

# head look: damped track on Head toward target empty
lk=S.empty('look',(0.4,1.0,1.6))
for bn,inf in (('Head',0.6),):
    c=W.pose.bones[bn].constraints.new('DAMPED_TRACK'); c.target=lk; c.track_axis='TRACK_Z'  # tentatively Z
    c.influence=0; c.keyframe_insert('influence',frame=30); c.influence=inf; c.keyframe_insert('influence',frame=45)
def lookat(frames):
    for f in frames:
        sc.frame_set(f)
        if f<366: tp=Vector(flypos(f))
        else:
            hp=B.matrix_world@B.pose.bones['Head'].tail; tp=Vector((hp.x,hp.y,hp.z))
        origin=Vector((0,-0.1,1.35)); d=tp-origin
        L=d.length
        if d.y>-0.3*L:   # target behind him: look over the shoulder instead of flipping the head
            sx=1 if d.x>=0 else -1; d.x=sx*max(abs(d.x),0.6*L); d.y=-0.3*L
        d.z=max(-0.5*L,min(d.z,0.3*L)); d=d.normalized()*1.5
        S.key(lk,f,loc=tuple(origin+d),interp='LINEAR')
key_fly()
lookat(list(range(1,366,6))+list(range(366,451,6)))
S.setinterp(fly,'LINEAR')

# ---------- cameras & cuts ----------
cA,_=S.cam('camA',(5.3,0.45,1.3),(0,0.45,1.15),32)
cB,_=S.cam('camB',(2.7,-0.4,1.3),(0,-0.4,1.1),38)
cF,_=S.cam('camF',(1.3,-0.95,1.45),(0,-0.12,1.38),55)
cM,_=S.cam('camM',(1.5,-1.0,1.15),(0.38,-0.5,0.9),55)
cL,_=S.cam('camL',(2.3,-0.6,0.95),(0,-0.65,1.1),32)
cC,_=S.cam('camC',(3.6,0.1,1.35),(-0.45,0.1,1.4),40)
for f,c in [(1,cA),(41,cF),(63,cB),(93,cF),(109,cB),(141,cM),(169,cA),(211,cL),(247,cA),(301,cF),(329,cA),(367,cC)]:
    m=sc.timeline_markers.new('c%d'%f,frame=f); m.camera=c
sc.camera=cA
# ---------- render ----------
r=sc.render; r.resolution_x,r.resolution_y=RES; r.resolution_percentage=100
if MODE=='workbench':
    r.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_cavity=True; sh.show_shadows=True; sh.show_object_outline=True; sh.background_type='WORLD' 
    sc.world=bpy.data.worlds.new('w'); sc.world.color=(0.55,0.6,0.68)
else:
    r.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=16
import os; os.makedirs(os.path.dirname(OUT),exist_ok=True)
frames=range(1,451,STEP) if FRAMES=='all' else [int(x) for x in FRAMES.split(',')]
for f in frames:
    sc.frame_set(f); r.filepath=OUT+'%04d.png'%f; bpy.ops.render.render(write_still=True)
print('DONE',len(list(frames)))
