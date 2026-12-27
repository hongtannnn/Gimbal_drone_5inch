"""blender -b --python canh_kho.py -- <main|gimbal> <thu muc anh> <dau> <cuoi> <buoc>"""
import sys,os,math,time
HERE=os.path.dirname(os.path.abspath(__file__)); VD=os.path.abspath(HERE+'/../../video'); sys.path[:0]=[HERE,VD]
try:                                                         # Windows: khong de tien trinh nen bi ha toc
    import ctypes; from ctypes import wintypes as wt
    k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=wt.HANDLE
    class PT(ctypes.Structure): _fields_=[('v',wt.ULONG),('c',wt.ULONG),('s',wt.ULONG)]
    k.SetProcessInformation(wt.HANDLE(k.GetCurrentProcess()),4,ctypes.byref(PT(1,5,0)),12); k.SetPriorityClass(wt.HANDLE(k.GetCurrentProcess()),0x8000)
except Exception as e: print('uu tien',e)
import kho as K
s=open(VD+'/2_dung_canh.py',encoding='utf-8').read().split('# ---- chuyen dong')[0]; a,b=s.index('# ---- phong'),s.index('# ---- anh sang')
_f=__file__; __file__=VD+'/2_dung_canh.py'; exec(compile(s[:a]+s[b:],'canh','exec'),globals()); __file__=_f
# ---- kho hang: gop theo vat lieu
G={}
def cube(m,c,z):
    v,f=G.setdefault(m,([],[])); n=len(v); c=np.array(c); z=np.array(z)/2
    v+=[tuple(c+z*np.array(q)) for q in((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]; f+=[tuple(n+i for i in q) for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
M_=dict(san=mat('san_',(.50,.50,.49),.6,scale=2),tuong=mat('tuong',(.55,.59,.64),.9),cot=mat('cot',(.05,.16,.42),.4),xa=mat('xa',(.85,.30,.04),.45),tam=mat('tam',(.45,.42,.38),.8),vach=mat('vach',(.9,.68,.05),.6),bien=mat('bien',(.9,.9,.9),.7))
for i,c in enumerate([(.55,.36,.20),(.62,.43,.26),(.48,.31,.17),(.68,.52,.34),(.16,.33,.55),(.62,.14,.11),(.80,.78,.72),(.13,.38,.24)]): M_['h%d'%i]=mat('hang%d'%i,c,.75)
yc=(K.Y0+K.Y1)/2; cube('san',(0,yc,-.05),(8.6,K.Y1-K.Y0,.1)); L=K.BAYS*K.BAYW
for y in(K.Y0-.05,K.Y1+.05): cube('tuong',(0,y,2.5),(8.8,.1,5))
for x in(-4.35,4.35): cube('tuong',(x,yc,2.5),(.1,K.Y1-K.Y0+.2,5))
for a in K.AISLE:
    for x in(-1,1): cube('vach',(a+x*1.38,L/2,.002),(.06,L,.004))
rng=np.random.default_rng(7)
for r,(xf,n) in enumerate(K.RACK):
    xc=xf-n*K.DEPTH/2
    for z in K.LEVEL:
        cube('tam',(xc,L/2,z-.015),(K.DEPTH,L,.03))
        for x in(xf-n*.02,xf-n*(K.DEPTH-.02)): cube('xa',(x,L/2,z-.045),(.04,L,.08))
    for b in range(K.BAYS+1):
        for x in(xf-n*.03,xf-n*(K.DEPTH-.03)): cube('cot',(x,b*K.BAYW,2.2),(.05,.05,4.4))
import collections; VL,FL,UV=[],[],[]; COLS=16; ROWS=15
for q in K.SLOTS:
    code=K.LABEL[K.slot(*q)]
    if code is None: continue
    r,b,l,s_=q; xf,n=K.RACK[r]; p=K.slot_pos(*q); w,h,d=rng.uniform(.40,.54),rng.uniform(.30,.46),rng.uniform(.3,.42); fx=xf-n*.04
    cube('h%d'%rng.choice(8,p=[.2,.2,.16,.16,.08,.06,.08,.06]),(fx-n*d/2,p[1],K.LEVEL[l]+h/2),(d,w,h))
    e=K.LSIZE*1.25/2; x=fx+n*.004; t=n; i=len(VL); VL+=[(x,p[1]-t*e,p[2]-e),(x,p[1]+t*e,p[2]-e),(x,p[1]+t*e,p[2]+e),(x,p[1]-t*e,p[2]+e)]; FL.append((i,i+1,i+2,i+3))
    u,v=code%COLS,ROWS-1-code//COLS; UV+=[(u/COLS,v/ROWS),((u+1)/COLS,v/ROWS),((u+1)/COLS,(v+1)/ROWS),(u/COLS,(v+1)/ROWS)]
for i,(k,p,n) in enumerate(K.MARK):
    z={(0,-1,0):0,(0,1,0):math.pi}[n]; plane('moc%d'%k,p,K.MSIZE*1.25,(math.pi/2,0,z),mat('moc%d'%k,(1,1,1),.8,img=f'{HERE}/ma/moc{k}.png'))
    if p[1]<K.Y1-1: cube('bien',(p[0],p[1]-n[1]*.012,p[2]),(K.MSIZE*1.3,.02,K.MSIZE*1.3))
# xe nang nguoi lay hang (order picker): nguoi dung tren san nang, xep thung bang tay. Dang do, khong co nguoi
M_['xe']=mat('xe',(.85,.42,.02),.4); M_['den']=mat('den_xe',(.03,.03,.035),.5); X,Y=-2.95,9.0; H=1.75
cube('xe',(X,Y+.75,.42),(.86,.85,.62)); cube('den',(X,Y+.75,.09),(.8,.8,.14)); cube('den',(X,Y+.75,.78),(.7,.7,.10))
for s_ in(-1,1): cube('den',(X+s_*.30,Y+.26,1.55),(.08,.12,2.9)); cube('den',(X+s_*.32,Y-.75,.07),(.14,1.9,.10)); cube('xe',(X+s_*.41,Y-.15,H+.55),(.04,.7,.05)); cube('xe',(X+s_*.41,Y-.48,H+.28),(.04,.04,.55)); cube('xe',(X+s_*.41,Y+.18,H+.28),(.04,.04,.55)); cube('den',(X+s_*.22,Y-1.05,H),(.12,1.1,.05))
cube('den',(X,Y+.26,3.0),(.68,.12,.08)); cube('xe',(X,Y-.15,H),(.86,.72,.07)); cube('den',(X,Y+.14,H+.85),(.5,.10,.30)); cube('tam',(X,Y-1.05,H+.08),(.8,1.0,.10))
for j,(u,w_,h_) in enumerate(((-.2,.42,.40),(.24,.36,.32))): cube('h%d'%j,(X+u,Y-1.0,H+.13+h_/2),(w_*.9,.5,h_))
for m,(v,f) in G.items():
    me=bpy.data.meshes.new(m); me.from_pydata(v,[],f); me.materials.append(M_[m]); col.objects.link(O.new('kho_'+m,me))
me=bpy.data.meshes.new('nhan'); me.from_pydata(VL,[],FL); uv=me.uv_layers.new()
for i,c in enumerate(UV): uv.data[i].uv=c
me.materials.append(mat('nhan',(1,1,1),.8,img=f'{HERE}/ma/nhan.png')); col.objects.link(O.new('nhan',me))
O['sun'].rotation_euler=(.18,.10,0); O['sun'].data.energy=1.5; O['sun'].data.angle=.6; sc.world.node_tree.nodes['Background'].inputs[1].default_value=.85
def glow(n,c,a,e):
    m=mat(n,c,.5,a); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e; return m
if view=='main':
    D=.95; a,b=D*math.tan(K.HF),D*math.tan(K.VF); me=bpy.data.meshes.new('non'); me.from_pydata([(0,0,0),(-a,D,-b),(a,D,-b),(a,D,b),(-a,D,b)],[],[(0,1,2),(0,2,3),(0,3,4),(0,4,1)])
    k=O.new('non',me); col.objects.link(k); k.parent=ep; k.location=LENS-PP; k.visible_shadow=False; gm=glow('non',(.1,.6,1),.13,.5); me.materials.append(gm); cam.data.angle=math.radians(62)
q=lambda ax,a:Matrix.Rotation(math.radians(a),3,ax).to_quaternion()
hs=0.; HS=[]; CUT=int(2.8*K.FPS) if K.CACH==1 else 0; C0=int((K.INTRO-1.2)*K.FPS) if K.CACH==1 else max(i for i in range(K.N) if K.frame(i)['kind']=='TINH')+1; SPIN=[i>=C0 if K.CACH==1 else any(K.frame(j)['p'][2]>.125 and K.frame(j)['t']-K.frame(i)['t']<9 and (K.frame(j)['t']<K.build.tb)==(K.frame(i)['t']<K.build.tb) for j in range(i,min(K.N,i+28))) for i in range(K.N)]; CB=next((i for i in range(K.N) if K.CACH==2 and K.frame(i)['t']>=K.build.tb),0)
for i in range(K.N): x=K.frame(i); hs+=(x['h']-hs)*(1-math.exp(-max(x['sp'],.01)/K.FPS/1.0)); HS.append(hs if K.CACH==1 else 0.)
f1=min(f1,K.N-1)
for i in range(f0,f1+1):
    x=K.frame(i); body.location=x['p']; body.rotation_quaternion=Matrix(x['R'].tolist()).to_quaternion()
    for e,ax,a in((ey,'Z',x['g'][0]),(er,'Y',x['g'][1]),(ep,'X',x['g'][2])): e.rotation_quaternion=q(ax,a); e.keyframe_insert('rotation_quaternion',frame=i)
    body.keyframe_insert('location',frame=i); body.keyframe_insert('rotation_quaternion',frame=i)
    sp=47 if SPIN[i] else 0
    for e,sg in props: e.rotation_quaternion=q('Z',sg*(i-C0)*sp); e.keyframe_insert('rotation_quaternion',frame=i)
    if view=='main':
        p=Vector(x['p']); f=Vector((-math.sin(HS[i]),math.cos(HS[i]),0)); rt=Vector((f.y,-f.x,0)); cam.location=p-f*1.12+rt*.30+Vector((0,0,.42)); cam.location.y=min(max(cam.location.y,K.Y0+.12),K.Y1-.12)
        tgt=p+f*.45+Vector((0,0,-.02)); 
        if K.CACH==2 and i<C0+110: u=max(0,min(1,(i-C0-5)/95)); u=u*u*(3-2*u); cam.location=(p+Vector((.55,-1.7,.6))).lerp(cam.location,u); tgt=(p+Vector((-.25,.9,.12))).lerp(tgt,u)
        if i<CUT: cam.location=(-1.35+.004*i,5.7+.004*i,1.95); tgt=Vector((-2.75,8.6,1.75))
        cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(tgt-cam.location).to_track_quat('-Z','Y'); cam.keyframe_insert('location',frame=i); cam.keyframe_insert('rotation_quaternion',frame=i)
r=sc.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y=(1280,720) if view=='main' else (960,540); r.resolution_percentage=100; r.fps=K.FPS
sc.eevee.taa_render_samples=16 if view=='main' else 10
r.image_settings.file_format='JPEG'; r.image_settings.quality=93; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=-.35
r.filepath=f'{OUT}/{view}_####'; r.use_persistent_data=True; r.use_overwrite=False; sc.frame_start,sc.frame_end,sc.frame_step=f0,f1,step
t=time.time(); bpy.ops.render.render(animation=True); print('RENDER',view,round(time.time()-t,1),'s')
