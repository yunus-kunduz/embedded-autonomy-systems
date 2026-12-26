# Elektronik Şemaları ve PCB Dosyaları — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosyalar elektronik şema ve PCB tasarım niyetini içerir; fiziksel PCB üretimi için Gerber dosyaları ve Gerber/CAM işlemleri gereklidir. Fiziksel inşaat için elektronik mühendisi onayı gerekir.

---

## 1. PCB Paket Yapısı

| Dosya | İçerik |
|---|---|
| `pcb_overview.md` | PCB genel görünüm, üç seviyeli ayrım, katman sayısı, boyutlar |
| `pcb_mission_computer.sch.md` | Mission computer PCB şeması (Jetson/Raspberry Pi arayüzleri) |
| `pcb_rtc.sch.md` | Real-time controller PCB şeması (STM32H743) |
| `pcb_safety_mcu.sch.md` | Safety MCU PCB şeması (STM32L4/TMS570) |
| `pcb_bms.sch.md` | BMS PCB şeması (16S LiFePO4) |
| `pcb_pdu.sch.md` | PDU / güç dağıtım şeması (48V DC bus, fuse, contactor, EPO) |
| `pcb_wiring_map.md` | Kablolama ve konnektör haritası (tüm PCB'ler arası bağlantı) |
| `pcb_gerber_note.md` | Gerber dosyası notları ve üretim talimatları |

---

## 2. PCB Genel Özellikler

| Özellik | Değer | Not |
|---|---|---|
| PCB adedi | 4 adet (mission computer, real-time controller, safety MCU, BMS) | Ayrı PCB'ler, fiziksel ayrım |
| Katman sayısı | 2-4 katman (misión computer 4 katman, diğerleri 2 katman) | Karmaşık bağlantılar için 4 katman |
| PCB boyutu | Mission computer: 100×60 mm; Diğerleri: 80×50 mm | Marine kutu içine sığacak boyut |
| Malzeme | FR-4, marine grade, conformal kaplamalı | Tuzlu su karşıtı |
| Min. trace genişliği | 0.2 mm (sinyal), 1.0 mm (güç) | 48V bus için geniş trace |
| Min. via boyutu | 0.3 mm delik, 0.6 mm pad | |
| İzolasyon | 48V bus için en az 3 mm clearance | Güvenlik için |

---

## 3. PCB Ayrımı (Three-Level Architecture)

| PCB | Sorumluluk | Safety-critical | Bağlantı |
|---|---|---|---|
| Mission Computer PCB | Perception, planning, HMI, edge AI, shore comms | Hayır (advisory only) | CAN-FD/UART → Real-time controller |
| Real-Time Controller PCB | Control loops, thruster allocation, IMU read | Hayır (safety MCU gate ile) | CAN-FD/UART ↔ Mission computer; UART/RS485 ↔ Safety MCU |
| Safety MCU PCB | Leak, grounding, over-depth, motor-enable | Evet (bağımsız) | UART/RS485 ↔ Real-time controller; direkt wiring → Motor-enable relay |
| BMS PCB | Batarya monitoring, SOC/SOH, cell balancing, protection | Evet (güç kesme) | CAN/CANopen → PDU/real-time controller |

---

## 4. Kullanım

Bu dosyalar şu amaçlar için kullanılabilir:

1. **PCB tasarımı:** KiCad, Eagle, Altium veya benzeri PCB yazılımında şema çizimi için referans.
2. **PCB üretimi:** Gerber dosyaları üretimi için CAM işlemleri için temel.
3. **Montaj:** Konnektör ve pin haritası ile monte işlemi için rehber.
4. **Mühendislik onası:** Elektronik mühendisi tarafından devre onayı için temel.

---

## 5. Sınırlılıklar

- Bu dosyalar host-reference / plans onlydır.
- Fiziksel PCB üretimi için elektronik mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve su sızdırmazlık testi gereklidir.
- Gerçek deniz koşullarında elektronik dayanım kanıtı için test gerekir.

---

**Sonraki adım:** `pcb_overview.md` — PCB genel görünüm ve teknik özellikler.