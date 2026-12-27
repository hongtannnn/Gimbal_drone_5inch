"""py thu_nhoe.py <thu muc anh>   Lam nhoe ngang anh chup de xem doc duoc bao nhieu ma (tren toan bo thung)."""
import sys,os,cv2,numpy as np,kho as K
sys.stdout.reconfigure(encoding='utf-8'); A=sys.argv[1]; T=np.array([w[0] for w in K.W]); det=cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)); I=[]
for e in K.EV: i=int(abs(T-e[0]).argmin()); i-=i%2; I.append((cv2.imread(f'{A}/gimbal_{i:04d}.jpg'),e))
fx=480/np.tan(K.HF); rng=np.random.default_rng(0)
for n in(1,3,5,7,9,13):
    S=set()
    for g,e in I:
        b=cv2.blur(g,(n,1)).astype(float)+rng.normal(0,4,g.shape); _,ids,_=det.detectMarkers(np.clip(b,0,255).astype(np.uint8)); S|=set() if ids is None else {int(v) for v in ids.ravel() if v<K.NS}
    print(f'nhoe {n:2d} px = {np.degrees(np.arctan(n/fx)):.2f} do trong luc mo man trap: doc {len(S)}/{K.NS-len(K.EMPTY)}')
