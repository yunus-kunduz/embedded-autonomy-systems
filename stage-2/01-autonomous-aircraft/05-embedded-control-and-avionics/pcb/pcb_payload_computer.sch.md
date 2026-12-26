# Payload Computer PCB Şeması — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Payload Computer PCB Genel Özellikleri

| Özellik | Değer | Not |
|---|---|---|
| Ana işlemci | Jetson Nano / Raspberry Pi 5 | Edge AI, perception, mission planning |
| PCB boyutu | 80×50 mm | 2 katman |
| Güç girişi | 12V/19V DC (PDU'dan DC-DC) | ~10-15W |
| Ana işlevler | Kamera, Lidar işleme, edge AI, payload management | Payload management |

---

## 2. Pin ve Bağlantı Haritası

| Pin/Kontekör | İşlev | Bağlantı Hedefi | Protokol |
|---|---|---|---|
| J1-1 | 12V/19V power in | PDU DC-DC output | Power |
| J1-2 | GND | Common ground | Power |
| J2-1 | Ethernet-TX+ | Flight controller Ethernet | 100 Mbps |
| J2-2 | Ethernet-TX- | Flight controller Ethernet | 100 Mbps |
| J2-3 | Ethernet-RX+ | Flight controller Ethernet | 100 Mbps |
| J2-4 | Ethernet-RX- | Flight controller Ethernet | 100 Mbps |
| J3-1 | USB-D+ | Kamera (USB) | USB 2.0 |
| J3-2 | USB-D- | Kamera (USB) | USB 2.0 |
| J3-3 | USB-VCC | 5V power | Power |
| J3-4 | USB-GND | Common ground | Power |
| J4-1 | Lidar-TX | Lidar sensörü | UART/Serial |
| J4-2 | Lidar-RX | Lidar sensörü | UART/Serial |
| J4-3 | Lidar-GND | Common ground | Power |
| J5-1 | GPIO-1 | Edge AI trigger/control | 3.3V logic |
| J5 | 2 | GPIO-2 | Status LED | 3.3V logic |
| J6 | 1 | Antenna-GNSS | GNSS alıcısı | RF |
| J6 | 2 | Antenna-VHF | VHF radyo | RF |

---

## 3. Ana Bileşenler

| Bileşen | Adet | Yer | Not |
|---|---|---|---|
| Jetson Nano / Raspberry Pi 5 | 1 | PCB merkezi | Ana işlemci |
| microSD slot (128GB) | 1 | PCB kenarı | İşletim sistemi ve veri |
| USB 2.0 port | 2 | PCB kenarı | Kamera, dış cihazlar |
| Ethernet port (RJ45 marine) | 1 | PCB kenarı | Flight controller ile bağlantı |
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

## 5. Hava / Nem Koruması ve Montaj

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 | Payload computer kutu |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
| Montaj | 4 vida ile kutuya sabitlenir | Titreşime karşı dayanıklı |

---

## 6. Kullanım

Bu şema şu amaçlar için kullanılabilir:

1. **PCB şema çizimi:** KiCad, Eagle, Altium'da payload computer PCB'si için referans.
2. **Montaj kılavusu:** Hangi pinin nereye bağlanacağını gösterir.
3. **Test ve kalibrasyon:** Test point'ler ve güç girişleri için rehber.
4. **Mühendislik onası:** Hava aracı mühendisi tarafından devre onayı için temel.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- Jetson Nano/Raspberry Pi pinout'u üretici datasheet'i ile doğrulanmalıdır.