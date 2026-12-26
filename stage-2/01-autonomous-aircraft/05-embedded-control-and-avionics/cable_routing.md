# Kablo Yollarını ve Koruma — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Kablo Yollarını Genel Görünüm

```
USV Kablo Yolu Haritası (üst - alt):
┌─────────────────────────────────────────────────────────┐
│  Üst Deck (Antenler, Kamera, Lidar)                     │
│     └── Kablo Set A: GNSS, Kamera, VHF, AIS             │
│           └── Route: Üst deck → Mission Computer kutu   │
├─────────────────────────────────────────────────────────┤
│  Mission Computer Kutu (IP67)                           │
│     └── Kablo Set B: CAN-FD, UART, Ethernet, USB        │
│           └── Route: Mission Computer → Real-Time Ctrl  │
├─────────────────────────────────────────────────────────┤
│  Real-Time Controller Kutu (IP67)                       │
│     └── Kablo Set C: PWM, Servo, IMU, GNSS              │
│           └── Route: RTC → Thruster ESC, IMU, GNSS      │
├─────────────────────────────────────────────────────────┤
│  Safety MCU Kutu (IP68)                                 │
│     └── Kablo Set D: Leak, Derinlik, Motor-Enable       │
│           └── Route: Safety MCU → Sensörler, Relay      │
├─────────────────────────────────────────────────────────┤
│  BMS Kutu (Batarya Paketi İçinde, IP67)                 │
│     └── Kablo Set E: Hücre voltajı, Akım, Sıcaklık      │
│           └── Route: BMS → PDU, Real-Time Controller    │
├─────────────────────────────────────────────────────────┤
│  PDU Kutu (IP67)                                        │
│     └── Kablo Set F: 48V DC bus, Thruster, DC-DC        │
│           └── Route: PDU → Thrusters, DC-DC'ler         │
├─────────────────────────────────────────────────────────┤
│  Batarya Paketi (IP67)                                  │
│     └── Kablo Set G: 48V DC Ana (Batarya → PDU)         │
│           └── Route: Batarya → PDU (Class T fuse ile)   │
└─────────────────────────────────────────────────────────┘
```

---

## 2. Kablo Yolu Tablosu

