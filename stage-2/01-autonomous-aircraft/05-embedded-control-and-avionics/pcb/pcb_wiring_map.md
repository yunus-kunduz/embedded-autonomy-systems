# Kablolama ve Konnektör Haritası — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Kablolama Genel Özellikleri

| Özellik | Değer | Not |
|---|---|---|
| Kablo tipi | Hava aracı grade, titreşim karşıtı | Tüm dış bağlantılar |
| Kablo izolasyonu | XLPE veya silicone, hava aracı grade | 48V DC için uygun |
| Min. kablo kalınlığı (güç) | 4 mm² (48V ana), 1.5 mm² (sinyal) | Akıma bağlı |
| Min. kablo kalınlığı (sinyal) | 0.2 mm² | CAN, UART, GPIO için |
| Konnektör tipi | Marine grade, su / hava geçirmez, circular | Tüm dış bağlantılar |
| Kablo bağlayıcı | Cable gland (su / hava geçirmez) | Kutu giriş çıkış noktaları |

---

## 2. Kablolama Haritası (PCB'ler Arası)

| Kaynak | Hedef | Kablo Tipi | Kalınlık | Konnektör | Protokol |
|---|---|---|---|---|---|
| Flight Computer | Real-Time Controller | Hava aracı twisted pair | 0.2 mm² | Circular hava aracı | CAN-FD, 1 Mbps |
| Flight Computer | Real-Time Controller | Hava aracı twisted pair | 0.2 mm² | Circular hava aracı | UART, 115.2 kbps |
| Flight Controller | Safety MCU | Hava aracı twisted pair | 0.2 mm² | Terminal block | UART/RS485, 115.2 kbps |
| Flight Controller | IMU | Hava aracı twisted pair | 0.2 mm² | Circular hava aracı | I2C, 400 kHz |
| Flight Controller | RTK-GNSS | Hava aracı twisted pair | 0.2 mm² | Circular hava aracı | UART/UBX, 115.2 kbps |
| Flight Controller | Thruster ESC 1 | Hava aracı power cable | 4 mm² | Circular hava aracı | PWM, 50-400 Hz |
| Flight Controller | Thruster ESC 2 | Hava aracı power cable | 4 mm² | Circular hava aracı | PWM, 50-400 Hz |
| Flight Controller | Thruster ESC 3 | Hava aracı power cable | 4 mm² | Circular hava aracı | PWM, 50-400 Hz |
| Flight Controller | Thruster ESC 4 | Hava aracı power cable | 4 mm² | Circular hava aracı | PWM, 50-400 Hz |
| Flight Controller | Forward Thruster ESC 1 | Hava aracı power cable | 4 mm² | Circular hava aracı | PWM, 50-400 Hz |
| Flight Controller | Forward Thruster ESC 2 | Hava aracı power cable | 4 mm² | Circular hava aracı | PWM, 50-400 Hz |
| Flight Controller | Azimuth Servo 1 | Hava aracı signal cable | 0.5 mm² | Circular hava aracı | PWM, 50 Hz |
| Flight Controller | Azimuth Servo 2 | Hava aracı signal cable | 0.5 mm² | Circular hava aracı | PWM, 50 Hz |
| Flight Controller | Azimuth Servo 3 | Hava aracı signal cable | 0.5 mm² | Circular hava aracı | PWM, 50 Hz |
| Flight Controller | Azimuth Servo 4 | Hava aracı signal cable | 0.5 mm² | Circular hava aracı | PWM, 50 Hz |
| PDU | VTOL Thruster ESC 1 | Hava aracı power cable | 4 mm² | Circular hava aracı | 48V DC, 60A peak |
| PDU | VTOL Thruster ESC 2 | Hava aracı power cable | 4 mm² | Circular hava aracı | 48V DC, 60A peak |
| PDU | VTOL Thruster ESC 3 | Hava aracı power cable | 4 mm² | Circular hava aracı | 48V DC, 60A peak |
| PDU | VTOL Thruster ESC 4 | Hava aracı power cable | 4 mm² | Circular hava aracı | 48V DC, 60A peak |
| PDU | Forward Thruster ESC 1 | Hava aracı power cable | 4 mm² | Circular hava aracı | 48V DC, 60A peak |
| PDU | Forward Thruster ESC 2 | Hava aracı power cable | 4 mm² | Circular hava aracı | 48V DC, 60A peak |
| PDU | DC-DC 24V | Hava aracı power cable | 2.5 mm² | Circular hava aracı | 24V DC |
| PDU | DC-DC 12V/5V | Hava aracı power cable | 1.5 mm² | Circular hava aracı | 12V/5V DC |
| PDU | DC-DC 19V/12V | Hava aracı power cable | 1.5 mm² | Circular hava aracı | 19V/12V DC |
| BMS | Flight Controller | Hava aracı twisted pair | 0.2 mm² | Circular hava aracı | CAN/CANopen |
| BMS | PDU | Hava aracı twisted pair | 0.2 mm² | Circular hava aracı | CAN/CANopen |
| Communication | Flight Computer | Hava aracı Ethernet/USB | — | Circular hava aracı | Ethernet/USB |
| Payload Computer | Flight Computer | Hava aracı Ethernet/USB | — | Circular hava aracı | Ethernet/USB |
| Safety MCU | Motor-enable relay | Direkt wiring | 1.5 mm² | Direkt wiring | Normally-energized + NO contact |
| Safety MCU | Leak sensörleri | Direkt wiring | 0.5 mm² | Direkt wiring | Digital input |
| Safety MCU | Derinlik sensörü | Direkt wiring | 0.5 mm² | Direkt wiring | Analog input |
| Mission Computer | Kamera | Hava aracı USB cable | — | USB hava aracı | USB 2.0 |
| Mission Computer | AIS/VHF | Hava aracı Ethernet cable | — | RJ45 hava aracı | Ethernet |
| Communication modem | Flight Computer | Hava aracı Ethernet/USB | — | Circular hava aracı | Ethernet/USB |
| Communication modem | Radyo anten | RF coax | RF kablosu | RF hava aracı | Anten yüksekliği |

