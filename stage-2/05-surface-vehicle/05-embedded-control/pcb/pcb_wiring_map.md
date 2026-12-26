# Kablolama ve Konnektör Haritası — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Kablolama Genel Özellikleri

| Özellik | Değer | Not |
|---|---|---|
| Kablo tipi | Marine grade, tuzlu su karşıtı | Tüm dış bağlantılar |
| Kablo izolasyonu | XLPE veya silicone, marine grade | 48V DC için uygun |
| Min. kablo kalınlığı (güç) | 4 mm² (48V ana), 1.5 mm² (sinyal) | Akıma bağlı |
| Min. kablo kalınlığı (sinyal) | 0.2 mm² | CAN, UART, GPIO için |
| Konnektör tipi | Marine grade, su geçirmez, circular | Tüm dış bağlantılar |
| Kablo bağlayıcı | Cable gland (su geçirmez) | Kutu giriş çıkışları |

---

## 2. Kablolama Haritası (PCB'ler Arası)

| Kaynak | Hedef | Kablo Tipi | Kalınlık | Konnektör | Protokol |
|---|---|---|---|---|---|
| Mission Computer | Real-Time Controller | Marine twisted pair | 0.2 mm² | Circular marine | CAN-FD, 1 Mbps |
| Mission Computer | Real-Time Controller | Marine twisted pair | 0.2 mm² | Circular marine | UART, 115.2 kbps |
| Real-Time Controller | Safety MCU | Marine twisted pair | 0.2 mm² | Terminal block | UART/RS485, 115.2 kbps |
| Real-Time Controller | IMU | Marine twisted pair | 0.2 mm² | Circular marine | I2C, 400 kHz |
| Real-Time Controller | RTK-GNSS | Marine twisted pair | 0.2 mm² | Circular marine | UART/UBX, 115.2 kbps |
| Real-Time Controller | Thruster ESC 1 | Marine power cable | 4 mm² | Circular marine | PWM, 50-400 Hz |
| Real-Time Controller | Thruster ESC 2 | Marine power cable | 4 mm² | Circular marine | PWM, 50-400 Hz |
| Real-Time Controller | Azimuth Servo 1 | Marine signal cable | 0.5 mm² | Circular marine | PWM, 50 Hz |
| Real-Time Controller | Azimuth Servo 2 | Marine signal cable | 0.5 mm² | Circular marine | PWM, 50 Hz |
| PDU | Thruster ESC 1 | Marine power cable | 4 mm² | Circular marine | 48V DC, 60A peak |
| PDU | Thruster ESC 2 | Marine power cable | 4 mm² | Circular marine | 48V DC, 60A peak |
| PDU | DC-DC 24V | Marine power cable | 2.5 mm² | Circular marine | 24V DC |
| PDU | DC-DC 12V/5V | Marine power cable | 1.5 mm² | Circular marine | 12V/5V DC |
| PDU | DC-DC 19V/12V | Marine power cable | 1.5 mm² | Circular marine | 19V/12V DC |
| BMS | PDU | Marine twisted pair | 0.2 mm² | Circular marine | CAN/CANopen |
| BMS | Real-Time Controller | Marine twisted pair | 0.2 mm² | Circular marine | CAN/CANopen |
| Safety MCU | Motor-enable relay | Direct wiring | 1.5 mm² | Direct wiring | Normally-energized + NO |
| Safety MCU | Leak sensörleri | Direct wiring | 0.5 mm² | Direct wiring | Digital input |
| Safety MCU | Derinlik sensörü | Direct wiring | 0.5 mm² | Direct wiring | Analog input |
| Mission Computer | Kamera | Marine USB cable | — | USB marine | USB 2.0 |
| Mission Computer | AIS/VHF | Marine Ethernet cable | — | RJ45 marine | Ethernet |
| Communication modem | Mission Computer | Marine Ethernet/USB | — | Circular marine | Ethernet/USB |

---

## 3. Konnektör Haritası (PCB Bazında)

