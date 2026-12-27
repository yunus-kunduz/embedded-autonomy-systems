# Kablo Yollarını ve Koruma — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz fiziksel kablolama referansıdır. Fiziksel inşaat için hava aracı ve elektrik mühendisi onayı gerekir.

---

## 1. Kablo Yollarını Genel Görünüm

```
Uçak Kablo Yolu Haritası (üst - alt):
┌─────────────────────────────────────────────────────────────────┐
│  Kokpit (Pilot, Mission Operator)                               │
│     └── Kablo Set A: 28 V DC essential, control signals         │
│           └── Route: Kokpit → Flight controller, Safety MCU     │
├─────────────────────────────────────────────────────────────────┤
│  Mission Computer Kutu (IP67)                                   │
│     └── Kablo Set B: CAN-FD, UART, Ethernet, USB                │
│           └── Route: Mission Computer → Flight Controller       │
├─────────────────────────────────────────────────────────────────┤
│  Flight Controller Kutu (IP67)                                  │
│     └── Kablo Set C: PWM, Servo, IMU, GNSS, AESA                │
│           └── Route: FC → Thrusters, AESA, Sensörler            │
├─────────────────────────────────────────────────────────────────┤
│  Safety MCU Kutu (IP68)                                         │
│     └── Kablo Set D: Leak, Over-depth, Motor-Enable             │
│           └── Route: Safety MCU → Sensörler, Relay              │
├─────────────────────────────────────────────────────────────────┤
│  BMS Kutu (IP67)                                                │
│     └── Kablo Set E: Hücre voltajı, Akım, Sıcaklık             │
│           └── Route: BMS → PDU, Flight Controller               │
├─────────────────────────────────────────────────────────────────┤
│  PDU Kutu (IP67)                                                │
│     └── Kablo Set F: 270 V DC bus, Thruster, DC-DC              │
│           └── Route: PDU → Thrusters, DC-DC'ler                 │
├─────────────────────────────────────────────────────────────────┤
│  Batarya Paketi (IP67)                                          │
│     └── Kablo Set G: 270 V DC Ana (Batarya → PDU)               │
│           └── Route: Batarya → PDU (Class T fuse ile)           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Kablo Yolu Tablosu

| Kablo Set | Kaynak | Hedef | Tip | Kalınlık | Konnektör | Koruma |
|-----------|--------|-------|-----|----------|-----------|--------|
| K-01 | Batarya (+) | PDU Ana Fuse | Hava aracı power | 4 mm² | Circular hava aracı (high current) | Kablo gland, su geçirmez |
| K-02 | Batarya (-) | PDU Ground Bus | Hava aracı power | 4 mm² | Circular hava aracı (high current) | Kablo gland, su geçirmez |
| K-03 | PDU | VTOL/Forward Thruster ESC | Hava aracı power | 4 mm² | Circular hava aracı | Kablo gland, titreşime dayanıklı |
| K-04 | PDU | DC-DC 28V | Hava aracı power | 2.5 mm² | Circular hava aracı | Kablo gland |
| K-05 | PDU | DC-DC 270V primary | Hava aracı power | 2.5 mm² | Circular hava aracı | Kablo gland |
| K-06 | DC-DC 28V | Mission Computer | Hava aracı power | 1.5 mm² | Circular hava aracı | Kablo gland |
| K-07 | DC-DC 270V | Flight Controller | Hava aracı power | 1.5 mm² | Circular hava aracı | Kablo gland |
| K-08 | DC-DC 12V/5V | Sensörler (IMU, Kompas) | Hava aracı signal | 0.5 mm² | Circular hava aracı | Kablo gland |
| K-09 | Mission Computer | Flight Controller | CAN-FD + UART | 0.2 mm² × 4 | Circular hava aracı | EMC korumalı |
| K-10 | Flight Controller | Safety MCU | UART/RS485 | 0.2 mm² × 2 | Circular hava aracı | Galvanik izolasyon |
| K-11 | Flight Controller | IMU | I2C | 0.2 mm² × 4 | Circular hava aracı | Kısa mesafe |
| K-12 | Flight Controller | RTK-GNSS | UART/UBX | 0.2 mm² × 4 | Circular hava aracı | 1 m uzunluk |
| K-13 | Flight Controller | AESA radar | Ethernet/SPI | Ethernet kablosu | Ethernet hava aracı | 1 m uzunluk |
| K-14 | Flight Controller | Thruster ESC | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-15 | BMS | PDU | CAN/CANopen | 0.2 mm² × 3 | Circular hava aracı | CAN iletişimi |
| K-16 | BMS | Flight Controller | CAN/CANopen | 0.2 mm² × 3 | Circular hava aracı | CAN iletişimi |
| K-17 | Safety MCU | Leak Sensör | Direkt | 0.5 mm² × 2 | Direkt wiring | Kısa mesafe |
| K-18 | Safety MCU | Derinlik Sensörü | Analog | 0.5 mm² × 3 | Circular hava aracı | 1 m uzunluk |
| K-19 | Safety MCU | Motor-Enable Relay | Direkt | 1.5 mm² × 2 | Direkt wiring | Normally-energized |
| K-20 | Safety MCU | Watchdog (Heartbeat) | Digital | 0.2 mm² × 2 | Circular hava aracı | FC ile |
| K-21 | Safety MCU | Alarm (LED/Izmarit) | Digital | 0.5 mm² × 2 | Direkt wiring | Alarm çubuğu |
| K-22 | Mission Computer | Kamera | Hava aracı USB | USB kablosu | USB hava aracı | 2 m uzunluk |
| K-23 | Mission Computer | AIS/VHF | Hava aracı Ethernet | Ethernet kablosu | RJ45 hava aracı | 1 m uzunluk |
| K-24 | Mission Computer | Radyo Modem | Hava aracı Ethernet/USB | Circular hava aracı | 1 m uzunluk |
| K-25 | Communication modem | Radyo anten | RF coax | RF kablosu | RF hava aracı | Anten yüksekliği |

---

## 3. Kablo Yolu Kategorileri

| Kategori | Kablolar | Yolu | Koruma |
|----------|----------|------|--------|
| Güç (270 V DC) | K-01, K-02, K-03 | Batarya → PDU → Thrusters | Boru hattı, kablo kolu |
| Güç (28 V DC essential) | K-04, K-05, K-06, K-07 | PDU → DC-DC → Cihazlar | Boru hattı |
| Veri (CAN-FD/UART) | K-09, K-10 | Mission Computer ↔ FC ↔ Safety MCU | EMC korumalı, screened |
| Veri (Sensör) | K-08, K-11, K-12, K-18 | FC → IMU, GNSS, Derinlik | Kısa mesafe, screened |
| Veri (PWM/Servo) | K-14 | FC → ESC, Servo | Screened, titreşime dayanıklı |
| Veri (CAN/BMS) | K-15, K-16 | BMS → PDU, FC | CAN, screened |
| Güvenlik (Direct) | K-17, K-18, K-19, K-20, K-21 | Safety MCU → Sensörler, Relay | Direct wiring, en kısa yol |
| Görüntü/Radyo | K-22, K-23, K-24 | Mission Computer → Kamera, AIS, Radyo | USB/Ethernet/RF |
| RF (Antene) | K-25 | Communication modem → Radyo anten | Coax, en kısa yol |

---

## 4. Kablo Koruma Yöntemleri

| Koruma Türü | Kullanım Alanı | Açıklama |
|-------------|---------------|----------|
| Boru hattı (conduit) | Güç kabloları (270V, 28V, 12V) | Mekanik koruma, titreşime karşı |
| Kablo kolu (cable tray) | Veri kabloları (CAN, UART, I2C) | organize etme, taşınmayı önleme |
| Kablo gland | Tüm kutu giriş çıkış noktaları | Hava sızdırmazlık, contanın önleme |
| Heat shrink | Kablo birleşim noktaları | İzolasyon, nem karşıtı |
| Spiral wrap | Hassas kablolar (PWM, sensör) | Titreşim, aşınma karşıtı |
| Conformal coating | PCB'ler, elektronik kutular | Nem ve korozyon karşıtı |
| Marine konnektör | Tüm dış bağlantılar | Hava sızdırmazlık, korozyon karşıtı |

---

## 5. Kablo Etiketleme

| Etiket | İçerik | Örnek |
|--------|--------|-------|
| Kaynak | Cihaz/PCB adı | "PDU", "FC", "BMS" |
| Hedef | Cihaz/PCB adı | "Thruster-ESC-1", "IMU" |
| Fonksiyon | Kablo işlevi | "270V-Plus", "CAN-H", "PWM-1" |
| Kalınlık | kablo çapı | "4mm2", "0.5mm2" |
| Sıra No | Benzersiz no | "K-01", "K-02" |

Örnek etiket: `K-03 | PDU → Thruster-ESC-1 | 270V-Plus | 4mm²`

---

## 6. Kablo Testleri

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Devre continuity | Multimetre | 0 ohm (yaklaşık), kesinti yok |
| İzolasyon | 500V megaohm metre | >10 MΩ (270V bus ile ground arası) |
| Gerçek gerilim | Multimetre (DC) | ±5% tolerans, doğru polarity |
| İletişim | Osciloskop / Logic analizör | CAN-FD, UART paket kaybı yok |
| Hava sızdırmazlık | Hava basınç testi | Konnektör ve kablo girişlerinde sızdırmazlık |
| Titreşim | Gerçek uçuş koşullarında | Kablo kopması, bağlanma bozulması yok |

---

## 7. Kablo Yolu Diyagramı (Metin)

```
Batarya Paketi (270 V DC nominal)
   │
   ├── K-01 (270V+) ───┐
   │                   ├── [Class T Fuse] ──┐
   │                                         ├── PDU ── K-03 ── Thruster ESC
   │                                         │             ├── K-04 ── DC-DC 28V ── K-06 ── Mission Computer
   ├── K-02 (270V-) ───┘                  │             │             ├── K-07 ── Flight Controller
   │                                     │             │             ├── K-08 ── Sensörler
   │                                     │             │
   │                                     ├── K-15 ── BMS ── K-16 ── Flight Controller
   │
   └── K-19 ── Safety MCU ── Motor-Enable Relay ── Thrusters (Güç Kesme)
   └── K-17 ── Safety MCU ── Leak Sensörleri
   └── K-18 ── Safety MCU ── Derinlik Sensörü
   └── K-20 ── Safety MCU ── Watchdog (Heartbeat) ── Flight Controller
   └── K-21 ── Safety MCU ── Alarm
```

---

## 8. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel kablolama için hava aracı ve elektrik mühendisi onayı gerekir.
- 270 V DC yüksek gerilim taşıyabilir; kablo kalınlığı ve fuse seçimi dikkatle yapılmalıdır.
- Hava aracı kablolama standartları kontrol edilmelidir.
- Hava sızdırmazlık testi gerekir.