---

## 3. Konnektör Haritası (PCB Bazında)

| PCB | Konnektör No | İşlev | Pin Sayısı | Konnektör Tipi | Koruma |
|---|---|---|---|---|---|
| Flight Computer | J1 | Power in | 2 | Circular hava aracı | IP67 |
| Flight Computer | J2 | CAN-FD | 3 | Circular hava aracı | IP67 |
| Flight Computer | J3 | UART | 3 | Circular hava aracı | IP67 |
| Flight Computer | J4 | Kamera USB | 4 | USB hava aracı | IP67 |
| Flight Computer | J5 | Ethernet | 4 | RJ45 hava aracı | IP67 |
| Flight Computer | J6 | GPIO | 6 | Circular hava aracı | IP67 |
| Flight Computer | J7 | Antenna (GNSS/VHF) | 2 | RF hava aracı | IP67 |
| Real-Time Controller | J1 | Power in | 2 | Circular hava aracı | IP67 |
| Real-Time Controller | J2 | CAN-FD | 3 | Circular hava aracı | IP67 |
| Real-Time Controller | J3 | UART/RS485 | 3 | Circular hava aracı | IP67 |
| Real-Time Controller | J4 | IMU I2C | 4 | Circular hava aracı | IP67 |
| Real-Time Controller | J5 | GNSS UART | 4 | Circular hava aracı | IP67 |
| Real-Time Controller | J6 | ESC PWM | 3 | Circular hava aracı | IP67 |
| Real-Time Controller | J7 | Azimuth servo | 3 | Circular hava aracı | IP67 |
| Safety MCU | J1 | Power in | 2 | Circular hava aracı | IP68 |
| Safety MCU | J2 | UART/RS485 | 3 | Circular hava aracı | IP68 |
| Safety MCU | J3 | Leak sensörü | 2 | Direkt wiring | IP68 |
| Safety MCU | J4 | Derinlik sensörü | 2 | Direkt wiring | IP68 |
| Safety MCU | J5 | Motor-enable | 2 | Direkt wiring | IP68 |
| Safety MCU | J6 | Watchdog | 2 | Direkt wiring | IP68 |
| Safety MCU | J7 | Alarm output | 2 | Direkt wiring | IP68 |
| BMS | J1 | Cell voltage | 13 | Circular hava aracı | IP67 |
| BMS | J2 | Current shunt | 2 | Circular hava aracı | IP67 |
| BMS | J3 | Temperature | 4 | Circular hava aracı | IP67 |
| BMS | J4 | CAN/CANopen | 3 | Circular hava aracı | IP67 |
| BMS | J5 | Cell balancing | 12 | Circular hava aracı | IP67 |
| BMS | J6 | Contactor | 2 | Circular hava aracı | IP67 |
| BMS | J7 | IMD | 2 | Circular hava aracı | IP67 |
| PDU | J1 | Battery in | 2 | Circular hava aracı (high current) | IP67 |
| PDU | J2 | Contactor | 2 | Circular hava aracı | IP67 |
| PDU | J3 | VTOL Thruster ESC 1-2 | 4 | Circular hava aracı (high current) | IP67 |
| PDU | J4 | Forward Thruster ESC 1-2 | 4 | Circular hava aracı (high current) | IP67 |
| PDU | J5 | DC-DC 24V | 2 | Circular hava aracı | IP67 |
| PDU | J6 | DC-DC 12V/5V | 2 | Circular hava aracı | IP67 |
| PDU | J6 | DC-DC 19V/12V | 2 | Circular hava aracı | IP67 |
| PDU | J7 | EPO | 2 | Direkt wiring | IP67 |
| PDU | J8 | BMS CAN | 3 | Circular hava aracı | IP67 |
| Communication | J1 | Power in | 2 | Circular hava aracı | IP67 |
| Communication | J2 | Ethernet | 4 | RJ45 hava aracı | IP67 |
| Communication | J3 | LTE/4G UART | 3 | Circular hava aracı | IP67 |
| Communication | J4 | AIS UART | 3 | Circular hava aracı | IP67 |
| Communication | J5 | VHF UART | 3 | Circular hava aracı | IP67 |
| Communication | J6 | Antenna (LTE/AIS/VHF) | 3 | RF hava aracı | IP67 |
| Payload Computer | J1 | Power in | 2 | Circular hava aracı | IP67 |
| Payload Computer | J2 | Ethernet | 4 | RJ45 hava aracı | IP67 |
| Payload Computer | J3 | Kamera USB | 4 | USB hava aracı | IP67 |
| Payload Computer | J4 | Lidar UART | 3 | Circular hava aracı | IP67 |
| Payload Computer | J5 | GPIO | 6 | Circular hava aracı | IP67 |
| Payload Computer | J6 | Antenna (GNSS/VHF) | 2 | RF hava aracı | IP67 |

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