| PCB | Konnektör No | İşlev | Pin Sayısı | Konnektör Tipi | Koruma |
|---|---|---|---|---|---|
| Mission Computer | J1 | Power in | 2 | Circular marine | IP67 |
| Mission Computer | J2 | CAN-FD | 3 | Circular marine | IP67 |
| Mission Computer | J3 | UART | 3 | Circular marine | IP67 |
| Mission Computer | J4 | Kamera USB | 4 | USB marine | IP67 |
| Mission Computer | J5 | Ethernet | 4 | RJ45 marine | IP67 |
| Mission Computer | J6 | GPIO | 6 | Circular marine | IP67 |
| Mission Computer | J7 | Antenna (GNSS/VHF) | 2 | RF marine | IP67 |
| Real-Time Controller | J1 | Power in | 2 | Circular marine | IP67 |
| Real-Time Controller | J2 | CAN-FD | 3 | Circular marine | IP67 |
| Real-Time Controller | J3 | UART/RS485 | 3 | Circular marine | IP67 |
| Real-Time Controller | J4 | IMU I2C | 4 | Circular marine | IP67 |
| Real-Time Controller | J5 | GNSS UART | 4 | Circular marine | IP67 |
| Real-Time Controller | J6 | ESC PWM | 3 | Circular marine | IP67 |
| Real-Time Controller | J7 | Azimuth servo | 3 | Circular marine | IP67 |
| Safety MCU | J1 | Power in | 2 | Circular marine | IP68 |
| Safety MCU | J2 | UART/RS485 | 3 | Circular marine | IP68 |
| Safety MCU | J3 | Leak sensörü | 2 | Direct wiring | IP68 |
| Safety MCU | J4 | Derinlik sensörü | 2 | Direct wiring | IP68 |
| Safety MCU | J5 | Motor-enable | 2 | Direct wiring | IP68 |
| Safety MCU | J6 | Watchdog | 2 | Direct wiring | IP68 |
| Safety MCU | J7 | Alarm output | 2 | Direct wiring | IP68 |
| BMS | J1 | Cell voltage | 17 | Circular marine | IP67 |
| BMS | J2 | Current shunt | 2 | Circular marine | IP67 |
| BMS | J3 | Temperature | 4 | Circular marine | IP67 |
| BMS | J4 | CAN/CANopen | 3 | Circular marine | IP67 |
| BMS | J5 | Cell balancing | 16 | Circular marine | IP67 |
| BMS | J6 | Contactor | 2 | Circular marine | IP67 |
| BMS | J7 | IMD | 2 | Circular marine | IP67 |
| PDU | J1 | Battery in | 2 | Circular marine (high current) | IP67 |
| PDU | J2 | Contactor | 2 | Circular marine | IP67 |
| PDU | J3 | Thruster ESC 1/2 | 4 | Circular marine (high current) | IP67 |
| PDU | J4 | DC-DC 24V | 2 | Circular marine | IP67 |
| PDU | J5 | DC-DC 12V/5V | 2 | Circular marine | IP67 |
| PDU | J6 | DC-DC 19V/12V | 2 | Circular marine | IP67 |
| PDU | J7 | EPO | 2 | Direct wiring | IP67 |
| PDU | J8 | BMS CAN | 3 | Circular marine | IP67 |

---

## 4. Kablo Renk Kodları (Önerilen)

| Fonksiyon | Renk | Not |
|---|---|---|
| 48V DC Pozitif | Kırmızı | Ana güç |
| 48V DC Negatif | Siyah | Ana ground |
| 24V DC Pozitif | Turuncu | House load |
| 12V/5V Pozitif | Yeşil | Logic |
| GND | Beyaz | Common ground |
| CAN-H | Mavi | CAN-FD |
| CAN-L | Gri | CAN-FD |
| UART-TX | Sarı | UART |
| UART-RX | Mor | UART |
| PWM | Kahverengi | Thruster/servo |
| Alarm | Kırmızı/beyaz | Safety alarm |

---

## 5. Montaj Sırası (Önerilen)

1. **Batarya → PDU** kablosu monte edilir (Class T fuse ile)
2. **PDU → Thruster ESC** kabloları monte edilir
3. **PDU → DC-DC converter** kabloları monte edilir
4. **DC-DC → Mission Computer** kablosu monte edilir
5. **DC-DC → Real-Time Controller** kablosu monte edilir
6. **PDU → Safety MCU** kablosu monte edilir
7. **PDU → BMS** kablosu monte edilir
8. **Mission Computer ↔ Real-Time Controller** CAN-FD/UART kabloları monte edilir
9. **Real-Time Controller ↔ Safety MCU** UART kablosu monte edilir
10. **Real-Time Controller → IMU/GNSS/ESC** kabloları monte edilir
11. **Safety MCU → Leak/derinlik/motor-enable** kabloları monte edilir
12. **Tüm bağlantıların su geçirmezliği testi** yapılır

---

## 6. Test ve Kalibrasyon

| Test | Açıklama | Kabul Kriteri |
|---|---|---|
| Devre� continuity testi | Tüm kabloların kesintisiz olması | 0 ohm (yaklaşık) |
| İzolasyon testi | 48V bus ile ground arası | >10 MΩ |
| Gerçek gerilim testi | Her çıkış hattında doğru gerilim | ±5% tolerans |
| İletişim testi | CAN-FD, UART, I2C bağlantısı | Hata yok |
| Su sızdırmazlık testi | Konnektör ve kablo girişleri | Su sızdırmamalı |

---

## 7. Kullanım

Bu harita şu amaçlar için kullanılabilir:

1. **Kablolama montajı:** Hangi kablo nereye gideceğine karar vermek için.
2. **Konnektör seçimi:** Hangi konnektör hangi PCB için uygun olacağına karar vermek için.
3. **Test ve kalibrasyon:** Tüm bağlantılarının test edilmesi için rehber.
4. **Mühendislik onası:** Elektrik mühendisi tarafından devre onayı için temel.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel kablolama için elektrik mühendisi onaması gerekir.
- 48V DC yüksek akım taşıyabilir; kablo kalınlığı ve fuse seçimi dikkatli yapılmalıdır.
- Marine kablolama standartları (IEC 60092-202) kontrol edilmelidir.