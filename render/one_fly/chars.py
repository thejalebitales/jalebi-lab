"""Character loader: Quaternius CC0 body + UAL actions, procedural clothes from skin weights."""
import bpy, glob, bmesh, math
from mathutils import Vector
import os
ROOT=os.environ.get('JT_ASSETS', os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..','assets','quaternius')))
CH=ROOT+'/chars/'; HR=ROOT+'/hair/'; UAL=ROOT+'/ual/'

def _new(fn):
    before=set(bpy.data.objects); fn()
    return [o for o in bpy.data.objects if o not in before]

def load_library(rm=False):
    new=_new(lambda: bpy.ops.import_scene.gltf(filepath=UAL+'UAL1_Standard.glb'))
    for o in new: bpy.data.objects.remove(o)

def mat(name,rgb,rough=0.7):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough
    m.diffuse_color=(*rgb,1); return m

def _shell(body,name,groups,material,thick=0.012,zmax=None,zmin=None):
    ob=body.copy(); ob.data=body.data.copy(); ob.name=name
    bpy.context.collection.objects.link(ob)
    vg={g.index:g.name for g in ob.vertex_groups}
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me)
    dl=bm.verts.layers.deform.active
    def dom(v):
        w=v[dl]; 
        if not w: return ''
        return vg[max(w.keys(),key=lambda k:w[k])]
    keep=set()
    for v in bm.verts:
        d=dom(v)
        if any(d.startswith(g) for g in groups):
            if zmax is not None and v.co.z>zmax: continue
            if zmin is not None and v.co.z<zmin: continue
            keep.add(v)
    kill=[f for f in bm.faces if not all(v in keep for v in f.verts)]
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(material)
    sol=ob.modifiers.new('thick','SOLIDIFY'); sol.thickness=thick; sol.offset=1; sol.use_rim=True
    # solidify must run before armature
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_move_to_index(modifier='thick',index=0)
    return ob

def build(kind='male',hair='Hair_SimpleParted',eyebrows='Eyebrows_Regular',beard=None,shirt=(0.45,0.62,0.8),pants=(0.12,0.13,0.18),shoes=(0.05,0.05,0.06),hair_rgb=None,tag='W'):
    new=_new(lambda: bpy.ops.import_scene.gltf(filepath=CH+('Superhero_Male_FullBody.gltf' if kind=='male' else 'Superhero_Female_FullBody.gltf')))
    arm=[o for o in new if o.type=='ARMATURE'][0]; arm.name='Arm_'+tag
    for o in list(new):
        if o.name.startswith('Icosphere'): bpy.data.objects.remove(o); new.remove(o)
    meshes=[o for o in new if o.type=='MESH']
    body=[o for o in meshes if o.name.startswith(('SuperHero','Superhero'))][0]
    # clothes
    parts=[]
    parts.append(_shell(body,'shirt_'+tag,('spine','clavicle','upperarm'),mat('shirt'+tag,shirt),0.03,zmin=0.0))
    parts.append(_shell(body,'pants_'+tag,('pelvis','thigh','calf'),mat('pants'+tag,pants),0.022))
    parts.append(_shell(body,'shoes_'+tag,('foot','ball'),mat('shoes'+tag,shoes,0.5),0.012))
    # hair etc.
    for n in [hair,eyebrows,beard]:
        if not n: continue
        nw=_new(lambda: bpy.ops.import_scene.gltf(filepath=HR+n+'.gltf'))
        for o in nw:
            if o.type=='MESH' and not o.name.startswith('Icosphere'):
                parts.append(o); o.name=n+'_'+tag
                if hair_rgb and n!=eyebrows:
                    import numpy as np
                    k=hair_rgb
                    for m in o.data.materials:
                        for nd in m.node_tree.nodes:
                            if nd.type=='TEX_IMAGE' and nd.image and 'BaseColor' in nd.image.name:
                                im=nd.image.copy(); im.name='dark_'+tag+nd.image.name
                                px=np.array(im.pixels[:],dtype=np.float32).reshape(-1,4); px[:,:3]=px[:,:3]*np.array(k,dtype=np.float32)
                                im.pixels=px.ravel(); nd.image=im
            elif o.type=='ARMATURE': 
                nw_arm=o
        for o in nw:
            if o.type=='MESH' and o in parts:
                o.parent=arm
                for md in o.modifiers:
                    if md.type=='ARMATURE': md.object=arm
        for o in list(nw):
            if o.name.startswith('Icosphere') or (o.type=='ARMATURE'): bpy.data.objects.remove(o)
    for o in parts:
        if o.parent is None: o.parent=arm
        for md in o.modifiers:
            if md.type=='ARMATURE': md.object=arm
        if not any(md.type=='ARMATURE' for md in o.modifiers):
            md=o.modifiers.new('Armature','ARMATURE'); md.object=arm
    for o in [body]+parts: o['char']=tag
    return arm,[body]+parts

def play(arm,action_name,start=1,repeat=1,track='base',extrap='HOLD'):
    act=bpy.data.actions[action_name]
    ad=arm.animation_data or arm.animation_data_create()
    tr=ad.nla_tracks.get(track) or ad.nla_tracks.new(); tr.name=track
    st=tr.strips.new(action_name,int(start),act)
    try: st.action_slot=act.slots[0]
    except Exception as e: pass
    st.repeat=repeat
    st.extrapolation=extrap
    return st