| Kablo Set | Kaynak | Hedef | Tip | Kalınlık | Konnektör | Koruma |
|-----------|--------|-------|-----|----------|-----------|--------|
| K-01 | Batarya (+) | PDU Ana Fuse | Hava aracı power | 4 mm² | Circular hava aracı (high current) | Kablo gland, su geçirmez |
| K-02 | Batarya (-) | PDU Ground Bus | Hava aracı power | 4 mm² | Circular hava aracı (high current) | Kablo gland, su geçirmez |
| K-03 | PDU | VTOL Thruster ESC 1 | Hava aracı power | 4 mm² | Circular hava aracı | Kablo gland, titreşime dayanıklı |
| K-04 | PDU | VTOL Thruster ESC 2 | Hava aracı power | 4 mm² | Circular hava aracı | Kablo gland, titreşime dayanıklı |
| K-05 | PDU | VTOL Thruster ESC 3 | Hava aracı power | 4 mm² | Circular hava aracı | Kablo gland, titreşime dayanıklı |
| K-06 | PDU | VTOL Thruster ESC 4 | Hava aracı power | 4 mm² | Circular hava aracı | Kablo gland, titreşime dayanıklı |
| K-07 | PDU | Forward Thruster ESC 1 | Hava aracı power | 4 mm² | Circular hava aracı | Kablo gland, titreşime dayanıklı |
| K-08 | PDU | Forward Thruster ESC 2 | Hava aracı power | 4 mm² | Circular hava aracı | Kablo gland, titreşime dayanıklı |
| K-09 | PDU | DC-DC 24V | Hava aracı power | 2.5 mm² | Circular hava aracı | Kablo gland |
| K-10 | PDU | DC-DC 12V/5V | Hava aracı power | 1.5 mm² | Circular hava aracı | Kablo gland |
| K-11 | PDU | DC-DC 19V/12V | Hava aracı power | 1.5 mm² | Circular hava aracı | Kablo gland |
| K-12 | DC-DC 19V/12V | Mission Computer | Hava aracı power | 1.5 mm² | Circular hava aracı | Kablo gland |
| K-13 | DC-DC 24V | Thruster Servo | Hava aracı signal | 0.5 mm² | Circular hava aracı | Kablo gland |
| K-14 | DC-DC 12V/5V | Real-Time Controller | Hava aracı power | 1.5 mm² | Circular hava aracı | Kablo gland |
| K-15 | DC-DC 12V/5V | Sensörler (IMU, Kompas) | Hava aracı signal | 0.5 mm² | Circular hava aracı | Kablo gland |
| K-16 | Mission Computer | Real-Time Controller | CAN-FD + UART | 0.2 mm² × 4 | Circular hava aracı | EMC korumalı |
| K-17 | Real-Time Controller | Safety MCU | UART/RS485 | 0.2 mm² × 2 | Circular hava aracı | Galvanik izolasyon |
| K-18 | Real-Time Controller | IMU | I2C | 0.2 mm² × 4 | Circular hava aracı | Kısa mesafe |
| K-19 | Real-Time Controller | RTK-GNSS | UART/UBX | 0.2 mm² × 4 | Circular hava aracı | 1 m uzunluk |
| K-20 | Real-Time Controller | VTOL Thruster ESC 1 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-21 | Real-Time Controller | VTOL Thruster ESC 2 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-22 | Real-Time Controller | VTOL Thruster ESC 3 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-23 | Real-Time Controller | VTOL Thruster ESC 4 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-24 | Real-Time Controller | Forward Thruster ESC 1 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-25 | Real-Time Controller | Forward Thruster ESC 2 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-26 | Real-Time Controller | Azimuth Servo 1 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-27 | Real-Time Controller | Azimuth Servo 2 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-28 | Real-Time Controller | Azimuth Servo 3 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-29 | Real-Time Controller | Azimuth Servo 4 | PWM | 0.5 mm² × 3 | Circular hava aracı | PWM sinyali |
| K-30 | BMS | PDU | CAN/CANopen | 0.2 mm² × 3 | Circular hava aracı | CAN iletişimi |
| K-31 | BMS | Real-Time Controller | CAN/CANopen | 0.2 mm² × 3 | Circular hava aracı | CAN iletişimi |
| K-32 | Safety MCU | Leak Sensör 1 | Direkt | 0.5 mm² × 2 | Direkt wiring | Kısa mesafe |
| K-33 | Safety MCU | Leak Sensör 2 | Direkt | 0.5 mm² × 2 | Direkt wiring | Kısa mesafe |
| K-34 | Safety MCU | Leak Sensör 3 | Direkt | 0.5 mm² × 2 | Direkt wiring | Kısa mesafe |
| K-35 | Safety MCU | Derinlik Sensörü | Analog | 0.5 mm² × 3 | Circular hava aracı | 1 m uzunluk |
| K-36 | Safety MCU | Motor-Enable Relay | Direkt | 1.5 mm² × 2 | Direkt wiring | Normally-energized |
| K-37 | Safety MCU | Watchdog (Heartbeat) | Digital | 0.2 mm² × 2 | Circular hava aracı | RTC ile |
| K-38 | Safety MCU | Alarm (LED/Izmarit) | Digital | 0.5 mm² × 2 | Direkt wiring | Alarm çubuğu |
| K-39 | Mission Computer | Kamera | Hava aracı USB | USB kablosu | USB hava aracı | 2 m uzunluk |
| K-40 | Mission Computer | AIS/VHF | Hava aracı Ethernet | Ethernet kablosu | RJ45 hava aracı | 1 m uzunluk |
| K-41 | Mission Computer | Radyo Modem | Hava aracı Ethernet/USB | Circular hava aracı | 1 m uzunluk |
| K-42 | Communication modem | Radyo anten | RF coax | RF kablosu | RF hava aracı | Anten yüksekliği |

---

## 3. Kablo Yolu Kategorileri

| Kategori | Kablolar | Yolu | Koruma |
|----------|----------|------|--------|
| Güç (48V DC) | K-01, K-02, K-03 ... K-08 | Batarya → PDU → Thrusters | Boru hattı, kablo kolu |
| Güç (Düşük Gerilim) | K-09, K-10, K-07, K-08 ... | PDU → DC-DC → Cihazlar | Boru hattı |
| Veri (CAN-FD/UART) | K-12, K-13 | Mission Computer ↔ RTC ↔ Safety MCU | EMC korumalı, screened |
| Veri (Sensör) | K-14, K-15, K-35 | RTC → IMU, GNSS, Derinlik | Kısa mesafe, screened |
| Veri (PWM/Servo) | K-20 ... K-29 | RTC → ESC, Servo | Screened, titreşime dayanıklı |
| Veri (CAN/BMS) | K-30, K-31 | BMS → PDU, RTC | CAN, screened |
| Güvenlik (Direct) | K-32 ... K-38 | Safety MCU → Sensörler, Relay | Direct wiring, en kısa yol |
| Görüntü/Radyo | K-39, K-40, K-41 | Mission Computer → Kamera, AIS, Radyo | USB/Ethernet/RF |
| RF (Antene) | K-42 | Communication modem → Radyo anten | Coax, en kısa yol |

