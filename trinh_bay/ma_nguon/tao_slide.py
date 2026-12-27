"""python tao_slide.py <thu muc anh khung hinh> <video nhung> <file pptx>"""
import sys,os,re,io
from pptx import Presentation
from pptx.util import Inches as I,Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR as TC
from pptx.enum.shapes import MSO_SHAPE as SH,MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN as AL,MSO_ANCHOR as AN
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE as CT,XL_LABEL_POSITION as LP
from pptx.oxml.ns import qn
from lxml import etree
A,VID,OUT=sys.argv[1:4]; P=Presentation(); P.slide_width,P.slide_height=I(13.333),I(7.5)
DK,LT,GR,RD,BL=TC.TEXT_1,TC.BACKGROUND_1,TC.ACCENT_1,TC.ACCENT_2,TC.ACCENT_3; TINT,MU=TC.BACKGROUND_2,TC.TEXT_2
# ---- chu de mau, phong chu, vi tri tieu de tren master
m=P.slide_master
for r in m.part.rels.values():
    if r.reltype.endswith('/theme'):
        x=r.target_part._blob.decode('utf-8')
        for k,v in dict(dk1='14202B',lt1='FFFFFF',dk2='51606E',lt2='EAF3EF',accent1='0E7A55',accent2='C8492A',accent3='1F6FB2',accent4='E0A21B',accent5='7A8896',accent6='3ECF8E').items(): x=re.sub(rf'<a:{k}>.*?</a:{k}>',f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>',x,flags=re.S)
        r.target_part._blob=x.encode('utf-8')
def place(s,x,y,w,h): s.left,s.top,s.width,s.height=I(x),I(y),I(w),I(h)
LAY=P.slide_layouts[5]
for holder in(m,LAY):
    for s in list(holder.placeholders):
        t=s.placeholder_format.type
        if 'TITLE' in str(t):
            place(s,.6,.4,12.1,.9); s.text_frame.margin_left=0; s.text_frame.vertical_anchor=AN.MIDDLE
        elif holder is LAY: s._element.getparent().remove(s._element)
ts=m._element.find(qn('p:txStyles')).find(qn('p:titleStyle')).find(qn('a:lvl1pPr')); ts.set('algn','l'); d=ts.find(qn('a:defRPr')); d.set('sz','3400'); d.set('b','1')
def color(f,c): f.theme_color=c
def text(s,x,y,w,h,runs,sz=16,c=DK,b=False,al=AL.LEFT,an=AN.TOP,gap=4):
    t=s.shapes.add_textbox(I(x),I(y),I(w),I(h)); fill(t.text_frame,runs,sz,c,b,al,an,gap); return t
def fill(f,runs,sz,c,b=False,al=AL.LEFT,an=AN.MIDDLE,gap=4,mg=0):
    f.word_wrap=True; f.vertical_anchor=an; f.margin_left=f.margin_right=I(mg); f.margin_top=f.margin_bottom=I(mg/2)
    for k,l in enumerate(runs if isinstance(runs,list) else [runs]):
        p=f.paragraphs[0] if k==0 else f.add_paragraph(); p.alignment=al; p.space_after=Pt(gap)
        for q in(l if isinstance(l,tuple) else (l,)):
            bold=b
            if q.startswith('*'): q,bold=q[1:],True
            r=p.add_run(); r.text=q; r.font.size=Pt(sz); r.font.bold=bold; color(r.font.color,c)
def box(s,x,y,w,h,runs,sz=16,bg=TINT,c=DK,b=False,al=AL.CENTER,sh=SH.ROUNDED_RECTANGLE,line=None,name=None):
    o=s.shapes.add_shape(sh,I(x),I(y),I(w),I(h)); o.shadow.inherit=False; o.fill.solid(); color(o.fill.fore_color,bg)
    if line: o.line.width=Pt(2); color(o.line.color,line)
    else: o.line.fill.background()
    if sh==SH.ROUNDED_RECTANGLE: o.adjustments[0]=.1
    fill(o.text_frame,runs,sz,c,b,al,mg=.12); o.name=name or 'Khối'; return o
def arrow(s,a,b,c=MU,both=False):
    o=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,I(a[0]),I(a[1]),I(b[0]),I(b[1])); o.line.width=Pt(2.5); color(o.line.color,c); ln=o.line._get_or_add_ln()
    if both: etree.SubElement(ln,qn('a:headEnd')).set('type','triangle')
    etree.SubElement(ln,qn('a:tailEnd')).set('type','triangle')
