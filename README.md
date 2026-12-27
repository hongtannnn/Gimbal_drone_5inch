# Gimbal camera 3 trục cho drone 5 inch

Gimbal 3 trục (yaw, roll, pitch) tự thiết kế, treo dưới mũi khung **GEPRC MK4 5 inch**, giữ cho **Raspberry Pi Camera Module 3** luôn thẳng khi drone nghiêng. Gimbal còn chủ động xoay camera để **tìm thẻ mốc AprilTag**, giúp drone biết vị trí khi bay trong nhà không có GPS.

Dự án gồm phần cơ khí, mạch điều khiển STM32F405 và mô phỏng một nhiệm vụ kiểm kê kho.

*A 3-axis camera gimbal for a 5-inch drone: mechanical design (Fusion), STM32F405 + DRV8313 controller board (KiCad), and Blender simulations, including GPS-free indoor navigation with AprilTags for a warehouse inventory task. Work in progress.*

![Drone 5 inch gắn gimbal 3 trục](docs/images/tong_the.jpg)

> **Trạng thái: đang thiết kế, chưa có phần cứng.** Các số liệu dưới đây lấy từ bản vẽ và mô phỏng, chưa đo trên gimbal thật.

## Mục tiêu

Trong nhà không có GPS, drone phải nhìn thẻ mốc để biết mình ở đâu. Nhưng cùng một camera cũng phải nhìn vào hàng hóa cần chụp. Dự án tìm hiểu cách dùng gimbal để **một camera làm được cả hai việc**, gồm ba phần:

1. **Điều khiển gimbal:** giữ camera ổn định khi drone nghiêng.
2. **Định vị qua gimbal:** tính vị trí drone từ ảnh thẻ mốc và góc ba trục.
3. **Chọn hướng nhìn:** quyết định lúc nào nhìn mục tiêu, lúc nào quay lại nhìn thẻ.

Kiểm kê kho là bài toán dùng để thử, không phải giới hạn ứng dụng.

## Video chuyển động gimbal

[![Mô phỏng gimbal khi drone bay](docs/images/demo.gif)](docs/demo_gimbal.mp4)

▶️ **[Xem video đầy đủ, 28 giây](docs/demo_gimbal.mp4)**

Hai khung hình bên phải so sánh **camera trên gimbal** với **camera gắn cứng vào drone**. Video lần lượt cho thấy drone cất cánh, bay tới, bay ngang, đứng yên quét nhiều góc, rồi bay ngang trong khi camera khóa vào mục tiêu.

Độ nghiêng của drone tính từ gia tốc, góc 3 motor tính bằng động học ngược. Mô phỏng giả định gimbal phản hồi tức thời, nên **không dùng để đánh giá sai số ổn định**.

## Mô phỏng kiểm kê kho

Kho mô phỏng có 4 kệ, 5 tầng, **240 vị trí hàng** và 6 thẻ mốc. Người dùng nhập sơ đồ kho, chương trình tự tính điểm dừng, đường bay và góc gimbal. Không cần lái drone đi trước để dạy đường.

| Cách 1: cất cánh từ bãi cố định | Cách 2: đặt drone ở đâu cũng được |
|---|---|
| [![Cách 1](docs/images/kiem_kho_cach_1.jpg)](docs/kiem_kho_cach_1.mp4) | [![Cách 2](docs/images/kiem_kho_cach_2.jpg)](docs/kiem_kho_cach_2.mp4) |
| ▶️ [Xem video, 77 giây](docs/kiem_kho_cach_1.mp4) | ▶️ [Xem video, 80 giây](docs/kiem_kho_cach_2.mp4) |

**Cách 2 tìm vị trí ban đầu như sau:**

```mermaid
flowchart TD
    A[Đặt drone dưới đất] --> B[Gimbal quét ±60°]
    B -- thấy thẻ --> C[Tính vị trí từ ảnh thẻ]
    C --> D[Bay lên tại chỗ]
    B -- không thấy --> E[Bay thẳng lên, quét lại]
    E -- thấy thẻ --> F[Tính vị trí]
    E -- không thấy --> G[Giữ gimbal, xoay thân drone]
    G -- thấy thẻ --> F
    D --> H[Xoay mũi, nối vào lộ trình]
    F --> H
```

### Kết quả trong mô phỏng

| Phép thử | Kết quả |
|---|---|
| Kiểm kê 240 vị trí (cả hai cách) | 234 đúng, 4 trống, 2 sai chỗ, khớp với dữ liệu đặt trước |
| Số điểm dừng, số ảnh | 20 điểm, 60 ảnh |
| Thời gian bay, cách 1 | 204 giây |
| Sai số vị trí ban đầu tính từ ảnh thẻ, cách 2 | 6–8 cm (2 lần đặt) |
| Vị trí ngang lệch bao nhiêu thì gán nhầm ô | Tới 20 cm vẫn đúng, từ 25 cm bắt đầu sai |

**Tỷ lệ tìm được thẻ khi đặt drone ngẫu nhiên**, 2.000 lần cho mỗi khu vực, tính bằng hình học:

