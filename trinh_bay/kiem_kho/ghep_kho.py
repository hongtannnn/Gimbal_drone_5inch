"""py ghep_kho.py <thu muc anh> <file mp4> [khung xem thu...]   Doc ma that tren anh camera gimbal, doi chieu danh sach, ghep video."""
import sys,os,glob,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import kho as K
sys.stdout.reconfigure(encoding='utf-8'); A,OUT=sys.argv[1:3]; one=[int(v) for v in sys.argv[3:]]
fo={}
def F(s,b=False): return fo.setdefault((s,b),ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if b else 'segoeui')+'.ttf',s))
BG,PN,W,MU,GR,RD,OR,BL,DM=(15,22,30),(25,35,46),(240,243,248),(156,168,182),(62,207,142),(255,96,84),(255,184,64),(95,180,255),(58,72,88)
# ---- 1. doc ma tren tung anh, tinh ra o hang tu vi tri + goc camera
det=cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)); fx=480/np.tan(K.HF); DET={}; FOUND={}
def bay_level(e): return K.SLOTS[e]
KD=[K.frame(i)['kind'] for i in range(K.N)]; IB=next((i for i in range(K.N) if K.CACH==2 and K.frame(i)['t']>=K.build.tb),0); SEG=[i for i in range(1,K.N) if KD[i]=='TINH'!=KD[i-1]]; IT=SEG[1] if K.CACH==2 else 0; HT=50   # HT: so khung cho toi khi hien vi tri
def known(i): return K.CACH==1 or i>=SEG[int(i>=IB)]+HT
OBJ,IMG,G_={},{},{}; _p=cv2.aruco.DetectorParameters(); _p.cornerRefinementMethod=cv2.aruco.CORNER_REFINE_APRILTAG; det2=cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11),_p)
M3=np.array([[-1,0,1],[1,0,1],[1,0,-1],[-1,0,-1]])*K.MSIZE/2       # 4 goc the, the huong -y
for i in range(0,K.N,K.GS):
    p=f'{A}/gimbal_{i:04d}.jpg'
    if not os.path.exists(p): continue
    c,ids,_=det.detectMarkers(cv2.imread(p)); x=K.frame(i); L=[]
    for q,n in zip(c,[] if ids is None else ids.ravel()):
        q=q[0]; n=int(n); e=None
        if n<K.NS and x['kind']=='CHUP':
            u,v=q.mean(0); d=x['C']@np.array([(u-480)/fx,1,-(v-270)/fx]); o=x['p']+x['R']@K.lens(x['g']); r=x['info'][1]; xf=K.RACK[r][0]-K.RACK[r][1]*.036; s=(xf-o[0])/d[0]; h=o+s*d
            if s>0 and max(np.linalg.norm(q-np.roll(q,1,0),axis=1))>.75*fx*K.LSIZE/s:      # ma qua nho = thung cua ke phia sau, bo qua
                ds=[(np.linalg.norm(K.slot_pos(*z)[1:]-h[1:]),K.slot(*z)) for z in K.SLOTS if z[0]==r]; m=min(ds)
                if m[0]<.29: e=m[1]; FOUND.setdefault(e,(i,n))
        L.append((q.tolist(),n,e))
    DET[i]=L
    sg=int(i>=IB)
    if x['kind']=='TINH' and SEG[sg]+30<=i<SEG[sg]+HT:
        c,ids,_=det2.detectMarkers(cv2.imread(p)); P=[(M3+np.array(K.MARK[n-500][1]),q[0]+.5) for q,n in zip(c,[] if ids is None else ids.ravel()) if n>=500]
        if P: OBJ.setdefault(sg,[]).append(np.vstack([p[0] for p in P])); IMG.setdefault(sg,[]).append(np.vstack([p[1] for p in P])); G_.setdefault(sg,[]).append((len(P),x['g'],i))
