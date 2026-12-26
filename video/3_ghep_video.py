"""py 3_ghep_video.py <thu muc anh> <file mp4> [frame de xem thu]"""
import sys,os,subprocess,numpy as np,cv2,glob
from PIL import Image,ImageDraw,ImageFont
import bay
A,OUT=sys.argv[1:3]; one=[int(v) for v in sys.argv[3:]]
F=lambda s,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if b else 'segoeui')+'.ttf',s)
data=bay.sim(); BG=(18,22,30); GR,RD,W,MU=(70,210,130),(255,110,95),(240,243,248),(150,160,175)
f34,f24,f22,f20=F(34,True),F(24,True),F(22),F(20)
def pill(d,xy,t,f,fill,fg=W):
    x,y=xy; b=d.textbbox((x,y),t,font=f); d.rounded_rectangle((b[0]-12,b[1]-8,b[2]+12,b[3]+8),8,fill=fill); d.text((x,y),t,font=f,fill=fg)
def frame(i):
    x=data[i]; im=Image.new('RGB',(1920,1080),BG)
    for v,p in(('main',(0,0)),('gimbal',(1280,0)),('cung',(1280,360))): im.paste(Image.open(f'{A}/{v}_{i:04d}.jpg'),p)
    d=ImageDraw.Draw(im); d.line((1280,0,1280,1080),fill=BG,width=6); d.line((1280,360,1920,360),fill=BG,width=6)
    ph=[n for t,n in bay.PHASE if t<=x['t']][-1]; pill(d,(32,28),ph,f34,(18,22,30))
    pill(d,(1302,16),'Camera trên gimbal',f22,(20,110,65)); pill(d,(1302,376),'Camera gắn cứng vào drone',f22,(150,45,35))
    X,Y=1310,738
    d.text((X,Y),'Góc so với mặt đất',font=f24,fill=W); d.text((X+300,Y+3),'Drone',font=f22,fill=RD); d.text((X+440,Y+3),'Camera',font=f22,fill=GR)
    s=lambda v:f'{0. if abs(v)<.05 else v:+.1f}°'.replace('.',',').replace('+0,0','0,0')
    for k,n in enumerate(('Chúi / ngửa','Nghiêng trái / phải')):
        y=Y+42+k*36; d.text((X,y),n,font=f22,fill=MU); d.text((X+300,y),s(x['drone'][k]),font=f22,fill=W); d.text((X+440,y),s(x['cam'][k]),font=f22,fill=W)
    y0=Y+138; d.text((X,y0),'Góc 3 motor gimbal',font=f24,fill=W)
    for k,(n,lo,hi) in enumerate((('Yaw',-90,90),('Roll',-20,20),('Pitch',-90,30))):
        y=y0+46+k*44; g=x['g'][k]; a,b=X+80,X+430; m=lambda v:a+(v-lo)/(hi-lo)*(b-a)
        d.text((X,y-14),n,font=f22,fill=MU); d.rounded_rectangle((a,y-4,b,y+4),4,fill=(55,63,78)); q=sorted((m(0),m(g))); d.rectangle((q[0],y-4,q[1],y+4),fill=(90,165,255)); d.line((m(0),y-9,m(0),y+9),fill=MU,width=2)
        d.ellipse((m(g)-9,y-9,m(g)+9,y+9),fill=W); d.text((b+22,y-14),s(g),font=f22,fill=W)
    d.text((X,1040),'Mô phỏng chuyển động, giả định gimbal phản hồi tức thời',font=F(18),fill=MU)
    return im
if one:
    for i in one: frame(i).save(f'{A}/../xem_{i}.png')
    sys.exit()
ff=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\CapCut\Apps\*\ffmpeg.exe')); n=len(data); tmp=OUT
if ff:
    enc=subprocess.run([ff[0],'-hide_banner','-encoders'],capture_output=True,text=True).stdout; c=[e for e in('libx264','h264_nvenc','h264_mf') if e in enc]; print('encoder',c)
w=cv2.VideoWriter(OUT,cv2.CAP_MSMF,cv2.VideoWriter_fourcc(*'H264'),30,(1920,1080),[cv2.VIDEOWRITER_PROP_QUALITY,95]) if not(ff and c) else None
if w is None:
    p=subprocess.Popen([ff[0],'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v',c[0],'-b:v','9M','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    for s in range(0,n,48):
        with ThreadPoolExecutor(6) as ex:
            for im in ex.map(frame,range(s,min(n,s+48))): p.stdin.write(im.tobytes())
    p.stdin.close(); print('ffmpeg',p.wait())
else:
    assert w.isOpened()
    for i in range(n): w.write(cv2.cvtColor(np.array(frame(i)),cv2.COLOR_RGB2BGR))
    w.release()
