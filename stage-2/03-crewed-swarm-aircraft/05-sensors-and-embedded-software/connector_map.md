# Konnektör Haritası — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu harita fiziksel konnektör referansıdır. Fiziksel montaj için hava aracı ve mühendislik onayı gerekir.

---

## 1. Konnektör Genel Özellikleri

| Özellik | Değer | Not |
|---------|-------|-----|
| Konnektör tipi | Hava aracı grade, circular, su/hava geçirmez | IP67/IP68 |
| Pin sayısı | 2-17 pin (işleve göre) | |
| Koruma | IP67 (ana kutular), IP68 (safety MCU) | Tuzlu su ve nem karşıtı |
| Kilitleme | Bayonet veya screw-lock | Titreşime karşı |
| Malzeme | Paslanmaz çelik / hava aracı alüminyum | Korozyon karşıtı |
| İzolasyon | Hava aracı grade plastik | 270 V DC için uygun |

---

## 2. Konnektör Haritası (PCB Bazında)

### Mission Computer (Jetson/Raspberry Pi PCB)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 28 V Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | CAN-H | Mavi | Flight controller CAN-H | CAN-FD, 1 Mbps |
| J2 | 2 | CAN-L | Gri | Flight controller CAN-L | CAN-FD, 1 Mbps |
| J2 | 3 | CAN-GND | Beyaz | Common Ground | Power |
| J3 | 1 | UART-TX | Sarı | Flight controller UART-RX | UART, 115.2 kbps |
| J3 | 2 | UART-RX | Mor | Flight controller UART-TX | UART, 115.2 kbps |
| J3 | 3 | UART-GND | Beyaz | Common Ground | Power |
| J4 | 1 | USB-D+ | - | Kamera | USB 2.0 |
| J4 | 2 | USB-D- | - | Kamera | USB 2.0 |
| J4 | 3 | USB-VCC | Kırmızı | 5V Power | Power |
| J4 | 4 | USB-GND | Siyah | Common Ground | Power |
| J5 | 1 | Ethernet-TX+ | - | Ethernet (AIS/VHF/Shore) | 100 Mbps |
| J5 | 2 | Ethernet-TX- | - | Ethernet (AIS/VHF/Shore) | 100 Mbps |
| J5 | 3 | Ethernet-RX+ | - | Ethernet (AIS/VHF/Shore) | 100 Mbps |
| J5 | 4 | Ethernet-RX- | - | Ethernet (AIS/VHF/Shore) | 100 Mbps |
| J6 | 1 | GPIO-1 | - | Edge AI Trigger | 3.3V logic |
| J6 | 2 | GPIO-2 | - | Status LED | 3.3V logic |
| J7 | 1 | Antenna-GNSS | - | GNSS alıcısı | RF |
| J7 | 2 | Antenna-VHF | - | VHF radyo | RF |

### Flight Controller (STM32H743 PCB)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 270 V/28 V Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | CAN-H | Mavi | Mission Computer CAN-H | CAN-FD, 1 Mbps |
| J2 | 2 | CAN-L | Gri | Mission Computer CAN-L | CAN-FD, 1 Mbps |
| J2 | 3 | CAN-GND | Beyaz | Common Ground | Power |
| J3 | 1 | UART-TX | Sarı | Safety MCU UART-RX | UART/RS485, 115.2 kbps |
| J3 | 2 | UART-RX | Mor | Safety MCU UART-TX | UART/RS485, 115.2 kbps |
| J3 | 3 | UART-GND | Beyaz | Common Ground | Power |
| J4 | 1 | IMU-SCL | - | IMU (9-DOF) | I2C, 400 kHz |
| J4 | 2 | IMU-SDA | - | IMU (9-DOF) | I2C, 400 kHz |
| J4 | 3 | IMU-VCC | Kırmızı | 3.3V Power | Power |
| J4 | 4 | IMU-GND | Siyah | Common Ground | Power |
| J5 | 1 | GNSS-TX | - | RTK-GNSS alıcısı | UART/UBX, 115.2 kbps |
| J5 | 2 | GNSS-RX | - | RTK-GNSS alıcısı | UART/UBX, 115.2 kbps |
| J5 | 3 | GNSS-VCC | Kırmızı | 3.3V Power | Power |
| J5 | 4 | GNSS-GND | Siyah | Common Ground | Power |
| J6 | 1 | ESC-PWM-1 | - | Thruster ESC 1 | PWM, 50-400 Hz |
| J6 | 2 | ESC-PWM-2 | - | Thruster ESC 2 | PWM, 50-400 Hz |
| J6 | 3 | ESC-PWM-3 | - | Thruster ESC 3 | PWM, 50-400 Hz |
| J6 | 4 | ESC-PWM-4 | - | Thruster ESC 4 | PWM, 50-400 Hz |
| J7 | 1 | AESA-TX | - | AESA radar | Ethernet/SPI |
| J7 | 2 | AESA-RX | - | AESA radar | Ethernet/SPI |

