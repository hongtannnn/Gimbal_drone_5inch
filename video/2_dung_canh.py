"""blender -b --python 2_dung_canh.py -- <view: main|gimbal|cung> <thu muc anh> <frame dau> <frame cuoi> <buoc>"""
import bpy,sys,os,math,time
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np, bay
from mathutils import Matrix,Vector,Euler
view,OUT,f0,f1,step=sys.argv[-5],os.path.abspath(sys.argv[-4]),*map(int,sys.argv[-3:])
bpy.ops.wm.open_mainfile(filepath=H+'/drone.blend'); sc=bpy.context.scene; col=sc.collection; O=bpy.data.objects
def mat(n,c,rough=.6,alpha=1,img=None,scale=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Alpha'].default_value=alpha
    if img: i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(img); nt.links.new(i.outputs[0],b.inputs['Base Color'])
    if scale:
        k=nt.nodes.new('ShaderNodeTexChecker'); k.inputs['Scale'].default_value=scale; k.inputs['Color1'].default_value=(*c,1); k.inputs['Color2'].default_value=(*[v*.72 for v in c],1)
        g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'],k.inputs['Vector']); nt.links.new(k.outputs[0],b.inputs['Base Color'])
    return m
def box(n,c,s,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m); return o
def plane(n,c,s,rot,m):
    bpy.ops.mesh.primitive_plane_add(size=s,location=c,rotation=rot); o=bpy.context.object; o.name=n; o.data.materials.append(m); return o
# ---- phong
wall=mat('tuong',(.42,.47,.54),.9); wood=mat('go',(.42,.27,.15)); metal=mat('ke',(.12,.2,.32),.4)
box('san',(0,0,-.05),(9,14,.1),mat('san_',(.5,.48,.45),.55,scale=2))
box('tuong_truoc',(0,5.05,1.5),(9,.1,3),wall); box('tuong_sau',(0,-7.05,1.5),(9,.1,3),wall)
for s in(-1,1): box('tuong_ben',(s*4.55,-1,1.5),(.1,12.2,3),wall)
cols=[(.75,.12,.1),(.95,.55,.05),(.1,.45,.2),(.08,.25,.65),(.85,.8,.7),(.5,.2,.5)]; cm=[mat('hop%d'%i,c,.5) for i,c in enumerate(cols)]
rng=np.random.default_rng(4)
def shelf(cx,cy,w,ax):
    for z in(.35,.85,1.35,1.85): box('ke',(cx,cy,z),(w,.4,.03) if ax else (.4,w,.03),wood)
    for u in(-w/2,w/2):
        for v in(-.18,.18): box('chan',(cx+u,cy+v,.98) if ax else (cx+v,cy+u,.98),(.04,.04,1.96),metal)
    for z in(.365,.865,1.365):
        u=-w/2+.2
        while u<w/2-.2:
            a,b,c=rng.uniform(.14,.28),rng.uniform(.15,.3),rng.uniform(.14,.36); m=cm[rng.integers(6)]
            box('hop',(cx+u,cy,z+c/2) if ax else (cx,cy+u,z+c/2),(a,b,c) if ax else (b,a,c),m); u+=a+rng.uniform(.06,.2)
shelf(-2.6,4.7,1.8,1); shelf(2.6,4.7,1.8,1)
for y in(-4,-1.5,1): shelf(-4.2,y,1.9,0); shelf(4.2,y,1.9,0)
# muc tieu: ban + hop do co AprilTag
box('ban',(0,3.95,.45),(1.1,.6,.9),wood); box('muc_tieu',(0,3.95,1.17),(.4,.36,.5),cm[0])
TD=H
def tag(i,c,s,rot): plane('tag%d'%i,c,s,rot,mat('tag%d'%i,(1,1,1),.8,img=os.path.abspath(f'{TD}/tag{i}.png')))
tag(0,(0,3.765,1.18),.3,(math.pi/2,0,0)); tag(1,(-1.2,4.99,1.5),.45,(math.pi/2,0,0)); tag(2,(1.2,4.99,1.5),.45,(math.pi/2,0,0))
# ---- anh sang
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.88,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
l=bpy.data.lights.new('sun','SUN'); l.energy=2.6; l.angle=.15; o=O.new('sun',l); o.rotation_euler=(.55,.35,0); col.objects.link(o)
# ---- drone
def empty(n,par,loc):
    e=O.new(n,None); col.objects.link(e); e.rotation_mode='QUATERNION'; e.parent=par; e.location=loc; return e
def put(name,e,world):                                   # gan vat vao truc, giu nguyen vi tri ban ve
    x=O[name]; x.parent=e; x.matrix_parent_inverse=Matrix.Translation(-Vector(world))
mm=lambda *a:Vector(a)/1000
PY,PR,PP=mm(-12,77,-17.3),mm(-21.4,56.9,-63.3),mm(-32.1,94.4,-63.3)
body=empty('BODY',None,(0,0,0)); ey=empty('E_YAW',body,PY); er=empty('E_ROLL',ey,PR-PY); ep=empty('E_PITCH',er,PP-PR)
put('THAN',body,(0,0,0)); put('YAW',ey,PY); put('ROLL',er,PR); put('PITCH',ep,PP); O.remove(O['CAP'],do_unlink=True)
haze=mat('dia_canh',(.75,.77,.8),.5,.10); props=[]
for n,x,y,s in(('PROP_CCW_1',86.01,70.74,1),('PROP_CCW_2',-86.01,-70.74,1),('PROP_CW_1',-86.01,70.74,-1),('PROP_CW_2',86.01,-70.74,-1)):
    c=mm(x,y,27.85); e=empty('E_'+n,body,c); put(n,e,c); props.append((e,s))
    bpy.ops.mesh.primitive_circle_add(vertices=64,radius=.0647,fill_type='NGON'); k=bpy.context.object; k.data.materials.append(haze); k.parent=body; k.location=c; k.visible_shadow=False
for m in bpy.data.materials:
    b=m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if 'xamtrong' in m.name: b.inputs['Alpha'].default_value=.38
    if 'PlasticMatteBlack' in m.name: b.inputs['Base Color'].default_value=(.035,.035,.04,1); b.inputs['Roughness'].default_value=.45
LENS=mm(0,107.5,-63.3)
def camera(n,par,loc,rot,fov):
    c=bpy.data.cameras.new(n); c.angle=fov; c.clip_start=.003; o=O.new(n,c); col.objects.link(o); o.parent=par; o.location=loc; o.rotation_euler=rot; return o
cam=dict(gimbal=lambda:camera('cg',ep,LENS-PP,(math.pi/2,0,0),math.radians(66)),cung=lambda:camera('cc',body,LENS,(math.pi/2,0,0),math.radians(66)),main=lambda:camera('cm',None,(0,0,0),(0,0,0),math.radians(40)))[view]()
sc.camera=cam
if view=='cung':
    for n in('YAW','ROLL','PITCH'): O[n].hide_render=True
if view=='gimbal': O['PITCH'].hide_render=True
# ---- chuyen dong
q=lambda ax,a:Matrix.Rotation(math.radians(a),3,ax).to_quaternion()
data=bay.sim()
# vi tri may quay ngoai so voi drone: t, (x,y,z)
CK=[(0,(.46,.52,.10)),(4,(.46,.52,.02)),(8.5,(.62,.36,.0)),(9.5,(.12,.72,-.02)),(14.3,(.12,.72,-.02)),(15.6,(.27,.42,-.06)),(22.4,(.27,.42,-.06)),(24,(.45,.6,.06))]
for i in range(f0,f1+1):
    x=data[i]
    body.location=x['p']; body.rotation_quaternion=Matrix(x['R'].tolist()).to_quaternion()
    for e,ax,a in((ey,'Z',x['g'][0]),(er,'Y',x['g'][1]),(ep,'X',x['g'][2])): e.rotation_quaternion=q(ax,a); e.keyframe_insert('rotation_quaternion',frame=i)
    body.keyframe_insert('location',frame=i); body.keyframe_insert('rotation_quaternion',frame=i)
    for e,s in props: e.rotation_quaternion=q('Z',s*i*47); e.keyframe_insert('rotation_quaternion',frame=i)
    if view=='main':
        t=x['t']; off=Vector([bay.key(t,[(a,b[k]) for a,b in CK]) for k in range(3)]); c=Vector(x['p'])+Vector((0,.05,-.025)); cam.location=Vector(x['p'])+off
        cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(c-cam.location).to_track_quat('-Z','Y'); cam.keyframe_insert('location',frame=i); cam.keyframe_insert('rotation_quaternion',frame=i)
# ---- render
r=sc.render; r.engine=[e for e in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE') if e in type(r).bl_rna.properties['engine'].enum_items.keys() or e=='BLENDER_EEVEE'][0]
r.resolution_x,r.resolution_y=(1280,1080) if view=='main' else (640,360); r.resolution_percentage=100; r.fps=30
sc.eevee.taa_render_samples=16 if view=='main' else 12
r.image_settings.file_format='JPEG'; r.image_settings.quality=94; sc.view_settings.view_transform='AgX' ; sc.view_settings.look='AgX - High Contrast'
sc.view_settings.exposure=-.25
r.filepath=f'{OUT}/{view}_####'; r.use_persistent_data=True; r.use_overwrite=False; sc.frame_start,sc.frame_end,sc.frame_step=f0,f1,step
t=time.time(); bpy.ops.render.render(animation=True); print('RENDER',view,time.time()-t,'s')
