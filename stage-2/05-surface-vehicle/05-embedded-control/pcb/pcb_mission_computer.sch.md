# Mission Computer PCB Şeması — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Mission Computer PCB Genel Özellikler

| Özellik | Değer | Not |
|---|---|---|
| Ana işlemci | NVIDIA Jetson Orin Nano 8GB (veya Raspberry Pi 5) | Mission computer, edge AI |
| PCB boyutu | 100×60 mm | 4 katman |
| Güç girişi | 12V/19V DC (PDU'dan DC-DC) | ~5-10W |
| İşletim sistemi | Embedded Linux (Yocto/Buildroot) | |
| Ana işlevler | Perception, mission planning, HMI, edge AI, shore comms | Advisory only |

---

## 2. Pin ve Bağlantı Haritası

| Pin/Kontekör | İşlev | Bağlantı Hedefi | Protokol |
|---|---|---|---|
| J1-1 | 12V/19V power in | PDU DC-DC output | Power |
| J1-2 | GND | Common ground | Power |
| J2-1 | CAN-H | Real-time controller CAN-H | CAN-FD, 1 Mbps |
| J2-2 | CAN-L | Real-time controller CAN-L | CAN-FD, 1 Mbps |
| J2-3 | CAN-GND | Common ground | Power |
| J3-1 | UART-TX | Real-time controller UART-RX | UART, 115.2 kbps |
| J3-2 | UART-RX | Real-time controller UART-TX | UART, 115.2 kbps |
| J3-3 | UART-GND | Common ground | Power |
| J4-1 | USB-D+ | Kamera (USB) | USB 2.0 |
| J4-2 | USB-D- | Kamera (USB) | USB 2.0 |
| J4-3 | USB-VCC | 5V power | Power |
| J4-4 | USB-GND | Common ground | Power |
| J5-1 | Ethernet-TX+ | Ethernet (AIS/VHF/shore) | 100 Mbps |
| J5-2 | Ethernet-TX- | Ethernet (AIS/VHF/shore) | 100 Mbps |
| J5-3 | Ethernet-RX+ | Ethernet (AIS/VHF/shore) | 100 Mbps |
| J5-4 | Ethernet-RX- | Ethernet (AIS/VHF/shore) | 100 Mbps |
| J6-1 | GPIO-1 | Edge AI trigger/control | 3.3V logic |
| J6-2 | GPIO-2 | Status LED | 3.3V logic |
| J7-1 | Antenna-GNSS | GNSS alıcısı | RF |
| J7-2 | Antenna-VHF | VHF radyo | RF |

---

## 3. Ana Bileşenler

| Bileşen | Adet | Yer | Not |
|---|---|---|---|
| NVIDIA Jetson Orin Nano 8GB | 1 | PCB merkezi | Ana işlemci |
| Raspberry Pi 5 (alternatif) | 1 | PCB merkezi | Prototip alternatifi |
| microSD slot (128GB) | 1 | PCB kenarı | İşletim sistemi ve veri |
| USB 2.0 port | 2 | PCB kenarı | Kamera, dış cihazlar |
| Ethernet port (RJ45 marine) | 1 | PCB kenarı | Shore/iletişim |
| GPIO header (40 pin) | 1 | PCB kenarı | Kontrol sinyalleri |
| Power input connector | 1 | PCB kenarı | 12V/19V DC |
| GND test point | 4 | PCB üzerinde | Test ve kalibrasyon |

---

## 4. Güç Dağıtımı (PCB İçinde)

| Devre | Giriş Gerilimi | Çıkış Gerilimi | Akım | Koruma |
|---|---|---|---|---|
| Ana güç girişi | 12V/19V DC | — | 1-2A | Fuse (per PCB) |
| Jetson core | 12V/19V DC | 5V/3.3V (onboard) | 3-5W | Onboard regulator |
| GPIO logic | 5V DC | 3.3V (onboard) | 0.5W | Onboard regulator |
| Fan/cooling | 5V DC | 5V | 1W | Direct |

---

## 5. Su Geçirmezlik ve Montaj

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 | Mission computer kutu |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
| Montaj | 4 vida ile kutuya sabitlenir | Titreşime karşı dayanıklı |

---

## 6. Kullanım

Bu şema şu amaçlar için kullanılabilir:

1. **PCB şema çizimi:** KiCad, Eagle, Altium'da mission computer PCB'si için referans.
2. **Montaj kılavusu:** Hangi pinin nereye bağlanacağını gösterir.
3. **Test ve kalibrasyon:** Test point'ler ve güç girişleri için rehber.
4. **Mühendislik onası:** Elektronik mühendisi tarafından devre onayı için temel.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için elektronik mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve su sızdırmazlık testi gereklidir.
- Jetson/Raspberry Pi pinout'ları üreticiye göre değişebilir; gerçek cihaz datasheet'i kontrol edilmelidir.