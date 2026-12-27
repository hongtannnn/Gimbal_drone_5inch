"""py ghep_video.py <thu muc anh> <file mp4> [khung xem thu...]"""
import sys,os,glob,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
import mo_phong as M
A,OUT=sys.argv[1:3]; one=[int(v) for v in sys.argv[3:]]
F=lambda s,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if b else 'segoeui')+'.ttf',s)
BG,GR,RD,W,MU,PN,BL=(16,24,32),(62,207,142),(255,122,89),(240,243,248),(158,170,184),(28,39,51),(95,180,255)
ta,tb=M.camera('chu_dong'),M.camera('khoa')
rms=lambda E:np.sqrt((E[int(4.5*M.FPS):int(42*M.FPS)]**2).sum(1).mean())
EA=[M.estimate(ta,k) for k in range(40)]; EB=[M.estimate(tb,k) for k in range(40)]; ra=np.array([rms(e) for e in EA]); rb=np.array([rms(e) for e in EB])
k=int((abs(ra/np.median(ra)-1)+abs(rb/np.median(rb)-1)).argmin()); EA,EB=EA[k],EB[k]; ea,eb=[100*np.linalg.norm(e,axis=1) for e in(EA,EB)]   # lan chay gan trung vi nhat
va=np.cumsum([len(x['seen'])>0 for x in ta]); vb=np.cumsum([len(x['seen'])>0 for x in tb]); PA=np.array([x['p'][:2] for x in ta])
print('lan chay',k,'RMS cm',ra[k]*100,rb[k]*100,'lon nhat',ea.max(),eb.max()); YM=float(np.ceil(max(ea.max(),eb.max())/10)*10)
f36,f26,f24,f22,f20,f18=F(36,True),F(26),F(24,True),F(22),F(20),F(18)
def pill(d,x,y,t,f,fill):
    b=d.textbbox((x,y),t,font=f); d.rounded_rectangle((b[0]-12,b[1]-8,b[2]+12,b[3]+8),8,fill=fill); d.text((x,y),t,font=f,fill=W)
def dash(d,pts,c,w):
    for i in range(0,len(pts)-1,2): d.line((*pts[i],*pts[i+1]),fill=c,width=w)
def topmap(i):
    """Ban do nhin tu tren, xoay ngang: truc y cua phong nam ngang."""
    s=2; im=Image.new('RGB',(640*s,360*s),PN); d=ImageDraw.Draw(im); k=33.5; m=lambda p:((95+(p[1]+7)*k)*s,(196+p[0]*k*1.0)*s)
    a,b=m((-4.5,-7)),m((4.5,5)); d.rectangle((*a,*b),fill=(38,52,66),outline=MU,width=3)
    d.rectangle((*m((-4.4,-4.95)),*m((-4,1.95))),fill=(62,78,94)); d.rectangle((*m((4,-4.95)),*m((4.4,1.95))),fill=(62,78,94)); d.rectangle((*m((-.55,3.65)),*m((.55,4.25))),fill=(196,70,62))
    x=ta[i]; pp=[m(p) for p in PA[::12]]; dash(d,pp,(92,110,128),4)
    if i>8:
        d.line([m(p) for p in (PA+EB)[:i+1:4]],fill=RD,width=5); d.line([m(p) for p in (PA+EA)[:i+1:4]],fill=GR,width=5)
    c=(x['p']+x['R']@M.LENS)[:2]; f=x['C'][:,1]; an=np.arctan2(f[1],f[0]); L=2.6; h=np.radians(33)
    ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov); od.polygon([m(c)]+[m((c[0]+L*np.cos(an+u),c[1]+L*np.sin(an+u))) for u in np.linspace(-h,h,14)],fill=(*BL,85)); im.paste(ov,(0,0),ov); d=ImageDraw.Draw(im)
    if x['aim'] is not None and x['aim'] in x['seen']: d.line((*m(c),*m(M.TP[x['aim']][:2])),fill=GR,width=5)
    for n,q in enumerate(M.TP):
        u=m(q[:2]); on=n in x['seen']; d.rectangle((u[0]-13,u[1]-13,u[0]+13,u[1]+13),fill=GR if on else W,outline=BG,width=3)
    u=m(x['p'][:2]); d.ellipse((u[0]-15,u[1]-15,u[0]+15,u[1]+15),fill=W,outline=BG,width=4); n=x['R'][:,1]; d.line((*u,*m(x['p'][:2]+.55*n[:2])),fill=W,width=6)
    return im.resize((640,360),Image.LANCZOS)