### Safety MCU (STM32L476/TMS570LC43x PCB)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | 270 V/5 V Power In | Kırmızı | PDU auxiliary / battery | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | UART-TX | Sarı | Flight controller UART-RX | UART/RS485, 115.2 kbps |
| J2 | 2 | UART-RX | Mor | Flight controller UART-TX | UART/RS485, 115.2 kbps |
| J2 | 3 | UART-GND | Beyaz | Common Ground | Power |
| J3 | 1 | Leak-IN | - | Leak sensörü (hull kompartmanı) | Digital input, 3.3V |
| J3 | 2 | Leak-GND | Siyah | Common Ground | Power |
| J4 | 1 | Depth-IN | - | Derinlik sensörü | Analog input, 0-3.3V |
| J4 | 2 | Depth-GND | Siyah | Common Ground | Power |
| J5 | 1 | Motor-Enable+ | Kırmızı | Motor-Enable relay (+) | Direct wiring, normally-energized |
| J5 | 2 | Motor-Enable- | Siyah | Motor-Enable relay (-) | Direct wiring, normally-open contact |
| J6 | 1 | Watchdog-IN | - | Flight controller heartbeat | Digital input, 3.3V |
| J6 | 2 | Watchdog-GND | Siyah | Common Ground | Power |
| J7 | 1 | Alarm-OUT | - | Alarm led/izmarit | Digital output, 3.3V |

### BMS PCB (48V / 270V system)

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1-13 | Cell-V1 ... V13 | - | Hücre 1-13 pozitif | Analog input |
| J2 | 1 | Current-Shunt+ | - | Akım sensörü shunt + | Analog input |
| J2 | 2 | Current-Shunt- | - | Akım sensörü shunt - | Analog input |
| J3 | 1-4 | Temp-1 ... Temp-4 | - | Sıcaklık sensörü (NTC) | Analog input |
| J4 | 1 | CAN-H | Mavi | Flight controller/PDU CAN-H | CAN/CANopen, 1 Mbps |
| J4 | 2 | CAN-L | Gri | Flight controller/PDU CAN-L | CAN/CANopen, 1 Mbps |
| J4 | 3 | CAN-GND | Beyaz | Common ground | Power |
| J5 | 1-12 | Bal-1 ... Bal-12 | - | Hücre 1-12 dengeleme MOSFET | Direct output |
| J6-1 | Contactor+ | Kırmızı | Contactor (+) | Direct output, high current |
| J6-2 | Contactor- | Siyah | Contactor (-) | Direct output, high current |
| J7-1 | IMD-IN | - | İzolasyon izleme (IMD) | Analog input |
| J7-2 | IMD-GND | Siyah | Common ground | Power |

### PDU (Power Distribution Unit) PCB

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | Battery+ | Kırmızı | Batarya pozitif terminali | 270 V DC, 200-400A |
| J1 | 2 | Battery- | Siyah | Batarya negatif terminali | 270 V DC |
| J2 | 1 | Contactor+ | Kırmızı | Contactor (+) | 270 V DC, 200A+ |
| J2 | 2 | Contactor- | Siyah | Contactor (-) | 270 V DC |
| J3 | 1 | VTOL/Forward-ESC-1+ | Kırmızı | Thruster ESC 1 pozitif | 270 V DC, 30A cont / 60A peak |
| J3 | 2 | VTOL/Forward-ESC-1- | Siyah | Thruster ESC 1 negatif | 270 V DC |
| J4 | 1 | DC-DC-28V+ | Turuncu | DC-DC 270V→28V | 28 V DC |
| J4 | 2 | DC-DC-28V- | Siyah | GND | GND |
| J5 | 1 | BMS-CAN-H | Mavi | BMS CAN-H | CAN/CANopen, 1 Mbps |
| J5 | 2 | BMS-CAN-L | Gri | BMS CAN-L | CAN/CANopen, 1 Mbps |
| J5 | 3 | BMS-CAN-GND | Beyaz | Common ground | Power |
| J6 | 1 | EPO-IN | Kırmızı | Acil durdurma düğmesi | Direct, normally-energized |
| J6 | 2 | EPO-GND | Siyah | Common ground | Power |

