# Communication PCB Şeması — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Communication PCB Genel Özellikleri

| Özellik | Değer | Not |
|---|---|---|
| Ana işlemci | LTE/4G modem / AIS / VHF transponder | İletişim, telemetry, shore comms |
| PCB boyutu | 80×50 mm | 2 katman |
| Güç girişi | 12V/19V DC (PDU'dan DC-DC) | ~5-10W |
| Ana işlevler | Radio, telemetry, AIS/VHF, shore comms | Communication |

---

## 2. Pin ve Bağlantı Haritası

| Pin/Kontekör | İşlev | Bağlantı Hedefi | Protokol |
|---|---|---|---|
| J1-1 | 12V/19V power in | PDU DC-DC output | Power |
| J1-2 | GND | Common ground | Power |
| J2-1 | Ethernet-TX+ | Flight computer Ethernet | 100 Mbps |
| J2-2 | Ethernet-TX- | Flight computer Ethernet | 100 Mbps |
| J2-3 | Ethernet-RX+ | Flight computer Ethernet | 100 Mbps |
| J2-4 | Ethernet-RX- | Flight computer Ethernet | 100 Mbps |
| J3-1 | UART-TX | LTE/4G modem | UART, 115.2 kbps |
| J3-2 | UART-RX | LTE/4G modem | UART, 115.2 kbps |
| J3-3 | UART-GND | Common ground | Power |
| J4-1 | AIS-TX | AIS transponder | UART/UBX, 115.2 kbps |
| J4-2 | AIS-RX | AIS transponder | UART/UBX, 115.2 kbps |
| J4-3 | AIS-GND | Common ground | Power |
| J5-1 | VHF-TX | VHF radio | UART/Serial |
| J5-2 | VHF-RX | VHF radio | UART/Serial |
| J5-3 | VHF-GND | Common ground | Power |
| J6-1 | Antenna-LTE | LTE/4G anten | RF |
| J6-2 | Antenna-AIS | AIS anten | RF |
| J6-3 | Antenna-VHF | VHF radyo | RF |

---

## 3. Ana Bileşenler

| Bileşen | Adet | Yer | Not |
|---|---|---|---|
| LTE/4G modem | 1 | PCB merkezi | İletişim |
| AIS transponder (Class B) | 1 | PCB kenarı | Trafik gözlemi |
| VHF radio | 1 | PCB kenarı | Kıyısel iletişim |
| Ethernet port (RJ45 marine) | 1 | PCB kenarı | Shore/iletişim |
| GPIO header (40 pin) | 1 | PCB kenarı | Kontrol sinyalleri |
| Power input connector | 1 | PCB kenarı | 12V/19V DC |
| GND test point | 4 | PCB üzerinde | Test ve kalibrasyon |

---

## 4. Güç Dağıtımı (PCB İçinde)

| Devre | Giriş Gerilimi | Çıkış Gerilimi | Akım | Koruma |
|---|---|---|---|---|
| Ana güç girişi | 12V/19V DC | — | 1-2A | Fuse (per PCB) |
| LTE/4G modem | 12V/19V DC | 5V/3.3V (onboard) | 3-5W | Onboard regulator |
| AIS transponder | 12V/19V DC | 5V/3.3V (onboard) | 1-2W | Onboard regulator |
| VHF radio | 12V/19V DC | 5V/3.3V (onboard) | 1-2W | Onboard regulator |
| GPIO logic | 5V DC | 3.3V (onboard) | 0.5W | Onboard regulator |

---

## 5. Hava / Nem Koruması ve Montaj

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 | Communication kutu |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
| Montaj | 4 vida ile kutuya sabitlenir | Titreşime karşı dayanıklı |

---

## 6. Kullanım

Bu şema şu amaçlar için kullanılabilir:

1. **PCB şema çizimi:** KiCad, Eagle, Altium'da communication PCB'si için referans.
2. **Montaj kılavusu:** Hangi pinin nereye bağlanacağını gösterir.
3. **Test ve kalibrasyon:** Test point'ler ve güç girişleri için rehber.
4. **Mühendislik onası:** Hava aracı mühendisi tarafından devre onayı için temel.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- LTE/4G ve VHF freqansları yerel regülasyonlara uygun olmalıdır.