"""py thu_lech.py <thu muc anh>   Neu drone tuong minh o cho khac that vai cm thi co gan nham o hang khong?"""
import sys,cv2,numpy as np,kho as K
A=sys.argv[1]; T=np.array([w[0] for w in K.W]); det=cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)); fx=480/np.tan(K.HF); D=[]
for e in K.EV:
    i=int(abs(T-e[0]).argmin())//2*2; c,ids,_=det.detectMarkers(cv2.imread(f'{A}/gimbal_{i:04d}.jpg')); D.append((K.frame(i),e[2],[(q[0].mean(0),int(n),max(np.linalg.norm(q[0]-np.roll(q[0],1,0),axis=1))) for q,n in zip(c,ids.ravel()) if n<K.NS]))
P=np.array([K.slot_pos(*z) for z in K.SLOTS]); RK=np.array([z[0] for z in K.SLOTS]); true={c:e for e,c in K.LABEL.items() if c is not None}; rng=np.random.default_rng(1)
for cm in(0,5,10,15,20,25,30):
    bad=[];mis=[]
    for _ in range(20):
        F={}; w=0
        for x,r,L in D:
            a=rng.uniform(0,2*np.pi); o=x['p']+x['R']@K.lens(x['g'])+cm/100*np.array([np.cos(a),np.sin(a),0]); xf=K.RACK[r][0]-K.RACK[r][1]*.036; ix=np.where(RK==r)[0]
            for (u,v),n,px in L:
                d=x['C']@np.array([(u-480)/fx,1,-(v-270)/fx]); s=(xf-o[0])/d[0]
                if s<=0 or px<.75*fx*K.LSIZE/s: continue
                m=np.linalg.norm(P[ix][:,1:]-(o+s*d)[1:],axis=1); j=m.argmin()
                if m[j]<.29: F.setdefault(int(ix[j]),n); w+=true[n]!=ix[j]
        bad.append(w); mis.append(sum(1 for n,e in true.items() if F.get(e)!=n))
    print(f'lech {cm:2d} cm: gan nham o TB {np.mean(bad):.1f} lan, o sai/thieu TB {np.mean(mis):.1f}, xau nhat {max(mis)} / {len(true)}')