| Cách tìm | Trước kệ | Trong lối đi |
|---|---|---|
| Camera khóa thẳng, dưới đất | 4% | 1% |
| Gimbal quét, dưới đất | 43% | 39% |
| Thêm bay lên rồi quét lại | 46% | 53% |
| Thêm xoay thân drone | **92%** | **100%** |

### Giới hạn của mô phỏng

- Mã được đọc bằng bộ nhận dạng AprilTag của OpenCV, nhưng trên **ảnh dựng 3D**, chưa có rung, nhòe và thiếu sáng như thật.
- Sau khi cất cánh, drone bay theo vị trí đúng trong mô phỏng. Sai số định vị trên đường bay chỉ là ước lượng từ mức nhiễu giả định.
- Khi chụp kệ, gimbal đang xoay tới đúng giới hạn ±90°. Bản thật nên chừa khoảng dự phòng.
- Drone chỉ bay theo sơ đồ đã biết, **chưa có tránh vật cản**.

## Thiết kế cơ khí

![Gimbal nhìn gần](docs/images/gimbal_can_canh.jpg)

| Thông số | Giá trị |
|---|---|
| Yaw | ±90° |
| Roll | ±20° |
| Pitch | từ −90° (nhìn thẳng xuống) đến +30° |
| Khối lượng gimbal | khoảng 147 g (ước tính từ bản vẽ) |
| Điểm thấp nhất | 89 mm dưới tấm đáy của khung |
| Giảm chấn | 4 bi cao su giữa hai tấm treo |

Ống kính nằm đúng mặt phẳng giữa của drone khi yaw = 0°. Vị trí các trục được chọn để cụm camera gần cân bằng mà không cần đối trọng.

**Ba trục xoay** (cáp camera được ẩn để dễ nhìn):

![Vị trí 0, yaw 50 độ, roll 18 độ, pitch -60 độ](docs/images/ba_truc.jpg)

**Mặt trước và mặt bên:**

![Mặt trước và mặt bên](docs/images/mat_truoc_ben.jpg)

<details>
<summary><b>Nhìn từ trên</b></summary>

![Nhìn từ trên](docs/images/mat_tren.jpg)

</details>

Khối màu xanh dương dưới Raspberry Pi là mạch gimbal và MTF-01. Hai phần này mới là khối giữ chỗ, chưa phải mô hình thật.

## Linh kiện chính

| Phần | Linh kiện |
|---|---|
| Khung | GEPRC MK4 5 inch |
| Camera | Raspberry Pi Camera Module 3 (bản thường) |
| Motor gimbal | 3 × 2204 260KV |
| Encoder | 3 × AS5600 |
| IMU gắn sau camera | ICM-42688-P |
| Mạch gimbal | STM32F405RGT6 + 3 × DRV8313 |
| Máy tính nhúng | Raspberry Pi 4 |
| Cảm biến giữ vị trí | MTF-01 (optical flow và đo khoảng cách) |
| Mạch bay | Tự thiết kế, STM32H743 |
| Cánh | HQProp 5131, 3 lá |

