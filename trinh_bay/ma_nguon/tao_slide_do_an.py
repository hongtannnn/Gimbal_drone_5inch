"""python tao_slide_do_an.py <anh cach 1> <anh cach 2> <video cach 1> <video cach 2> <bia 1> <bia 2> <file pptx>"""
import sys,os
A1,A2,V1,V2,B1,B2,OUT=sys.argv[1:8]; sys.argv[1:]=[A1,V1,OUT]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tao_slide.py'),encoding='utf-8').read().split('\n# 1\n')[0])   # dung chung kieu trinh bay
F=lambda c,v,i:f'{(A1,A2)[c-1]}/{v}_{i:04d}.jpg'
# 1
s=P.slides.add_slide(LAY); s.background.fill.solid(); color(s.background.fill.fore_color,DK); pic(s,F(1,'main',800),5.6,1.58,7.733,'Drone chụp kệ hàng bằng camera trên gimbal')
place(s.shapes.title,.6,1.5,4.0,2.9); fill(s.shapes.title.text_frame,'Gimbal ba trục cho drone tự hành trong nhà',34,LT,True,an=AN.TOP)
text(s,.6,4.45,4.6,1.6,'Thiết kế và điều khiển, ứng dụng kiểm tra và giám sát các vị trí trên cao',18,LT); s.notes_slide.notes_text_frame.text='Tên đầy đủ: Thiết kế và điều khiển gimbal ba trục cho drone tự hành trong nhà, ứng dụng kiểm tra và giám sát các vị trí trên cao. Mọi số liệu trong slide là mô phỏng, chưa có phần cứng.'
# 2
s=slide('Một camera phải làm hai việc cùng lúc','Camera chỉ nhìn được một hướng mỗi lúc. Nhìn mục tiêu lâu thì vị trí trôi, nhìn thẻ nhiều thì không chụp được mục tiêu.')
for x,c,i,t,k in((.6,1,800,'Việc 1: chụp mục tiêu',GR),(6.87,2,750,'Việc 2: nhìn thẻ mốc để biết mình ở đâu',BL)): pic(s,F(c,'gimbal',i),x,1.5,5.87,t); text(s,x,4.9,5.87,.4,t,18,k,True)
text(s,.6,5.6,12.1,1.4,[('*Trong nhà không có GPS. ','Cảm biến MTF-01 giữ được vị trí tạm thời, nhưng sai số cộng dồn theo quãng đường.'),('*Mục tiêu và thẻ thường ở hai hướng khác nhau, ','nên camera gắn cứng khó làm tốt cả hai.')],17,gap=6)
# 3
s=slide('Đồ án nghiên cứu cách chia thời gian cho camera','Phần có sẵn, không phải đóng góp: ArduPilot, bộ nhận dạng AprilTag, Pi 4, camera, MTF-01, FC mua sẵn.')
box(s,.6,1.55,12.1,.95,'Gimbal chủ động giúp một camera vừa định vị vừa quan sát tốt hơn camera cố định bao nhiêu?',20,bg=DK,c=LT,b=True)
for k,(h,t,r,c) in enumerate((('1. Điều khiển gimbal','Xoay nhanh, đúng góc, ít rung','Đo: sai số góc, độ nhòe ảnh',BL),('2. Định vị qua gimbal','Tính vị trí drone khi camera luôn xoay','Đo: sai số vị trí (cm)',BL),('3. Chọn hướng nhìn','Khi nào nhìn mục tiêu, khi nào nhìn thẻ','Đo: % thấy thẻ, số mục tiêu chụp được',GR))): box(s,.6+k*4.12,2.85,3.86,2.3,['*'+h,t,r],17,bg=c,c=LT,al=AL.LEFT)
text(s,.6,5.5,12.1,1.4,[('*Nội dung 3 là điểm riêng nhất. ','Nội dung 1 và 2 là nền để làm được nó.'),('*Tự làm: ','cơ khí gimbal, mạch STM32F405, firmware, thuật toán.'),('*Dùng sẵn: ','ArduPilot, bộ đọc AprilTag, Pi 4, camera, MTF-01, FC.')],17,gap=6)
# 3b
s=slide('Đề tài nối tiếp nghiên cứu đã có, làm nhỏ và rẻ hơn','Mới đọc phần chính của các bài, chưa khảo sát đầy đủ. Không nói là chưa ai làm.')
table(s,[('Nguồn','Họ đã làm','Đồ án khác ở đâu'),('Lin và cộng sự, 2024','Drone kiểm kho, học tăng cường để chọn góc đọc AprilTag','Vừa định vị vừa chụp; dùng luật đơn giản, chạy trên Pi 4'),('Patel và cộng sự, 2019','Gimbal chủ động giúp định vị tốt hơn, bay ngoài trời','Drone nhỏ, trong nhà, tự làm gimbal'),('PIVOT, 9/2026','Chọn góc nhìn để định vị, thử trên robot chó','Thử trên drone'),('Hướng dẫn ArduPilot','Pi 3 đọc AprilTag, camera cố định nhìn xuống','Camera xoay được, thẻ đặt trên cao')],.6,1.6,[2.9,4.8,4.4],.72,16)
text(s,.6,5.5,12.1,1.5,['Lin và cộng sự: Drones 2024, 8(6), 220','Patel, Warren, Schoellig: Point Me In The Right Direction, CRV 2019','Chen và cộng sự: PIVOT, arXiv 2609.19510','ardupilot.org/dev/docs/ros-apriltag-detection.html'],14,MU,gap=2)
# 4
s=slide('Drone tự bay trọn nhiệm vụ theo sơ đồ biết trước','Thang mức này tự chia cho dễ hiểu, không phải tiêu chuẩn chính thức.')
table(s,[('Mức','Drone làm được gì','Đồ án'),('1','Tự giữ thăng bằng và độ cao','Có, do FC'),('2','Tự giữ vị trí, không cần GPS','Có'),('3','Tự lập lộ trình từ sơ đồ, tự bay, chụp và về hạ cánh','Mục tiêu'),('4','Tự phát hiện và tránh vật cản','Không làm'),('5','Tự khám phá nơi chưa biết','Không làm')],.6,1.6,[1.2,8.0,2.9],.58,17,hl=3)
text(s,.6,5.4,12.1,1.5,[('*Người vẫn phải: ','dán thẻ và đo vị trí thẻ, nhập sơ đồ, kiểm tra lối đi trống, cầm tay điều khiển để giành quyền lái.'),('*Drone tự lo: ','lộ trình, vị trí của mình, và nhìn mục tiêu hay nhìn thẻ.')],17,gap=6)
# 5
s=slide('Gimbal ba trục hợp bài toán nhất, dù phức tạp nhất','Điểm là đánh giá ban đầu, cần tự chấm lại. Nếu tăng trọng số Đơn giản lên 30% (hai tiêu chí đầu còn 20%, chống rung còn 10%), gimbal 3 trục chỉ còn 3,0 điểm và đứng cuối. Khi bảo vệ phải giải thích được trọng số.')
table(s,[('Tiêu chí (5 là tốt nhất)','Trọng số','Cố định','Cố định, xoay drone','Hai camera cố định','Gimbal 2 trục','Gimbal 3 trục'),('Nhìn nhiều hướng','25%','1','3','3','4','5'),('Vừa quan sát vừa định vị','25%','2','2','4','3','4'),('Chống rung','15%','1','1','1','4','5'),('Đơn giản, ít rủi ro','15%','5','4','3','3','1'),('Nhẹ','10%','5','5','4','3','2'),('Rẻ','10%','5','5','4','3','2'),('Tổng','','2,65','3,00','3,15','3,40','3,55')],.6,1.55,[3.2,1.3,1.3,1.7,1.7,1.4,1.5],.48,15,hl=7)
text(s,.6,5.65,12.1,1.4,[('*Chênh lệch nhỏ và phụ thuộc trọng số. ','Nếu coi trọng đơn giản hơn, gimbal ba trục không còn đứng đầu.'),'Vì vậy phải đo thật để chứng minh, không chỉ dựa vào bảng điểm.'],17,gap=6)
# 6
s=slide('Thẻ mốc và MTF-01 là cách định vị rẻ và nhẹ','Giá LiDAR và D435i là ước lượng đã tra trước đó, cần kiểm tra lại khi viết báo cáo.')
table(s,[('Phương án','Điểm mạnh','Vì sao không chọn'),('GPS','Rẻ, phổ biến','Không tin cậy trong nhà'),('Chỉ MTF-01','Rẻ, nhẹ','Sai số tăng theo quãng đường'),('LiDAR 2D','Không cần dán thẻ','Thêm khoảng 2,5–2,8 triệu, vẫn cần camera'),('Camera chiều sâu D435i','Có bản đồ 3D','Thêm từ khoảng 15 triệu, cần máy mạnh hơn Pi 4'),('UWB','Không cần nhìn thấy mốc','Phải lắp trạm phát, vẫn cần camera'),('Thẻ mốc + MTF-01','Dùng luôn camera sẵn có','Được chọn. Đổi lại phải dán và đo thẻ trước')],.6,1.6,[3.3,3.6,5.2],.6,16,hl=6)
text(s,.6,6.1,12.1,.8,'MTF-01 giữ vị trí giữa hai lần thấy thẻ. Mỗi lần thấy thẻ, phần trôi được sửa lại.',17,MU)
# 7
s=slide('Pi quyết định, FC bay, mạch gimbal xoay camera','Mạch gimbal nối Pi bằng UART4 460800, nối FC bằng USART1 115200. FC và Pi nói chuyện bằng MAVLink.')
box(s,.6,2.0,2.5,1.2,['*Camera Module 3','chụp thẻ và mục tiêu'],16,line=GR); box(s,4.4,1.8,3.7,1.6,['*Raspberry Pi 4','Lập lộ trình, tính vị trí','Chọn hướng nhìn'],17,bg=GR,c=LT); box(s,9.5,1.8,3.2,1.6,['*FC H743, mua sẵn','Giữ thăng bằng, bay tới điểm'],17,bg=DK,c=LT)
box(s,4.4,4.6,3.7,1.6,['*Mạch gimbal STM32F405','Chống rung, xoay 3 motor','Đo góc bằng 3 AS5600'],17,bg=BL,c=LT); box(s,.6,4.8,2.5,1.2,['*Gimbal 3 trục','mang camera'],16,line=BL); box(s,9.5,4.8,3.2,1.2,['*MTF-01','độ trôi và độ cao'],16,line=DK)
arrow(s,(3.1,2.6),(4.4,2.6),GR); arrow(s,(8.1,2.6),(9.5,2.6),GR); text(s,8.05,1.85,1.5,.7,['vị trí,','điểm đến'],14,GR,True,AL.CENTER,gap=0); arrow(s,(5.6,3.4),(5.6,4.6),BL); text(s,3.75,3.8,1.75,.4,'góc cần nhìn',14,BL,True,AL.RIGHT); arrow(s,(6.9,4.6),(6.9,3.4),BL); text(s,7.05,3.8,1.8,.4,'góc thật đo được',14,BL,True)
arrow(s,(4.4,5.4),(3.1,5.4),BL); arrow(s,(11.1,4.8),(11.1,3.4),DK); text(s,.6,6.5,12.1,.5,'Khối xanh dương là phần cứng tự thiết kế. Nếu Pi treo, FC vẫn giữ thăng bằng.',16,MU)
# 8
s=slide('Từ ảnh thẻ, Pi tính ngược ra vị trí drone','Mô phỏng: khi coi ống kính đứng yên thì lệch 15,0 cm. Tính đủ ba khớp và dò góc thẻ kỹ hơn thì còn 8,4 cm. Khi gimbal xoay khoảng 65 độ, ống kính dời khoảng 3,5 cm so với công thức cũ.')
for k,(h,t,src) in enumerate((('Thẻ ở đâu?','Vị trí thẻ trong phòng, đo bằng thước một lần','Đo sẵn'),('Camera cách thẻ thế nào?','Tính từ kích thước và hình dạng thẻ trong ảnh','Pi 4'),('Gimbal đang xoay góc nào?','Đọc 3 khớp, đúng lúc chụp ảnh','AS5600'),('Drone ở đâu?','Ghép ba điều trên, gửi FC để sửa phần trôi','Pi 4 → FC'))):
    x=.6+k*3.1; last=k==3; box(s,x,1.6,2.8,2.3,[('*'+h),t],17,bg=GR if last else TINT,c=LT if last else DK); text(s,x,3.98,2.8,.4,src,15,GR if last else MU,True,AL.CENTER)
    if k<3: arrow(s,(x+2.8,2.75),(x+3.1,2.75),DK)
