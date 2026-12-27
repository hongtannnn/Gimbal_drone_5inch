# Drone bay trong nhà nhờ camera trên gimbal

| File | Nội dung |
|---|---|
| [slide_do_an.pptx](slide_do_an.pptx) | **Slide đồ án mới**: nghiên cứu, so sánh phương án, cách 1 và cách 2, thí nghiệm. Tạo bằng [ma_nguon/tao_slide_do_an.py](ma_nguon/tao_slide_do_an.py) |
| [van_hanh_he_thong.pptx](van_hanh_he_thong.pptx) | Slide cũ, kịch bản bay trong phòng |
| [van_hanh_he_thong.mp4](van_hanh_he_thong.mp4) | Video mô phỏng một chuyến bay |
| [ma_nguon/mo_phong.py](ma_nguon/mo_phong.py) | Đường bay, luật chọn thẻ, mô hình sai số. Chạy trực tiếp để xem số liệu |
| [ma_nguon/dung_canh.py](ma_nguon/dung_canh.py) | Dựng cảnh trong Blender, dùng lại mô hình ở [video/](../video/) |
| [ma_nguon/ghep_video.py](ma_nguon/ghep_video.py) | Ghép các khung hình, bản đồ và biểu đồ |
| [ma_nguon/tao_slide.py](ma_nguon/tao_slide.py) | Tạo file slide (cần `pip install python-pptx`) |

**Lưu ý:** mức nhiễu trong mô phỏng là giả định, chưa tính ảnh mờ do rung và độ trễ. Không dùng các con số này làm kết quả đo trong báo cáo.

## Kiểm kê kho

| File | Nội dung |
|---|---|
| [kiem_ke_kho.mp4](kiem_ke_kho.mp4) | Cách 1, bãi đáp cố định. Video drone kiểm kê kho 240 vị trí, kệ 5 tầng (nhãn cao nhất 3,9 m), hàng xếp bằng xe nâng người lấy hàng |
| [kiem_ke_kho_cach_2.mp4](kiem_ke_kho_cach_2.mp4) | Cách 2, đặt drone ở đâu cũng được: gimbal quét ±60° tìm thẻ; không thấy thì drone bay lên, xoay thân để tìm; Pi tính vị trí rồi nối vào lộ trình |
| [kiem_kho/kho.py](kiem_kho/kho.py) | Sơ đồ kho và phần tự tính lộ trình. Đổi số kệ, khoang, tầng ở đầu file |
| [kiem_kho/canh_kho.py](kiem_kho/canh_kho.py) | Dựng kho trong Blender |
| [kiem_kho/ghep_kho.py](kiem_kho/ghep_kho.py) | Đọc mã trên ảnh camera, đối chiếu danh sách, ghép video |
| [kiem_kho/thu_nhoe.py](kiem_kho/thu_nhoe.py) | Thử độ nhòe ảnh làm hỏng việc đọc mã từ mức nào |
| [kiem_kho/thu_lech.py](kiem_kho/thu_lech.py) | Thử vị trí drone lệch bao nhiêu thì gán nhầm ô hàng |
| [kiem_kho/thu_dat.py](kiem_kho/thu_dat.py) | Đặt drone ngẫu nhiên, đếm tỷ lệ tìm được thẻ ở từng bước tìm |

Mã được đọc bằng bộ nhận dạng AprilTag của OpenCV trên ảnh dựng 3D. Vị trí drone khi tính ô hàng là vị trí đúng trong mô phỏng, chưa cộng sai số định vị. Thử riêng bằng `thu_lech.py`: lệch ngang đến 20 cm vẫn đúng hết, 25 cm bắt đầu sai. Phép thử này chưa tính sai góc camera.

Chọn cách bằng biến môi trường `KHO_CACH=1` hoặc `KHO_CACH=2` trước khi chạy `kho.py`, `canh_kho.py` và `ghep_kho.py`. Ở cách 2, vị trí hiện lúc đặt drone được tính từ ảnh thẻ và góc gimbal; chuyến bay sau đó vẫn chạy theo vị trí đúng trong mô phỏng.
