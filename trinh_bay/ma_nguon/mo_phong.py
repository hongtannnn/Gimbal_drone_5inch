"""Mo phong drone trong nha, dinh vi bang AprilTag (camera tren gimbal) + optical flow.
Cac muc nhieu la GIA DINH, khong phai so do that. Chay truc tiep: so 3 cach dieu khien camera tren 80 lan."""
import os,sys
import numpy as np
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','video'); sys.path.insert(0,V)
from bay import S,rx,ry,rz,key
FPS=24; T=47.0; N=int(T*FPS); DT=1/FPS
WP=[(0,-5.,0),(4.5,0,-5.),(9.5,0,-1.5),(10.2,0,-1.5),(14.7,2.2,1.),(15.6,2.2,1.),(19.2,0,1.9),(30,0,1.9),(35,-2.2,-1.),(35.7,-2.2,-1.),(41.7,0,-5.),(T,0,-5.)]
WP[0]=(0,0,-5.)
HEAD=[(0,0),(9.4,0),(10.4,-41),(14.8,-41),(15.8,68),(18.6,68),(20,0),(28,0),(30,143),(35,143),(36,209),(T,209)]
ALT=[(.5,.12),(3,1.25),(43,1.25),(46,.12)]
# the: vi tri, phap tuyen, canh (m)
TAG=[((-1.2,4.99,1.5),(0,-1,0)),((1.2,4.99,1.5),(0,-1,0)),((3.97,.6,1.3),(-1,0,0)),((3.97,-3.6,1.3),(-1,0,0)),((-3.97,.6,1.3),(1,0,0)),((-3.97,-3.6,1.3),(1,0,0)),((0,-6.99,1.5),(0,1,0))]
TP=np.array([t[0] for t in TAG]); TN=np.array([t[1] for t in TAG],float); SIZE=.36
BOX=np.array([0,3.95,1.17])
SHOT=[(20.8,0,0),(22.4,-.55,.0),(24.,.55,.25)]                    # t, lech ngang, lech cao so voi hop
RANGE,INC,AZ,EL=5.,60.,29.,17.                                    # gioi han doc the (gia dinh) va goc nhin Module 3 da tru le
PHASE=[(0,'1. Cất cánh','MTF-01 đo độ cao và độ trôi'),(3,'2. Quét tìm thẻ','Gimbal xoay hai bên để tìm AprilTag'),(4.5,'3. Bay tới điểm 1','Camera giữ thẻ, Pi tính vị trí gửi cho FC'),
 (9.5,'4. Bay tới điểm 2','Gimbal chủ động đổi sang thẻ dễ nhìn hơn'),(14.8,'5. Bay tới chỗ kiểm tra','Thân quay một hướng, camera nhìn hướng khác'),(20,'6. Chụp vật cần kiểm tra','Camera ưu tiên vật, không còn bám một thẻ cố định'),
 (25.4,'7. Nhìn lại thẻ','Xóa phần sai số vừa tích lũy'),(28,'8. Bay về','Tiếp tục đổi thẻ dọc đường'),(42,'9. Hạ cánh','Về đúng điểm xuất phát')]
def plan(t): return np.array([key(t,[(w[0],w[1]) for w in WP]),key(t,[(w[0],w[2]) for w in WP]),key(t,ALT)])
from functools import lru_cache
@lru_cache(None)
def pose(i):
    t=i/FPS; h=.03; p=plan(t); v=(plan(t+h)-plan(t-h))/(2*h); a=(plan(t+h)-2*p+plan(t-h))/h**2
    f=a+.35*v+np.array([0,0,9.81]); z=f/np.linalg.norm(f); psi=np.radians(key(t,HEAD)); y0=np.array([-np.sin(psi),np.cos(psi),0])
    x=np.cross(y0,z); x/=np.linalg.norm(x); R=np.column_stack([x,np.cross(z,x),z]); j=np.radians(.7)*S((t-1)/1.5)*S((46-t)/1.5)
    return p,v,R@rx(j*(np.sin(9*t)+.6*np.sin(15.7*t+1)))@ry(j*(np.sin(8*t+2)+.6*np.sin(17*t))),psi
LENS=np.array([0,.105,-.063])
def look(c,q): d=q-c; return np.arctan2(-d[0],d[1]),np.arctan2(d[2],np.hypot(d[0],d[1]))
AABB=[((-.2,3.77,.92),(.2,4.13,1.42)),((-.55,3.65,0),(.55,4.25,.9))]     # hop va ban co the che the
def hidden(c,q):
    d=q-c; d=np.where(abs(d)<1e-9,1e-9,d)
    for a,b in AABB:
        u,w=(np.array(a)-c)/d,(np.array(b)-c)/d
        if max(np.minimum(u,w).max(),0)<min(np.maximum(u,w).min(),1): return True
    return False
def blocked(c): return np.array([hidden(c,q) or hidden(c,q+o) or hidden(c,q-o) for q,o in ((q,np.array([abs(n[1]),abs(n[0]),0])*SIZE/2) for q,n in zip(TP,TN))])
def seen(c,C):
    d=TP-c; r=np.linalg.norm(d,axis=1); u=d@C; inc=np.degrees(np.arccos(np.clip(-(d*TN).sum(1)/r,-1,1)))
    return (u[:,1]>0)&(abs(np.degrees(np.arctan2(u[:,0],u[:,1])))<AZ)&(abs(np.degrees(np.arctan2(u[:,2],u[:,1])))<EL)&(r<RANGE)&(inc<INC)&~blocked(c),r
