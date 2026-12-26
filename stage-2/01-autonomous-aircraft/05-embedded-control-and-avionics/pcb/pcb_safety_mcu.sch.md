# Safety MCU PCB Şeması — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Safety MCU PCB Genel Özellikler

| Özellik | Değer | Not |
|---|---|---|
| Ana işlemci | STM32L476 veya TI TMS570LC43x | Safety MCU, bağımsız |
| PCB boyutu | 60×40 mm | 2 katman |
| Güç girişi | 48V DC veya 5V auxiliary | ~1-2W |
| Ana işlevler | Leak detection, grounding, over-depth, motor-enable | Safety-critical, independent |

---

## 2. Pin ve Bağlantı Haritası

| Pin/Kontekör | İşlev | Bağlantı Hedefi | Protokol |
|---|---|---|---|
| J1-1 | 48V/5V power in | PDU auxiliary / battery | Power |
| J1-2 | GND | Common ground | Power |
| J2-1 | UART-TX | Flight controller UART-RX | UART/RS485, 115.2 kbps |
| J2-2 | UART-RX | Flight controller UART-TX | UART/RS485, 115.2 kbps |
| J2-3 | UART-GND | Common ground | Power |
| J3-1 | Leak-IN | Leak sensörü (hull kompartmanı) | Digital input, 3.3V |
| J3-2 | Leak-GND | Common ground | Power |
| J4-1 | Depth-IN | Derinlik sensörü | Analog input, 0-3.3V |
| J4-2 | Depth-GND | Common ground | Power |
| J5-1 | Motor-Enable+ | Motor-enable relay (+) | Direct wiring, normally-energized |
| J5-2 | Motor-Enable- | Motor-enable relay (-) | Direct wiring, normally-open contact |
| J6-1 | Watchdog-IN | Flight controller heartbeat | Digital input, 3.3V |
| J6-2 | Watchdog-GND | Common ground | Power |
| J7-1 | Alarm-OUT | Alarm led/izmarit | Digital output, 3.3V |

---

## 3. Ana Bileşenler

| Bileşen | Adet | Yer | Not |
|---|---|---|---|
| STM32L476 / TMS570LC43x | 1 | PCB merkezi | Safety MCU, bağımsız |
| Windowed watchdog chip | 1 | PCB kenarı | Motor-enable cutoff on timeout |
| Motor-enable relay (passive) | 1 | PCB kenarı | Thrusters-to-safe-state fiziksel kesme |
| Leak sensor interface | 3 | PCB kenarı | Hull kompartmanlarında |
| Depth sensor interface | 1 | PCB kenarı | Over-depth/under-keel protection |
| Power input connector | 1 | PCB kenarı | 48V/5V DC |
| GND test point | 4 | PCB üzerinde | Test ve kalibrasyon |

---

## 4. Güç Dağıtımı (PCB İçinde)

| Devre | Giriş Gerilimi | Çıkış Gerilimi | Akım | Koruma |
|---|---|---|---|---|
| Ana güç girişi | 48V/5V DC | — | 0.2-0.5A | Fuse (per PCB) |
| Safety MCU core | 48V/5V DC | 3.3V (onboard LDO) | 0.1W | Onboard regulator |
| Watchdog | 3.3V DC | 3.3V | 0.05W | Direct |
| Motor-enable relay | 48V/5V DC (coil) | — | 0.1W | Direct, normally-energized |
| Alarm output | 3.3V DC | 3.3V | 0.02W | Direct |

---

## 5. Hava / Nem Koruması ve Montaj

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP68 | Safety MCU en kritik kutu, en yüksek koruma |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
| Montaj | 4 vida ile ayrı kutuya sabitlenir | Flight controller'dan fiziksel ayrım |
| Fiziksel ayrım | Flight controller PCB'den en az 10 cm | Safety-critical ayrım |

---

## 6. Kullanım

Bu şema şu amaçlar için kullanılabilir:

1. **PCB şema çizimi:** KiCad, Eagle, Altium'da safety MCU PCB'si için referans.
2. **Montaj kılavusu:** Hangi pinin nereye bağlanacağını gösterir.
3. **Test ve kalibrasyon:** Test point'ler ve güç girişleri için rehber.
4. **Mühendislik onası:** Hava aracı mühendisi tarafından devre onayı için temel.
5. **Güvenlik onası:** Motor-enable fiziksel kesme ve watchdog zinciri için güvenlik incelemesi.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- Safety MCU'nun uyumluluğu için dış onay gereklidir.
- Motor-enable relay fiziksel kesme işlemi donanım düzeyinde zorunlu kılınmalıdır.