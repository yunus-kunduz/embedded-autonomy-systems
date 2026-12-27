# Konnektör Haritası — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu harita fiziksel konnektör referansıdır. Fiziksel montaj için deniz aracı ve mühendislik onayı gerekir.

---

## 1. Konnektör Genel Özellikleri

| Özellik | Değer | Not |
|---------|-------|-----|
| Konnektör tipi | Marine/deniz grade, circular, su geçirmez | IP67/IP68 |
| Pin sayısı | 2-17 pin (işleve göre) | |
| Koruma | IP67 (ana kutular), IP68 (hull penetrator) | Tuzlu su ve nem karşıtı |
| Kilitleme | Bayonet veya screw-lock | Titreşime karşı |
| Malzeme | Paslanmaz çelik / deniz alüminyum | Korozyon karşıtı |
| İzolasyon | Deniz grade plastik | 48V DC için uygun |

---

## 2. Konnektör Haritası (PCB Bazında)

### Real-time Controller (STM32H7 PCB)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 48 V Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | CAN-H | Mavi | Safety MCU CAN-H | CAN, 1 Mbps |
| J2 | 2 | CAN-L | Gri | Safety MCU CAN-L | CAN, 1 Mbps |
| J2 | 3 | CAN-GND | Beyaz | Common Ground | Power |
| J3 | 1 | UART-TX | Sarı | DVL UART-RX | UART, 115.2 kbps |
| J3 | 2 | UART-RX | Mor | DVL UART-TX | UART, 115.2 kbps |
| J3 | 3 | UART-GND | Beyaz | Common Ground | Power |
| J4 | 1 | I2C-SCL | - | IMU, Magnetometer | I2C, 400 kHz |
| J4 | 2 | I2C-SDA | - | IMU, Magnetometer | I2C, 400 kHz |
| J4 | 3 | I2C-VCC | Kırmızı | 3.3V Power | Power |
| J4 | 4 | I2C-GND | Siyah | Common Ground | Power |
| J5 | 1 | Depth-IN | - | Pressure/depth sensörü | Analog input, 0-3.3V |
| J5 | 2 | Depth-GND | Siyah | Common Ground | Power |
| J6 | 1 | Sonar-TX | - | Forward sonar | UART/Serial |
| J6 | 2 | Sonar-RX | - | Forward sonar | UART/Serial |
| J7 | 1 | Thruster-PWM-1 | - | Thruster 1 | PWM, 50-400 Hz |
| J7 | 2 | Thruster-PWM-2 | - | Thruster 2 | PWM, 50-400 Hz |
| J7 | 3 | Thruster-PWM-3 | - | Thruster 3 | PWM, 50-400 Hz |
| J7 | 4 | Thruster-GND | Siyah | Common Ground | Power |

### Safety MCU (STM32G4 PCB)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 48 V/5 V Power In | Kırmızı | PDU auxiliary / battery | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | CAN-H | Mavi | Real-time controller CAN-H | CAN, 1 Mbps |
| J2 | 2 | CAN-L | Gri | Real-time controller CAN-L | CAN, 1 Mbps |
| J2 | 3 | CAN-GND | Beyaz | Common Ground | Power |
| J3 | 1 | Leak-IN | - | Leak sensörü (hull kompartmanı) | Digital input, 3.3V |
| J3 | 2 | Leak-GND | Siyah | Common Ground | Power |
| J4 | 1 | Depth-IN | - | Derinlik sensörü | Analog input, 0-3.3V |
| J4 | 2 | Depth-GND | Siyah | Common Ground | Power |
| J5 | 1 | Motor-Enable+ | Kırmızı | Motor-Enable relay (+) | Direct wiring, normally-energized |
| J5 | 2 | Motor-Enable- | Siyah | Motor-Enable relay (-) | Direct wiring, normally-open contact |
| J6 | 1 | Watchdog-IN | - | Real-time controller heartbeat | Digital input, 3.3V |
| J6 | 2 | Watchdog-GND | Siyah | Common Ground | Power |
| J7 | 1 | Alarm-OUT | - | Alarm led/izmarit | Digital output, 3.3V |

### Mission Computer (Jetson Orin NX class PCB)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 48 V Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | Ethernet-TX+ | - | Operator interface | 100 Mbps |
| J2 | 2 | Ethernet-TX- | - | Operator interface | 100 Mbps |
| J2 | 3 | Ethernet-RX+ | - | Operator interface | 100 Mbps |
| J2 | 4 | Ethernet-RX- | - | Operator interface | 100 Mbps |
| J3 | 1 | GNSS-TX | - | GNSS alıcısı (surface) | UART/UBX, 115.2 kbps |
| J3 | 2 | GNSS-RX | - | GNSS alıcısı (surface) | UART/UBX, 115.2 kbps |
| J3 | 3 | GNSS-VCC | Kırmızı | 3.3V Power | Power |
| J3 | 4 | GNSS-GND | Siyah | Common Ground | Power |
| J4 | 1 | USB-D+ | - | Operator console | USB 2.0 |
| J4 | 2 | USB-D- | - | Operator console | USB 2.0 |
| J4 | 3 | USB-VCC | Kırmızı | 5V Power | Power |
| J4 | 4 | USB-GND | Siyah | Common Ground | Power |