def pic(s,f,x,y,w,alt): o=s.shapes.add_picture(f,I(x),I(y),width=I(w)); o._element.nvPicPr.cNvPr.set('descr',alt); return o
def slide(t,note):
    s=P.slides.add_slide(LAY); s.shapes.title.text=t; s.notes_slide.notes_text_frame.text=note; return s
def table(s,rows,x,y,ws,h,sz=15,hl=None):
    g=s.shapes.add_table(len(rows),len(ws),I(x),I(y),I(sum(ws)),I(h*len(rows))); t=g.table; g._element.graphic.graphicData.tbl.tblPr.set('bandRow','0')
    for j,w in enumerate(ws): t.columns[j].width=I(w)
    for i,r in enumerate(rows):
        t.rows[i].height=I(h)
        for j,v in enumerate(r):
            c=t.cell(i,j); c.fill.solid(); color(c.fill.fore_color,DK if i==0 else (TINT if i==hl or(hl is None and i%2==0) else LT)); c.vertical_anchor=AN.MIDDLE; c.margin_left=c.margin_right=I(.12); c.margin_top=c.margin_bottom=I(.04)
            f=c.text_frame; f.word_wrap=True; r_=f.paragraphs[0].add_run(); r_.text=v; r_.font.size=Pt(sz); r_.font.bold=i==0 or j==0 or i==hl; color(r_.font.color,LT if i==0 else DK)
F=lambda v,i:f'{A}/{v}_{i:04d}.jpg'
# 1
s=P.slides.add_slide(LAY); s.background.fill.solid(); color(s.background.fill.fore_color,DK); pic(s,F('main',375),5.3,1.5,8.033,'Drone đọc thẻ AprilTag bằng camera trên gimbal')
place(s.shapes.title,.6,1.5,4.5,2.9); fill(s.shapes.title.text_frame,'Drone bay trong nhà nhờ camera trên gimbal',38,LT,True,an=AN.TOP)
text(s,.6,4.5,4.4,1.5,'Hệ thống chạy thế nào, cần mua gì và làm theo thứ tự nào. Không dùng GPS, không dùng LiDAR để lập bản đồ.',17,LT); s.notes_slide.notes_text_frame.text='MTF-01 có một tia laser nhỏ để đo độ cao so với sàn. Nó không phải LiDAR quét bản đồ.'
# 2
s=slide('Gimbal giúp camera nhìn thấy thẻ thường xuyên hơn','Hai ảnh chụp cùng một thời điểm, giây 5,2 của video mô phỏng.')
for x,v,t,c in((.6,'cung','Camera gắn cứng: chỉ nhìn được phía trước',RD),(6.87,'gimbal','Camera trên gimbal: xoay sang bên để đọc thẻ',GR)):
    pic(s,F(v,125),x,1.5,5.87,t); text(s,x,4.9,5.87,.4,t,18,c,True)