# ---- 1b. cach 2: tu goc the tren anh + 3 goc encoder -> vi tri va huong mui drone (khong dung vi tri that)
POSE,ERR={},{}
from bay import rx,ry,rz
KM=np.array([[fx,0,480],[0,fx,270],[0,0,1.]])
for sg in OBJ:
    E_=[]
    for o,u,(n,g,i) in zip(OBJ[sg],IMG[sg],G_[sg]):
        _,rv,tv=cv2.solvePnP(o,u,KM,None,flags=cv2.SOLVEPNP_SQPNP); rv,tv=cv2.solvePnPRefineLM(o,u,KM,None,rv,tv); Rc=cv2.Rodrigues(rv)[0]
        C=np.column_stack([Rc[0],Rc[2],-Rc[1]]); g=np.radians(g); B=C@(rz(g[0])@ry(g[1])@rx(g[2])).T; c=(-Rc.T@tv).ravel(); p=c-B@K.lens(np.degrees(g)); E_.append((*p,np.degrees(np.arctan2(-B[0,1],B[1,1]))))
    POSE[sg]=np.mean(E_,0); X=K.frame(G_[sg][0][2]); ERR[sg]=np.linalg.norm(POSE[sg][:3]-X['p'])*100; hd=np.degrees(X['h']); print('tinh huong','AB'[sg],'vi tri tinh tu anh',POSE[sg].round(3),'that',X['p'].round(3),round(hd,2),f'lech {ERR[sg]:.1f} cm, {abs((POSE[sg][3]-hd+180)%360-180):.2f} do; so the',G_[sg][0][0],'so anh',len(E_))
# ---- 2. doi chieu: o nao da chup xong ma khong co ma -> trong
T=np.array([w[0] for w in K.W]); STATE={}
for z in K.SLOTS:
    e=K.slot(*z); t=[v[0] for v in K.EV if e in v[4]][0]+.3; i=int(np.searchsorted(T,t)); i=max(i,int(K.INTRO*K.FPS))
    if e in FOUND: STATE[e]=(max(FOUND[e][0],0),'dung' if FOUND[e][1]==e else 'sai',FOUND[e][1])
    else: STATE[e]=(i,'trong',None)
cnt=lambda i:[sum(1 for s in STATE.values() if s[0]<=i and s[1]==k) for k in('dung','trong','sai')]
def name(e):
    r,b,l,s=K.SLOTS[e]; left=(s==0) if K.RACK[r][1]>0 else (s==1); return f'Kệ {r+1}, khoang {b+1}, tầng {l+1}, ô '+('trái' if left else 'phải')
ALERT=sorted((s[0],e,s[1],s[2]) for e,s in STATE.items() if s[1]!='dung')
true={**{e:'trong' for e in K.EMPTY},**{e:'sai' for e in K.SW}}; ok=all(STATE[e][1]==true.get(e,'dung') for e in STATE)
print('ket qua',cnt(K.N),'khop voi su that',ok); [print(a,name(a[1])) for a in ALERT]
TR=np.array([x[1][:2] for x in K.TR[::24]]); K0=0 if K.CACH==1 else next(j for j,x in enumerate(K.TR[::24]) if x[0]>=K.build.t2); IN=int(K.INTRO*K.FPS); STP=[(K.AISLE[a]+(-.5 if k==0 else .5),y) for a,k,y in K.stops()]; NP,NA=len(STP),len(K.EV); CUT=int(2.8*K.FPS) if K.CACH==1 else 0; J0=CUT
def pill(d,x,y,t,f,fill,fg=W,an='la'):
    b=d.textbbox((x,y),t,font=f,anchor=an); d.rounded_rectangle((b[0]-12,b[1]-8,b[2]+12,b[3]+8),8,fill=fill); d.text((x,y),t,font=f,fill=fg,anchor=an)