---

## 4. Kablo Koruma Yöntemleri

| Koruma Türü | Kullanım Alanı | Açıklama |
|-------------|---------------|----------|
| Boru hattı (conduit) | Güç kabloları (48V, 24V, 12V) | Mekanik koruma, titreşime karşı |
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
| Kaynak | Cihaz/PCB adı | "PDU", "RTC", "BMS" |
| Hedef | Cihaz/PCB adı | "Thruster-ESC-1", "IMU" |
| Fonksiyon | Kablo işlevi | "48V-Plus", "CAN-H", "PWM-1" |
| Kalınlık | kablo çapı | "4mm2", "0.5mm2" |
| Sıra No | Benzersiz no | "K-01", "K-02" |

Örnek etiket: `K-03 | PDU → Thruster-ESC-1 | 48V-Plus | 4mm²`

---

## 6. Kablo Testleri

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Devre continuity | Multimetre | 0 ohm (yaklaşık), kesinti yok |
| İzolasyon | 500V megaohm metre | >10 MΩ (48V bus ile ground arası) |
| Gerçek gerilim | Multimetre (DC) | ±5% tolerans, doğru polarity |
| İletişim | Osciloskop / Logic analizör | CAN-FD, UART paket kaybı yok |
| Hava sızdırmazlık | Hava basınç testi | Konnektör ve kablo girişlerinde sızdırmazlık |
| Titreşim | Gerçek uçuş koşullarında | Kablo kopması, bağlanma bozulması yok |

---

## 7. Kablo Yolu Diyagramı (Metin)

```
Batarya Paketi
   │
   ├── K-01 (48V+) ───┐
   │                  ├── [Class T Fuse] ──┐
   │                                          ├── PDU ── K-03 ── VTOL Thruster ESC 1
   │                                          │             └── K-04 ── VTOL Thruster ESC 2
   ├── K-02 (48V-) ───┘                  │             ├── K-05 ── VTOL Thruster ESC 3
   │                                     │             └── K-06 ── VTOL Thruster ESC 4
   │                                     │             ├── K-07 ── Forward Thruster ESC 1
   │                                     │             └── K-08 ── Forward Thruster ESC 2
   │                                     ├── K-05 ── DC-DC 24V ── K-09 ── Thruster Servo
   │                                     │             │
   │                                     ├── K-06 ── DC-DC 12V/5V ── K-10 ── Real-Time Ctrl
   │                                     │                                └── K-11 ── Sensörler
   │                                     │
   │                                     ├── K-07 ── DC-DC 19V/12V ── K-08 ── Mission Computer
   │                                     │                                ├── K-12 ── Real-Time Ctrl (CAN-FD/UART)
   │                                     │                                ├── K-39 ── Kamera
   │                                     │                                ├── K-40 ── AIS/VHF
   │                                     │                                └── K-41 ── Radyo Modem
   │                                     │
   │                                     └── K-30 ── BMS ── K-31 ── Real-Time Ctrl
   │
   └── K-36 ── Safety MCU ── Motor-Enable Relay ── Thrusters (Güç Kesme)
   └── K-32, K-33, K-34 ── Safety MCU ── Leak Sensörleri
   └── K-35 ── Safety MCU ── Derinlik Sensörü
   └── K-37 ── Safety MCU ── Watchdog (Heartbeat) ── Real-Time Ctrl
   └── K-38 ── Safety MCU ── Alarm
```

---

## 8. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel kablolama için hava aracı mühendisi onaması gerekir.
- 48V DC yüksek akım taşıyabilir; kablo kalınlığı ve fuse seçimi dikkatli yapılmalıdır.
- Hava aracı kablolama standartları kontrol edilmelidir.
- Hava sızdırmazlık testi gerekir.

---

**Sonraki adım:** `connector_map.md` — Tüm konnektörlerin pin ve konum haritası.