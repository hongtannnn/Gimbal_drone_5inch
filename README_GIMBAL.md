# Gimbal 3 trục: chi phí và thiết kế mạch điều khiển (STM32F405RGT6)

> Mở bằng **Ctrl + Shift + V**. Tài liệu liên quan: [mạch FC](README_FC_H743_DESIGN.md), [đóng gói của FC](README_PACKAGES.md).
> Cập nhật 25/12/2026. Tên footprint và kích thước lấy trực tiếp từ thư viện KiCad 10 trên máy.

## Mục lục
1. [Chi phí 1 bộ gimbal](#1-chi-phí-1-bộ-gimbal)
2. [Yêu cầu và giới hạn của bo](#2-yêu-cầu-và-giới-hạn-của-bo)
3. [Sơ đồ khối](#3-sơ-đồ-khối)
4. [Phân chân STM32F405RGT6](#4-phân-chân-stm32f405rgt6)
5. [Linh kiện chi tiết và đóng gói](#5-linh-kiện-chi-tiết-và-đóng-gói)
6. [Nối mạch từng khối](#6-nối-mạch-từng-khối)
7. [Đầu nối](#7-đầu-nối)
8. [Phân vùng và bố trí linh kiện](#8-phân-vùng-và-bố-trí-linh-kiện)
9. [Quy tắc đi dây](#9-quy-tắc-đi-dây)
10. [Vẽ trong KiCad](#10-vẽ-trong-kicad)
11. [Hàn và chạy lần đầu](#11-hàn-và-chạy-lần-đầu)
12. [Việc cần kiểm tra trước khi đặt hàng](#12-việc-cần-kiểm-tra-trước-khi-đặt-hàng)

---

## 1. Chi phí 1 bộ gimbal

Tính cho **1 gimbal hoàn chỉnh**. Raspberry Pi 4 đi mượn nên không tính. Drone, FC, ESC, pin và MTF-01 cũng không tính. Tỷ giá dùng để tính: **1 ¥ = 3.950 đ** (giá bán ngân hàng ngày 25/12/2026).

| Khoản | Thấp (VND) | Cao (VND) |
|---|---|---|
| A. Motor, cảm biến, dây, vít (¥177–304) | 700.000 | 1.200.000 |
| B. Linh kiện mạch gimbal (¥92–222) | 360.000 | 880.000 |
| C. PCB và stencil (¥20–150) | 80.000 | 590.000 |
| D. Ship Trung Quốc → Việt Nam, 1–1,5 kg [4] | 50.000 | 150.000 |
| E. In 3D, khoảng 75 g chi tiết, tính 150 g vì có lần in hỏng | 150.000 | 220.000 |
| Dự phòng 15% (hỏng, mua dư, phí thẻ) | 200.000 | 460.000 |
| **Tổng 1 bộ gimbal, chưa có camera** | **1.540.000** | **3.500.000** |
| F. Camera Module 3 bản thường, nếu không mượn được [5] | 950.000 | 950.000 |
| **Tổng có camera** | **2.490.000** | **4.450.000** |

**Nên chuẩn bị khoảng 2.520.000 đ** (mức giữa, chưa có camera).

> Taobao không cho tra giá tự động, nên phần lớn là **khoảng ước tính**, chưa phải báo giá. Cột "Cơ sở giá" ghi rõ dòng nào có nguồn. Khi mua, ghi giá thật vào bảng rồi cộng lại.

### A. Motor, cảm biến, dây, vít
| Hạng mục | SL | Từ khóa tìm trên Taobao | Thành tiền (¥) | Cơ sở giá |
|---|---|---|---|---|
| Motor gimbal 2204 260KV trục rỗng | 3 | `2204 260KV 云台电机 空心轴` | 84–120 | [1] |
| Mạch AS5600 lỗ cách 16 mm | 3 | `AS5600 磁编码器模块` | 15–24 | [1] |
| Nam châm Ø6 × 2,5 mm **từ hóa xuyên tâm** | 3 | `AS5600 径向磁铁 6x2.5` | 3–9 | ước tính |
| Mạch ICM-42688-P 20 × 15 mm, 8 chân | 1 | `ICM42688 模块` | 25–60 | ước tính |
| Bi cao su giảm chấn (gói) | 4 viên | `云台 减震球` | 5–10 | ước tính |
| Vít M2, M2.5, M3 các cỡ | 1 bộ | `内六角螺丝套装 M2 M2.5 M3` | 15–25 | ước tính |
| Dây silicone 28–30 AWG | 3–5 màu | `硅胶线 30AWG` | 10–20 | ước tính |
| Cáp JST-SH 1,0 mm bấm sẵn 4P/7P | 6 | `SH1.0 端子线 单头` | 10–18 | ước tính |
| Đầu XT30 | 1 cặp | `XT30 插头` | 5–8 | ước tính |
| Cáp CSI 15 chân, 30 cm, loại mềm | 1 | `树莓派 摄像头 排线 15P 30cm` | 5–10 | ước tính |
| **Cộng** | | | **177–304** | |

### B. Linh kiện mạch gimbal (cho 1 bo)
| Hạng mục | SL | Từ khóa tìm trên Taobao | Thành tiền (¥) | Cơ sở giá |
|---|---|---|---|---|
| STM32F405RGT6 | 1 | `STM32F405RGT6` | 18–43 | cận trên [2] |
| DRV8313PWPR | 3 | `DRV8313PWPR 原装` | 30–93 | cận trên [2] |
| INA180A1IDBVR | 3 | `INA180A1IDBVR` | 5–9 | ước tính |
| LMR16006XDDCR | 1 | `LMR16006XDDCR` | 3–5 | [2] |
| AP2112K-3.3TRG1 | 1 | `AP2112K-3.3` | 1–2 | [2] |
| AO4485 (SOP-8) | 1 | `AO4485 SOP-8` | 1–2 | [2] |
| SMAJ18A, B5819W, Zener 12 V | 1 bộ | tên từng mã | 2–4 | ước tính |
| Cầu chì, tụ 100 µF, cuộn cảm 22 µH, thạch anh 8 MHz | mỗi loại 1 | xem mục 5 | 4–8 | ước tính |
| Nút KMR221G, 3 LED 0603 | 1 bộ | `KMR221GLFS`, `0603 LED` | 2–4 | ước tính |
| Đế JST-SH: 4P × 5, 7P × 1 | 6 | `SM04B-SRSS-TB`, `SM07B-SRSS-TB` | 6–12 | [2] |
| Tụ, trở 0402–1206 (mua theo dây) | 1 bộ | `0402 电阻包`, `0402 电容包` | 20–40 | ước tính |
| **Cộng** | | | **92–222** | |

### C. PCB
| Hạng mục | SL | Từ khóa tìm trên Taobao | Thành tiền (¥) | Cơ sở giá |
|---|---|---|---|---|
| PCB 4 lớp 36 × 36 mm | 5 bo | đặt tại JLC (`嘉立创`) | 0–100 | [3] |
| Stencil 2 mặt | 1–2 | `SMT 钢网` | 20–50 | ước tính |
| **Cộng** | | | **20–150** | |

### Mua thêm để thử trước khi đặt PCB (không bắt buộc)
| Hạng mục | SL | Từ khóa tìm trên Taobao | Thành tiền (¥) | Cơ sở giá |
|---|---|---|---|---|
| Mạch SimpleFOC Mini (DRV8313) | 1 | `SimpleFOC Mini DRV8313` | 10–30 | ước tính |
| Bo STM32F405RGT6 | 1 | `STM32F405RGT6 核心板` | 25–60 | ước tính |
| ST-Link V2 | 1 | `ST-LINK V2` | 10–20 | ước tính |
| **Cộng** | | | **45–110** | |

Khoản này thêm khoảng 180.000–430.000 đ. Nó giúp thử motor và firmware một trục trước khi tốn tiền làm mạch.

### Khi đặt Taobao
- **Hỏi người bán vòng lỗ motor 2204 là 12 mm**, vít M2 ở cả hai mặt. Bản vẽ gimbal làm theo số này.
- **Nam châm AS5600 phải từ hóa xuyên tâm (径向)**. Loại dọc trục (轴向) nhìn giống hệt nhưng không đo góc được.
- **STM32F405 và DRV8313 giá rẻ bất thường** thường là hàng tháo máy hoặc hàng nhái. Nên mua dư 1 con mỗi loại.
- Mạch ICM-42688-P phải là loại **20 × 15 mm, 2 lỗ cách 15,5 mm**, đúng file 3D đang dùng.
- Gom một đợt cho đỡ phí ship. Pin LiPo khó gửi về, nên mua trong nước.

**Nguồn giá**
- [1] Giá niêm yết trên 1688: [motor 2204](https://tw.1688.com/item/-32323034C2EDB4EF.html) khoảng ¥28–40, [mạch AS5600](https://www.1688.com/ic/-35363030.html) khoảng ¥5. Taobao bán lẻ thường cao hơn.
- [2] LCSC, giá lẻ, quy đổi 1 USD ≈ ¥7: [STM32F405RGT6](https://www.lcsc.com/product-detail/C15742.html) 4,7–6,0 USD, [DRV8313PWPR](https://www.lcsc.com/product-detail/Motor-Driver-ICs_Texas-Instruments-DRV8313PWPR_C92482.html) 4,5 USD, [LMR16006XDDCR](https://www.lcsc.com/product-detail/C87080.html) 0,6 USD, [AP2112K](https://www.lcsc.com/product-detail/C51118.html) 0,17 USD, [AO4485](https://lcsc.com/product-detail/mosfets_jsmsemi-ao4485_C5183843.html) 0,2 USD, [SM04B-SRSS-TB](https://www.lcsc.com/product-detail/C160404.html) 0,2–0,3 USD.
- [3] [JLC](https://www.jlc.com/) có chương trình làm mẫu miễn phí nhưng giới hạn lượt và cần tài khoản Trung Quốc. Các mức giá 4 lớp cỡ dưới 5 cm tìm được chênh nhau nhiều, xem báo giá trên trang khi đặt.
- [4] Theo người dùng [diễn đàn VOZ](https://voz.vn/p/42953400/), phí gửi khoảng 25.000–80.000 đ/kg tùy đơn vị.
- [5] [Hshop](https://hshop.vn/raspberry-pi-camera-module-3-imx708-12mp-sensor-and-autofocus): 950.000 đ.

---

## 2. Yêu cầu và giới hạn của bo

| Thông số | Giá trị |
|---|---|
| Kích thước | **36 × 36 mm**, góc bo R2 |
| Lỗ bắt | 4 lỗ Ø3,2 (M3) cách nhau **30,5 × 30,5 mm** |
| Số lớp | **4 lớp**, dày 1,6 mm, đồng ngoài 1 oz |
| Điện vào | Pin 4S: 12–16,8 V |
| Tải | 3 motor 2204 260KV, tối đa khoảng 0,6 A mỗi motor theo trang bán |
| Tín hiệu | 1 IMU SPI, 3 AS5600 I2C, 2 UART |

**Vị trí trên drone** (theo bản vẽ Fusion): bo nằm dưới khay, dưới Pi 4.

| Mặt | Hướng | Giới hạn |
|---|---|---|
| **F (Top)** | Xuống đất | Chỗ cao nhất là tụ C1 7,7 mm, chưa vượt quá đáy của MTF-01 |
| **B (Bottom)** | Lên khay | Khe chỉ **4 mm**. Mọi linh kiện phải **thấp hơn 3,2 mm** |
| Cạnh trước | Phía gimbal | Thoáng, dành cho dây motor, cáp IMU, encoder |
| Cạnh trái, phải | | Thoáng |
| **Cạnh sau** | Phía MTF-01 | Thành khay chỉ cách bo **2,5 mm**. **Không đặt đầu cắm ở mặt B cạnh này** |

---

## 3. Sơ đồ khối

```
PIN 4S ─ J1 ─ F1 3A ─ Q1 (chống ngược cực) ─┬─ D1 TVS ─ C1 100µF ─► VM
                                            │                       ├─► U2 DRV8313 ─► motor ROLL
                                            │                       ├─► U3 DRV8313 ─► motor PITCH
                                            │                       └─► U4 DRV8313 ─► motor YAW
                                            └─► U8 LMR16006X ─ 5V ─► U9 AP2112K ─ 3V3 ─► MCU, encoder, IMU

IMU (SPI2) ─────────┐
AS5600 ×3 (I2C1/2/3)┤                          ┌─► 9 PWM + 3 EN ─► U2, U3, U4
FC (USART1) ────────┼─► U1 STM32F405RGT6 ──────┤
Pi 4 (UART4) ───────┤                          └─► LED, nSLEEP
Dòng ×3, VBAT, nhiệt┘ (ADC)
```

STM32F405 (168 MHz, có FPU) đủ cho 3 motor. Nó có **đúng 3 bus I2C**, nên mỗi AS5600 dùng một bus riêng. Điều này bắt buộc vì AS5600 có địa chỉ cố định 0x36.

---

## 4. Phân chân STM32F405RGT6

Số chân theo gói LQFP-64, đã đối chiếu với symbol `MCU_ST_STM32F4:STM32F405RGTx`.

| Chức năng | Tín hiệu | Chân MCU | Số chân | Ngoại vi |
|---|---|---|---|---|
| **Motor ROLL** (U2) | IN1 / IN2 / IN3 | PA0 / PA1 / PA2 | 14 / 15 / 16 | TIM5 CH1–3 (AF2) |
| | EN, nFAULT | PA3, PA4 | 17, 20 | GPIO |
| **Motor PITCH** (U3) | IN1 / IN2 / IN3 | PA7 / PB0 / PB1 | 23 / 26 / 27 | TIM3 CH2–4 (AF2) |
| | EN, nFAULT | PC5, PC4 | 25, 24 | GPIO |
| **Motor YAW** (U4) | IN1 / IN2 / IN3 | PC6 / PC7 / PC8 | 37 / 38 / 39 | TIM8 CH1–3 (AF3) |
| | EN, nFAULT | PB2, PC12 | 28, 53 | GPIO |
| 3 driver chung | nSLEEP + nRESET | PB5 | 57 | GPIO |
| **Encoder ROLL** (J5) | SCL, SDA | PB6, PB7 | 58, 59 | I2C1 (AF4) |
| **Encoder PITCH** (J6) | SCL, SDA | PB10, PB11 | 29, 30 | I2C2 (AF4) |
| **Encoder YAW** (J7) | SCL, SDA | PA8, PC9 | 41, 40 | I2C3 (AF4) |
| **IMU** (J8) | CS | PB12 | 33 | GPIO |
| | SCK / MISO / MOSI | PB13 / PB14 / PB15 | 34 / 35 / 36 | SPI2 (AF5) |
| | INT | PA5 | 21 | EXTI5 |
| **UART FC** (J9) | TX, RX | PA9, PA10 | 42, 43 | USART1 (AF7) |
| **UART Pi** (J10) | TX, RX | PC10, PC11 | 51, 52 | UART4 (AF8) |
| ADC | VBAT | PC0 | 8 | ADC123_IN10 |
| | Dòng ROLL / PITCH / YAW | PC1 / PC2 / PC3 | 9 / 10 / 11 | ADC123_IN11–13 |
| | Nhiệt độ | PA6 | 22 | ADC12_IN6 |
| LED | RUN, ERR | PB3, PB4 | 55, 56 | GPIO |
| SWD | SWDIO, SWCLK | PA13, PA14 | 46, 49 | |
| USB (pad) | DM, DP | PA11, PA12 | 44, 45 | OTG FS |
| Thạch anh | OSC_IN, OSC_OUT | PH0, PH1 | 5, 6 | 8 MHz |
| Khởi động | NRST, BOOT0 | | 7, 60 | |
| Nguồn | VDD | | 19, 32, 48, 64 | VBAT = chân 1, nối 3V3 |
| | VSS, VSSA | | 18, 63, 12 | |
| | VDDA | | 13 | Qua ferrite FB1 |
| | **VCAP_1, VCAP_2** | | **31, 47** | Tụ 2,2 µF xuống GND. **Không nối 3V3** |
| Còn trống | | PC13, PC14, PC15, PA15, PD2, PB8, PB9 | 2, 3, 4, 50, 54, 61, 62 | |

- **Không dùng TIM1 cho motor**, vì TIM1_CH1 nằm ở PA8, trùng với I2C3_SCL.
- **PB2 là BOOT1**. R16 kéo xuống GND vừa giữ motor tắt, vừa để vào được bootloader.
- Chân PWM nằm ở phía bo hướng về driver, nên dây ngắn và ít cắt nhau.
- PWM đề xuất: center-aligned **25 kHz**, có 1680 mức với TIM3/TIM5 (84 MHz) và 3360 mức với TIM8 (168 MHz). DRV8313 nhận tới 250 kHz.

### 4.1 Cấu hình CubeMX

Đã cấu hình sẵn trong [gimbal_5inch_mcu.ioc](gimbal_5inch_mcu/gimbal_5inch_mcu.ioc), kèm code khởi tạo. Tên chân trong code trùng bảng trên, ví dụ `ROLL_EN`, `IMU_CS`.

| Khối | Cấu hình |
|---|---|
| Clock | HSE 8 MHz → **168 MHz**; APB1 42 MHz, APB2 84 MHz |
| TIM5, TIM3, TIM8 | PWM 25 kHz, center-aligned; ARR = 1680, 1680, 3360; duty ban đầu 0 |
| TIM6 | Ngắt **2 kHz** cho vòng điều khiển |
| I2C1, I2C2, I2C3 | 400 kHz, có ngắt |
| SPI2 | Mode 3, **1,31 MHz** vì dây IMU dài, có DMA |
| ADC1 | Quét liên tục 5 kênh bằng DMA vòng, thứ tự: dòng ROLL, PITCH, YAW, VBAT, NTC |
| USART1 (FC) | 115200, DMA thu và phát |
| UART4 (Pi) | 460800, DMA thu, phát bằng ngắt |
| GPIO | EN, nSLEEP, LED mức thấp lúc khởi động; CS mức cao |

Ưu tiên ngắt: IMU (1) → encoder (2) → vòng điều khiển (3) → UART (6) → ADC (8).

- **Duty của YAW có thang gấp đôi** (0–3360), vì TIM8 chạy 168 MHz còn hai timer kia chạy 84 MHz.
- **Bộ đệm ADC nên dài 5 × 64 mẫu.** Một lượt quét chỉ mất khoảng 16 µs, đệm quá ngắn sẽ gây ngắt dồn dập.
- PA4 và PC4 dùng chung đường ngắt số 4, nên nFAULT được **đọc trong vòng 2 kHz**, không dùng ngắt.
- Code sinh ra **mới chỉ khởi tạo ngoại vi**, chưa có FOC, chưa đọc cảm biến.
- Khi viết code, chỉ viết giữa `USER CODE BEGIN` và `USER CODE END`, nếu không CubeMX sẽ xóa khi sinh lại.

---

## 5. Linh kiện chi tiết và đóng gói

Kích thước là **courtyard** của footprint, tức vùng chiếm chỗ (mm).

### 5.1 IC và bán dẫn
| Ref | Mã | Gói | Footprint KiCad | Courtyard | Vai trò |
|---|---|---|---|---|---|
| U1 | **STM32F405RGT6** | LQFP-64, 10×10, bước 0,5 | `Package_QFP:LQFP-64_10x10mm_P0.5mm` | 13,4 × 13,4 | Vi điều khiển |
| U2–U4 | **DRV8313PWPR** | HTSSOP-28 có pad nhiệt, bước 0,65 | `Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm_ThermalVias` | 8,1 × 10,3 | Driver 3 pha, 8–60 V |
| U5–U7 | **INA180A1IDBVR** (20 V/V) | SOT-23-5 | `Package_TO_SOT_SMD:SOT-23-5` | 4,2 × 3,5 | Khuếch đại dòng. **Loại A1**, bản B1 khác chân |
| U8 | **LMR16006XDDCR** (700 kHz) | SOT-23-6 mỏng (DDC) | `Package_TO_SOT_SMD:TSOT-23-6` | 4,2 × 3,5 | Buck 5 V, 60 V, 0,6 A |
| U9 | **AP2112K-3.3TRG1** | SOT-23-5 | `Package_TO_SOT_SMD:SOT-23-5` | 4,2 × 3,5 | LDO 3,3 V 600 mA, cùng loại với FC |
| Q1 | **AO4485** (P-MOS 40 V) | SOIC-8 | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | 7,4 × 5,4 | Chống ngược cực |
| D1 | **SMAJ18A** | SMA | `Diode_SMD:D_SMA` | 7,1 × 3,6 | TVS, chặn xung nguồn |
| D2 | **B5819W** (40 V 1 A) | SOD-123 | `Diode_SMD:D_SOD-123` | 4,8 × 2,4 | Diode của buck |
| D3 | Zener **12 V**, vd BZT52C12S | SOD-323 | `Diode_SMD:D_SOD-323` | 3,3 × 2,0 | Bảo vệ cực G của Q1 |

### 5.2 Thụ động
| Ref | Giá trị | Gói | Vai trò |
|---|---|---|---|
| C1 | **100 µF 35 V**, tụ hóa Ø6,3 × 7,7 | SMD | Tụ lớn cho VM |
| C101, C102 (201…, 301…) | 100 nF **50 V** X7R | 0603 | Mỗi chân VM của driver một con |
| C103… | 100 nF 25 V | 0402 | VCP xuống **VM** (không phải GND) |
| C104… | 10 nF **50 V** | 0402 | Giữa CPH và CPL |
| C105… | 10 µF **50 V** X5R/X7R | 1206 | Tụ VM riêng của mỗi driver |
| C106… | 470 nF 16 V | 0402 | Chân V3P3 của driver |
| C107… | 100 nF 16 V | 0402 | Nguồn INA180 |
| RS1–RS3 | **0,1 Ω 1 %**, 0,25 W trở lên | 0805 | Đo dòng motor |
| C2 | 4,7 µF **50 V** | 1206 | Đầu vào buck |
| C3, C4 | 22 µF 10 V | 0805 | Đầu ra 5 V |
| C5 | 100 nF 50 V | 0402 | Cboot của U8 |
| L1 | **22 µH**, Isat ≥ 0,9 A, 4 × 4 × 2 mm, vd SWPA4020S220MT | 4020 | Cuộn cảm buck |
| R5, R6 | 56 kΩ 1 %, 10 kΩ 1 % | 0402 | Đặt 5 V |
| C6, C7 | 10 µF 10 V | 0603 | Vào và ra LDO |
| C10–C13, C16 | 100 nF 16 V | 0402 | VBAT, VDD 64, 19, 32, 48 |
| C14, C15 | **2,2 µF** 10 V X7R | 0603 | VCAP_1, VCAP_2 |
| C17 | 10 µF 10 V | 0603 | Tụ lớn 3V3 của MCU |
| FB1, C18, C19 | 600 Ω @ 100 MHz, 1 µF, 100 nF | 0603, 0402 | Lọc VDDA |
| C20, R7 | 100 nF, 10 kΩ | 0402 | NRST, kéo BOOT0 xuống |
| Y1, C8, C9 | **8 MHz**, CL ≈ 10 pF; 2 × 12 pF | 3225, 0402 | Thạch anh |
| R8, R9, C21 | 100 kΩ, 18 kΩ, 100 nF | 0402 | Đo VBAT |
| R10–R12, C22–C24 | 100 Ω, 10 nF | 0402 | Lọc tín hiệu dòng |
| R13, RT1 | 10 kΩ, NTC 10 kΩ (B3950) | 0402 | Đo nhiệt, RT1 cạnh driver giữa |
| R14–R16 | 10 kΩ xuống GND | 0402 | EN của ROLL, PITCH, YAW |
| R17 | 10 kΩ xuống GND | 0402 | nSLEEP |
| R18–R20 | 10 kΩ lên 3V3 | 0402 | nFAULT của ROLL, PITCH, YAW |
| R21, R22 | 33 Ω | 0402 | Nối tiếp SCK, MOSI |
| R23 | 10 kΩ lên 3V3 | 0402 | CS của IMU |
| R24–R29 | 4,7 kΩ lên 3V3 | 0402 | SDA/SCL của 3 bus I2C |
| R30–R33 | 100 Ω | 0402 | Nối tiếp TX/RX của FC, Pi |
| R1 | 100 kΩ | 0402 | Cực G của Q1 |
| R2–R4 | 1 kΩ | 0402 | LED |

### 5.3 Cơ, đầu nối, khác
| Ref | Mã | Footprint KiCad | Courtyard |
|---|---|---|---|
| F1 | Cầu chì **3 A**, 63 V, 1206 | `Fuse:Fuse_1206_3216Metric` | 4,7 × 2,4 |
| J1A, J1B | Pad hàn dây 20 AWG | `Connector_Wire:SolderWirePad_1x01_SMD_2x4mm` | 2,6 × 4,6 |
| J2A–C, J3A–C, J4A–C | **Pad hàn** dây motor 1,5 × 3 mm, 3 pad mỗi motor | `Connector_Wire:SolderWirePad_1x01_SMD_1.5x3mm` | 2,0 × 3,5 mỗi pad |
| J5–J7, J9, J10 | JST **SM04B-SRSS-TB** | `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | 7,9 × 6,7 |
| J8 | JST **SM07B-SRSS-TB** | `…SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal` | 10,9 × 6,7 |
| SW1 | Nút **KMR221G** | `Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2` | 5,7 × 3,7 |
| LD1–LD3 | LED 0603 lục, lam, đỏ | `LED_SMD:LED_0603_1608Metric` | 3,1 × 1,6 |
| JP1 | Jumper hàn 3 pad | `Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm_NumberLabels` | 4,7 × 2,6 |
| TP1–TP7 | Pad 1 × 1 mm | `TestPoint:TestPoint_Pad_1.0x1.0mm` | 2,1 × 2,1 |
| H1–H4 | Lỗ M3 | `MountingHole:MountingHole_3.2mm_M3` | Ø7 |

---

## 6. Nối mạch từng khối

### 6.1 Nguồn vào
- `J1A → F1 → chân D của Q1`. Chân **S của Q1 → VM**. Chân G qua R1 (100 kΩ) xuống GND.
- D3 nối giữa S và G của Q1, **cực K ở phía S**. Nó giữ Vgs không quá khoảng 12 V.
- D1 và C1 nối giữa VM và GND.
- SMAJ18A chịu được 18 V nên **bo chỉ dùng cho 4S trở xuống**. Không cắm pin 6S.

### 6.2 Mỗi DRV8313
| Chân | Tên | Nối tới |
|---|---|---|
| 1, 2 | CPL, CPH | 10 nF 50 V giữa hai chân |
| 3 | VCP | 100 nF lên **VM** |
| 4, 11 | VM | VM, mỗi chân một tụ 100 nF sát chân |
| 5, 8, 9 | OUT1, OUT2, OUT3 | 3 dây motor |
| 6, 7, 10 | PGND1–3 | Nối chung, qua RSx (0,1 Ω) xuống GND |
| 12, 13 | COMPP, COMPN | GND (không dùng) |
| 14, 20, 28 | GND | GND |
| 15 | V3P3 | Chỉ tụ 470 nF. **Không nối vào 3V3 của bo** |
| 16, 17 | nRESET, nSLEEP | Nối chung, về PB5 |
| 18 | nFAULT | MCU, kéo lên 3V3 |
| 19, 21 | nCOMPO, NC | Để trống |
| 22, 24, 26 | EN3, EN2, EN1 | Nối chung, về chân EN của trục |
| 23, 25, 27 | IN3, IN2, IN1 | 3 chân PWM |
| 29 | Pad nhiệt | GND, có via tản nhiệt |

### 6.3 Đo dòng và điện áp
- INA180A1: chân 3 (IN+) nối phía PGND, chân 4 (IN−) nối phía GND của RSx, chân 5 lên 3V3, chân 2 GND, chân 1 ra ADC.
- **I = Vadc / 2** (0,1 Ω × 20 lần), đo được tới khoảng 1,6 A.
- Đây là **dòng tổng của driver**, dạng xung theo PWM, bằng 0 khi cả 3 pha cùng mức. Firmware lấy giá trị **lớn nhất** trong một khoảng ngắn để bảo vệ quá dòng. Không dùng nó làm dòng từng pha. Firmware chạy FOC kiểu điều khiển điện áp.
- **VBAT = Vadc × 6,56**, đo được tới 21,6 V.

### 6.4 Buck 5 V và LDO
- U8: chân 5 VIN; chân 6 SW nối L1, cực K của D2 và C5; chân 1 CB nối đầu kia của C5; chân 3 FB nối điểm giữa R5–R6; chân 2 GND; chân 4 SHDN **để hở** là tự bật.
- 0,765 × (1 + 56/10) = **5,05 V**.
- U9: VIN và EN nối 5 V, VOUT là 3V3.
- Nguồn 5 V này chỉ nuôi mạch gimbal. **Không cấp cho Pi**.

### 6.5 IMU và encoder
- JP1 chọn nguồn cho mạch IMU: mặc định 1–2 là **3V3**, cắt rồi hàn 2–3 là 5 V. Xem chữ in trên mạch thật rồi mới chọn. Tín hiệu SPI luôn là 3,3 V.
- Cấp AS5600 bằng **3V3**. Chân DIR trên mạch nối GND hoặc 3V3, không thả nổi.
- Mạch AS5600 thường có sẵn trở kéo. Hàn R24–R29 vẫn được; nếu tín hiệu xuống chậm thì bỏ bớt.

---

## 7. Đầu nối

| Cổng | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| J5, J6, J7 (encoder ROLL, PITCH, YAW) | 3V3 | GND | SDA | SCL | | | |
| J8 (IMU) | VIMU | GND | SCK | MISO | MOSI | CS | INT |
| J9 (FC), J10 (Pi) | **để trống** | GND | TX | RX | | | |

**Motor hàn thẳng vào pad**, không qua đầu cắm:

| Motor | Pad A | Pad B | Pad C |
|---|---|---|---|
| ROLL (U2) | J2A = OUT1 | J2B = OUT2 | J2C = OUT3 |
| PITCH (U3) | J3A = OUT1 | J3B = OUT2 | J3C = OUT3 |
| YAW (U4) | J4A = OUT1 | J4B = OUT2 | J4C = OUT3 |

- Nhìn từ mặt F, pad A nằm **bên phải**, đúng thứ tự chân OUT của driver nên ba đường không cắt nhau.
- In chữ **R, P, Y** cạnh từng nhóm pad trên silkscreen.
- Hàn xong, chấm keo giữ dây ngay sau pad để rung không làm bong pad.
- Chừa một vòng dây chùng, đủ để tháo bo ra mà không phải khò dây.
- UART nối chéo: TX của bo sang RX bên kia. Chân 1 để trống để 5 V của Pi và FC không đẩy ngược vào bo.
- Thứ tự dây motor sai chỉ làm quay ngược, sửa bằng phần mềm.
- **Hai loại cổng 4 chân giống nhau:** encoder và UART. In tên rõ trên bo để không cắm nhầm.
- JST-SH không có khóa, nên **chấm keo nóng** khi bay.

---

## 8. Phân vùng và bố trí linh kiện

Bố trí này đã được **xếp thử bằng footprint thật**: 128 linh kiện, không chồng nhau, không chạm vùng ốc M3. Mặt F dùng khoảng 68 % diện tích, mặt B khoảng 58 %. Phần đi dây thì **chưa thử**.

**Gốc tọa độ** là góc trên trái khi nhìn mặt F. x sang phải, y xuống dưới, đơn vị mm. Cạnh y = 0 là **mũi drone**. Tọa độ mặt B dùng cùng hệ trục, giống cách KiCad hiển thị.

### Mặt F: công suất
![Mặt F](mach_gimbal/bo_tri_F.svg)

| Vùng | y (mm) | Nội dung |
|---|---|---|
| F1 | 0,5–4,1 | 9 pad hàn dây motor, sát cạnh trước. Khoảng y 4,1–6,8 để trống cho đường OUT |
| F2 | 6,8–17,5 | 3 DRV8313, chân ra motor quay về phía pad, chân điều khiển quay về phía MCU |
| F3 | 17,7–21,2 | INA180, tụ 10 µF |
| F4 | 21,4–36, bên trái | Pad pin, cầu chì, Q1, TVS, C1 |
| F5 | 21–29,5, giữa | LED, nút BOOT, NTC. Nhìn và bấm được từ dưới drone |
| F6 | góc phải sau | UART FC (cạnh phải), UART Pi (cạnh sau) |

### Mặt B: điều khiển
![Mặt B](mach_gimbal/bo_tri_B.svg)

| Vùng | y (mm) | Nội dung |
|---|---|---|
| B1 | cạnh trước, trái, phải | Encoder và IMU |
| B2 | 6,9–12,8, bên phải | Buck 5 V |
| B3 | 6,7–10,5, bên trái | LDO, jumper IMU |
| *Vùng đỏ* | 11,8–15,1 | Via tản nhiệt của 3 driver. **Không đặt linh kiện** |
| B6 | 15,8–18 | Trở kéo, nằm giữa driver và MCU |
| B4 | 19–36, giữa | STM32F405, chân 17–32 quay về phía driver, thạch anh bên trái |
| B5 | 23,7–29,4, bên trái | Lọc ADC |
| B7 | 23,5–27,7, bên phải | Pad SWD: 3V3, SWDIO, SWCLK, NRST, GND; pad USB |

Pad SWD nằm phía khay nên khó chạm tới khi đã lắp. Hãy **hàn sẵn 5 dây ngắn** trước khi bắt bo lên drone. Khi cần vẫn nạp được qua J9 (USART1) bằng cách giữ nút BOOT.

<details>
<summary><b>Tọa độ từng linh kiện, mặt F</b></summary>

| Ref | Giá trị | Footprint KiCad | x | y | Vùng |
|---|---|---|---|---|---|
| J2A | ROLL 1 | `SolderWirePad_1x01_SMD_1.5x3mm` | 13,2 | 2,3 | F1 |
| J2B | ROLL 2 | `SolderWirePad_1x01_SMD_1.5x3mm` | 11 | 2,3 | F1 |
| J2C | ROLL 3 | `SolderWirePad_1x01_SMD_1.5x3mm` | 8,8 | 2,3 | F1 |
| U2 | DRV8313PWPR | `HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm_ThermalVias` | 7,65 | 13,45 | F2 |
| C101 | 100n 50V | `C_0603_1608Metric` | 4,01 | 7,6 | F2 |
| RS1 | 0R1 1% | `R_0805_2012Metric` | 7,29 | 7,95 | F2 |
| C102 | 100n 50V | `C_0603_1608Metric` | 10,85 | 7,6 | F2 |
| C103 | 100n 25V | `C_0402_1005Metric` | 9,96 | 8,9 | F2 |
| C104 | 10n 50V | `C_0402_1005Metric` | 11,85 | 8,9 | F2 |
| U5 | INA180A1 | `SOT-23-5` | 4,75 | 19,45 | F3 |
| C105 | 10u 50V | `C_1206_3216Metric` | 9,35 | 18,95 | F3 |
| C106 | 470n 16V | `C_0402_1005Metric` | 8,05 | 20,7 | F3 |
| C107 | 100n 16V | `C_0402_1005Metric` | 10,15 | 20,7 | F3 |
| J3A | PITCH 1 | `SolderWirePad_1x01_SMD_1.5x3mm` | 20,2 | 2,3 | F1 |
| J3B | PITCH 2 | `SolderWirePad_1x01_SMD_1.5x3mm` | 18 | 2,3 | F1 |
| J3C | PITCH 3 | `SolderWirePad_1x01_SMD_1.5x3mm` | 15,8 | 2,3 | F1 |
| U3 | DRV8313PWPR | `HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm_ThermalVias` | 18 | 13,45 | F2 |
| C201 | 100n 50V | `C_0603_1608Metric` | 14,36 | 7,6 | F2 |
| RS2 | 0R1 1% | `R_0805_2012Metric` | 17,64 | 7,95 | F2 |
| C202 | 100n 50V | `C_0603_1608Metric` | 21,2 | 7,6 | F2 |
| C203 | 100n 25V | `C_0402_1005Metric` | 20,31 | 8,9 | F2 |
| C204 | 10n 50V | `C_0402_1005Metric` | 22,2 | 8,9 | F2 |
| U6 | INA180A1 | `SOT-23-5` | 15,1 | 19,45 | F3 |
| C205 | 10u 50V | `C_1206_3216Metric` | 19,7 | 18,95 | F3 |
| C206 | 470n 16V | `C_0402_1005Metric` | 18,4 | 20,7 | F3 |
| C207 | 100n 16V | `C_0402_1005Metric` | 20,5 | 20,7 | F3 |
| J4A | YAW 1 | `SolderWirePad_1x01_SMD_1.5x3mm` | 27,2 | 2,3 | F1 |
| J4B | YAW 2 | `SolderWirePad_1x01_SMD_1.5x3mm` | 25 | 2,3 | F1 |
| J4C | YAW 3 | `SolderWirePad_1x01_SMD_1.5x3mm` | 22,8 | 2,3 | F1 |
| U4 | DRV8313PWPR | `HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm_ThermalVias` | 28,35 | 13,45 | F2 |
| C301 | 100n 50V | `C_0603_1608Metric` | 24,71 | 7,6 | F2 |
| RS3 | 0R1 1% | `R_0805_2012Metric` | 27,99 | 7,95 | F2 |
| C302 | 100n 50V | `C_0603_1608Metric` | 31,55 | 7,6 | F2 |
| C303 | 100n 25V | `C_0402_1005Metric` | 30,66 | 8,9 | F2 |
| C304 | 10n 50V | `C_0402_1005Metric` | 32,55 | 8,9 | F2 |
| U7 | INA180A1 | `SOT-23-5` | 25,45 | 19,45 | F3 |
| C305 | 10u 50V | `C_1206_3216Metric` | 30,05 | 18,95 | F3 |
| C306 | 470n 16V | `C_0402_1005Metric` | 28,75 | 20,7 | F3 |
| C307 | 100n 16V | `C_0402_1005Metric` | 30,85 | 20,7 | F3 |
| C1 | 100u 35V | `CP_Elec_6.3x7.7` | 5,05 | 25,05 | F4 |
| F1 | 3A 63V | `Fuse_1206_3216Metric` | 9,4 | 29,85 | F4 |
| J1A | VBAT+ | `SolderWirePad_1x01_SMD_2x4mm` | 8,1 | 33,4 | F4 |
| J1B | GND | `SolderWirePad_1x01_SMD_2x4mm` | 10,9 | 33,4 | F4 |
| Q1 | AO4485 | `SOIC-8_3.9x4.9mm_P1.27mm` | 16,5 | 32,7 | F4 |
| D1 | SMAJ18A | `D_SMA` | 15,3 | 27,9 | F4 |
| D3 | Zener 12V | `D_SOD-323` | 11,8 | 24,9 | F4 |
| R1 | 100k | `R_0402_1005Metric` | 11,8 | 23,2 | F4 |
| SW1 | BOOT0 | `SW_Push_1P1T_NO_CK_KMR2` | 22,3 | 27,5 | F5 |
| LD1 | 3V3 | `LED_0603_1608Metric` | 27,2 | 22 | F5 |
| R2 | 1k | `R_0402_1005Metric` | 24,6 | 22 | F5 |
| LD2 | RUN | `LED_0603_1608Metric` | 27,2 | 23,56 | F5 |
| R3 | 1k | `R_0402_1005Metric` | 24,6 | 23,56 | F5 |
| LD3 | ERR | `LED_0603_1608Metric` | 27,2 | 25,12 | F5 |
| R4 | 1k | `R_0402_1005Metric` | 24,6 | 25,12 | F5 |
| RT1 | NTC 10k | `R_0402_1005Metric` | 18 | 22,2 | F5 |
| J9 | UART FC | `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | 32,67 | 25,4 | F6 |
| J10 | UART PI | `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | 25,5 | 32,67 | F6 |

</details>

<details>
<summary><b>Tọa độ từng linh kiện, mặt B</b></summary>

| Ref | Giá trị | Footprint KiCad | x | y | Vùng |
|---|---|---|---|---|---|
| J6 | ENC PITCH | `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | 12,55 | 3,33 | B1 |
| J8 | IMU | `JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal` | 22 | 3,33 | B1 |
| J5 | ENC ROLL | `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | 3,33 | 19,25 | B1 |
| J7 | ENC YAW | `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | 32,67 | 19,25 | B1 |
| C2 | 4u7 50V | `C_1206_3216Metric` | 34,5 | 9,3 | B2 |
| U8 | LMR16006X | `TSOT-23-6` | 31,1 | 8,7 | B2 |
| D2 | B5819W | `D_SOD-123` | 27,6 | 9,3 | B2 |
| L1 | 22uH | `L_Sunlord_SWPA4020S` | 23,9 | 9,25 | B2 |
| C3 | 22u 10V | `C_0805_2012Metric` | 20,35 | 8,75 | B2 |
| C4 | 22u 10V | `C_0805_2012Metric` | 18,2 | 8,75 | B2 |
| C5 | 100n 50V | `C_0402_1005Metric` | 30,1 | 11,05 | B2 |
| R5 | 56k 1% | `R_0402_1005Metric` | 32,15 | 11,05 | B2 |
| R6 | 10k 1% | `R_0402_1005Metric` | 32,6 | 12,3 | B2 |
| U9 | AP2112K-3.3 | `SOT-23-5` | 14,8 | 8,7 | B3 |
| C6 | 10u 10V | `C_0603_1608Metric` | 11,8 | 8,5 | B3 |
| C7 | 10u 10V | `C_0603_1608Metric` | 10,1 | 8,5 | B3 |
| JP1 | IMU 3V3/5V | `SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm_NumberLabels` | 6,8 | 8 | B3 |
| U1 | STM32F405RGT6 | `LQFP-64_10x10mm_P0.5mm` | 18 | 28,7 | B4 |
| Y1 | 8MHz | `Crystal_SMD_3225-4Pin_3.2x2.5mm` | 8,9 | 30,4 | B4 |
| C8 | 12p | `C_0402_1005Metric` | 8,9 | 27,5 | B4 |
| C9 | 12p | `C_0402_1005Metric` | 8,9 | 33,4 | B4 |
| C10 | 100n VBAT | `C_0402_1005Metric` | 8,9 | 34,42 | B4 |
| C11 | 100n VDD64 | `C_0402_1005Metric` | 10,2 | 35,44 | B4 |
| C12 | 100n VDD19 | `C_0402_1005Metric` | 13,6 | 21,4 | B4 |
| C13 | 100n VDD32 | `C_0402_1005Metric` | 22,9 | 21,4 | B4 |
| C14 | 2u2 VCAP1 | `C_0603_1608Metric` | 22,6 | 20 | B4 |
| C15 | 2u2 VCAP2 | `C_0603_1608Metric` | 26,4 | 31,6 | B4 |
| C16 | 100n VDD48 | `C_0402_1005Metric` | 25,9 | 33 | B4 |
| C17 | 10u 3V3 | `C_0603_1608Metric` | 26,4 | 34,4 | B4 |
| FB1 | 600R | `L_0603_1608Metric` | 9,1 | 24 | B4 |
| C18 | 1u VDDA | `C_0402_1005Metric` | 9,6 | 25,35 | B4 |
| C19 | 100n VDDA | `C_0402_1005Metric` | 9,6 | 26,45 | B4 |
| C20 | 100n NRST | `C_0402_1005Metric` | 6,6 | 26,45 | B4 |
| R7 | 10k BOOT0 | `R_0402_1005Metric` | 5,6 | 28,1 | B4 |
| R8 | 100k | `R_0402_1005Metric` | 1,5 | 24,2 | B5 |
| R9 | 18k | `R_0402_1005Metric` | 3,6 | 24,2 | B5 |
| C21 | 100n | `C_0402_1005Metric` | 5,7 | 24,2 | B5 |
| R10 | 100R | `R_0402_1005Metric` | 1,5 | 25,4 | B5 |
| C22 | 10n | `C_0402_1005Metric` | 3,6 | 25,4 | B5 |
| R11 | 100R | `R_0402_1005Metric` | 1,5 | 26,55 | B5 |
| C23 | 10n | `C_0402_1005Metric` | 3,6 | 26,55 | B5 |
| R12 | 100R | `R_0402_1005Metric` | 1,5 | 27,7 | B5 |
| C24 | 10n | `C_0402_1005Metric` | 3,6 | 27,7 | B5 |
| R13 | 10k NTC | `R_0402_1005Metric` | 1,5 | 28,85 | B5 |
| R14 | 10k EN_R | `R_0402_1005Metric` | 8,6 | 16,3 | B6 |
| R15 | 10k EN_P | `R_0402_1005Metric` | 10,95 | 16,3 | B6 |
| R16 | 10k EN_Y | `R_0402_1005Metric` | 13,3 | 16,3 | B6 |
| R17 | 10k nSLP | `R_0402_1005Metric` | 15,65 | 16,3 | B6 |
| R18 | 10k nFLT_R | `R_0402_1005Metric` | 18 | 16,3 | B6 |
| R19 | 10k nFLT_P | `R_0402_1005Metric` | 20,35 | 16,3 | B6 |
| R20 | 10k nFLT_Y | `R_0402_1005Metric` | 22,7 | 16,3 | B6 |
| R21 | 33R SCK | `R_0402_1005Metric` | 25,05 | 16,3 | B6 |
| R22 | 33R MOSI | `R_0402_1005Metric` | 8,6 | 17,5 | B6 |
| R23 | 10k CS | `R_0402_1005Metric` | 10,95 | 17,5 | B6 |
| R24 | 4k7 SDA1 | `R_0402_1005Metric` | 13,3 | 17,5 | B6 |
| R25 | 4k7 SCL1 | `R_0402_1005Metric` | 15,65 | 17,5 | B6 |
| R26 | 4k7 SDA2 | `R_0402_1005Metric` | 18 | 17,5 | B6 |
| R27 | 4k7 SCL2 | `R_0402_1005Metric` | 20,35 | 17,5 | B6 |
| R28 | 4k7 SDA3 | `R_0402_1005Metric` | 22,7 | 17,5 | B6 |
| R29 | 4k7 SCL3 | `R_0402_1005Metric` | 25,05 | 17,5 | B6 |
| R30 | 100R TX_FC | `R_0402_1005Metric` | 26,6 | 28,6 | B6 |
| R31 | 100R RX_FC | `R_0402_1005Metric` | 28,75 | 28,6 | B6 |
| R32 | 100R TX_PI | `R_0402_1005Metric` | 26,6 | 29,75 | B6 |
| R33 | 100R RX_PI | `R_0402_1005Metric` | 28,75 | 29,75 | B6 |
| TP1 | 3V3 | `TestPoint_Pad_1.0x1.0mm` | 26 | 24,5 | B7 |
| TP2 | SWDIO | `TestPoint_Pad_1.0x1.0mm` | 28,12 | 24,5 | B7 |
| TP3 | SWCLK | `TestPoint_Pad_1.0x1.0mm` | 30,24 | 24,5 | B7 |
| TP4 | NRST | `TestPoint_Pad_1.0x1.0mm` | 32,36 | 24,5 | B7 |
| TP5 | GND | `TestPoint_Pad_1.0x1.0mm` | 34,48 | 24,5 | B7 |
| TP6 | USB_DM | `TestPoint_Pad_1.0x1.0mm` | 26 | 26,65 | B7 |
| TP7 | USB_DP | `TestPoint_Pad_1.0x1.0mm` | 28,12 | 26,65 | B7 |

</details>

---

## 9. Quy tắc đi dây

**Các lớp:** F.Cu tín hiệu và công suất → In1 **GND liền khối** → In2 VM (phía trước), 3V3 (phía sau) → B.Cu tín hiệu.

| Net | Bề rộng tối thiểu |
|---|---|
| Pin, VM | Đổ đồng, chỗ hẹp nhất ≥ 1,5 mm |
| OUT motor | 0,8 mm |
| PGND tới RSx | Đổ đồng |
| 5 V, 3V3 nhánh chính | 0,5 mm |
| Tín hiệu | 0,15–0,2 mm, khoảng cách 0,15 mm |
| Via tín hiệu / công suất | 0,5/0,3 mm / 0,6/0,3 mm, công suất dùng từ 3 via trở lên |

1. **In1 không bị cắt.** Không chia GND thành nhiều vùng, chỉ giữ dòng motor ở nửa trước bo.
2. **Pad nhiệt DRV8313** cần ít nhất 8 via 0,3 mm xuống In1 và mảng đồng ở mặt B. Mỗi driver tỏa ước khoảng 0,3 W ở 0,6 A.
3. **Tụ 100 nF của VM, C103, C104** đặt sát chân, nối trên cùng mặt F.
4. **Hai dây đo của INA180** lấy từ đúng hai đầu RSx, đi song song, không dùng chung đường với dòng motor.
5. **Buck:** vòng C2 – U8 – D2 càng nhỏ càng tốt. Đảo đồng SW nhỏ. Dây FB tránh xa L1. J8 (IMU) nằm gần đó, nên dây SPI đi về phía MCU, không đi dưới L1.
6. **Thạch anh:** không cho dây khác chạy dưới Y1.
7. **VCAP** đặt sát chân 31 và 47.
8. **SCK, SDA, SCL không chạy song song với OUT motor.** Nếu phải cắt nhau thì cắt vuông góc, có GND ở giữa.
9. Quanh lỗ M3 chừa Ø7 mm không có đồng tín hiệu.

---

## 10. Vẽ trong KiCad

1. Tạo project mới, vẽ sơ đồ nguyên lý theo mục 4–7. Chia trang: nguồn, MCU, driver (dùng 1 sheet lặp lại 3 lần), cảm biến.
2. **Symbol phải tự tạo: DRV8313.** Thư viện KiCad 10 không có; vẽ theo bảng ở mục 6.2.
3. **Symbol dùng thay:** `Regulator_Switching:LMR16006YQ` cho LMR16006X, `Transistor_FET:IRF7404` cho AO4485 (P-MOS SO-8, chân 1–3 S, 4 G, 5–8 D). Nhớ đổi Value.
4. Gán footprint theo mục 5, đặt đúng số Ref như bảng để dùng được tọa độ.
5. Vẽ khung bo 36 × 36, đặt lỗ tại (2,75; 2,75), (33,25; 2,75), (2,75; 33,25), (33,25; 33,25).
6. Đặt linh kiện theo tọa độ mục 8, hoặc mở song song file tham khảo để nhìn theo.
7. Khai báo Net Class theo mục 9 trước khi đi dây. Cuối cùng chạy ERC và DRC.

| File | Dùng để |
|---|---|
| [bo_tri_tham_khao.kicad_pcb](mach_gimbal/bo_tri_tham_khao.kicad_pcb) | Bo đã đặt sẵn linh kiện để **tham khảo**. Chưa có net, chưa có dây, không phải file đặt hàng |
| [bo_tri.py](mach_gimbal/bo_tri.py) | Sửa tọa độ rồi chạy lại để kiểm tra chồng lấn |

---

## 11. Hàn và chạy lần đầu

**Thứ tự hàn:** mặt B trước (quét kem hàn, khò), rồi mặt F. DRV8313 có pad nhiệt dưới bụng, phải dùng kem hàn và khò nhiệt. Đầu JST, C1, dây pin hàn tay sau cùng. Dây motor chỉ hàn sau khi xong bước 5 bên dưới.

1. Chưa hàn motor. Đo điện trở VM–GND, 5V–GND, 3V3–GND, không được chập.
2. Cấp **12 V, giới hạn 0,1 A** từ nguồn phòng lab. Đo 5 V và 3,3 V. **Chưa cắm IMU và encoder** cho tới khi hai mức này đúng.
3. Nạp chương trình nháy LED qua SWD.
4. Đọc lần lượt 3 encoder rồi IMU.
5. Bật nSLEEP, kiểm tra nFAULT ở mức cao.
6. Hàn **1 motor**, giới hạn 0,5 A, quay vòng hở với điện áp thấp (khoảng 2 V).
7. Chạy vòng kín từng trục rồi mới chạy cả 3.

---

## 12. Việc cần kiểm tra trước khi đặt hàng

- [ ] Đo điện trở pha của motor 2204. Trang bán không ghi, nên mới biết dòng tối đa 0,6 A.
- [ ] Xem chữ in 8 chân trên mạch ICM-42688-P và điện áp cấp, rồi mới chốt J8 và JP1.
- [ ] So footprint với datasheet của đúng mã đã mua, nhất là L1, C1, SW1 và Y1.
- [ ] Kiểm tra datasheet AO4485: Vds 40 V, thứ tự chân SO-8.
- [ ] Đo cáp CSI, cáp IMU và khe 4 mm phía trên bo trên mẫu in.
- [ ] Thử 1 trục bằng SimpleFOC Mini trước khi đặt PCB.

**Datasheet đã dùng:** [STM32F405RG](https://www.st.com/resource/en/datasheet/stm32f405rg.pdf), [DRV8313](https://www.ti.com/lit/ds/symlink/drv8313.pdf), [LMR16006](https://www.ti.com/lit/ds/symlink/lmr16006.pdf), [INA180](https://www.ti.com/lit/ds/symlink/ina180.pdf)