**Chi phí ước tính cho 1 bộ gimbal: khoảng 1,5–3,5 triệu đồng**, chưa gồm camera và Raspberry Pi. Xem [bảng chi phí chi tiết](README_GIMBAL.md#1-chi-phí-1-bộ-gimbal).

## Mạch điều khiển gimbal

Bo **36 × 36 mm, 4 lớp**, lỗ M3 cách nhau 30,5 mm, nguồn vào pin 4S.

```mermaid
flowchart LR
    BAT[Pin 4S] --> PROT[Cầu chì, chống ngược cực, TVS]
    PROT --> DRV[3 × DRV8313]
    PROT --> PWR[Buck 5 V → LDO 3,3 V]
    PWR --> MCU[STM32F405RGT6]
    IMU[ICM-42688-P] -- SPI --> MCU
    ENC[3 × AS5600] -- 3 bus I2C --> MCU
    FC[Mạch bay] <-- UART --> MCU
    PI[Raspberry Pi 4] <-- UART --> MCU
    MCU -- 9 PWM --> DRV
    DRV -- dòng điện --> MCU
    DRV --> MOT[Motor yaw, roll, pitch]
```

| Mặt dưới (F): driver, nguồn, pad motor | Mặt trên (B): MCU, nguồn 5 V và 3,3 V, cảm biến |
|---|---|
| ![Bố trí mặt F](docs/images/mach_mat_F.png) | ![Bố trí mặt B](docs/images/mach_mat_B.png) |

Đây là bố trí tham khảo, **chưa có sơ đồ nguyên lý và chưa đi dây**. File [bo_tri_tham_khao.kicad_pcb](mach_gimbal/bo_tri_tham_khao.kicad_pcb) không dùng để đặt mạch.

Phân chân, danh sách linh kiện, footprint và quy tắc đi dây nằm trong [README_GIMBAL.md](README_GIMBAL.md).

## Tiến độ

- [x] Thiết kế cơ khí 3 trục, kiểm tra va chạm trên bản vẽ
- [x] Chọn linh kiện và ước tính chi phí
- [x] Phân chân STM32F405, bố trí linh kiện trên bo
- [x] Cấu hình CubeMX, code khởi tạo ngoại vi (đã biên dịch, chưa chạy trên chip)
- [x] Mô phỏng chuyển động gimbal
- [x] Mô phỏng kiểm kê kho: tự lập lộ trình, tìm thẻ mốc, đọc mã hàng
- [ ] Sơ đồ nguyên lý và đi dây PCB
- [ ] Driver AS5600, ICM-42688-P và điều khiển motor (FOC)
- [ ] In 3D, lắp ráp và cân chỉnh
- [ ] Đo sai số ổn định trên phần cứng thật
- [ ] Tích hợp với mạch bay và Raspberry Pi
- [ ] So sánh camera cố định và gimbal chủ động bằng thực nghiệm

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| [fusion/](fusion/) | Script Python dựng gimbal và cánh trong Autodesk Fusion |
| [mach_gimbal/](mach_gimbal/) | Bố trí linh kiện mạch gimbal cho KiCad 10 |
| [gimbal_5inch_mcu/](gimbal_5inch_mcu/) | Dự án STM32CubeMX cho STM32F405RGT6 |
| [video/](video/) | Cảnh Blender và script tạo video chuyển động gimbal |
| [trinh_bay/](trinh_bay/) | Mô phỏng kiểm kê kho, slide đồ án và video đầy đủ |
| [STL/](STL/) | Mô hình 3D của khung, motor, camera, Pi và cảm biến |
| [docs/](docs/) | Ảnh và video dùng trong README |

| Tài liệu | Nội dung |
|---|---|
| [README_GIMBAL.md](README_GIMBAL.md) | Chi phí và thiết kế mạch gimbal |
| [trinh_bay/README.md](trinh_bay/README.md) | Danh sách slide, video và script mô phỏng |
| [README_FC_H743_DESIGN.md](README_FC_H743_DESIGN.md) | Thiết kế mạch bay STM32H743 |
| [README_LAYOUT.md](README_LAYOUT.md) | Bố trí PCB mạch bay |
| [README_PACKAGES.md](README_PACKAGES.md) | Đóng gói linh kiện mạch bay |

## Sử dụng

**Cơ khí:** trong Fusion, mở một thiết kế đã có khung GEPRC MK4 5 inch, rồi vào *Utilities > Add-Ins > Scripts and Add-Ins* và chạy [gimbal3_build.py](fusion/gimbal3_build.py). Kích thước chỉnh trong *Change Parameters*, các tham số bắt đầu bằng `g3_`. Script [canh_5131.py](fusion/canh_5131.py) vẽ cánh lên 4 motor. Chạy lại script sẽ xóa và vẽ lại các cụm cũ cùng tên.

**Firmware:** mở [gimbal_5inch_mcu.ioc](gimbal_5inch_mcu/gimbal_5inch_mcu.ioc) bằng STM32CubeMX, hoặc import thư mục `gimbal_5inch_mcu` vào STM32CubeIDE.

**Tạo lại video gimbal:** cần Blender 5.3, Python có `numpy`, `opencv-python`, `Pillow`, và Windows. Bước ghép dùng `ffmpeg` đi kèm CapCut nếu có, nếu không thì dùng bộ mã hóa của Windows.

```bash
cd video
python bay.py                 # kiểm tra kịch bản bay và giới hạn góc
blender -b --python 2_dung_canh.py -- main   ./anh 0 839 1
blender -b --python 2_dung_canh.py -- gimbal ./anh 0 839 1
blender -b --python 2_dung_canh.py -- cung   ./anh 0 839 1
python 3_ghep_video.py ./anh gimbal_hoat_dong.mp4
```

Quãng đường, thời gian bay và góc quét chỉnh trong [bay.py](video/bay.py).

**Mô phỏng kho:** dùng cùng các công cụ trên. Đặt biến môi trường `KHO_CACH` là `1` hoặc `2` để chọn cách. Ví dụ với Git Bash:

```bash
cd trinh_bay/kiem_kho
export KHO_CACH=1
python kho.py                 # tính lộ trình, in số khung hình (cách 1: 1649, cách 2: 1735)
python thu_dat.py             # thử đặt drone ngẫu nhiên, không cần Blender
blender -b --python canh_kho.py -- main   ./anh 0 1648 1
blender -b --python canh_kho.py -- gimbal ./anh 0 1648 2
python ghep_kho.py ./anh kiem_ke_kho.mp4
```

Với cách 2, đổi khung cuối thành `1734` và bước của `gimbal` thành `1`. Số kệ, khoang, tầng và vị trí thẻ chỉnh ở đầu [kho.py](trinh_bay/kiem_kho/kho.py).

## Ghi nhận

Mô hình 3D của khung, motor, Raspberry Pi, camera và cảm biến trong `STL/` thuộc về tác giả gốc của từng mô hình. Thư viện CMSIS và STM32 HAL giữ nguyên giấy phép của ARM và STMicroelectronics.
