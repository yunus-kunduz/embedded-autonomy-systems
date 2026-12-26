# PDU / Güç Dağıtım Şeması — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P4 — Power & Energy (PDU PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. PDU PCB Genel Özellikleri

| Özellik | Değer | Not |
|---|---|---|
| Ana bus gerilimi | 48V DC nominal (51.2V LiPo) | |
| PCB boyutu | 100×80 mm | 2-4 katman |
| Max akım | 200-400A (ana fuse ile) | Class T fuse ile korumalı |
| Ana işlevler | Güç dağıtım, fuse koordinasyonu, contactor kontrolü, EPO | 48V DC bus merkezi |

---

## 2. Pin ve Bağlantı Haritası

| Pin/Kontekör | İşlev | Bağlantı Hedefi | Protokol |
|---|---|---|---|
| J1-1 | Battery+ | Batarya pozitif terminali | 48V DC, 200-400A |
| J1-2 | Battery- | Batarya negatif terminali | 48V DC, 200-400A |
| J2-1 | Contactor+ | Contactor (+) | 48V DC, 200A+ |
| J2-2 | Contactor- | Contactor (-) | 48V DC, 200A+ |
| J3-1 | VTOL-ESC-1+ | VTOL Thruster ESC 1 pozitif | 48V DC, 30A cont / 60A peak |
| J3-2 | VTOL-ESC-1- | VTOL Thruster ESC 1 negatif | 48V DC |
| J3-3 | VTOL-ESC-2+ | VTOL Thruster ESC 2 pozitif | 48V DC, 30A cont / 60A peak |
| J3-4 | VTOL-ESC-2- | VTOL Thruster ESC 2 negatif | 48V DC |
| J3-5 | VTOL-ESC-3+ | VTOL Thruster ESC 3 pozitif | 48V DC, 30A cont / 60A peak |
| J3-6 | VTOL-ESC-3- | VTOL Thruster ESC 3 negatif | 48V DC |
| J3-7 | VTOL-ESC-4+ | VTOL Thruster ESC 4 pozitif | 48V DC, 30A cont / 60A peak |
| J3-8 | VTOL-ESC-4- | VTOL Thruster ESC 4 negatif | 48V DC |
| J4-1 | Forward-ESC-1+ | Forward Thruster ESC 1 pozitif | 48V DC, 30A cont / 60A peak |
| J4-2 | Forward-ESC-1- | Forward Thruster ESC 1 negatif | 48V DC |
| J4-3 | Forward-ESC-2+ | Forward Thruster ESC 2 pozitif | 48V DC, 30A cont / 60A peak |
| J4-4 | Forward-ESC-2- | Forward Thruster ESC 2 negatif | 48V DC |
| J5-1 | DC-DC-24V+ | DC-DC 48V→24V | 24V DC, 200W |
| J5-2 | DC-DC-24V- | DC-DC 48V→24V | GND |
| J6-1 | DC-DC-12V+ | DC-DC 48V→12V/5V | 12V/5V DC, 100W |
| J6-2 | DC-DC-12V- | DC-DC 48V→12V/5V | GND |
| J7-1 | DC-DC-19V+ | DC-DC 48V→19V/12V | 19V/12V DC, 150W |
| J7-2 | DC-DC-19V- | DC-DC 48V→19V/12V | GND |
| J8-1 | EPO-IN | Acil durdurma düğmesi | Direct, normally-energized |
| J8-2 | EPO-GND | Common ground | Power |
| J9-1 | BMS-CAN-H | BMS CAN-H | CAN/CANopen, 1 Mbps |
| J9-2 | BMS-CAN-L | BMS CAN-L | CAN/CANopen, 1 Mbps |
| J9-3 | BMS-CAN-GND | Common ground | Power |

---

## 3. Ana Bileşenler

| Bileşen | Adet | Yer | Not |
|---|---|---|---|
| Class T fuse (58V 200-400A) | 1 | Batarya pozitif yakınında | Ana short-circuit koruması |
| Contactor (magnetic latching) 48V 200A+ | 1 | Ana bus üzerinden | Battery-bus bağlantısı |
| Pre-charge resistor | 1 | Contactor parallel | Inrush current sınırlama |
| DC-DC converter 48V→24V 200W | 1 | PDU üzerinde | Thruster/servo için |
| DC-DC converter 48V→12V/5V 100W | 1 | PDU üzerinde | Elektronikler için |
| DC-DC converter 48V→19V/12V 150W | 1 | PDU üzerinde | Mission computer için |
| Branch fuses (per thruster/converter) | 6 | Her çıkış hattına | Selective coordination |
| Power input connector | 1 | PCB kenarı | 48V DC |
| GND bus bar | 1 | PCB üzerinde | Common ground |

---

## 4. Güç Dağıtım Haritası

| Hedef | Gerilim | Max Akım | Koruma |
|---|---|---|---|
| VTOL Thruster ESC 1 | 48V DC | 60A peak | Branch fuse |
| VTOL Thruster ESC 2 | 48V DC | 60A peak | Branch fuse |
| VTOL Thruster ESC 3 | 48V DC | 60A peak | Branch fuse |
| VTOL Thruster ESC 4 | 48V DC | 60A peak | Branch fuse |
| Forward Thruster ESC 1 | 48V DC | 60A peak | Branch fuse |
| Forward Thruster ESC 2 | 48V DC | 60A peak | Branch fuse |
| DC-DC 24V | 48V DC | 200W | Branch fuse |
| DC-DC 12V/5V | 48V DC | 100W | Branch fuse |
| DC-DC 19V/12V | 48V DC | 150W | Branch fuse |
| Auxiliary (BMS, safety MCU) | 48V DC | 50W | Direct, always on |

---

## 5. EPO (Emergency Power Off) Şeması

```
EPO Düğmesi ──► Contactor Coil ──► Açık (normalde)
                 │
                 └─► Tüm yüksek güç contactorları açık
                 
Normal durum: Contactor kapalı (güç akıyor)
EPO basıldığında: Contactor açık (güç kesilir)
Auxiliary power: BMS ve safety MCU çalışmaya devam eder
```

---

## 6. Hava / Nem Koruması ve Montaj

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 | PDU kutu |
| Konnektör | Marine grade, high current, su geçirmez | 48V DC yüksek akım için |
| Montaj | 4 vida ile kutuya sabitlenir | Titreşime karşı dayanıklı |
| Bus bar | Bakır, tinlenmiş bakır | 48V DC yüksek akım |

---

## 7. Kullanım

Bu şema şu amaçlar için kullanılabilir:

1. **PCB şema çizimi:** KiCad, Eagle, Altium'da PDU PCB'si için referans.
2. **Montaj kılavusu:** Hangi pinin nereye bağlanacağını gösterir.
3. **Test ve kalibrasyon:** Test point'ler ve güç girişleri için rehber.
4. **Mühendislik onası:** Hava aracı mühendisi tarafından devre onayı için temel.
5. **Güç güvenliği:** Fuse koordinasyonu ve EPO için güvenlik incelemesi.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- 48V DC yüksek akım taşıyabilir; fuse seçimi dikkatli yapılmalıdır.
- Hava aracı DC distribution standartları kontrol edilmelidir.