text(s,.6,5.55,12.1,1.4,[('*Vấn đề: ','trong nhà không có GPS. Cảm biến optical flow giữ được vị trí nhưng sai số cộng dồn theo quãng đường.'),('*Cách giải: ','dán vài thẻ AprilTag ở vị trí đã đo sẵn. Mỗi lần đọc được thẻ, drone biết lại mình đang ở đâu.')],17,gap=6)
# 3
s=slide('Ba bộ não, mỗi bộ não lo một việc','UART đã cấu hình sẵn: mạch gimbal nối Pi bằng UART4 460800, nối FC bằng USART1 115200. FC và Pi nối nhau bằng một UART khác, dùng MAVLink.')
box(s,.6,2.0,2.5,1.2,['*Camera Module 3','chụp ảnh thẻ'],16,line=GR); box(s,4.4,1.8,3.7,1.6,['*Raspberry Pi 4','Đọc thẻ, tính vị trí drone','Chọn thẻ và đường bay'],17,bg=GR,c=LT); box(s,9.5,1.8,3.2,1.6,['*FC (STM32H743)','Giữ thăng bằng, bay tới điểm'],17,bg=DK,c=LT)
box(s,4.4,4.6,3.7,1.6,['*Mạch gimbal (STM32F405)','Chống rung, xoay 3 motor','Đo góc bằng 3 AS5600'],17,bg=BL,c=LT); box(s,.6,4.8,2.5,1.2,['*Gimbal 3 trục','mang camera'],16,line=BL); box(s,9.5,4.8,3.2,1.2,['*MTF-01','độ trôi và độ cao'],16,line=DK)
arrow(s,(3.1,2.6),(4.4,2.6),GR); arrow(s,(8.1,2.6),(9.5,2.6),GR); text(s,8.05,2.12,1.5,.4,'vị trí',14,GR,True,AL.CENTER); arrow(s,(5.6,3.4),(5.6,4.6),BL); text(s,3.75,3.8,1.75,.4,'góc cần nhìn',14,BL,True,AL.RIGHT); arrow(s,(6.9,4.6),(6.9,3.4),BL); text(s,7.05,3.8,1.8,.4,'góc thật đo được',14,BL,True)
arrow(s,(4.4,5.4),(3.1,5.4),BL); arrow(s,(11.1,4.8),(11.1,3.4),DK); text(s,.6,6.5,12.1,.5,'Nếu Pi treo, FC vẫn tự giữ thăng bằng và giữ vị trí tạm bằng MTF-01.',16,MU)
# 4
s=slide('Từ một thẻ trên tường, drone suy ra vị trí của mình','Nhân nối tiếp các phép biến đổi: phòng-thẻ, thẻ-camera, camera-gimbal-thân. Sai 1 độ ở góc gimbal gây lệch khoảng 3,5 cm khi thẻ cách 2 m, nên phải calib encoder.')
for k,(h,t,src) in enumerate((('Thẻ ở đâu?','Vị trí thẻ trong phòng, đo bằng thước một lần','Đo sẵn'),('Camera cách thẻ bao xa?','Tính từ kích thước và hình dạng thẻ trong ảnh','Pi 4'),('Camera đang xoay góc nào?','Đọc góc 3 khớp gimbal, đúng lúc chụp ảnh','AS5600'),('Drone ở đâu?','Ghép ba điều trên, gửi FC để sửa phần trôi','Pi 4 → FC'))):
    x=.6+k*3.1; last=k==3; box(s,x,1.7,2.8,2.9,[('*'+h),t],17,bg=GR if last else TINT,c=LT if last else DK); text(s,x,4.7,2.8,.4,src,15,GR if last else MU,True,AL.CENTER)
    if k<3: arrow(s,(x+2.8,3.15),(x+3.1,3.15),DK)