def blocks(d,x):
    """So do luong du lieu, sang len khi dang dung."""
    on=len(x['seen'])>0; X0,Y0=34,848
    def box(x,y,w,t,s,c):
        d.rounded_rectangle((x,y,x+w,y+74),10,fill=(24,72,58) if c==GR else (33,46,60),outline=c,width=3); d.text((x+w/2,y+24),t,font=F(21,True),fill=W,anchor='mm'); d.text((x+w/2,y+51),s,font=f18,fill=W if c==GR else MU,anchor='mm')
    def arr(a,b,c):
        d.line((*a,*b),fill=c,width=4); v=np.subtract(b,a)/np.hypot(*np.subtract(b,a)); n=np.array([-v[1],v[0]]); d.polygon([tuple(b),tuple(np.array(b)-13*v+8*n),tuple(np.array(b)-13*v-8*n)],fill=c)
    g=GR if on else (92,106,122); cam='đọc được thẻ '+str(int(x['seen'][x['r'][x['seen']].argmin()])) if on else 'chưa thấy thẻ'
    arr((204,Y0+37),(238,Y0+37),g); arr((408,Y0+37),(442,Y0+37),g); arr((300,Y0+138),(300,Y0+78),GR); arr((346,Y0+78),(346,Y0+138),BL); arr((527,Y0+138),(527,Y0+78),GR); arr((238,Y0+175),(208,Y0+175),BL); 
    box(X0,Y0,170,'Camera',cam,g); box(242,Y0,166,'Raspberry Pi 4','tính vị trí',g); box(446,Y0,166,'FC','lái 4 motor',GR)
    box(X0,Y0+138,170,'Gimbal','xoay camera',BL); box(242,Y0+138,166,'Mạch gimbal','STM32F405',BL); box(446,Y0+138,166,'MTF-01','trôi + độ cao',GR)
def chart(d,i):
    x0,y0,x1,y1=700,838,1240,1030; d.text((x0-42,768),'Sai số vị trí ước lượng (cm)',font=f24,fill=W); d.text((x0-42,800),'mô phỏng, mức nhiễu giả định',font=f18,fill=MU)
    X=lambda t:x0+(x1-x0)*t/M.T; Y=lambda e:y1-(y1-y0)*e/YM
    for g in np.arange(0,YM+1,10): d.line((x0,Y(g),x1,Y(g)),fill=(50,64,78)); d.text((x0-10,Y(g)),f'{g:.0f}',font=f18,fill=MU,anchor='rm')
    for g in range(0,46,15): d.text((X(g),y1+14),f'{g} s',font=f18,fill=MU,anchor='mm')
    for e,c in((eb,RD),(ea,GR)):
        if i>6: d.line([(X(j*M.DT),Y(e[j])) for j in range(0,i+1,3)],fill=c,width=3)
    d.text((1240,774),f'Gimbal {ea[i]:.0f} cm',font=F(20,True),fill=GR,anchor='ra'); d.text((1240,802),f'Cố định {eb[i]:.0f} cm',font=F(20,True),fill=RD,anchor='ra')
