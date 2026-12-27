"""Tu so do kho -> tu tinh lo trinh, goc gimbal, thoi gian. Khong can bay day tuyen. Chay truc tiep de xem ke hoach."""
import os,sys,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','video'))
from bay import S,rx,ry,rz
# ======== SO DO KHO (nguoi dung nhap) ========
BAYS,BAYW,LEVEL,HALF,DEPTH=6,1.3,(.15,1.05,1.95,2.85,3.75),1.5,.5   # so khoang, rong khoang, cao do 5 tang, nua be rong loi di (xe nang nguoi vao duoc), sau ke
AISLE=(-2.,2.)                                                  # tam 2 loi di
RACK=[(-3.5,1),(-.5,-1),(.5,1),(3.5,-1)]                          # mat ke (x), huong nhin ra loi di
CACH=int(os.environ.get('KHO_CACH','1'))                          # 1: bai dap co dinh. 2: dat o dau cung duoc, gimbal tu tim the
HOME=np.array([-2.,-1.2,.12]); Y0,Y1=-2.6,10.8; H0=0.; CROSS=-1.2
if CACH==2: HOME=np.array([1.9,-1.0,.12]); Y0=-4.6; H0=np.radians(178)   # cho dat va huong mui: chuong trinh KHONG duoc biet truoc
QUET=60                                                          # gimbal chi quet trong +-60 do (co khi cho phep +-90)
ORD=sorted((0,1),key=lambda a:abs(AISLE[a]-HOME[0]))               # di loi gan truoc
MARK=[(500+3*a+k,(x,y,2.1),(0,-1,0)) for a in(0,1) for k,(x,y) in enumerate(((AISLE[a]-HALF+.2,2.6),(AISLE[a]-HALF+.2,5.2),(AISLE[a],Y1-.03)))]   # moi loi: 2 bien nho ra + 1 the cuoi loi
MSIZE,LSIZE=.36,.14
# ======== HANG: 4 ke x 6 khoang x 5 tang x 2 o = 240 vi tri. Ma dung = so thu tu o ========
NL=len(LEVEL); NS=4*BAYS*NL*2
def slot(r,b,l,s): return ((r*BAYS+b)*NL+l)*2+s
def slot_pos(r,b,l,s): return np.array([RACK[r][0],(b+.5)*BAYW+(-.3 if s==0 else .3),LEVEL[l]+.18])
SLOTS=[(r,b,l,s) for r in range(4) for b in range(BAYS) for l in range(NL) for s in range(2)]
LABEL={slot(*q):slot(*q) for q in SLOTS}                          # o -> ma that su dang nam o do
EMPTY=[slot(0,2,0,1),slot(1,4,3,0),slot(3,3,4,1),slot(2,4,1,0)]
for e in EMPTY: LABEL[e]=None
SW=(slot(0,4,3,0),slot(2,1,2,1)); LABEL[SW[0]],LABEL[SW[1]]=SW[1],SW[0]   # 2 thung bi dat nham cho nhau
# ======== TU TINH LO TRINH ========
PIVY,PIVR,PIVP,OK_=[np.array(v)/1000 for v in((-12,77,-17.3),(-21.4,56.9,-63.3),(-32.1,94.4,-63.3),(0,107.5,-63.3))]   # 3 truc xoay va ong kinh, do tu ban ve
def lens(g):
    """Vi tri ong kinh trong he than drone khi gimbal o goc g (yaw, roll, pitch, do). Ong kinh doi cho khi xoay."""
    a,b,c=np.radians(g); return PIVY+rz(a)@(PIVR-PIVY+ry(b)@(PIVP-PIVR+rx(c)@(OK_-PIVP)))
def bi_che(c,q):
    """Tia tu c toi q co xuyen qua ke khong (coi ke la khoi dac)."""
    for x,n in RACK:
        a,b=sorted((x,x-n*DEPTH)); t0,t1=0.,1.
        for k,lo,hi in((0,a,b),(1,0.,BAYS*BAYW)):
            d=q[k]-c[k]
            if abs(d)<1e-9:
                if not lo<c[k]<hi: t1=-1.
                continue
            u,v=sorted(((lo-c[k])/d,(hi-c[k])/d)); t0,t1=max(t0,u),min(t1,v)
        if t0<t1: return True
    return False