box(s,.6,5.5,12.1,1.2,('*Khó nhất ở bước 3: ','ảnh và góc gimbal phải cùng thời điểm. Lệch góc 1° làm sai vị trí khoảng 3,5 cm khi thẻ cách 2 m. Phần này là khác biệt so với camera gắn cứng.'),17,line=RD,bg=LT,al=AL.LEFT)
# 5
s=slide('Gimbal chọn thẻ dễ đọc nhất, rồi giữ thẻ đó','Đúng luật đang chạy trong mo_phong.py: điểm = cos(góc xiên) / khoảng cách; thẻ đang giữ được nhân 1,35 để tránh đổi qua lại liên tục.')
pic(s,A+'/../ban_do.png',.6,1.6,6.6,'Bản đồ nhìn từ trên lúc drone đọc thẻ'); text(s,.6,5.4,6.6,1.2,['Hình quạt xanh là vùng camera nhìn thấy, ô xanh lá là thẻ đang đọc được.','Drone đang bay một hướng nhưng camera nhìn hướng khác.'],15,MU)
for k,(h,t) in enumerate((('Loại thẻ không đọc được','xa hơn 5 m, xiên quá 60°, bị che, ngoài tầm xoay'),('Chấm điểm thẻ còn lại','càng gần, càng nhìn thẳng thì điểm càng cao'),('Ưu tiên thẻ đang giữ','để camera không đổi qua đổi lại liên tục'),('Xoay tới và giữ ở giữa ảnh','vừa xoay vừa chống rung'))):
    y=1.6+k*1.2; box(s,7.6,y+.05,.65,.65,str(k+1),20,bg=GR,c=LT,b=True,sh=SH.OVAL); text(s,8.45,y,4.3,1.1,['*'+h,t],17,gap=2)
