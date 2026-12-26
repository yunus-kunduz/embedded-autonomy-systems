# PCB Genel Görünüm — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. PCB Genel Özellikler Tablosu

| PCB | Boyut (mm) | Katman | Malzeme | Ana Bileşen | Bağlantı |
|---|---|---|---|---|---|
| Mission Computer | 100×60 | 4 | FR-4 marine | NVIDIA Jetson Orin Nano / Raspberry Pi 5 | CAN-FD/UART → RTC |
| Real-Time Controller | 80×50 | 2 | FR-4 marine | STM32H743 | CAN-FD/UART ↔ MC; UART/RS485 ↔ Safety MCU |
| Safety MCU | 60×40 | 2 | FR-4 marine | STM32L476 / TMS570LC43x | UART/RS485 ↔ RTC; direkt → Motor-enable relay |
| BMS | 70×50 | 2 | FR-4 marine | TI BQ76940 / Custom | CAN/CANopen → PDU/RTC |

**Toplam PCB sayısı:** 4 adet  
**Fiziksel ayrım:** Safety MCU ve BMS PCB'leri mission computer ve real-time controller'dan fiziksel olarak ayrı veya ayrı kutu içinde.

---

## 2. PCB Yerleşim Planı (Gemi İçinde)

| PCB | Yer | Koruma | Not |
|---|---|---|---|
| Mission Computer | Gövde merkezi, üst deck altı | IP67 kutu, conformal coating | Kamera, GNSS, AIS ile bağlantı |
| Real-Time Controller | Gövde orta, thrusters yakınında | IP67 kutu, conformal coating | Thruster ESC, IMU, GNSS ile bağlantı |
| Safety MCU | Gövde merkezi, ayrı kutu | IP68 kutu, fiziksel ayrım | Leak sensörü, derinlik sensörü, motor-enable relay ile bağlantı |
| BMS | Batarya paketi içinde | IP67 kutu, conformal coating | Batarya hücreleri, PDU ile bağlantı |

---

## 3. Güç Dağıtımı (PCB Bazında)

| PCB | Güç Kaynağı | Gerilim | Akım |
|---|---|---|---|
| Mission Computer | PDU'dan DC-DC 48V→19V/12V | 12V/19V | ~5-10W |
| Real-Time Controller | PDU'dan DC-DC 48V→12V/5V | 5V/12V | ~3-5W |
| Safety MCU | PDU'dan doğrudan 48V veya ayrı auxiliary | 48V/5V | ~1-2W |
| BMS | Batarya paketinden doğrudan | 48V (51.2V) | ~1-3W |

---

## 4. PCB Arası İletişim Haritası

| Kaynak | Hedef | Protokol | Hız | Kablolama |
|---|---|---|---|---|
| Mission Computer | Real-Time Controller | CAN-FD | 1 Mbps | Circular marine connector |
| Real-Time Controller | Mission Computer | CAN-FD/UART | 1 Mbps/115.2 kbps | Circular marine connector |
| Real-Time Controller | Safety MCU | UART/RS485 | 115.2 kbps | Terminal block, direct wiring |
| Safety MCU | Real-Time Controller | UART/RS485 | 115.2 kbps | Terminal block, direct wiring |
| BMS | Real-Time Controller | CAN/CANopen | 1 Mbps | Circular marine connector |
| BMS | PDU | CAN/CANopen | 1 Mbps | Circular marine connector |
| Safety MCU | Motor-enable relay | Direkt wiring | — | Direct wiring, normally-energized + NO contact |

---

## 5. Su Geçirmezlik ve Koruma

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 (mission computer, RTC, BMS), IP68 (safety MCU) | Su geçirmezlik |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar için |
| Kablo giriş | Cable gland (su geçirmez) | Kutu giriş çıkış noktaları |

---

## 6. Kullanım

Bu genel görünüm şu amaçlar için kullanılabilir:

1. **PCB tasarım planı:** Hangi PCB'nin ne kadar büyük olacağı, hangi bileşenleri barındıracağına karar vermek için.
2. **Mekanik entegrasyon:** PCB'lerin gemide nerede monte edileceğine karar vermek için.
3. **Güç dağıtım planı:** Hangi PCB'ye hangi gerilim verileceğine karar vermek için.
4. **İletişim planı:** Hangi PCB'nin hangi protokol ile nasıl konuşacağına karar vermek için.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için elektronik mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve su sızdırmazlık testi gereklidir.
- Gerçek deniz koşullarında elektronik dayanım kanıtı için test gerekir.