LENS=np.array([0,.105,-.063]); HF,VF=np.radians(33),np.radians(20.5)
PASS=[(1.50,[(-22,(0,1))]),(3.45,[(-27,(2,3)),(6,(4,))])]           # luot bay: (do cao, [(goc ngang/cui, cac tang chup duoc)])
def stops():
    n=max(1,int(np.ceil(BAYS*BAYW/(2*HALF*np.tan(HF)*.9)))); y=(np.arange(n)+.5)*BAYS*BAYW/n                  # chong anh toi thieu 10%
    return [(a,k,v) for a in ORD for k in(0,1) for v in(y if k==0 else y[::-1])]                             # moi loi: di o thap, ve o cao, mui luon huong thang
STEP=BAYS*BAYW/max(1,int(np.ceil(BAYS*BAYW/(2*HALF*np.tan(HF)*.9))))
RATE,TAU=np.radians(150),.10; DT=1/96
def build():
    """May trang thai: BAY -> (NHIN THE neu nghi lech > nguong) -> CHUP 4 goc -> diem sau. Tra ve mau theo thoi gian."""
    tr=[]; ev=[]; st=dict(t=0.,p=HOME.copy(),h=H0,psi=H0,th=0.,P=.01**2)
    def step(p,h,g,kind,info=None):
        lim=RATE*DT; k=1-np.exp(-DT/TAU); rel=st['psi']-st['h']; tg=np.clip((g[0]-h+np.pi)%(2*np.pi)-np.pi,-np.radians(90),np.radians(90))
        rel+=np.clip((tg-rel)*k,-lim,lim); st['th']+=np.clip((g[1]-st['th'])*k,-lim,lim); v=np.linalg.norm(p-st['p'])/DT
        st['P']+=(.022**2+(.03*v)**2)*DT
        st.update(p=p,h=h,psi=h+rel,t=st['t']+DT); c=p+rz(h)@LENS; m=None
        for k_,(i,q,n) in enumerate(MARK):
            q=np.array(q); d=q-c; r=np.linalg.norm(d); u=d@(rz(st['psi'])@rx(st['th'])); inc=np.degrees(np.arccos(np.clip(-(d@np.array(n))/r,-1,1)))
            if u[1]>0 and abs(np.arctan2(u[0],u[1]))<HF*.9 and abs(np.arctan2(u[2],u[1]))<VF*.88 and r<7 and inc<60 and not bi_che(c,q): m=k_ if m is None else m
        if m is not None:
            s=.02+.004*np.linalg.norm(np.array(MARK[m][1])-c); st['P']*=1-(st['P']/(st['P']+s*s))*DT*8 if DT*8<1 else 1
        tr.append((st['t'],p.copy(),h,st['psi'],st['th'],2*np.sqrt(st['P']),kind,info,-1 if m is None else m)); return abs(tg-rel)<.02 and abs(g[1]-st['th'])<.02
    def move(q,T,kind,h=None,info=None,g=None):
        a=st['p'].copy(); h0=st['h']; h=h0 if h is None else h; n=int(T/DT)
        for i in range(n): u=S((i+1)/n); hh=h0+(h-h0)*u; step(a+(np.array(q)-a)*u,hh,(hh,0.) if g is None else g(),kind,info)
    def aim(k): d=np.array(MARK[k][1])-(st['p']+rz(st['h'])@LENS); return np.arctan2(-d[0],d[1]),np.arctan2(d[2],np.hypot(d[0],d[1]))
    def best():
        o=[]
        for k,(i,q,n) in enumerate(MARK):
            d=np.array(q)-(st['p']+rz(st['h'])@LENS); r=np.linalg.norm(d); ci=-(d@np.array(n))/r; g=aim(k); rel=abs((g[0]-st['h']+np.pi)%(2*np.pi)-np.pi)
            if r<7 and ci>np.cos(np.radians(56)) and rel<np.radians(88) and abs(g[1])<np.radians(24) and not bi_che(st['p'],q): o.append((ci/max(r,1.5),k))
        return max(o)[1] if o else None
    def look(force=False):
        k=best()
        if k is None: return
        n=0
        while n*DT<3 and (st['P']>.022**2 or n*DT<.7): step(st['p'],st['h'],aim(k),'THE',k); n+=1
    def hold(T,kind,g=None):
        for _ in range(int(T/DT)): step(st['p'],st['h'],g or (st['h'],0.),kind)
    def quet(pit):
        """Than dung yen, gimbal quet trai roi phai trong +-QUET. Tra ve True ngay khi thay the."""
        r=0.
        for goal in(QUET,-QUET,0):
            while abs(r-goal)>.3:
                r+=np.clip(goal-r,-60*DT,60*DT); step(st['p'],st['h'],(st['h']+np.radians(r),np.radians(pit)),'TIM')
                if tr[-1][8]>=0: return True
        return False
    def tinh():
        k=best()
        for _ in range(int(3.5/DT)): step(st['p'],st['h'],aim(k),'TINH',k)
        return lambda:aim(k)
    ALT=PASS[0][0]
    if CACH==1: hold(.5,'DAT'); move((*HOME[:2],ALT),2.6,'CAT')
    else:
        # A: thay the ngay duoi dat -> tinh vi tri -> van phai bay len moi xoay duoc than
        A=np.array([1.4,-1.2,.12]); st.update(p=A,h=np.radians(55),psi=np.radians(55),th=0.,P=.25); assert quet(14); g=tinh(); move((*A[:2],ALT),2.6,'CAT',g=g); move((*A[:2],ALT),2.2,'QUAY',h=0.,g=g); hold(1.,'QUAY',g())
        # B: khong thay -> bay thang len -> quet -> van khong thay thi giu gimbal, xoay than
        build.tb=st['t']; st.update(p=HOME.copy(),h=H0,psi=H0,th=0.,P=.25); assert not quet(14); hold(1.2,'KHONG'); move((*HOME[:2],ALT),2.6,'NANG'); assert not quet(6)
        w=0.; thay=0.
        while w>0 or not thay:                                      # xoay phai 30 do/s, tang giam toc em
            thay=max(thay,float(tr[-1][8]>=0)); w=float(np.clip(w+(-60 if thay else 60)*DT,0,30)); step(st['p'],st['h']-np.radians(w)*DT,(st['h'],np.radians(6)),'XOAY'); assert st['h']>H0-2*np.pi
        build.t2=st['t']; g=tinh(); move((*HOME[:2],ALT),2.2,'QUAY',h=0.,g=g)
    hold(.4,'CAT'); look(); n=0
    for a,k0,y in stops():
        x=AISLE[a]; ALT=PASS[k0][0]; p=st['p']
        if abs(p[0]-x)>2: move((p[0],CROSS,p[2]),3.0,'BAY'); move((x,CROSS,p[2]),5.4,'BAY'); move((x,CROSS,ALT),3.2,'BAY'); look()
        elif abs(p[2]-ALT)>.1: move((p[0],p[1],ALT),3.2,'LEN'); look()
        d=np.hypot(x-st['p'][0],y-st['p'][1]); move((x,y,ALT),1.2+d/.75,'BAY',info=n); hold(.35,'BAY')
        if 2*np.sqrt(st['P'])>.10: look()
        sh=PASS[k0][1]
        for side,(pt,lv) in [(0,q) for q in sh[::-1]]+[(1,q) for q in sh]:
            if 2*np.sqrt(st['P'])>.10: look()
            g=(st['h']+(np.pi/2 if side==0 else -np.pi/2),np.radians(pt)); rk=2*a+side; cov=[slot(rk,b,l,s) for b in range(BAYS) for l in lv for s in(0,1) if abs(slot_pos(rk,b,l,s)[1]-y)<=STEP/2+1e-6]
            while not step(st['p'],st['h'],g,'CHUP',(n,rk,lv)): pass
            t0=st['t']
            for _ in range(int(.75/DT)): step(st['p'],st['h'],g,'CHUP',(n,rk,lv))
            ev.append((t0+.35,n,rk,lv,cov))
        n+=1
    move((AISLE[ORD[-1]],CROSS,ALT),3.0,'VE'); move((*HOME[:2],ALT),5.4,'VE'); look(); move(HOME,4.5,'HA'); hold(.5,'DAT'); return tr,ev
