# Konnektör Haritası — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu harita fiziksel konnektör referansıdır. Fiziksel montaj için imalat ve mühendislik onayı gerekir.

---

## 1. Konnektör Genel Özellikleri

| Özellik | Değer | Not |
|---------|-------|-----|
| Konnektör tipi | Marine/robot grade, circular, su/hava geçirmez | IP67/IP68 |
| Pin sayısı | 2-17 pin (işleve göre) | |
| Koruma | IP67 (ana kutular), IP68 (kritik) | Tuzlu su ve nem karşıtı |
| Kilitleme | Bayonet veya screw-lock | Titreşime karşı |
| Malzeme | Paslanmaz çelik / robot alüminyum | Korozyon karşıtı |
| İzolasyon | Robot grade plastik | 48V DC için uygun |

---

## 2. Konnektör Haritası (PCB Bazında)

### MCU Board (STM32H7 + secure element)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 48V/12V Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | CAN-H | Mavi | SoC carrier CAN-H | CAN-FD, 1 Mbps |
| J2 | 2 | CAN-L | Gri | SoC carrier CAN-L | CAN-FD, 1 Mbps |
| J2 | 3 | CAN-GND | Beyaz | Common Ground | Power |
| J3 | 1 | UART-TX | Sarı | Bacak kontrolör UART-RX | UART/RS485, 115.2 kbps |
| J3 | 2 | UART-RX | Mor | Bacak kontrolör UART-TX | UART/RS485, 115.2 kbps |
| J3 | 3 | UART-GND | Beyaz | Common Ground | Power |
| J4 | 1 | I2C-SCL | - | IMU | I2C, 400 kHz |
| J4 | 2 | I2C-SDA | - | IMU | I2C, 400 kHz |
| J4 | 3 | I2C-VCC | Kırmızı | 3.3V Power | Power |
| J4 | 4 | I2C-GND | Siyah | Common Ground | Power |
| J5 | 1 | SPI-MOSI | - | Sensörler | SPI |
| J5 | 2 | SPI-MISO | - | Sensörler | SPI |
| J5 | 3 | SPI-SCLK | - | Sensörler | SPI |
| J5 | 4 | SPI-CS | - | Sensörler | SPI |
| J6 | 1 | GPIO-1 | - | Edge AI Trigger | 3.3V logic |
| J6 | 2 | GPIO-2 | - | Status LED | 3.3V logic |
| J7 | 1 | Antenna-GNSS | - | GNSS alıcısı | RF |
| J7 | 2 | Antenna-Radyo | - | Radyo modül | RF |

### SoC Carrier (Jetson Orin Nano / i.MX8)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 12V/19V Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | CAN-H | Mavi | MCU board CAN-H | CAN-FD, 1 Mbps |
| J2 | 2 | CAN-L | Gri | MCU board CAN-L | CAN-FD, 1 Mbps |
| J2 | 3 | CAN-GND | Beyaz | Common Ground | Power |
| J3 | 1 | UART-TX | Sarı | Radyo modül UART-RX | UART, 115.2 kbps |
| J3 | 2 | UART-RX | Mor | Radyo modül UART-TX | UART, 115.2 kbps |
| J3 | 3 | UART-GND | Beyaz | Common Ground | Power |
| J4 | 1 | USB-D+ | - | Kamera | USB 2.0 |
| J4 | 2 | USB-D- | - | Kamera | USB 2.0 |
| J4 | 3 | USB-VCC | Kırmızı | 5V Power | Power |
| J4 | 4 | USB-GND | Siyah | Common Ground | Power |
| J5 | 1 | Ethernet-TX+ | - | LiDAR/ToF | 100 Mbps |
| J5 | 2 | Ethernet-TX- | - | LiDAR/ToF | 100 Mbps |
| J5 | 3 | Ethernet-RX+ | - | LiDAR/ToF | 100 Mbps |
| J5 | 4 | Ethernet-RX- | - | LiDAR/ToF | 100 Mbps |
| J6 | 1 | GPIO-1 | - | Edge AI Trigger | 3.3V logic |
| J6 | 2 | GPIO-2 | - | Status LED | 3.3V logic |