| Adım | İşlem |
|------|-------|
| 1 | Batarya → PDU kablosu monte edilir (Class T fuse ile) |
| 2 | PDU → VTOL Thruster ESC kabloları monte edilir |
| 3 | PDU → Forward Thruster ESC kabloları monte edilir |
| 4 | PDU → DC-DC converter kabloları monte edilir |
| 5 | DC-DC → Flight Computer kablosu monte edilir |
| 6 | DC-DC → Real-Time Controller kablosu monte edilir |
| 7 | PDU → Safety MCU kablosu monte edilir |
| 8 | PDU → BMS kablosu monte edilir |
| 9 | Flight Computer ↔ Real-Time Controller CAN-FD/UART kabloları monte edilir |
| 10 | Flight Controller → Safety MCU UART kablosu monte edilir |
| 11 | Flight Controller → IMU/GNSS/ESC kabloları monte edilir |
| 12 | Safety MCU → Leak/derinlik/motor-enable kabloları monte edilir |
| 13 | Tüm bağlantıların hava sızdırmazlığı testi yapılır |

---

## 6. Test ve Kalibrasyon

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Devre continuity testi | Multimetre | 0 ohm (yaklaşık), kesinti yok |
| İzolasyon testi | 500V megaohm metre | >10 MΩ (48V bus ile ground arası) |
| Gerçek gerilim testi | Multimetre (DC) | ±5% tolerans, doğru polarity |
| İletişim testi | Osciloskop / Logic analizör | CAN-FD, UART paket kaybı yok |
| Hava sızdırmazlık testi | Hava basınç testi | Konnektör ve kablo girişlerinde sızdırmazlık |
| Titreşim testi | Gerçek uçuş koşullarında | Kablo kopması, bağlantı bozulması yok |

---

## 7. Kullanım

Bu harita şu amaçlar için kullanılabilir:

1. **Kablolama montajı:** Hangi kablo nereye gideceğine karar vermek için.
2. **Konnektör seçimi:** Hangi konnektör hangi PCB için uygun olacağına karar vermek için.
3. **Test ve kalibrasyon:** Tüm bağlantılarının test edilmesi için rehber.
4. **Mühendislik onası:** Hava aracı mühendisi tarafından devre onayı için temel.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel kablolama için hava aracı mühendisi onaması gerekir.
- 48V DC yüksek akım taşıyabilir; kablo kalınlığı ve fuse seçimi dikkatle yapılmalıdır.
- Hava aracı kablolama standartları kontrol edilmelidir.
- Hava sızdırmazlık testi gerekir.

---

**Sonraki adım:** `pcb_gerber_note.md` — Gerber dosyası notları ve üretim talimatları.