TR,EV=build(); TEND=TR[-1][0]
# ======== THOI GIAN VIDEO: cham o doan dau va khi phat hien loi, con lai tua nhanh ========
FPS=24; INTRO=8.5 if CACH==1 else 0.; GS=2 if CACH==1 else 1          # GS: buoc khung anh gimbal
def warp():
    """Tra ve list (t mo phong, toc do) cho tung khung."""
    first=[e[0] for e in EV if e[1]==0][-1]+.6; second=[e[0] for e in EV if e[1]==1][-1]+.6
    slow=[]
    for e in EMPTY+[SW[0]]:
        q=[v[0] for v in EV if e in v[4]]; slow.append((q[0]-.9,q[0]+.5))
    out=[(0.,0.)]*int(INTRO*FPS); t=0.
    while t<TEND-1e-6:
        sp=1. if t<first or t>TEND-3 else (2. if t<second else 5. if CACH==1 else 8.)
        if CACH==1 and any(a<t<b for a,b in slow): sp=1.
        out.append((t,sp)); t+=sp/FPS
    return out
W=warp(); N=len(W); TT=np.array([x[0] for x in TR])
@__import__('functools').lru_cache(None)
def frame(i):
    t,sp=W[i]; k=min(len(TR)-1,int(np.searchsorted(TT,t))); _,p,h,psi,th,u,kind,info,m=TR[k]; a=min(len(TR)-13,max(12,k))
    acc=(TR[a+12][1]-2*TR[a][1]+TR[a-12][1])/(12*DT)**2; v=(TR[a+12][1]-TR[a-12][1])/(24*DT); f=0*acc+[0,0,9.81] if np.linalg.norm(v)*24*DT>.5 else acc+.35*v+np.array([0,0,9.81]); f=f if abs(f[2])<15 else np.array([0,0,9.81]); z=f/np.linalg.norm(f)
    y0=np.array([-np.sin(h),np.cos(h),0]); x=np.cross(y0,z); x/=np.linalg.norm(x); R=np.column_stack([x,np.cross(z,x),z]); air=min(1,max(0,(p[2]-.13)/.3)); j=np.radians(.6)*air; tv=i/FPS
    R=R@rx(j*np.sin(9*tv))@ry(j*np.sin(8*tv+2)); C=rz(psi)@rx(th); G=R.T@C
    g=np.degrees([np.arctan2(G[1,0],G[0,0]),-np.arcsin(np.clip(G[2,0],-1,1)),np.arctan2(G[2,1],G[2,2])])
    return dict(t=t,sp=sp,p=p,h=h,R=R,C=C,g=g,unc=u,kind=kind,info=info,mark=m)
if __name__=='__main__':
    print('diem dung',len(stops()),'anh',len(EV),'bay thuc',round(TEND,1),'s; video',round(N/FPS,1),'s',N,'khung')
    G=np.array([frame(i)['g'] for i in range(0,N,5)]); print('gimbal',G.min(0).round(1),G.max(0).round(1)); K=[x[6] for x in TR]; print({k:round(K.count(k)*DT,1) for k in set(K)}); print('lech uoc luong lon nhat cm',round(100*max(x[5] for x in TR),1))
    print('nhin the luc',[(round(TR[i][0],1),MARK[TR[i][7]][0]) for i in range(1,len(TR)) if TR[i][6]=='THE' and TR[i-1][6]!='THE'])
