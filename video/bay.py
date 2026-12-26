"""Kich ban bay + dong hoc nguoc gimbal 3 truc. Goc nghieng drone suy ra tu gia toc; gimbal ly tuong (khong tre)."""
import numpy as np
FPS=30
S=lambda u:(lambda u:u**3*(10-15*u+6*u*u))(np.clip(u,0,1))
# t0, t1, truc, luong dich (m)
MOVE=[(0.5,3.0,2,1.15),(4.5,7.7,1,5.0),(9.3,11.1,0,-1.5),(11.7,14.1,0,3.0),(23.6,26.6,0,-3.0)]
P0=np.array([0,-5.0,.12]); T=28.0; TARGET=np.array([0,3.75,1.18])
PHASE=[(0,'1. Cất cánh'),(4.2,'2. Bay tới: drone chúi rồi ngửa'),(9.0,'3. Bay ngang: drone nghiêng trái, phải'),
       (15.0,'4. Drone đứng yên, gimbal quét nhiều góc'),(23.0,'5. Bay ngang, camera khóa vào mục tiêu')]
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def pos(t):
    p=P0.copy()
    for a,b,k,d in MOVE: p[k]+=d*S((t-a)/(b-a))
    return p+np.array([.012*np.sin(1.3*t),.01*np.sin(1.7*t+1),.008*np.sin(2.1*t)])*S((t-1)/2)
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if a<=t<=b: return x+(y-x)*S((t-a)/(b-a))
    return ks[-1][1] if t>ks[-1][0] else ks[0][1]
def sim():
    out=[]; h=.02
    for i in range(int(T*FPS)):
        t=i/FPS; p=pos(t); v=(pos(t+h)-pos(t-h))/(2*h); a=(pos(t+h)-2*p+pos(t-h))/h**2
        f=a+.35*v+np.array([0,0,9.81]); z=f/np.linalg.norm(f)              # luc day huong theo gia toc + luc can
        x=np.cross([0,1,0],z); x/=np.linalg.norm(x); R=np.column_stack([x,np.cross(z,x),z])
        j=np.radians(.7)*S((t-1)/1.5)                                       # drone lac nhe lien tuc
        R=R@rx(j*(np.sin(9*t)+.6*np.sin(15.7*t+1)))@ry(j*(np.sin(8*t+2)+.6*np.sin(17*t)))@rz(j*np.sin(3*t))
        psi=np.radians(key(t,[(15.4,0),(17,60),(17.4,60),(19.6,-60),(20,-60),(21.2,0)]))
        th=np.radians(key(t,[(17.4,0),(18.5,-25),(20,-25),(21.2,-60),(21.8,-60),(22.8,0)]))
        w=S((t-22.9)/.6)                                                     # khoa muc tieu
        q=TARGET-(p+R@np.array([0,.105,-.063])); psi=(1-w)*psi+w*np.arctan2(-q[0],q[1]); th=(1-w)*th+w*np.arctan2(q[2],np.hypot(q[0],q[1]))
        C=rz(psi)@rx(th); G=R.T@C
        yaw,roll,pit=np.arctan2(G[1,0],G[0,0]),-np.arcsin(G[2,0]),np.arctan2(G[2,1],G[2,2])
        e=lambda M:(np.degrees(np.arcsin(M[2,1])),np.degrees(np.arctan2(-M[2,0],M[2,2])))
        out.append(dict(t=t,p=p,R=R,C=C,g=np.degrees([yaw,roll,pit]),drone=e(R),cam=(np.degrees(th),0.,np.degrees(psi)),v=np.linalg.norm(v)))
    return out
if __name__=='__main__':
    o=sim(); g=np.array([x['g'] for x in o]); d=np.array([x['drone'] for x in o])
    print('gimbal yaw/roll/pitch',g.min(0).round(1),g.max(0).round(1)); print('drone chui/nghieng',d.min(0).round(1),d.max(0).round(1),'v max',max(x['v'] for x in o))
    err=max(np.abs(x['R']@rz(np.radians(x['g'][0]))@ry(np.radians(x['g'][1]))@rx(np.radians(x['g'][2]))-x['C']).max() for x in o); print('sai so dong hoc nguoc',err)
    assert abs(g[:,0]).max()<90 and abs(g[:,1]).max()<20 and g[:,2].min()>-90 and g[:,2].max()<30