def frame(i):
    x=ta[i]; im=Image.new('RGB',(1920,1080),BG); j=i-i%2
    im.paste(Image.open(f'{A}/main_{i:04d}.jpg'),(0,0)); im.paste(Image.open(f'{A}/gimbal_{j:04d}.jpg'),(1280,0)); im.paste(Image.open(f'{A}/cung_{j:04d}.jpg'),(1280,360)); im.paste(topmap(i),(1280,720))
    d=ImageDraw.Draw(im); d.line((1280,0,1280,1080),fill=BG,width=6)
    for y in(360,720): d.line((1280,y,1920,y),fill=BG,width=6)
    d.line((0,722,1280,722),fill=BG,width=6); ph=[p for p in M.PHASE if p[0]<=x['t']][-1]
    pill(d,32,24,ph[1],f36,BG); pill(d,32,88,ph[2],f22,BG)
    pc=lambda v:f'{100*v[i]/(i+1):.0f}%'
    pill(d,1302,16,'Camera trên gimbal: '+('đọc được thẻ' if len(x['seen']) else 'không đọc được'),f22,(20,110,75) if len(x['seen']) else (70,80,92))
    s=len(tb[i]['seen']); pill(d,1302,376,'Camera gắn cứng: '+('đọc được thẻ' if s else 'không đọc được'),f22,(20,110,75) if s else (150,58,38))
    d.text((1300,728),'Nhìn từ trên',font=F(20,True),fill=W); d.text((1430,729),'Đường drone tự ước lượng:',font=f18,fill=MU); d.text((1660,729),'gimbal',font=F(18,True),fill=GR); d.text((1735,729),'cố định',font=F(18,True),fill=RD)
    d.text((34,768),'Hệ thống đang làm gì',font=f24,fill=W); d.text((34,800),'xanh lá: đang cấp dữ liệu vị trí',font=f18,fill=MU); blocks(d,x); chart(d,i)
    return im
def card():
    im=Image.new('RGB',(1920,1080),BG); d=ImageDraw.Draw(im); w=slice(int(4.5*M.FPS),int(42*M.FPS)); sa,sb=[np.mean([len(x['seen'])>0 for x in t[w]])*100 for t in(ta,tb)]
    d.text((960,170),'Kết quả của lần bay mô phỏng này',font=F(54,True),fill=W,anchor='mm')
    for X,t in((960,'Camera gắn cứng'),(1450,'Gimbal chủ động')): d.text((X,320),t,font=F(36,True),fill=RD if X==960 else GR,anchor='mm')
    for y,n,b,a in((440,'Thời gian đọc được thẻ',f'{sb:.0f}%',f'{sa:.0f}%'),(570,'Sai số vị trí (RMS)',f'{rms(EB)*100:.0f} cm',f'{rms(EA)*100:.0f} cm'),(700,'Sai số lớn nhất',f'{eb.max():.0f} cm',f'{ea.max():.0f} cm')):
        d.text((230,y),n,font=F(34),fill=W,anchor='lm'); d.text((960,y),b,font=F(60,True),fill=RD,anchor='mm'); d.text((1450,y),a,font=F(60,True),fill=GR,anchor='mm')
    d.text((960,880),'Mức nhiễu là giả định. Số thật phải đo khi có phần cứng.',font=F(30),fill=MU,anchor='mm'); return im
if one:
    for i in one: (card() if i<0 else frame(i)).save(f'{A}/../xem_{i}.png')
    sys.exit()
ff=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\CapCut\Apps\*\ffmpeg.exe'))[0]; enc=subprocess.run([ff,'-hide_banner','-encoders'],capture_output=True,text=True).stdout; c=[e for e in('libx264','h264_nvenc','h264_mf') if e in enc][0]
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(M.FPS),'-i','-','-c:v',c,'-b:v','5M','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
from concurrent.futures import ThreadPoolExecutor
for s in range(0,M.N,48):
    with ThreadPoolExecutor(5) as ex:
        for im in ex.map(frame,range(s,min(M.N,s+48))): p.stdin.write(im.tobytes())
e=card().tobytes()
for _ in range(5*M.FPS): p.stdin.write(e)
p.stdin.close(); print(c,'ffmpeg',p.wait())
