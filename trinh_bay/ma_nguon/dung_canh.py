"""blender -b --python dung_canh.py -- <main|gimbal|cung> <thu muc anh> <dau> <cuoi> <buoc>   (dung lai phong va drone cua thu muc video/)"""
import sys,os,math,time
HERE=os.path.dirname(os.path.abspath(__file__)); VD=os.path.abspath(HERE+'/../../video'); sys.path[:0]=[HERE,VD]
import mo_phong as M
try:                                                         # Windows: khong de tien trinh nen bi ha toc
    import ctypes; from ctypes import wintypes as wt
    k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=wt.HANDLE
    class PT(ctypes.Structure): _fields_=[('v',wt.ULONG),('c',wt.ULONG),('s',wt.ULONG)]
    k.SetProcessInformation(wt.HANDLE(k.GetCurrentProcess()),4,ctypes.byref(PT(1,5,0)),12); k.SetPriorityClass(wt.HANDLE(k.GetCurrentProcess()),0x8000)
except Exception as e: print('uu tien',e)
s=open(VD+'/2_dung_canh.py',encoding='utf-8').read().split('# ---- chuyen dong')[0]
i,j=s.index("TD=H"),s.index("# ---- anh sang"); s=s[:i]+'TAGS()\n'+s[j:]
def TAGS():
    for k,(c,n) in enumerate(M.TAG): plane('the%d'%k,c,M.SIZE*1.25,(math.pi/2,0,{(0,-1,0):0,(0,1,0):math.pi,(-1,0,0):-math.pi/2,(1,0,0):math.pi/2}[n]),mat('the%d'%k,(1,1,1),.8,img=f'{HERE}/the{k}.png'))
_f=__file__; __file__=VD+'/2_dung_canh.py'; exec(compile(s,'canh','exec'),globals()); __file__=_f
def join(names):                                             # gop vat tinh de ve nhanh hon
    ob=[o for o in O if o.type=='MESH' and o.name.split('.')[0] in names]; bpy.ops.object.select_all(action='DESELECT')
    for o in ob: o.select_set(True)
    bpy.context.view_layer.objects.active=ob[0]; bpy.ops.object.join(); print('gop',len(ob))
join({'san','tuong_truoc','tuong_sau','tuong_ben','ke','chan','hop','ban','muc_tieu'})
data=M.camera('khoa' if view=='cung' else 'chu_dong')
def glow(n,c,a,e):
    m=mat(n,c,.5,a); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e; return m
beam=None
if view=='main':
    L=.75; a,b=L*math.tan(math.radians(33)),L*math.tan(math.radians(20.5)); me=bpy.data.meshes.new('non'); me.from_pydata([(0,0,0),(-a,L,-b),(a,L,-b),(a,L,b),(-a,L,b)],[],[(0,1,2),(0,2,3),(0,3,4),(0,4,1)])
    k=O.new('non',me); col.objects.link(k); k.parent=ep; k.location=LENS-PP; me.materials.append(glow('non',(.1,.6,1),.13,.5)); k.visible_shadow=False
    bpy.ops.mesh.primitive_cylinder_add(radius=.006,depth=1); beam=bpy.context.object; beam.data.materials.append(glow('tia',(.05,1,.35),1,2.5)); beam.visible_shadow=False; beam.rotation_mode='QUATERNION'
    cam.data.angle=math.radians(52)
q=lambda ax,a:Matrix.Rotation(math.radians(a),3,ax).to_quaternion()
hs=data[0]['hd']; HS=[]
for x in data: hs+=(x['hd']-hs)*(1-math.exp(-M.DT/.9)); HS.append(hs)
for i in range(f0,f1+1):
    x=data[i]; body.location=x['p']; body.rotation_quaternion=Matrix(x['R'].tolist()).to_quaternion()
    for e,ax,a in((ey,'Z',x['g'][0]),(er,'Y',x['g'][1]),(ep,'X',x['g'][2])): e.rotation_quaternion=q(ax,a); e.keyframe_insert('rotation_quaternion',frame=i)
    body.keyframe_insert('location',frame=i); body.keyframe_insert('rotation_quaternion',frame=i)
    for e,sg in props: e.rotation_quaternion=q('Z',sg*i*47); e.keyframe_insert('rotation_quaternion',frame=i)
    if view=='main':
        p=Vector(x['p']); u=HS[i]+math.radians(-138); off=Vector((-math.sin(u)*.95,math.cos(u)*.95,.30)); cam.location=p+off; cam.location.z=max(cam.location.z,.35)
        tgt=p+Vector((-math.sin(HS[i])*.22,math.cos(HS[i])*.22,.03)); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(tgt-cam.location).to_track_quat('-Z','Y'); cam.keyframe_insert('location',frame=i); cam.keyframe_insert('rotation_quaternion',frame=i)
        on=x['aim'] is not None and x['aim'] in x['seen']; c=Vector(x['p']+x['R']@M.LENS)
        if on: d=Vector(M.TP[x['aim']])-c; beam.location=c+d/2; beam.rotation_quaternion=d.to_track_quat('Z','Y'); beam.scale=(1,1,d.length)
        else: beam.scale=(0,0,0)
        for h in('location','rotation_quaternion','scale'): beam.keyframe_insert(h,frame=i)
r=sc.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y=(1280,720) if view=='main' else (640,360); r.resolution_percentage=100; r.fps=M.FPS
sc.eevee.taa_render_samples=16 if view=='main' else 10
r.image_settings.file_format='JPEG'; r.image_settings.quality=93; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=-.25
r.filepath=f'{OUT}/{view}_####'; r.use_persistent_data=True; r.use_overwrite=False; sc.frame_start,sc.frame_end,sc.frame_step=f0,f1,step
t=time.time(); bpy.ops.render.render(animation=True); print('RENDER',view,round(time.time()-t,1),'s')