### Communication PCB

| Konnektör | Pin | İşlev | Renk | Hedef | Protokol |
|-----------|-----|-------|------|-------|----------|
| J1 | 1 | Power In | Kırmızı | PDU DC-DC | Power |
| J1 | 2 | GND | Siyah | Common Ground | Power |
| J2 | 1 | Ethernet-TX+ | - | Mission Computer Ethernet | 100 Mbps |
| J2 | 2 | Ethernet-TX- | - | Mission Computer Ethernet | 100 Mbps |
| J2 | 3 | Ethernet-RX+ | - | Mission Computer Ethernet | 100 Mbps |
| J2 | 4 | Ethernet-RX- | - | Mission Computer Ethernet | 100 Mbps |
| J3 | 1 | LTE-TX | - | LTE/4G modem | UART, 115.2 kbps |
| J3 | 2 | LTE-RX | - | LTE/4G modem | UART, 115.2 kbps |
| J3 | 3 | LTE-GND | Siyah | Common Ground | Power |
| J4 | 1 | AIS-TX | - | AIS transponder | UART/UBX, 115.2 kbps |
| J4 | 2 | AIS-RX | - | AIS transponder | UART/UBX, 115.2 kbps |
| J4 | 3 | AIS-GND | Siyah | Common Ground | Power |
| J5 | 1 | VHF-TX | - | VHF radyo | UART/Serial |
| J5 | 2 | VHF-RX | - | VHF radyo | UART/Serial |
| J5 | 3 | VHF-GND | Siyah | Common Ground | Power |
| J6 | 1 | Antenna-LTE | - | LTE/4G anten | RF |
| J6 | 2 | Antenna-AIS | - | AIS anten | RF |
| J6 | 3 | Antenna-VHF | - | VHF radyo | RF |

---

## 3. Konnektör Tedarikçisi ve Model Önerileri

| Konnektör Türü | Örnek Model | Tedarikçi | Uygulama |
|---------------|-------------|-----------|----------|
| Circular hava aracı (2-3 pin) | Amphenol LTW / M12 | Hava aracı konnektör tedarikçisi | Güç, CAN, UART |
| Circular hava aracı (4-8 pin) | Amphenol LTW / M12 | Hava aracı konnektör tedarikçisi | IMU, GNSS, Sensörler |
| USB hava aracı | Waterproof USB | Hava aracı konnektör tedarikçisi | Kamera |
| RJ45 hava aracı | Waterproof Ethernet | Hava aracı konnektör tedarikçisi | AIS/VHF, Shore |
| RF hava aracı | SMA / N-type waterproof | Hava aracı konnektör tedarikçisi | GNSS, VHF anten |
| Direkt kablolama | Heat shrink + crimp | Elektrik tedarikçisi | Motor-enable, Leak, Derinlik |
| Circular hava aracı (yüksek akım) | Amphenol / Anderson Powerpole | Hava aracı konnektör tedarikçisi | 270 V DC Ana Bus |

---

## 4. Konnektör Montaj Sırası

| Adım | İşlem | Kontrol |
|------|-------|---------|
| 1 | Konnektör pin sayısı ve tipi kontrolü | BOM ile karşılaştır |
| 2 | Kablo kırpma ve izolasyon çıkarma | Kalınlık uygun mu? |
| 3 | Pin çıkarma ve kablo bağlama | Renk kodları uygun mu? |
| 4 | Konnektör montajı ve kilitleme | Hava sızdırmazlık kontrolü |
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
| Hava sızdırmazlık | Hava basınç testi | Konnektörlerde sızdırmazlık |
| Titreşim | Gerçek uçuş koşullarında | Bağlantı bozulması yok |

---

## 6. Sınırlılıklar

- Bu harita host-reference / plans onlydır.
- Fiziksel konnektör montajı için hava aracı ve mühendislik onayı gerekir.
- 270 V DC yüksek gerilim taşıyabilir; konnektör akım Rating'i dikkatle seçilmeli.
- Hava aracı konnektör standartları kontrol edilmelidir.
- Hava sızdırmazlık testi gerekir.