CO={'dung':GR,'trong':RD,'sai':OR}
def grids(d,i,x0,y0):
    d.text((x0,y0),'Từng ô hàng đã kiểm',font=F(24,True),fill=W)
    for r in range(4):
        X,Y=x0+(r%2)*298,y0+38+(r//2)*139; d.text((X,Y),f'Kệ {r+1}',font=F(18,True),fill=MU)
        for z in K.SLOTS:
            if z[0]!=r: continue
            e=K.slot(*z); a=z[1]*2+z[3]; a=a if K.RACK[r][1]>0 else 11-a; x=X+a*22+(a//2)*2; y=Y+26+(K.NL-1-z[2])*22; s=STATE[e]; c=CO[s[1]] if s[0]<=i else DM
            new=0<=i-s[0]<8; d.rounded_rectangle((x,y,x+19,y+19),3,fill=W if new else c)
    x=x0
    for t,c in(('đúng',GR),('trống',RD),('sai chỗ',OR),('chưa kiểm',DM)): d.rounded_rectangle((x,y0+318,x+14,y0+332),3,fill=c); d.text((x+20,y0+313),t,font=F(17),fill=MU); x+=95 if t!='sai chỗ' else 105
def tmap(d,x,i,x0,y0):
    d.text((x0,y0),'Lộ trình tự tính',font=F(24,True),fill=W); s=min(25,340/(K.Y1-K.Y0)); m=lambda p:(x0+(p[1]-K.Y0)*s,y0+142+p[0]*s); a,b=m((-4.3,K.Y0)),m((4.3,K.Y1)); d.rectangle((*a,*b),fill=PN,outline=MU,width=2); L=K.BAYS*K.BAYW
    for xf,n in K.RACK: u=sorted([m((xf,0)),m((xf-n*K.DEPTH,L))],key=lambda q:q[1]); d.rectangle((m((0,0))[0],u[0][1],m((0,L))[0],u[1][1]),fill=(70,86,104))
    kn=known(i)
    if K.CACH==2: q=min(1,max(0,(i-IT-HT-4)/26)); n=K0+int(q*(len(TR)-K0)) if q>0 else 0; ns=int(q*NP)
    elif i<IN: q=min(1,max(0,(i-J0-50)/70)); n=int(q*len(TR)); ns=int(q*(NP+.99))
    else: n=len(TR); ns=NP
    for j in range(K0,n-3,4): d.line((*m(TR[j]),*m(TR[j+2])),fill=(110,130,150),width=2)
    if i>=IN:
        k=int(x['t']*4); P=[m(p) for p in TR[K0:k+1]]
        if len(P)>1: d.line(P,fill=GR,width=4)
    for j,p in enumerate(STP[:ns]):
        u=m(p); done=x['t']>[v[0] for v in K.EV if v[1]==j][-1]; d.ellipse((u[0]-6,u[1]-6,u[0]+6,u[1]+6),fill=GR if done else W)
    for j,(q,p,_) in enumerate(K.MARK): u=m(p); on=x['mark']==j; d.rectangle((u[0]-6,u[1]-6,u[0]+6,u[1]+6),fill=BL if on else (200,206,214),outline=BG)
    if not kn: d.text((x0+178,y0+142),'?',font=F(80,True),fill=OR,anchor='mm'); return
    if i>=IN: f=x['C'][:,1]; an=np.arctan2(f[1],f[0]); c=x['p'][:2]; d.polygon([m(c)]+[m((c[0]+1.5*np.cos(an+u),c[1]+1.5*np.sin(an+u))) for u in np.linspace(-K.HF,K.HF,10)],fill=(52,110,160))
    u=m(x['p'][:2]); d.ellipse((u[0]-8,u[1]-8,u[0]+8,u[1]+8),fill=W,outline=BG,width=3)
    d.text((x0,y0+258),'tròn: điểm dừng   vuông: thẻ mốc',font=F(17),fill=MU); d.text((x0,y0+282),'hàng trên: bay thấp   hàng dưới: bay cao',font=F(17),fill=MU)
def state(d,x,i,x0,y0):
    d.text((x0,y0),'Drone đang làm',font=F(24,True),fill=W); k=x['kind']; mk=x['mark']>=0
    unk=not known(i); A_=[('Bay',k in('BAY','LEN','CAT','VE','HA','NANG','QUAY','XOAY')),('Đọc thẻ mốc',mk and i>=IN),('Chụp hàng',k=='CHUP')]
    for j,(t,on) in enumerate(A_): y=y0+44+j*46; d.rounded_rectangle((x0,y,x0+270,y+38),8,fill=((24,96,150) if j==1 else (24,104,74)) if on else PN); d.text((x0+135,y+19),t,font=F(20,True),fill=W if on else MU,anchor='mm')
    u=100*x['unc'] if not unk else 100; u=max(u,ERR[int(i>=IB)]) if K.CACH==2 and not unk and k in('TINH','QUAY','CAT') and i<IT+130 else u; y=y0+196; d.text((x0,y),'Vị trí có thể lệch',font=F(18),fill=MU); d.text((x0+270,y-2),'chưa biết' if unk else f'{u:.0f} cm',font=F(20,True),fill=W,anchor='ra'); d.rounded_rectangle((x0,y+32,x0+270,y+46),7,fill=DM); d.rounded_rectangle((x0,y+32,x0+max(14,270*min(1,u/20)),y+46),7,fill=GR if u<8 else OR)
    X=x0+270*10/20; d.line((X,y+26,X,y+52),fill=W,width=2); d.text((x0,y+60),'Quá 10 cm: ưu tiên nhìn lại thẻ',font=F(17),fill=MU)
def result(d,i):
    X,Y=1312,384; W_=576
    if K.CACH==2 and i<IT+130:
        sg=int(i>=IB); x=K.frame(i); k=x['kind']; air=x['p'][2]>.3; ln=lambda y,a,b,c=W: (d.text((X,y),a,font=F(22),fill=MU),d.text((X+W_,y),b,font=F(22,True),fill=c,anchor='ra'))
        d.text((X,Y),('A. Đặt chếch, thấy thẻ ngay','B. Đặt quay lưng vào thẻ')[sg],font=F(28,True),fill=W); sn=x['mark']>=0 or i>=SEG[sg]
        ln(Y+50,'Drone đang ở','trên không' if air else 'dưới đất'); ln(Y+88,'Góc xoay ngang của gimbal',f"{round(x['g'][0])}°".replace('-','−')); d.rounded_rectangle((X,Y+126,X+W_,Y+138),6,fill=DM)
        px=lambda v:X+W_/2-v*W_/200
        d.rounded_rectangle((px(60),Y+126,px(-60),Y+138),6,fill=(24,104,74)); [d.line((px(v),Y+120,px(v),Y+144),fill=RD,width=3) for v in(90,-90)]; u=px(x['g'][0]); d.ellipse((u-9,Y+123,u+9,Y+141),fill=W)
        d.text((X,Y+148),'Xanh: vùng quét ±60°. Vạch đỏ: giới hạn cơ khí ±90°',font=F(17),fill=MU)
        ST=[('Quét gimbal dưới đất',k=='TIM' and not air),('Tính vị trí từ thẻ',k=='TINH'),('Bay lên tại chỗ',k=='CAT'),('Xoay mũi về hướng lối đi',k=='QUAY')] if sg==0 else [('Quét gimbal dưới đất',k in('TIM','KHONG') and not air),('Không thấy: bay thẳng lên tại chỗ',k=='NANG'),('Quét gimbal trên không',k=='TIM' and air),('Vẫn không thấy: giữ gimbal, xoay thân',k=='XOAY'),('Thấy thẻ: tính vị trí',k=='TINH'),('Xoay mũi, nối vào lộ trình',k in('QUAY','CAT','THE','BAY'))]
        if k=='KHONG': ST[0]=('Quét gimbal dưới đất: không thấy',True)
        c=next((j for j,q in enumerate(ST) if q[1]),len(ST)-1)
        for j,(s_,_) in enumerate(ST): y=Y+186+j*46; d.rounded_rectangle((X,y,X+W_,y+40),8,fill=((120,44,38) if k=='KHONG' else (24,104,74)) if j==c else PN); d.text((X+16,y+20),f'{j+1}. {s_}',font=F(20,True),fill=W if j<=c else MU,anchor='lm')
        if known(i):
            y=Y+478; v=lambda q,n=2: f'{q:.{n}f}'.replace('.',',').replace('-','−'); P_=POSE[sg]; d.text((X,y),'Vị trí tính từ ảnh thẻ',font=F(24,True),fill=GR)
            ln(y+40,'Ngang x, dọc lối y',f'{v(P_[0])} m;  {v(P_[1])} m'); ln(y+76,'Mũi lệch lối đi, lúc đo',v(abs((P_[3]+180)%360-180),0)+'°'); ln(y+112,'Sai so với vị trí thật',v(ERR[sg],1)+' cm')
        return
    if i<CUT:
        d.text((X,Y),'Vì sao vẫn phải kiểm kê?',font=F(28,True),fill=W)
        for j,t in enumerate(('Xe nâng chỉ đưa người lên cao.','Người xếp thùng bằng tay.','Phần mềm chỉ biết mã đã quét,','không biết thùng nằm thật ở ô nào.')): d.text((X,Y+54+j*42),t,font=F(24),fill=MU if j<2 else W)
        return
    if i<IN+10:
        i-=J0
        d.text((X,Y),'Đầu vào: sơ đồ kho',font=F(28,True),fill=W)
        for j,(a,b) in enumerate((('Kệ hàng','4 kệ, 2 lối đi'),('Mỗi kệ','6 khoang, 5 tầng, 2 ô'),('Vị trí hàng',f'{K.NS}'),('Thẻ mốc',f'{len(K.MARK)} thẻ'))): d.text((X,Y+54+j*44),a,font=F(22),fill=MU); d.text((X+W_,Y+54+j*44),b,font=F(22,True),fill=W,anchor='ra')
        if i>50:
            d.text((X,Y+264),'Pi tự tính ra',font=F(28,True),fill=GR)
            for j,(a,b) in enumerate((('Điểm dừng',f'{NP} (thấp 1,5 m, cao 3,45 m)'),('Số ảnh',f'{NA}'),('Thời gian bay',f'{K.TEND:.0f} giây'))):
                if i>62+j*16: d.text((X,Y+318+j*44),a,font=F(22),fill=MU); d.text((X+W_,Y+318+j*44),b,font=F(22,True),fill=W,anchor='ra')
        if i>112: d.rounded_rectangle((X,Y+474,X+W_,Y+534),10,fill=(24,104,74)); d.text((X+W_/2,Y+504),'Không cần bay dạy tuyến',font=F(26,True),fill=W,anchor='mm')
        return
    a,b,c=cnt(i); n=a+b+c; d.text((X,Y),'Kết quả kiểm kê',font=F(28,True),fill=W); d.text((X,Y+38),f'{n}',font=F(76,True),fill=W); w=d.textlength(f'{n}',font=F(76,True)); d.text((X+w+10,Y+86),f'/ {K.NS} ô',font=F(30),fill=MU)
    d.rounded_rectangle((X,Y+146,X+W_,Y+160),7,fill=DM)
    if n: d.rounded_rectangle((X,Y+146,X+max(14,W_*n/K.NS),Y+160),7,fill=GR)
    for j,(t,v,q) in enumerate((('Đúng',a,GR),('Trống',b,RD),('Sai chỗ',c,OR))): x=X+j*196; d.rounded_rectangle((x,Y+180,x+184,Y+264),10,fill=PN); d.text((x+16,Y+188),t,font=F(19),fill=MU); d.text((x+16,Y+210),str(v),font=F(36,True),fill=q)
    d.text((X,Y+284),'Cần người kiểm lại',font=F(24,True),fill=W); L=[q for q in ALERT if q[0]<=i]
    if not L: d.text((X,Y+326),'Chưa có',font=F(20),fill=MU)
    for j,(f,e,k,m) in enumerate(L[-6:]):
        y=Y+320+j*58; new=i-f<30; d.rounded_rectangle((X,y,X+W_,y+53),8,fill=(70,38,34) if k=='trong' and new else (76,58,24) if new else PN); d.text((X+14,y+2),name(e),font=F(20,True),fill=W); d.text((X+14,y+27),f'Trống, thiếu SP-{e:03d}' if k=='trong' else f'Đang để SP-{m:03d}, đúng ra là SP-{e:03d}',font=F(18),fill=CO[k])
def caption(x,i):
    k=x['kind']
    if K.CACH==2:
        air=x['p'][2]>.3; sg=int(i>=IB)
        if k=='TIM' and not air: return ('Tình huống A: đặt mũi chếch','Tình huống B: đặt quay lưng vào thẻ')[sg],'Drone nằm yên, gimbal quét trong ±60°'
        if k=='KHONG': return 'Không thấy thẻ nào','Dưới đất không xoay thân được, phải bay lên'
        if k=='NANG': return 'Bay thẳng lên tại chỗ','Chưa biết vị trí nên không bay ngang, MTF-01 giữ chỗ'
        if k=='TIM': return 'Quét lại khi ở trên không','Thân đứng yên, chỉ gimbal xoay'
        if k=='XOAY': return 'Giữ gimbal, xoay thân drone','Xoay tại chỗ tới khi camera gặp thẻ'
        if k=='TINH': return ('Thấy thẻ mốc, tính vị trí' if not known(i) else 'Đã biết vị trí và hướng mũi'),'Từ góc nhìn thẻ và góc xoay của gimbal'
        if k=='CAT' and sg==0: return 'Bay lên tại chỗ','Biết vị trí rồi vẫn phải bay lên mới xoay được mũi'
        if k=='QUAY': return 'Xoay mũi về hướng lối đi','Gimbal vẫn giữ thẻ trong lúc thân xoay'
        if k in('VE','HA'): return 'Kiểm xong, bay về hạ cánh','Về đúng chỗ người dùng đã đặt'
        if k=='BAY' and i<IT+500 and x['info']==0: return 'Nối vào lộ trình','Bay tới điểm đầu tiên của lối gần nhất'
    if i<CUT: return 'Hàng được xếp bằng xe nâng người lấy hàng','Người đứng trên sàn nâng, đặt thùng vào ô bằng tay'
    if i<IN: return 'Nhập sơ đồ kho, Pi tự lập lộ trình','Không cần cầm drone đi dạy từng điểm'
    if k=='CAT': return 'Cất cánh','MTF-01 đo độ cao và độ trôi'
    if k=='LEN': return 'Bay lên 3,45 m','Chụp các tầng 3, 4 và 5'
    if k=='THE': return 'Nhìn thẻ mốc','Biết chính xác mình đang ở đâu'
    if k=='CHUP': n,r,h=x['info']; return f'Điểm {n+1}/{NP}: chụp kệ {r+1}, tầng '+' và '.join(str(v+1) for v in h),'Drone đứng yên, chỉ gimbal xoay'
    if k in('VE','HA'): return 'Kiểm xong, bay về hạ cánh','Dùng thẻ mốc để về đúng chỗ xuất phát'
    if k=='DAT': return 'Đã hạ cánh','Gửi danh sách cần kiểm lại'
    return ('Sang lối đi thứ hai' if K.AISLE[0]+.05<x['p'][0]<K.AISLE[1]-.7 else 'Bay tới điểm tiếp theo'),'Vừa bay vừa nhìn thẻ mốc phía trước'
def frame(i):
    x=K.frame(i); im=Image.new('RGB',(1920,1080),BG); im.paste(Image.open(f'{A}/main_{i:04d}.jpg'),(0,0)); j=i-i%K.GS; g=Image.open(f'{A}/gimbal_{j:04d}.jpg').resize((640,360),Image.LANCZOS); gd=ImageDraw.Draw(g); s=640/960
    for q,n,e in DET.get(j,[]):
        p=[(a*s,b*s) for a,b in q]; c=BL if n>=500 else (MU if e is None else GR if n==e else OR); gd.line(p+[p[0]],fill=c,width=4,joint='curve')
        if n>=500 or e is not None: t=f'mốc {n-499}' if n>=500 else f'SP-{n:03d}'; u=(min(a for a,_ in p),max(b for _,b in p)+4); b=gd.textbbox(u,t,font=F(17,True)); gd.rectangle((b[0]-4,b[1]-2,b[2]+4,b[3]+2),fill=BG); gd.text(u,t,font=F(17,True),fill=c)
    if x['kind']=='CHUP':
        o=x['p']+x['R']@K.lens(x['g'])                                         # khoanh o trong
        for f_,e,k,m in ALERT:
            z=K.SLOTS[e]
            if k=='trong' and f_<=i and z[0]==x['info'][1]:
                P=[]
                for dy,dz in((-.24,-.16),(.24,-.16),(.24,.24),(-.24,.24)): v=(K.slot_pos(*z)+np.array([0,dy,dz])-o)@x['C']; P.append((v[0]/v[1]*fx+480,270-v[2]/v[1]*fx) if v[1]>.2 else None)
                if None not in P and all(-60<a<1020 and -60<b<600 for a,b in P): P=[(a*s,b*s) for a,b in P]; gd.line(P+[P[0]],fill=RD,width=4); u=min(P,key=lambda q:q[0]+q[1]); gd.rectangle((u[0],u[1],u[0]+66,u[1]+26),fill=RD); gd.text((u[0]+7,u[1]+1),'Trống',font=F(18,True),fill=W)
    if any(0<=x['t']-v[0]<.10*max(1,x['sp']) for v in K.EV) and x['kind']=='CHUP': gd.rectangle((0,0,639,359),outline=W,width=8)
    im.paste(g,(1280,0)); d=ImageDraw.Draw(im); d.rectangle((1280,0,1285,1080),fill=BG); d.rectangle((0,720,1285,725),fill=BG); d.rectangle((1280,360,1920,365),fill=BG)
    a,b=caption(x,i); pill(d,32,24,a,F(34,True),BG); pill(d,32,86,b,F(22),BG)
    if x['sp']>1: pill(d,1250,24,f'Tua nhanh ×{x["sp"]:.0f}',F(22,True),(150,92,16),an='ra')
    pill(d,1306,16,'Camera trên gimbal',F(20),BG); grids(d,i,34,738); tmap(d,x,i,628,738); state(d,x,i,985,738); result(d,i); return im
def card():
    im=Image.new('RGB',(1920,1080),BG); d=ImageDraw.Draw(im); a,b,c=cnt(K.N); d.text((140,90),'Báo cáo sau chuyến bay',font=F(56,True),fill=W); d.text((140,172),f'{K.NS} vị trí, {NA} ảnh, {(K.TEND if K.CACH==1 else sum(1 for q in K.TR if q[0]>=K.build.tb and q[1][2]>.125)*K.DT):.0f} giây bay (trong mô phỏng)',font=F(28),fill=MU)
    for j,(t,v,q) in enumerate((('Đúng',a,GR),('Trống',b,RD),('Sai chỗ',c,OR))): x=140+j*560; d.rounded_rectangle((x,250,x+520,430),16,fill=PN); d.text((x+30,268),t,font=F(28),fill=MU); d.text((x+30,300),str(v),font=F(88,True),fill=q)
    d.text((140,480),'Danh sách cần người kiểm lại',font=F(32,True),fill=W)
    for j,(f,e,k,m) in enumerate(ALERT): y=535+j*62; d.rounded_rectangle((140,y,1780,y+54),8,fill=PN); d.text((164,y+27),name(e),font=F(26,True),fill=W,anchor='lm'); d.text((1756,y+27),f'Trống, thiếu SP-{e:03d}' if k=='trong' else f'Đang để SP-{m:03d}, đúng ra là SP-{e:03d}',font=F(26),fill=CO[k],anchor='rm')
    d.text((140,950),'Mã được đọc thật bằng bộ nhận dạng AprilTag trên ảnh dựng 3D. Ảnh dựng không bị rung, nhòe và thiếu sáng như thật.',font=F(26),fill=MU); return im
if one:
    for i in one: (card() if i<0 else frame(i)).save(f'{A}/../xem_{i}.png')
    sys.exit()
ff=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\CapCut\Apps\*\ffmpeg.exe'))[0]; enc=subprocess.run([ff,'-hide_banner','-encoders'],capture_output=True,text=True).stdout; c=[e for e in('libx264','h264_nvenc','h264_mf') if e in enc][0]
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(K.FPS),'-i','-','-c:v',c,'-b:v','6M','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
from concurrent.futures import ThreadPoolExecutor
for s in range(0,K.N,48):
    with ThreadPoolExecutor(5) as ex:
        for im in ex.map(frame,range(s,min(K.N,s+48))): p.stdin.write(im.tobytes())
e=card().tobytes()
for _ in range(8*K.FPS): p.stdin.write(e)
p.stdin.close(); print(c,'ffmpeg',p.wait())