box(s,.6,4.75,5.9,1.9,['*Ống kính dời chỗ khi gimbal xoay','Bỏ qua điều này là sai. Tính đủ ba khớp và dò góc thẻ kỹ hơn: 15,0 cm giảm còn 8,4 cm (mô phỏng).'],17,line=GR,bg=LT,al=AL.LEFT); box(s,6.8,4.75,5.9,1.9,['*Góc gimbal sai 1°','Vị trí lệch khoảng 3,5 cm khi thẻ cách 2 m. Vì vậy phải calib encoder, và ảnh với góc phải cùng thời điểm.'],17,line=RD,bg=LT,al=AL.LEFT)
# 9
s=slide('Luật nhìn: lệch quá 10 cm thì quay lại nhìn thẻ','Các ngưỡng là đề xuất ban đầu. Mô phỏng đang dùng ngưỡng 10 cm; phần mất thẻ 3 giây và 10 giây chưa mô phỏng.')
box(s,.6,1.9,2.7,1.5,['*Bay tới điểm','MTF-01 giữ vị trí'],17); box(s,4.0,1.9,3.0,1.5,['*Có thể đang lệch','quá 10 cm?'],17,bg=DK,c=LT); box(s,7.9,1.9,2.2,1.5,['*Chụp','mục tiêu'],17,bg=GR,c=LT); box(s,10.8,1.9,1.9,1.5,['*Điểm','tiếp theo'],17); box(s,4.0,4.4,3.0,1.3,['*Nhìn lại thẻ','sửa vị trí'],17,bg=BL,c=LT)
arrow(s,(3.3,2.65),(4.0,2.65)); arrow(s,(7.0,2.65),(7.9,2.65),GR); text(s,6.95,2.15,1.0,.4,'không',14,GR,True,AL.CENTER); arrow(s,(10.1,2.65),(10.8,2.65)); arrow(s,(5.0,3.4),(5.0,4.4),BL); text(s,4.2,3.7,.7,.4,'có',14,BL,True,AL.RIGHT); arrow(s,(6.0,4.4),(6.0,3.4),BL); text(s,6.15,3.7,1.6,.4,'xong',14,BL,True)
text(s,7.9,4.3,4.8,1.6,['*Khi mất thẻ (đề xuất, chưa mô phỏng)','Quá 3 giây: đứng yên, quét tìm','Quá 10 giây: hạ cánh'],17); text(s,.6,6.2,12.1,.8,'Trong báo cáo, so luật này với cách nhìn thẻ theo lịch cố định, ví dụ cứ 4 ảnh nhìn một lần.',17,MU)
# 10
s=slide('Có hai cách để drone biết điểm xuất phát','Cách 1 dùng trước để dễ lặp lại thí nghiệm. Cách 2 thể hiện rõ ích lợi của gimbal, và thử được khi chưa bay.')
for x,c,i,h,k in((.6,1,190,'Cách 1: bãi đáp cố định',DK),(6.87,2,130,'Cách 2: đặt tự do, gimbal tìm thẻ',GR)): pic(s,F(c,'main',i),x,1.45,4.6,h); 
table(s,[('','Cách 1','Cách 2'),('Cách đặt','Đúng một chỗ, đúng hướng mũi','Chỗ phẳng bất kỳ, phía trên trống'),('Biết vị trí nhờ','Nhập sẵn','Gimbal quét thẻ, Pi tự tính từ ảnh'),('Nếu sai','Đặt lệch thì bay lệch lúc đầu','Không thấy thẻ: bay thẳng lên, xoay thân để tìm'),('Dùng khi','Mới thử, cần lặp lại giống nhau','Dùng thật, đổi chỗ thường xuyên')],.6,4.55,[2.1,5.0,5.0],.5,16)
text(s,5.3,1.45,1.45,2.0,['*Cách 1','Bãi đáp cố định'],16,DK); text(s,11.57,1.45,1.13,2.0,['*Cách 2','Đặt tự do'],16,GR)
def video(t,v,b,cap,note): 
    s=slide(t,note); s.shapes.add_movie(v,I(1.9),I(1.4),I(9.53),I(5.36),poster_frame_image=b,mime_type='video/mp4'); text(s,1.9,6.85,9.5,.4,cap,14,MU,al=AL.CENTER)
