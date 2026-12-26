# Elektronik Şemaları ve PCB Dosyaları — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosyalar elektronik şema ve PCB tasarım niyeti içerir; fiziksel PCB üretimi için Gerber dosyaları ve Gerber/CAM işlemleri gereklidir. Fiziksel inşaat için hava aracı mühendisi onayı gerekir.

---

## 1. PCB Paket Yapısı

| Dosya | İçerik |
|---|---|
| `pcb_readme.md` | Bu dosya, PCB paketi açıklaması |
| `pcb_overview.md` | PCB genel görünüş, üç seviyeli ayrım, katman sayısı, boyutlar |
| `pcb_flight_controller.sch.md` | Flight controller PCB şeması (mission computer + autopilot) |
| `pcb_power_distribution.sch.md` | PDU / güç dağıtım şeması (48V DC bus, fuse, contactor, EPO) |
| `pcb_bms.sch.md` | BMS PCB şeması (12S LiPo) |
| `pcb_communication.sch.md` | İletişim PCB şeması (radio, telemetry, AIS/VHF) |
| `pcb_payload_computer.sch.md` | Payload computer PCB şeması (kamera, Lidar işleme) |
| `pcb_wiring_map.md` | Kablolama ve konnektör haritası (tüm PCB'ler arası bağlantı) |
| `pcb_gerber_note.md` | Gerber dosyası notları ve üretim talimatları |

---

## 2. PCB Genel Özellikler

| Özellik | Değer | Not |
|---|---|---|
| PCB adedi | 5 adet (flight controller, PDU, BMS, communication, payload computer) | Ayrı PCB'ler, fiziksel ayrım |
| Katman sayısı | 2-4 katman (flight controller 4 katman, diğerleri 2 katman) | Karmaşık bağlantılar için 4 katman |
| PCB boyutu | Flight computer: 100×60 mm; Diğerleri: 80×50 mm | Hava aracı kabini içine sığacak boyut |
| Malzeme | FR-4, hava aracı grade, conformal kaplamalı | Titreşim ve nem karşıtı |
| Min. trace genişliği | 0.2 mm (sinyal), 1.0 mm (güç) | 48V bus için geniş trace |
| Min. via boyutu | 0.3 mm delik, 0.6 mm pad | |
| İzolasyon | 48V bus için en az 3 mm clearance | Güvenlik için |

---

## 3. PCB Ayrımı (Three-Level Architecture)

| PCB | Sorumluluk | Safety-critical | Bağlantı |
|---|---|---|---|
| Flight Computer PCB | Perception, mission planning, HMI, edge AI, shore comms | Hayır (advisory only) | CAN-FD/UART → Flight controller |
| Flight Controller (Autopilot) PCB | Control loops, thruster allocation, IMU read, servo | Hayır (safety MCU gate ile) | CAN-FD/UART ↔ Mission computer; UART/RS485 ↔ Safety MCU |
| Safety MCU PCB | Leak, grounding, over-depth, motor-enable | Evet (bağımsız) | UART/RS485 ↔ Flight controller; direkt wiring → Motor-enable relay |
| BMS PCB | Batarya monitoring, SOC/SOH, cell balancing, protection | Evet (güç kesme) | CAN/CANopen → PDU/flight controller |
| Communication PCB | Radio, telemetry, AIS/VHF, shore comms | Hayır | Ethernet/RF → Mission computer |

---

## 4. PCB Yerleşim Planı (Gemi İçinde)

| PCB | Yer | Koruma | Not |
|---|---|---|---|
| Flight Computer | Gövde merkezi, üst deck altı | IP67 kutu, conformal coating | Kamera, GNSS, AIS, VHF ile bağlantı |
| Flight Controller | Gövde orta, thrusters yakınında | IP67 kutu, conformal coating | Thruster ESC, IMU, GNSS ile bağlantı |
| Safety MCU | Gövde merkezi, ayrı kutu | IP68 kutu, fiziksel ayrım | Leak sensörü, derinlik sensörü, motor-enable relay ile bağlantı |
| BMS | Batarya paketi içinde | IP67 kutu, conformal coating | Batarya hücreleri, PDU ile bağlantı |
| Communication | Gövde üstü, anten yakınında | IP67 kutu, conformal coating | Radio, LTE, AIS, VHF ile bağlantı |
| Payload Computer | Gövde üstü, payload bayı | IP67 kutu, conformal coating | Kamera, Lidar ile bağlantı |

---

## 5. Güç Dağıtımı (PCB Bazında)

| PCB | Güç Kaynağı | Gerilim | Akım |
|---|---|---|---|
| Flight Computer | PDU'dan DC-DC 48V→19V/12V | 12V/19V | ~5-10W |
| Flight Controller | PDU'dan DC-DC 48V→12V/5V | 5V/12V | ~3-5W |
| Safety MCU | PDU'dan doğrudan 48V veya ayrı auxiliary | 48V/5V | ~1-2W |
| BMS | Batarya paketinden doğrudan | 48V (44.4V) | ~1-3W |
| Communication | PDU'dan DC-DC 48V→12V | 12V | ~5-10W |
| Payload Computer | PDU'dan DC-DC 48V→19V/12V | 12V/19V | ~10-15W |

---

## 6. PCB Arası İletişim Haritası

| Kaynak | Hedef | Protokol | Hız | Kablolama |
|---|---|---|---|---|
| Flight Computer | Flight Controller | CAN-FD | 1 Mbps | Circular marine connector |
| Flight Controller | Flight Computer | CAN-FD/UART | 1 Mbps/115.2 kbps | Circular marine connector |
| Flight Controller | Safety MCU | UART/RS485 | 115.2 kbps | Terminal block, direct wiring |
| Safety MCU | Flight Controller | UART/RS485 | 115.2 kbps | Terminal block, direct wiring |
| BMS | Flight Controller | CAN/CANopen | 1 Mbps | Circular marine connector |
| BMS | PDU | CAN/CANopen | 1 Mbps | Circular marine connector |
| Communication | Flight Computer | Ethernet/MQTT | 100 Mbps | Circular marine connector |
| Payload Computer | Flight Computer | USB/Ethernet | 100 Mbps | Circular marine connector |
| Safety MCU | Motor-enable relay | Direkt wiring | — | Direct wiring, normally-energized + NO contact |

---

## 7. Hava / Nem Koruması

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 (mission computer, RTC, BMS), IP68 (safety MCU) | Su geçirmezlik |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
| Kablo giriş | Cable gland (su geçirmez) | Kutu giriş çıkış noktaları |

---

## 8. Kullanım

Bu genel görünüm şu amaçlar için kullanılabilir:

1. **PCB tasarım planı:** Hangi PCB'nin ne kadar büyük olacağı, hangi bileşenleri barındıracağına karar vermek için.
2. **Mekanik entegrasyon:** PCB'lerin gemide nerede monte edileceğine karar vermek için.
3. **Güç dağıtım planı:** Hangi PCB'ye hangi gerilim verileceğine karar vermek için.
4. **İletişim planı:** Hangi PCB'nin hangi protokol ile nasıl konuşacağına karar vermek için.

---

## 9. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gerekir.
- Gerçek uçuş koşullarında elektronik dayanım kanıtı için test gerekir.

---

**Sonraki adım:** `pcb_flight_controller.sch.md` — Flight controller PCB şeması.