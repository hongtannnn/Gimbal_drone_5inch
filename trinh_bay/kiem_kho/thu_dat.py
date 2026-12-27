"""py thu_dat.py   Dat drone ngau nhien tren san, mui huong bat ky: bao nhieu lan thay it nhat 1 the moc? Chi tinh hinh hoc."""
import os; os.environ['KHO_CACH']='2'
import numpy as np,kho as K
rng=np.random.default_rng(3); N=20000; L=K.BAYS*K.BAYW
chan=K.bi_che
fv=K.VF*.88
for ten in('truoc ke','trong loi di'):
    n=2000; S=np.zeros(4)
    for _ in range(n):
        x,y=(rng.uniform(-3.9,3.9),rng.uniform(K.Y0+.4,-.3)) if ten[1]=='r' and ten[2]=='u' else (K.AISLE[rng.integers(2)]+rng.uniform(-1,1),rng.uniform(0,L)); h=rng.uniform(-np.pi,np.pi); see=np.zeros(4,bool)
        for z,pit in((.06,14),(1.44,6)):
            c=np.array([x,y,z])
            for _,q,m in K.MARK:
                d=np.array(q)-c; r=np.linalg.norm(d); inc=np.degrees(np.arccos(-(d@np.array(m))/r))
                if r>7 or inc>60 or chan(c,np.array(q)): continue
                e=abs((np.arctan2(-d[0],d[1])-h+np.pi)%(2*np.pi)-np.pi); v=np.arctan2(d[2],np.hypot(d[0],d[1])); up=abs(v-np.radians(pit))<fv
                if z<1: see[0]|=e<K.HF*.9 and abs(v)<fv; see[1]|=up and e<np.radians(K.QUET)+K.HF*.9
                else: see[2]|=up and e<np.radians(K.QUET)+K.HF*.9; see[3]|=up
        see[2]|=see[1]; see[3]|=see[2]; S+=see
    print(f'{ten}: camera khoa thang duoi dat {100*S[0]/n:.0f}%; them gimbal quet duoi dat {100*S[1]/n:.0f}%; them bay len, quet {100*S[2]/n:.0f}%; them xoay than {100*S[3]/n:.0f}% ({n} lan dat)')
