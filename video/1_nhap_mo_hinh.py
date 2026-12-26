# nhap USD, gan nhom theo truc, gop luoi, luu drone.blend (goc = goc ban ve, don vi m)
import bpy,sys,json,re,collections
from mathutils import Matrix,Vector
D=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.usd_import(filepath=D+'/drone.usdz')
rows=[(r[0],r[1],Vector(r[2])/100,Vector(r[3])/100) for r in json.load(open(D+'/map.json'))]
def grp(p):
    if 'D_XOAY_PITCH' in p: return 'PITCH'
    if 'C_XOAY_ROLL' in p: return 'ROLL'
    if 'B_XOAY_YAW' in p: return 'YAW'
    if 'CAP_CAMERA' in p: return 'CAP'
    m=re.search(r'MUA_Canh_5131_(CCW|CW):(\d)',p)
    return 'PROP_%s_%s'%m.groups() if m else 'THAN'
bpy.context.view_layer.update()
groups=collections.defaultdict(list); used=set(); worst=[]
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    co=[o.matrix_world@v.co for v in o.data.vertices]
    lo=Vector([min(c[i] for c in co) for i in range(3)]); hi=Vector([max(c[i] for c in co) for i in range(3)])
    nm=re.sub(r'\.\d+$','',o.name); k=min((i for i in range(len(rows)) if i not in used),key=lambda i:(rows[i][2]-lo).length+(rows[i][3]-hi).length)
    e=((rows[k][2]-lo).length+(rows[k][3]-hi).length)*1000; used.add(k); worst.append((round(e,2),o.name,rows[k][0][-45:],rows[k][1])); groups[grp(rows[k][0])].append(o)
worst.sort(reverse=True); print('LECH',worst[:12]); print('NHOM',{k:len(v) for k,v in groups.items()},'thieu',len(rows)-len(used))
for g,obs in groups.items():
    for o in obs:
        mw=o.matrix_world.copy(); o.parent=None
        if o.data.users>1: o.data=o.data.copy()
        o.data.transform(mw); o.matrix_world=Matrix()
        if mw.determinant()<0: o.data.flip_normals()
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    obs[0].name=g; obs[0].data.name=g
for o in [o for o in bpy.data.objects if o.type!='MESH']: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for o in bpy.data.objects: print('OBJ',o.name,len(o.data.polygons),[round(v*1000,1) for v in o.bound_box[0]],[round(v*1000,1) for v in o.bound_box[6]])
bpy.ops.wm.save_as_mainfile(filepath=D+'/drone.blend')
