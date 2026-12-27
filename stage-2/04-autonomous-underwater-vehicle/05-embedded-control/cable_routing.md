# Kablo Yollarını ve Koruma — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz fiziksel kablolama referansıdır. Fiziksel inşaat için deniz aracı ve elektrik mühendisi onayı gerekir.

---

## 1. Kablo Yollarını Genel Görünüm

```
AUV Kablo Yolu Haritası (hull - thrusters - elektronik):
┌─────────────────────────────────────────────────────────────────┐
│  Pressure Hull Merkezi (STM32H7, STM32G4, Mission Computer)     │
│     └── Kablo Set A: 48V DC ana, batarya → PDU                 │
│     └── Kablo Set B: CAN, UART, I2C                             │
│           └── Route: Hull → Thrusters, Sensörler                │
├─────────────────────────────────────────────────────────────────┤
│  Thrusters (3 × 50 N-class)                                     │
│     └── Kablo Set C: Thruster power + PWM                       │
│           └── Route: PDU → Thrusters                            │
├─────────────────────────────────────────────────────────────────┤
│  Batarya Paketi (48V 40 Ah, IP67)                               │
│     └── Kablo Set D: 48V DC Ana (Batarya → PDU)                 │
│           └── Route: Batarya → PDU (Class T fuse ile)           │
├─────────────────────────────────────────────────────────────────┤
│  Sensörler (IMU, DVL, pressure/depth, GNSS, magnetometer, sonar)│
│     └── Kablo Set E: Sensör verileri ve güç                     │
│           └── Route: Hull → Sensörler                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Kablo Yolu Tablosu

| Kablo Set | Kaynak | Hedef | Tip | Kalınlık | Konnektör | Koruma |
|-----------|--------|-------|-----|----------|-----------|--------|
| K-01 | Batarya (+) | PDU Ana Fuse | Hava/deniz power | 4 mm² | Circular marine (high current) | Kablo gland, su geçirmez |
| K-02 | Batarya (-) | PDU Ground Bus | Hava/deniz power | 4 mm² | Circular marine (high current) | Kablo gland, su geçirmez |
| K-03 | PDU | Thruster 1 | Hava/deniz power | 2.5 mm² | Circular marine | Kablo gland, titreşime dayanıklı |
| K-04 | PDU | Thruster 2 | Hava/deniz power | 2.5 mm² | Circular marine | Kablo gland, titreşime dayanıklı |
| K-05 | PDU | Thruster 3 | Hava/deniz power | 2.5 mm² | Circular marine | Kablo gland, titreşime dayanıklı |
| K-06 | PDU | DC-DC converters | Hava/deniz power | 1.5 mm² | Circular marine | Kablo gland |
| K-07 | DC-DC | Real-time controller | Hava/deniz power | 1.5 mm² | Circular marine | Kablo gland |
| K-08 | DC-DC | Safety MCU | Hava/deniz power | 1.0 mm² | Circular marine | Kablo gland |
| K-09 | DC-DC | Mission computer | Hava/deniz power | 1.5 mm² | Circular marine | Kablo gland |
| K-10 | Real-time controller | Safety MCU | CAN | 0.2 mm² × 3 | Circular marine | Screened |
| K-11 | Real-time controller | IMU | I2C | 0.2 mm² × 4 | Circular marine | Kısa mesafe, screened |
| K-12 | Real-time controller | DVL | UART | 0.2 mm² × 4 | Circular marine | 1 m uzunluk |
| K-13 | Real-time controller | Pressure/depth | Analog | 0.5 mm² × 3 | Circular marine | 1 m uzunluk |
| K-14 | Real-time controller | Magnetometer | I2C | 0.2 mm² × 4 | Circular marine | Kısa mesafe |
| K-15 | Real-time controller | Forward sonar | UART/Serial | 0.2 mm² × 4 | Circular marine | 1 m uzunluk |
| K-16 | Safety MCU | Leak sensors | Digital | 0.2 mm² × 2 | Direkt wiring | Kısa mesafe |
| K-17 | Safety MCU | Over-depth | Analog | 0.5 mm² × 3 | Circular marine | 1 m uzunluk |
| K-18 | Safety MCU | Motor-enable relay | Direkt | 1.5 mm² × 2 | Direkt wiring | Normally-energized |
| K-19 | Safety MCU | Watchdog | Digital | 0.2 mm² × 2 | Circular marine | RTC ile |
| K-20 | Safety MCU | Alarm | Digital | 0.5 mm² × 2 | Direkt wiring | Alarm çubuğu |
| K-21 | Mission computer | GNSS (surface) | UART | 0.2 mm² × 4 | Circular marine | 1 m uzunluk |
| K-22 | Mission computer | Operator interface | Ethernet | Ethernet kablosu | Ethernet marine | 2 m uzunluk |
| K-23 | BMS | PDU | CAN | 0.2 mm² × 3 | Circular marine | CAN iletişimi |
| K-24 | BMS | Real-time controller | CAN | 0.2 mm² × 3 | Circular marine | CAN iletişimi |

---

## 3. Kablo Yolu Kategorileri

| Kategori | Kablolar | Yolu | Koruma |
|----------|----------|------|--------|
| Güç (48V DC) | K-01, K-02, K-03 ... K-05 | Batarya → PDU → Thrusters | Boru hattı, kablo kolu |
| Güç (Düşük Gerilim) | K-06 ... K-09 | PDU → DC-DC → Cihazlar | Boru hattı |
| Veri (CAN) | K-10, K-23, K-24 | RTC ↔ Safety MCU ↔ BMS | Screened |
| Veri (Sensör) | K-11 ... K-15 | RTC → IMU, DVL, depth, magnetometer, sonar | Kısa mesafe, screened |
| Güvenlik (Direct) | K-16 ... K-20 | Safety MCU → Sensörler, Relay | Direct wiring, en kısa yol |
| Görüntü/Radyo | K-21, K-22 | Mission computer → GNSS, operator | UART/Ethernet |

---

## 4. Kablo Koruma Yöntemleri

| Koruma Türü | Kullanım Alanı | Açıklama |
|-------------|---------------|----------|
| Boru hattı (conduit) | Güç kabloları (48V, 12V, 5V) | Mekanik koruma, titreşime karşı |
| Kablo kolu (cable tray) | Veri kabloları (CAN, UART, I2C) | organize etme, taşınmayı önleme |
| Kablo gland | Tüm kutu giriş çıkış noktaları | Sızdırmazlık, contanın önleme |
| Heat shrink | Kablo birleşim noktaları | İzolasyon, nem karşıtı |
| Spiral wrap | Hassas kablolar (PWM, sensör) | Titreşim, aşınma karşıtı |
| Conformal coating | PCB'ler, elektronik kutular | Nem ve korozyon karşıtı |
| Marine konnektör | Tüm dış bağlantılar | Sızdırmazlık, korozyon karşıtı |

---

## 5. Kablo Etiketleme

| Etiket | İçerik | Örnek |
|--------|--------|-------|
| Kaynak | Cihaz/PCB adı | "PDU", "RTC", "BMS" |
| Hedef | Cihaz/PCB adı | "Thruster-1", "IMU" |
| Fonksiyon | Kablo işlevi | "48V-Plus", "CAN-H", "Depth-IN" |
| Kalınlık | kablo çapı | "4mm2", "0.5mm2" |
| Sıra No | Benzersiz no | "K-01", "K-02" |

Örnek etiket: `K-03 | PDU → Thruster-1 | 48V-Plus | 2.5mm²`

---

## 6. Kablo Testleri

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Devre continuity | Multimetre | 0 ohm (yaklaşık), kesinti yok |
| İzolasyon | 500V megaohm metre | >10 MΩ (48V bus ile ground arası) |
| Gerçek gerilim | Multimetre (DC) | ±5% tolerans, doğru polarity |
| İletişim | Osciloskop / Logic analizör | CAN, UART paket kaybı yok |
| Sızdırmazlık | Hava basınç testi | Konnektör ve kablo girişlerinde sızdırmazlık |
| Titreşim | Gerçek deniz koşullarında | Kablo kopması, bağlanma bozulması yok |

---

## 7. Kablo Yolu Diyagramı (Metin)

```
Batarya Paketi (48V, 40 Ah, 1,924 Wh)
   │
   ├── K-01 (48V+) ── [Class T Fuse] ── PDU
   ├── K-02 (48V-) ─────────────────── PDU Ground
   │
   PDU ── K-03 ── Thruster 1 (50 N)
   PDU ── K-04 ── Thruster 2 (50 N)
   PDU ── K-05 ── Thruster 3 (50 N)
   PDU ── K-06 ── DC-DC converters ── K-07 ── Real-time Ctrl
   │                                     ├── K-08 ── Safety MCU
   │                                     └── K-09 ── Mission Computer
   │
   RTC ── K-10 ── Safety MCU (CAN)
   RTC ── K-11 ── IMU (I2C)
   RTC ── K-12 ── DVL (UART)
   RTC ── K-13 ── Pressure/depth (Analog)
   RTC ── K-14 ── Magnetometer (I2C)
   RTC ── K-15 ── Forward sonar (UART)
   │
   Safety MCU ── K-16 ── Leak sensors
   Safety MCU ── K-17 ── Over-depth
   Safety MCU ── K-18 ── Motor-enable relay
   Safety MCU ── K-19 ── Watchdog
   Safety MCU ── K-20 ── Alarm
   │
   Mission Computer ── K-21 ── GNSS (surface)
   Mission Computer ── K-22 ── Operator interface
   │
   BMS ── K-23 ── PDU (CAN)
   BMS ── K-24 ── Real-time Ctrl (CAN)
```

---

## 8. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel kablolama için deniz aracı ve elektrik mühendisi onayı gerekir.
- 48V DC yüksek akım taşıyabilir; kablo kalınlığı ve fuse seçimi dikkatle yapılmalıdır.
- Deniz aracı kablolama standartları kontrol edilmelidir.
- Sızdırmazlık testi gerekir.
- **Counter-current energy:** 0.5 m/s head current needs ~2,475 Wh vs 1,924 Wh pack; larger pack or mission limit required.