### Bacak Kontrolör PCB (6 adet, her biri aynı)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 12V/5V Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | CAN-H | Mavi | MCU board CAN-H | CAN-FD, 1 Mbps |
| J2 | 2 | CAN-L | Gri | MCU board CAN-L | CAN-FD, 1 Mbps |
| J2 | 3 | CAN-GND | Beyaz | Common Ground | Power |
| J3 | 1 | PWM-1 | - | Aktüatör 1 (coxa) | PWM, 50-400 Hz |
| J3 | 2 | PWM-2 | - | Aktüatör 2 (femur) | PWM, 50-400 Hz |
| J3 | 3 | PWM-3 | - | Aktüatör 3 (tibia) | PWM, 50-400 Hz |
| J3 | 4 | PWM-GND | Siyah | Common Ground | Power |
| J4 | 1 | Encoder-A | - | Aktüatör 1 enkoder | Digital input |
| J4 | 2 | Encoder-B | - | Aktüatör 1 enkoder | Digital input |
| J4 | 3 | Encoder-VCC | Kırmızı | 3.3V Power | Power |
| J4 | 4 | Encoder-GND | Siyah | Common Ground | Power |
| J5 | 1 | Foot-Force-1 | - | Ayak fuerza sensörü | Analog input, 0-3.3V |
| J5 | 2 | Foot-Force-GND | Siyah | Common Ground | Power |

### Yük Kaseti (Payload Cassette)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1-8 | Latch-1 ... Latch-8 | Kırmızı | Latch micro-actuator 1-8 | PWM/power, fail-closed |
| J2 | 1-8 | Presence-1 ... Presence-8 | - | Cell presence sensör 1-8 | Digital input |
| J3 | 1-8 | Lock-1 ... Lock-8 | - | Cell lock sensör 1-8 | Digital input |
| J4 | 1 | Arm-Switch | - | Keyed arm switch | Digital input, normally-open |
| J4 | 2 | Arm-GND | Siyah | Common Ground | Power |
| J5 | 1 | Cell-ID-1 ... Cell-ID-8 | - | Hücre ID (1-wire/I2C) | Digital input |

### BMS Board (6S1P)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1-7 | Cell-V1 ... Cell-V7 | - | Hücre 1-7 voltajı | Analog input |
| J2 | 1 | Current-Shunt+ | - | Akım sensörü shunt + | Analog input |
| J2 | 2 | Current-Shunt- | - | Akım sensörü shunt - | Analog input |
| J3 | 1-4 | Temp-1 ... Temp-4 | - | Sıcaklık sensörü (NTC) | Analog input |
| J4 | 1 | CAN-H | Mavi | PDU/MCU CAN-H | CAN/CANopen, 1 Mbps |
| J4 | 2 | CAN-L | Gri | PDU/MCU CAN-L | CAN/CANopen, 1 Mbps |
| J4 | 3 | CAN-GND | Beyaz | Common ground | Power |
| J5 | 1-5 | Bal-1 ... Bal-5 | - | Hücre dengeleme MOSFET | Direct output |
| J6-1 | Contactor+ | Kırmızı | Contactor (+) | Direct output, high current |
| J6-2 | Contactor- | Siyah | Contactor (-) | Direct output, high current |