wrap=lambda a:(a+np.pi)%(2*np.pi)-np.pi
def camera(mode):
    """Tra ve tung khung: R than, C camera, goc 3 motor, the dang nham, cac the doc duoc."""
    out=[]; psi=th=0.; cur=None
    for i in range(N):
        t=i*DT; p,v,R,hd=pose(i); c=p+R@LENS; aim=None; shot=False
        if mode=='khoa': C=R
        elif mode=='chong_rung': C=rz(hd)
        else:
            if t<3: g=(hd,0.); cur=None
            elif t<4.5: g=(hd+np.radians(key(t,[(3,0),(3.6,55),(4.4,-45),(4.5,-45)])),0.)
            elif 20<=t<25.2:
                k=max([s for s in SHOT if s[0]-.9<=t] or [SHOT[0]]); g=look(c,BOX+np.array([k[1],0,k[2]])); shot=True; cur=None
            else:
                d=TP-c; r=np.linalg.norm(d,axis=1); ci=-(d*TN).sum(1)/r; sc=np.where((r<RANGE*.97)&(ci>np.cos(np.radians(INC-4))),ci/np.maximum(r,1.5),0)
                rel=np.array([abs(np.degrees(wrap(look(c,q)[0]-hd))) for q in TP]); sc=np.where((rel<82)&~blocked(c),sc,0)
                if cur is not None: sc[cur]*=1.35
                cur=int(sc.argmax()) if sc.max()>0 else None; g=look(c,TP[cur]) if cur is not None else (hd,0.)
            lim=np.radians(150)*DT; k=1-np.exp(-DT/.12)
            psi+=np.clip(wrap(g[0]-psi)*k,-lim,lim); th=np.clip(th+np.clip((g[1]-th)*k,-lim,lim),-np.radians(80),np.radians(24))
            rel=np.clip(wrap(psi-hd),-np.radians(85),np.radians(85)); psi=hd+rel; C=rz(psi)@rx(th)
        G=R.T@C; m=np.degrees([np.arctan2(G[1,0],G[0,0]),-np.arcsin(np.clip(G[2,0],-1,1)),np.arctan2(G[2,1],G[2,2])]); s,r=seen(c,C)
        out.append(dict(t=t,p=p,v=v,R=R,C=C,g=m,aim=cur,seen=np.where(s)[0],r=r,shot=shot,hd=hd))
    return out
def estimate(tr,seed):
    """Sai so vi tri ngang (m): troi cua optical flow, duoc keo ve khi doc duoc the."""
    g=np.random.default_rng(seed); sc=g.normal(0,.04); yb=np.radians(g.normal(0,.25)); bias=g.normal(0,.012,(len(TAG),2)); gm=np.radians(g.normal(0,.6))
    e=np.zeros(2); y=0.; P=1e-4; Y=1e-5; E=np.zeros((N,2))
    for i,x in enumerate(tr):
        v=x['v'][:2]; y+=yb*DT; e=e+(sc*v+y*np.array([-v[1],v[0]]))*DT+g.normal(0,.02*np.sqrt(DT),2)
        P+=((.05*np.linalg.norm(v))**2*DT+.02**2)*DT; Y+=np.radians(.3)**2*DT
        if i%3==0 and len(x['seen']) and g.random()<.9:              # 8 lan/giay
            k=x['seen'][x['r'][x['seen']].argmin()]; r=x['r'][k]; s=.015+.012*r; d=(TP[k]-x['p'])[:2]
            m=bias[k]*r/2+gm*np.array([-d[1],d[0]])+g.normal(0,s,2); K=P/(P+s*s); e=e+K*(m-e); P*=1-K
            sy=np.radians(1.5); K=Y/(Y+sy*sy); y+=K*(g.normal(0,sy)-y); Y*=1-K
        E[i]=e
    return E
if __name__=='__main__':
    import time; t0=time.time()
    print('v max',max(np.linalg.norm(pose(i)[1]) for i in range(N)).round(2))
    for m in('khoa','chong_rung','chu_dong'):
        tr=camera(m); g=np.array([x['g'] for x in tr]); a=[x for x in tr if 4.5<x['t']<42]; vis=np.array([len(x['seen'])>0 for x in tr]); gap=mx=0
        for x,s in zip(tr,vis): gap=0 if s or x['t']<4.5 or x['t']>42 else gap+DT; mx=max(mx,gap)
        D=np.array([np.linalg.norm(estimate(tr,k),axis=1) for k in range(80)]); w=D[:,int(4.5*FPS):int(42*FPS)]
        print(f"{m:11s} thay the {100*np.mean([len(x['seen'])>0 for x in a]):.0f}%  mat lau nhat {mx:.1f}s  sai so RMS trung vi {100*np.median(np.sqrt((w**2).mean(1))):.1f}cm  lon nhat trung vi {100*np.median(w.max(1)):.1f}  p95 {100*np.percentile(w.max(1),95):.1f}  luc ha canh {100*np.median(D[:,-1]):.1f}")
        if m=='chu_dong':
            print('  gimbal min',g.min(0).round(1),'max',g.max(0).round(1)); al=[x['aim'] for x in tr]; print('  doi the',[(round(x['t'],1),x['aim']) for x,b in zip(tr[1:],al) if x['aim']!=b])
    print('  luc chup vat, the lot vao anh:',[(round(x['t'],1),list(map(int,x['seen']))) for x in tr if 20.5<x['t']<25.5][::12]); print(round(time.time()-t0,1),'s')
