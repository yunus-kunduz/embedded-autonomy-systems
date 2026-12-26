# Flight Controller PCB Şeması — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Flight Controller PCB Genel Özellikleri

| Özellik | Değer | Not |
|---|---|---|
| Ana işlemci | STM32H743 (Cortex-M7, 480 MHz, FPU) | Real-time control, thruster allocation |
| PCB boyutu | 80×50 mm | 2 katman |
| Güç girişi | 5V/12V DC (PDU'dan DC-DC) | ~3-5W |
| Ana işlevler | Speed/heading autopilot, thruster allocation, IMU read, servo | Real-time controller |

---

## 2. Pin ve Bağlantı Haritası

| Pin/Kontekör | İşlev | Bağlantı Hedefi | Protokol |
|---|---|---|---|
| J1-1 | 5V/12V power in | PDU DC-DC output | Power |
| J1-2 | GND | Common ground | Power |
| J2-1 | CAN-H | Mission computer CAN-H | CAN-FD, 1 Mbps |
| J2-2 | CAN-L | Mission computer CAN-L | CAN-FD, 1 Mbps |
| J2-3 | CAN-GND | Common ground | Power |
| J3-1 | UART-TX | Safety MCU UART-RX | UART/RS485, 115.2 kbps |
| J3-2 | UART-RX | Safety MCU UART-TX | UART/RS485, 115.2 kbps |
| J3-3 | UART-GND | Common ground | Power |
| J4-1 | IMU-SCL | IMU (9-DOF) | I2C, 400 kHz |
| J4-2 | IMU-SDA | IMU (9-DOF) | I2C, 400 kHz |
| J4-3 | IMU-VCC | 3.3V power | Power |
| J4-4 | IMU-GND | Common ground | Power |
| J5-1 | GNSS-TX | RTK-GNSS alıcısı | UART/UBX, 115.2 kbps |
| J5-2 | GNSS-RX | RTK-GNSS alıcısı | UART/UBX, 115.2 kbps |
| J5-3 | GNSS-VCC | 3.3V power | Power |
| J5-4 | GNSS-GND | Common ground | Power |
| J6-1 | ESC-PWM-1 | VTOL Thruster ESC 1 | PWM, 50-400 Hz |
| J6-2 | ESC-PWM-2 | VTOL Thruster ESC 2 | PWM, 50-400 Hz |
| J6-3 | ESC-PWM-3 | VTOL Thruster ESC 3 | PWM, 50-400 Hz |
| J6-4 | ESC-PWM-4 | VTOL Thruster ESC 4 | PWM, 50-400 Hz |
| J7-1 | Forward ESC-PWM-1 | Forward Thruster ESC 1 | PWM, 50-400 Hz |
| J7-2 | Forward ESC-PWM-2 | Forward Thruster ESC 2 | PWM, 50-400 Hz |
| J7-3 | Forward ESC-GND | Common ground | Power |
| J8-1 | Azimuth-Servo-1 | VTOL Thruster 1 azimuth servo | PWM, 50 Hz |
| J8-2 | Azimuth-Servo-2 | VTOL Thruster 2 azimuth servo | PWM, 50 Hz |
| J8-3 | Azimuth-Servo-3 | VTOL Thruster 3 azimuth servo | PWM, 50 Hz |
| J8-4 | Azimuth-Servo-4 | VTOL Thruster 4 azimuth servo | PWM, 50 Hz |

---

## 3. Ana Bileşenler

| Bileşen | Adet | Yer | Not |
|---|---|---|---|
| STM32H743 | 1 | PCB merkezi | Ana işlemci |
| Crystal oscillator (25 MHz) | 1 | Yakın | İşlemci saat |
| CAN-FD transceiver (ISO11898-2) | 1 | J2 yakınında | CAN-FD iletişimi |
| UART/RS485 transceiver | 1 | J3 yakınında | Safety MCU ile iletişim |
| I2C pull-up resistors (4.7k) | 2 | J4 yakınında | IMU I2C için |
| PWM output driver | 6 | J6, J7 yakınında | ESC ve servo için |
| Power input connector | 1 | PCB kenarı | 5V/12V DC |
| GND test point | 4 | PCB üzerinde | Test ve kalibrasyon |

---

## 4. Güç Dağıtımı (PCB İçinde)

| Devre | Giriş Gerilimi | Çıkış Gerilimi | Akım | Koruma |
|---|---|---|---|---|
| Ana güç girişi | 5V/12V DC | — | 0.5-1A | Fuse (per PCB) |
| STM32 core | 5V/12V DC | 3.3V (onboard LDO) | 0.5W | Onboard regulator |
| CAN transceiver | 3.3V DC | 3.3V | 0.1W | Direct |
| PWM driver | 5V DC | 5V | 0.2W | Direct |
| I2C logic | 3.3V DC | 3.3V | 0.05W | Direct |

---

## 5. Hava / Nem Koruması ve Montaj

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 | Flight controller kutu |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
| Montaj | 4 vida ile kutuya sabitlenir | Titreşime karşı dayanıklı |

---

## 6. Kullanım

Bu şema şu amaçlar için kullanılabilir:

1. **PCB şema çizimi:** KiCad, Eagle, Altium'da real-time controller PCB'si için referans.
2. **Montaj kılavusu:** Hangi pinin nereye bağlanacağını gösterir.
3. **Test ve kalibrasyon:** Test point'ler ve güç girişleri için rehber.
4. **Mühendislik onası:** Hava aracı mühendisi tarafından devre onayı için temel.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- STM32H743 pinout'u üretici datasheet'i ile doğrulanmalıdır.