# PCB Genel Görünüm — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. PCB Genel Özellikler Tablosu

| PCB | Boyut (mm) | Katman | Malzeme | Ana Bileşen | Bağlantı |
|---|---|---|---|---|---|
| Flight Computer | 100×60 | 4 | FR-4 hava aracı grade | NVIDIA Jetson Orin Nano / Raspberry Pi 5 | CAN-FD/UART → Flight controller |
| Flight Controller | 80×50 | 2 | FR-4 hava aracı grade | STM32H743 | CAN-FD/UART ↔ MC; UART/RS485 ↔ Safety MCU |
| Safety MCU | 60×40 | 2 | FR-4 hava aracı grade | STM32L476 / TMS570LC43x | UART/RS485 ↔ Flight controller; direkt → Motor-enable relay |
| BMS | 70×50 | 2 | FR-4 hava aracı grade | TI BQ76940 / Custom | CAN/CANopen → PDU/flight controller |
| Communication | 80×50 | 2 | FR-4 hava aracı grade | LTE/4G modem / AIS / VHF | Ethernet/RF → Mission computer |
| Payload Computer | 80×50 | 2 | FR-4 hava aracı grade | Jetson Nano / Raspberry Pi | USB/Ethernet → Flight computer |

**Toplam PCB sayısı:** 5 adet  
**Fiziksel ayrım:** Safety MCU ve BMS PCB'leri flight computer ve flight controller'dan fiziksel olarak ayrı veya ayrı kutu içinde.

---

## 2. PCB Yerleşim Planı (Gemi İçinde)

| PCB | Yer | Koruma | Not |
|---|---|---|---|
| Flight Computer | Gövde merkezi, üst deck altı | IP67 kutu, conformal coating | Kamera, GNSS, AIS, VHF ile bağlantı |
| Flight Controller | Gövde orta, thrusters yakınında | IP67 kutu, conformal coating | Thruster ESC, IMU, GNSS ile bağlantı |
| Safety MCU | Gövde merkezi, ayrı kutu | IP68 kutu, fiziksel ayrım | Leak sensörü, derinlik sensörü, motor-enable relay ile bağlantı |
| BMS | Batarya paketi içinde | IP67 kutu, conformal coating | Batarya hücreleri, PDU ile bağlantı |
| Communication | Gövde üstü, anten yakınında | IP67 kutu, conformal coating | Radio, LTE, AIS, VHF ile bağlantı |
| Payload Computer | Gövde üstü, payload bayı | IP67 kutu, conformal coating | Kamera, Lidar ile bağlantı |

---

## 3. Güç Dağıtımı (PCB Bazında)

| PCB | Güç Kaynağı | Gerilim | Akım |
|---|---|---|---|
| Flight Computer | PDU'dan DC-DC 48V→19V/12V | 12V/19V | ~5-10W |
| Flight Controller | PDU'dan DC-DC 48V→12V/5V | 5V/12V | ~3-5W |
| Safety MCU | PDU'dan doğrudan 48V veya ayrı auxiliary | 48V/5V | ~1-2W |
| BMS | Batarya paketinden doğrudan | 48V (44.4V) | ~1-3W |
| Communication | PDU'dan DC-DC 48V→12V | 12V | ~5-10W |
| Payload Computer | PDU'dan DC-DC 48V→19V/12V | 12V/19V | ~10-15W |

---

## 4. PCB Arası İletişim Haritası

| Kaynak | Hedef | Protokol | Hız | Kablolama |
|---|---|---|---|---|
| Flight Computer | Real-Time Controller | CAN-FD | 1 Mbps | Circular marine connector |
| Flight Controller | Mission Computer | CAN-FD/UART | 1 Mbps/115.2 kbps | Circular marine connector |
| Flight Controller | Safety MCU | UART/RS485 | 115.2 kbps | Terminal block, direct wiring |
| Safety MCU | Flight Controller | UART/RS485 | 115.2 kbps | Terminal block, direct wiring |
| BMS | Flight Controller | CAN/CANopen | 1 Mbps | Circular marine connector |
| BMS | PDU | CAN/CANopen | 1 Mbps | Circular marine connector |
| Communication | Flight Computer | Ethernet/MQTT | 100 Mbps | Circular marine connector |
| Payload Computer | Flight Computer | USB/Ethernet | 100 Mbps | Circular marine connector |
| Safety MCU | Motor-enable relay | Direkt wiring | — | Direct wiring, normally-energized + NO contact |

---

## 5. Hava / Nem Koruması

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 (mission computer, RTC, BMS), IP68 (safety MCU) | Su geçirmezlik |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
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
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- Gerçek uçuş koşullarında elektronik dayanım kanıtı için test gerekir.

---

**Sonraki adım:** `pcb_flight_controller.sch.md` — Flight controller PCB şeması.