# 11
video('Cách 1: cất cánh từ bãi đáp, kiểm 240 ô',V1,B1,'Bấm để phát, 77 giây. Mỗi lối bay hai lượt, ở 1,5 m và 3,45 m.','20 điểm dừng, 60 ảnh, 204 giây bay trong mô phỏng. Kết quả 234 đúng, 4 trống, 2 sai chỗ, khớp với dữ liệu đặt sẵn.')
# 12
s=slide('Cách 2: không thấy thẻ thì bay lên và xoay thân','Đây là tình huống B, drone đặt quay lưng vào thẻ. Tình huống A: thấy thẻ ngay dưới đất thì tính vị trí trước, nhưng vẫn phải bay lên mới xoay được mũi. Gimbal chỉ quét ±60 độ, còn cơ khí cho phép ±90 độ. Đề xuất an toàn, chưa mô phỏng: xoay đủ một vòng mà vẫn không thấy thẻ thì hạ cánh tại chỗ. Khi bay lên lúc chưa biết vị trí, phía trên drone phải trống.')
for k,(i,h,t) in enumerate(((340,'1. Quét dưới đất','Gimbal quét trong ±60°, không thấy thẻ'),(440,'2. Bay thẳng lên','MTF-01 giữ chỗ, không bay ngang'),(520,'3. Quét trên không','Vẫn không thấy thẻ'),(640,'4. Giữ gimbal, xoay thân','Tới khi camera gặp thẻ'),(750,'5. Thấy thẻ, tính vị trí','Lệch 6,1 cm so với thật'),(900,'6. Nối vào lộ trình','Bắt đầu từ lối gần nhất'))):
    x,y=.6+(k%3)*4.12,1.5+(k//3)*2.85; pic(s,F(2,'main',i),x,y,3.45,h); text(s,x,y+1.98,3.86,.75,['*'+h,t],15,gap=0)
# 13
video('Cách 2: đặt tự do, vẫn kiểm đủ 240 ô',V2,B2,'Bấm để phát, 80 giây. Tình huống A: thấy thẻ dưới đất. Tình huống B: phải bay lên, xoay thân.','Tình huống A lệch 8,2 cm, tình huống B lệch 6,1 cm. Chỉ bước đặt drone dùng vị trí tính từ ảnh. Chuyến bay sau đó vẫn chạy theo vị trí đúng trong mô phỏng.')
# 14
s=slide('Bay lên rồi xoay thân giúp hầu như luôn thấy thẻ','Trong đó thêm bay lên và quét gimbal, chưa xoay thân: 46% trước kệ, 53% trong lối đi. Phần 8% không thấy là do quá xa, quá chếch hoặc bị kệ che. 2000 lần đặt mỗi khu vực, chỉ tính hình học. Camera khóa thẳng thấp một phần vì thẻ treo cao 2,1 m mà drone nằm dưới đất. Khi thí nghiệm nên so thêm camera gắn chếch lên.')
d=CategoryChartData(); d.categories=['Trước kệ hàng','Trong lối đi']; d.add_series('Camera khóa thẳng, dưới đất',(4,1)); d.add_series('Gimbal quét dưới đất',(43,39)); d.add_series('Bay lên, xoay thân',(92,100)); g=s.shapes.add_chart(CT.COLUMN_CLUSTERED,I(.6),I(1.95),I(6.2),I(4.0),d); c=g.chart; c.has_title=False; c.has_legend=True; c.legend.include_in_layout=False; from pptx.enum.chart import XL_LEGEND_POSITION as LG; c.legend.position=LG.BOTTOM; c.font.size=Pt(13); c.font.name='+mn-lt'; c.value_axis.visible=False; c.value_axis.has_major_gridlines=False; c.value_axis.minimum_scale=0; p=c.plots[0]; p.gap_width=60; p.overlap=-5; p.has_data_labels=True; p.data_labels.number_format='0"%"'; p.data_labels.number_format_is_linked=False; p.data_labels.position=LP.OUTSIDE_END; p.data_labels.font.size=Pt(18); p.data_labels.font.bold=True
for q,k in zip(p.series,(RD,BL,GR)): q.format.fill.solid(); color(q.format.fill.fore_color,k)
text(s,.6,1.5,6.2,.45,'Tỷ lệ tìm thấy ít nhất một thẻ, đặt drone ngẫu nhiên',16,b=True)
text(s,7.2,1.5,5.5,.45,'Mục tiêu thiết kế rút ra từ mô phỏng kho',16,b=True); table(s,[('Đại lượng','Vẫn ổn','Bắt đầu sai'),('Camera xoay lúc chụp','0,4°','0,54°'),('Drone lệch ngang','20 cm','25 cm')],7.2,2.0,[2.6,1.4,1.5],.52,16)
text(s,7.2,3.85,5.5,2.2,['*Lưu ý','Dưới đất, riêng gimbal chỉ thấy thẻ khoảng 40% số lần. Drone vẫn phải bay lên mới xoay thân được.','Camera khóa thẳng thiệt vì thẻ treo cao 2,1 m. Cần so thêm camera gắn chếch lên.'],16,gap=6)
text(s,.6,6.3,12.1,.7,('*Chưa phải kết quả đo thật. ','Ảnh dựng không rung, không nhòe, không méo ống kính.'),16,RD)
# 15
s=slide('Kiểm kê kho là bài thử nghiệm cho gimbal','Thời gian người quét là giả định: 10 giây mỗi ô ở kệ thấp; 30 giây mỗi ô và hai người ở kệ cao. Drone tính 350 ô cho 5 phút bay mỗi pin theo mô phỏng. Nên bấm giờ thật trước khi đưa vào báo cáo.')
table(s,[('Loại kho','Cách hợp lý nhất','Cần drone?'),('Kệ thấp, vài trăm ô','Người cầm máy quét','Không'),('Kệ cao, ít ô, vài tháng đếm một lần','Người đứng trên xe nâng','Không'),('Kệ cao, hàng nghìn ô, đếm hàng tuần','Drone, hoặc camera gắn xe nâng','Đáng cân nhắc'),('Kho tự động','Phần mềm đã biết hàng ở đâu','Không')],.6,1.6,[5.0,4.7,2.4],.58,17,hl=3)
text(s,.6,4.85,5.8,2.1,['*Vì sao chọn làm bài thử','Có đáp án đúng, sai rõ ràng','Mục tiêu nằm ở nhiều hướng và nhiều độ cao','Dễ dựng mô hình thu nhỏ'],17); text(s,6.9,4.85,5.8,2.1,['*Hướng mở rộng','Kiểm tra đồng hồ, van, đường ống, máng cáp trên cao','Chỉ cần đổi sơ đồ và danh sách mục tiêu, nhưng nhận dạng khó hơn'],17)
# 16
s=slide('Năm thí nghiệm, bốn thí nghiệm không cần bay','Lặp mỗi thí nghiệm ít nhất 10 lần, ghi trung bình và độ lệch chuẩn. Đo vị trí bằng điểm chuẩn trên sàn, không dùng encoder để tự chấm chính nó.')
table(s,[('Thí nghiệm','So sánh','Số liệu','Cần bay?'),('1. Điều khiển gimbal','PID và PID có bù từ con quay','Sai số góc, thời gian đáp ứng','Không'),('2. Chống rung ảnh','Tắt và bật gimbal','Độ nhòe, tỷ lệ đọc mã','Không'),('3. Định vị','Chỉ MTF-01, chỉ thẻ, kết hợp','Sai số vị trí (cm)','Cầm tay'),('4. Chọn hướng nhìn','Khóa cứng, theo lịch, chủ động','% thấy thẻ, số mục tiêu','Cầm tay'),('5. Cả hệ thống','Khóa cứng, xoay thân, gimbal','Đúng, sót, thời gian','Có')],.6,1.55,[3.1,4.0,3.5,1.5],.6,16,hl=4)
text(s,.6,5.45,12.1,1.5,[('*Phải so cả với cách xoay cả thân drone. ','Đây là câu hội đồng dễ hỏi nhất.'),('*Khóa gimbal nhìn thẳng ','là có ngay camera cố định để so, không cần thêm phần cứng.')],17,gap=6)
# 17
s=slide('Phần mới cần mua khoảng 3,2–5,4 triệu đồng','Gimbal lấy từ README_GIMBAL.md. MTF-01 quy đổi 26.000 đ/USD. Giá in thẻ là ước lượng.')
table(s,[('Hạng mục','Vai trò','Chi phí'),('Gimbal 3 trục và mạch STM32F405','Xoay và giữ camera','1,5–3,5 triệu'),('Camera Module 3 bản thường','Đọc thẻ, chụp mục tiêu','~950 nghìn'),('MTF-01','Độ trôi và độ cao','~670–860 nghìn'),('Thẻ AprilTag','Mốc vị trí','~100 nghìn (ước lượng)'),('Raspberry Pi 4','Lập lộ trình, tính vị trí','Mượn'),('ArduPilot, thư viện AprilTag','Lái drone, đọc thẻ','Miễn phí')],.6,1.6,[5.6,3.6,2.9],.58,16)
text(s,.6,5.95,12.1,1.1,'Chưa gồm khung, FC, ESC, motor, pin và tay điều khiển.',17,MU)
# 18
s=slide('Làm từng bước, dừng ở đâu cũng có kết quả','Chỉ dùng chữ tự hành khi đạt bước 6. Nếu dừng sớm hơn, đổi tên đề tài thành: Thiết kế gimbal ba trục chủ động hỗ trợ định vị và quan sát cho drone trong nhà.')
for k,(h,t,c) in enumerate((('1. Camera đọc thẻ','Pi 4 và Module 3 đặt trên bàn. Calib camera, đo sai số.',GR),('2. Gimbal một trục','Quay motor, đọc AS5600, chỉnh bộ điều khiển.',GR),('3. Gimbal đủ ba trục','Thí nghiệm 1 và 2.',BL),('4. Cầm tay trong phòng','Thí nghiệm 3 và 4, thử cả hai cách đặt.',BL),('5. Drone giữ vị trí','FC mua sẵn, MTF-01, rồi thêm vị trí từ thẻ.',DK),('6. Bay hết lộ trình','Cách 1 trước, cách 2 sau. Thí nghiệm 5.',DK))):
    x,y=.6+(k%3)*4.12,1.6+(k//3)*2.1; box(s,x,y,3.86,1.8,['*'+h,t],17,bg=c,c=LT,al=AL.LEFT)
text(s,.6,5.95,12.1,1.1,[('*Bắt buộc: ','bước 1–3.   Nên có: bước 4.   Làm được thì tốt: bước 5–6.'),('*Giới hạn: ','chưa tránh vật cản, cần dán thẻ trước, luôn có người giám sát.')],17,gap=6)
P.core_properties.title='Gimbal ba trục cho drone tự hành trong nhà'; P.core_properties.author=''; P.save(OUT); print('ok',len(P.slides))