text(s,7.6,6.45,5.1,.4,'Các ngưỡng 5 m và 60° là giả định, cần đo lại.',14,MU)
# 6
s=slide('Một chuyến bay đi qua sáu bước','Ảnh lấy từ video mô phỏng.')
for k,(i,h,t) in enumerate(((0,'1. Cất cánh','MTF-01 đo độ cao, giữ chỗ'),(90,'2. Tìm thẻ','Gimbal quét hai bên'),(375,'3. Bay và đổi thẻ','Thân bay, camera giữ thẻ'),(540,'4. Chụp vật','Camera chuyển sang vật'),(625,'5. Nhìn lại thẻ','Xóa sai số vừa cộng dồn'),(1065,'6. Hạ cánh','Vừa hạ vừa nhìn thẻ'))):
    x,y=.6+(k%3)*4.12,1.5+(k//3)*2.85; pic(s,F('main',i),x,y,3.45,h); text(s,x,y+1.98,3.86,.75,['*'+h,t],15,gap=0)
# 7
s=slide('Xem hệ thống chạy trong video mô phỏng','Bấm vào hình để phát. Video dài 52 giây.')
s.shapes.add_movie(VID,I(1.9),I(1.4),I(9.53),I(5.36),poster_frame_image=A+'/../bia.jpg',mime_type='video/mp4'); text(s,1.9,6.85,9.5,.4,'Trên: drone, hai góc camera. Dưới: luồng dữ liệu, sai số vị trí, bản đồ nhìn từ trên.',14,MU,al=AL.CENTER)
# 8
s=slide('Mô phỏng: gimbal chủ động giảm sai số khoảng một phần ba','Lấy trung vị của 40 lần chạy ngẫu nhiên. Sai số RMS ngang từ giây 4,5 tới 42. Chưa mô phỏng ảnh mờ do rung, nên hai kiểu khóa cứng và chỉ chống rung ra gần như nhau.')
def chart(x,t,v,fmt):
    d=CategoryChartData(); d.categories=['Camera gắn cứng','Gimbal chủ động']; d.add_series(t,v); g=s.shapes.add_chart(CT.COLUMN_CLUSTERED,I(x),I(1.95),I(3.2),I(3.7),d); c=g.chart; c.has_legend=False; c.has_title=False; c.font.size=Pt(13); c.value_axis.visible=False; c.value_axis.has_major_gridlines=False; c.value_axis.minimum_scale=0; p=c.plots[0]; p.gap_width=55; p.has_data_labels=True; p.data_labels.number_format=fmt; p.data_labels.number_format_is_linked=False; p.data_labels.position=LP.OUTSIDE_END; p.data_labels.font.size=Pt(20); p.data_labels.font.bold=True
    for i,k in enumerate((RD,GR)): f=p.series[0].points[i].format.fill; f.solid(); color(f.fore_color,k)
    text(s,x,1.5,3.2,.45,t,16,b=True,al=AL.CENTER)
chart(.6,'Thời gian đọc được thẻ',(49,91),'0"%"'); chart(4.0,'Sai số vị trí RMS (cm)',(7.8,5.1),'0.0')
text(s,7.6,1.5,5.1,.45,'Đổi mức nhiễu, kết luận vẫn giữ (cm)',16,b=True); table(s,[('Trường hợp','Gắn cứng','Gimbal'),('Mức gốc','7,8','5,1'),('Flow tốt gấp đôi','5,4','4,0'),('Flow kém gấp đôi','13,3','6,5'),('Đọc thẻ kém gấp đôi','10,8','8,0')],7.6,2.0,[2.6,1.3,1.2],.5)
box(s,7.6,4.75,5.1,.95,'Flow càng kém, gimbal càng có ích.',17,bg=GR,c=LT,b=True)
text(s,.6,6.0,12.1,.9,('*Chưa phải kết quả thật. ','Mức nhiễu là giả định, chưa tính ảnh mờ do rung và độ trễ. Số trong báo cáo phải đo trên phần cứng.'),16,RD)
# 9
s=slide('Khi có sự cố, drone luôn có việc an toàn để làm','Các ngưỡng thời gian là đề xuất ban đầu, chỉnh lại sau khi bay thử.')
table(s,[('Chuyện gì xảy ra','Drone làm gì'),('Mất thẻ dưới 3 giây','Bay tiếp bằng MTF-01, gimbal quét tìm thẻ khác'),('Mất thẻ quá 3 giây','Dừng lại, đứng yên, quét rộng ±85°'),('Mất thẻ quá 10 giây','Hạ cánh tại chỗ'),('Vị trí từ thẻ nhảy đột ngột','Bỏ qua số đo đó, chờ vài lần đọc khớp nhau'),('Gimbal hỏng hoặc Pi treo','FC giữ vị trí bằng MTF-01 rồi hạ cánh'),('Có người hoặc vật lạ gần drone','Người lái gạt công tắc giành quyền ngay')],.6,1.6,[4.4,7.7],.62,17)
text(s,.6,6.25,12.1,.8,'MTF-01 cần sàn có hoa văn và đủ sáng. Hệ thống này không tự tránh vật cản, nên đường bay phải trống và có người trông.',16,MU)
# 10
s=slide('Phần mới cần mua khoảng 3,2–5,4 triệu đồng','Gimbal lấy từ README_GIMBAL.md. MTF-01: Robofusion 25,8 USD, Pyrodrone 32,99 USD, quy đổi 26.000 đ/USD. Giá in thẻ là ước lượng.')
table(s,[('Hạng mục','Vai trò','Chi phí'),('Gimbal 3 trục và mạch STM32F405','Xoay và giữ camera','1,5–3,5 triệu'),('Camera Module 3 bản thường','Đọc thẻ, chụp vật','~950 nghìn'),('MTF-01','Độ trôi và độ cao','~670–860 nghìn'),('7 thẻ AprilTag, cạnh 36 cm','Mốc vị trí trong phòng','~100 nghìn (ước lượng)'),('Raspberry Pi 4','Đọc thẻ, ra lệnh','Mượn'),('Phần mềm: ArduPilot, thư viện AprilTag','Lái drone, đọc thẻ','Miễn phí')],.6,1.6,[5.6,3.6,2.9],.58,16)
text(s,.6,5.95,12.1,1.1,['Chưa gồm khung, FC, ESC, motor, pin và tay điều khiển.','So với hướng SLAM 3D: riêng camera D435i đã khoảng 12,7–13,5 triệu, lại cần máy tính mạnh hơn Pi 4.'],16,MU)
# 11
s=slide('Điểm học thuật: so bốn cách điều khiển camera','Cách 4 rất quan trọng: nếu chỉ cần xoay thân drone là đủ thì gimbal không cần thiết. Hội đồng dễ hỏi câu này.')
table(s,[('Cách','Camera','Để trả lời câu hỏi'),('1. Khóa cứng','Luôn nhìn thẳng theo thân','Mức gốc'),('2. Chỉ chống rung','Giữ ngang, vẫn hướng theo mũi','Chống rung thôi đã đủ chưa?'),('3. Gimbal chủ động','Tự chọn và giữ thẻ','Hướng đề xuất'),('4. Khóa cứng, xoay thân','Drone tự quay để nhìn thẻ','Có thật sự cần gimbal không?')],.6,1.6,[3.3,4.4,4.4],.58,16,hl=3)
text(s,.6,4.85,5.8,2.2,['*Đo gì','Tỷ lệ thời gian đọc được thẻ','Sai số vị trí so với mốc đo trên sàn (cm)','Độ trễ từ lúc chụp tới lúc có vị trí (ms)'],16); text(s,6.9,4.85,5.8,2.2,['*Phần thêm nếu còn thời gian','Chụp vật từ nhiều chỗ, dựng mô hình 3D trên máy tính bằng COLMAP','Kích thước thật lấy từ các thẻ'],16)
# 12
s=slide('Hướng này nối tiếp các nghiên cứu đã có','Mới đọc phần chính của các bài, chưa khảo sát đầy đủ. Không viết là đầu tiên trên thế giới.')
table(s,[('Nguồn','Họ đã làm','Mình khác ở đâu'),('Hướng dẫn ArduPilot','Pi 3 đọc AprilTag, camera cố định nhìn xuống','Camera xoay được, thẻ ở tường'),('Patel và cộng sự, 2019','Gimbal chủ động giúp định vị tốt hơn, bay ngoài trời','Drone nhỏ, trong nhà, rẻ'),('PIVOT, 9/2026','Chọn góc nhìn: ảnh định vị được 99% so với 70,5%','Họ thử trên robot chó, mình thử trên drone'),('FUEL, 2020','Tự khám phá 3D bằng D435i và chip i7','Không cần camera chiều sâu')],.6,1.6,[3.1,5.0,4.0],.68,16)
text(s,.6,5.3,12.1,1.6,['ardupilot.org/dev/docs/ros-apriltag-detection.html','Patel, Warren, Schoellig: Point Me In The Right Direction, CRV 2019','Chen và cộng sự: PIVOT, arXiv 2609.19510','Zhou và cộng sự: FUEL, arXiv 2010.11561'],13,MU,gap=2)
# 13
s=slide('Làm theo thứ tự này, dừng ở đâu cũng có kết quả','Bước 1 và 2 chưa cần drone, có thể bắt đầu ngay.')
for k,(h,t,c) in enumerate((('1. Camera đọc thẻ','Pi 4 + Module 3 đặt trên bàn. Đo sai số khoảng cách.',GR),('2. Gimbal một trục','Quay motor bằng SimpleFOC, đọc AS5600.',GR),('3. Gimbal đủ 3 trục','Chống rung, nhận góc từ Pi, tự giữ thẻ.',BL),('4. Cầm tay đi quanh phòng','So 3 cách đầu, đã đủ số liệu báo cáo.',BL),('5. Drone giữ vị trí','FC + MTF-01, sau đó thêm vị trí từ thẻ.',DK),('6. Bay theo điểm','Chạy cả hệ thống, so đủ 4 cách.',DK))):
    x,y=.6+(k%3)*4.12,1.6+(k//3)*2.2; box(s,x,y,3.86,1.9,['*'+h,t],17,bg=c,c=LT,al=AL.LEFT)
box(s,.6,6.1,12.1,.8,'Việc nên làm tuần này: in một thẻ AprilTag và cho Pi 4 đọc thử.',19,b=True,line=GR,bg=LT)
P.core_properties.title='Drone bay trong nhà nhờ camera trên gimbal'; P.core_properties.author=''; P.save(OUT); print('ok',len(P.slides))