### BMS PCB (48V 40 Ah)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1-13 | Cell-V1 ... V13 | - | Hücre 1-13 voltajı | Analog input |
| J2 | 1 | Current-Shunt+ | - | Akım sensörü shunt + | Analog input |
| J2 | 2 | Current-Shunt- | - | Akım sensörü shunt - | Analog input |
| J3 | 1-4 | Temp-1 ... Temp-4 | - | Sıcaklık sensörü (NTC) | Analog input |
| J4 | 1 | CAN-H | Mavi | PDU/RTC CAN-H | CAN/CANopen, 1 Mbps |
| J4 | 2 | CAN-L | Gri | PDU/RTC CAN-L | CAN/CANopen, 1 Mbps |
| J4 | 3 | CAN-GND | Beyaz | Common ground | Power |
| J5 | 1-5 | Bal-1 ... Bal-5 | - | Hücre dengeleme MOSFET | Direct output |
| J6-1 | Contactor+ | Kırmızı | Contactor (+) | Direct output, high current |
| J6-2 | Contactor- | Siyah | Contactor (-) | Direct output, high current |
| J7-1 | IMD-IN | - | İzolasyon izleme (IMD) | Analog input |
| J7-2 | IMD-GND | Siyah | Common ground | Power |

### PDU (Power Distribution Unit) PCB

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | Battery+ | Kırmızı | Batarya pozitif terminali | 48V DC, 200-400A |
| J1 | 2 | Battery- | Siyah | Batarya negatif terminali | 48V DC |
| J2 | 1 | Contactor+ | Kırmızı | Contactor (+) | 48V DC, 200A+ |
| J2 | 2 | Contactor- | Siyah | Contactor (-) | 48V DC |
| J3 | 1 | Thruster-1+ | Kırmızı | Thruster 1 pozitif | 48V DC, 30A cont / 60A peak |
| J3 | 2 | Thruster-1- | Siyah | Thruster 1 negatif | 48V DC |
| J4 | 1 | Thruster-2+ | Kırmızı | Thruster 2 pozitif | 48V DC, 30A cont / 60A peak |
| J4 | 2 | Thruster-2- | Siyah | Thruster 2 negatif | 48V DC |
| J5 | 1 | Thruster-3+ | Kırmızı | Thruster 3 pozitif | 48V DC, 30A cont / 60A peak |
| J5 | 2 | Thruster-3- | Siyah | Thruster 3 negatif | 48V DC |
| J6 | 1 | DC-DC-12V+ | Turuncu | DC-DC 48V→12V | 12 V DC |
| J6 | 2 | DC-DC-12V- | Siyah | GND | GND |
| J7 | 1 | DC-DC-5V+ | Turuncu | DC-DC 48V→5V | 5 V DC |
| J7 | 2 | DC-DC-5V- | Siyah | GND | GND |
| J8 | 1 | BMS-CAN-H | Mavi | BMS CAN-H | CAN/CANopen, 1 Mbps |
| J8 | 2 | BMS-CAN-L | Gri | BMS CAN-L | CAN/CANopen, 1 Mbps |
| J8 | 3 | BMS-CAN-GND | Beyaz | Common ground | Power |
| J9 | 1 | EPO-IN | Kırmızı | Acil durdurma düğmesi | Direct, normally-energized |
| J9 | 2 | EPO-GND | Siyah | Common ground | Power |

---

## 3. Konnektör Tedarikçisi ve Model Önerileri

| Konnektör Türü | Örnek Model | Tedarikçi | Uygulama |
|---------------|-------------|-----------|----------|
| Circular deniz (2-3 pin) | Amphenol LTW / M12 | Deniz konnektör tedarikçisi | Güç, CAN, UART |
| Circular deniz (4-8 pin) | Amphenol LTW / M12 | Deniz konnektör tedarikçisi | IMU, DVL, Sensörler |
| Ethernet deniz | Waterproof Ethernet | Deniz konnektör tedarikçisi | Operator interface |
| RF deniz | SMA / N-type waterproof | Deniz konnektör tedarikçisi | GNSS anten |
| Direkt kablolama | Heat shrink + crimp | Elektrik tedarikçisi | Motor-enable, Leak, Depth |
| Circular deniz (yüksek akım) | Amphenol / Anderson Powerpole | Deniz konnektör tedarikçisi | 48V DC Ana Bus |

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
| Titreşim | Gerçek deniz koşullarında | Bağlantı bozulması yok |

---

## 6. Sınırlılıklar

- Bu harita host-reference / plans onlydır.
- Fiziksel konnektör montajı için deniz aracı ve mühendislik onayı gerekir.
- 48V DC yüksek akım taşıyabilir; konnektör akım Rating'i dikkatle seçilmeli.
- Deniz konnektör standartları kontrol edilmelidir.
- Sızdırmazlık testi gerekir.