### PDU (Power Distribution Unit)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | Battery+ | Kırmızı | Batarya pozitif | 48V DC, 200-400A |
| J1 | 2 | Battery- | Siyah | Batarya negatif | 48V DC |
| J2 | 1 | Contactor+ | Kırmızı | Contactor (+) | 48V DC, 200A+ |
| J2 | 2 | Contactor- | Siyah | Contactor (-) | 48V DC |
| J3 | 1 | DC-DC-12V+ | Turuncu | DC-DC 48V→12V | 12V DC |
| J3 | 2 | DC-DC-12V- | Siyah | GND | GND |
| J4 | 1 | DC-DC-5V+ | Turuncu | DC-DC 48V→5V | 5V DC |
| J4 | 2 | DC-DC-5V- | Siyah | GND | GND |
| J5 | 1 | DC-DC-3.3V+ | Turuncu | DC-DC 48V→3.3V | 3.3V DC |
| J5 | 2 | DC-DC-3.3V- | Siyah | GND | GND |
| J6 | 1 | DC-DC-1.8V+ | Turuncu | DC-DC 48V→1.8V | 1.8V DC |
| J6 | 2 | DC-DC-1.8V- | Siyah | GND | GND |
| J7 | 1 | BMS-CAN-H | Mavi | BMS CAN-H | CAN/CANopen, 1 Mbps |
| J7 | 2 | BMS-CAN-L | Gri | BMS CAN-L | CAN/CANopen, 1 Mbps |
| J7 | 3 | BMS-CAN-GND | Beyaz | Common ground | Power |
| J8 | 1 | EPO-IN | Kırmızı | Acil durdurma düğmesi | Direct, normally-energized |
| J8 | 2 | EPO-GND | Siyah | Common ground | Power |

### Radyo Modül (FHSS/sub-GHz/2.4 GHz)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | UART-TX | Sarı | SoC carrier UART-RX | UART, 115.2 kbps |
| J2 | 2 | UART-RX | Mor | SoC carrier UART-TX | UART, 115.2 kbps |
| J2 | 3 | UART-GND | Beyaz | Common Ground | Power |
| J3 | 1 | Antenna-RF | - | Radyo anten | RF, şifreli |

---

## 3. Konnektör Tedarikçisi ve Model Önerileri

| Konnektör Türü | Örnek Model | Tedarikçi | Uygulama |
|---------------|-------------|-----------|----------|
| Circular robot (2-3 pin) | Amphenol LTW / M12 | Robot konnektör tedarikçisi | Güç, CAN, UART |
| Circular robot (4-8 pin) | Amphenol LTW / M12 | Robot konnektör tedarikçisi | IMU, GNSS, Sensörler |
| USB robot | Waterproof USB | Robot konnektör tedarikçisi | Kamera |
| Ethernet robot | Waterproof Ethernet | Robot konnektör tedarikçisi | LiDAR/ToF |
| RF robot | SMA / N-type waterproof | Robot konnektör tedarikçisi | GNSS, Radyo anten |
| Direkt kablolama | Heat shrink + crimp | Elektrik tedarikçisi | Arm switch, E-stop, Tamper |
| Circular robot (yüksek akım) | Amphenol / Anderson Powerpole | Robot konnektör tedarikçisi | 48V DC Ana Bus |

---

## 4. Konnektör Montaj Sırası

| Adım | İşlem | Kontrol |
|------|-------|---------|
| 1 | Konnektör pin sayısı ve tipi kontrolü | BOM ile karşılaştır |
| 2 | Kablo kırpma ve izolasyon çıkarma | Kalınlık uygun mu? |
| 3 | Pin çıkarma ve kablo bağlama | Renk kodları uygun mu? |
| 4 | Konnektör montajı ve kilitleme | Sızdırmazlık kontrolü |
| 5 | Her konnektör için continuity testi | 0 ohm (yaklaşık) |
| 6 | İzolasyon testi | >10 MΩ |
| 7 | Etiketleme | Sıra no, kaynak, hedef, fonksiyon |

---

## 5. Konnektör Testleri

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Görsel kontrol | Konnektör pinleri, kablo bağlantısı | Pinler doğru, kablo sıkı |
| Continuity | Multimetre | 0 ohm (yaklaşık) |
| İzolasyon | 500V megaohm metre | >10 MΩ |
| Gerçek gerilim | Multimetre (DC) | ±5% tolerans |
| Sızdırmazlık | Hava basınç testi | Konnektörlerde sızdırmazlık |
| Titreşim | Gerçek operasyon koşullarında | Bağlantı bozulması yok |

---

## 6. Sınırlılıklar

- Bu harita host-reference / plans onlydır.
- Fiziksel konnektör montajı için imalat ve mühendislik onayı gerekir.
- 48V DC yüksek akım taşıyabilir; konnektör akım Rating'i dikkatle seçilmeli.
- Robot konnektör standartları kontrol edilmelidir.
- Sızdırmazlık testi gerekir.