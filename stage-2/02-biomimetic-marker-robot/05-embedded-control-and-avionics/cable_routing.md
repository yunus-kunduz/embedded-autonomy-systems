# Kablo Yollarını ve Koruma — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz fiziksel kablolama referansıdır. Fiziksel inşaat için imalat ve elektrik mühendisi onayı gerekir.

---

## 1. Kablo Yollarını Genel Görünüm

```
Robot Kablo Yolu Haritası (şasi - bacak - yük kaseti - elektronik):
┌─────────────────────────────────────────────────────────────────┐
│  Şasi Merkezi (MCU, SoC, PDU, BMS, batarya paketi)              │
│     └── Kablo Set A: 48V DC ana, batarya → PDU                 │
│     └── Kablo Set B: CAN-FD, UART, I2C, SPI                     │
│           └── Route: Şasi → Bacak kontrolörler (6 adet)         │
├─────────────────────────────────────────────────────────────────┤
│  Bacak Modülleri (6 adet, her biri)                             │
│     └── Kablo Set C: Aktüatör PWM, enkoder, rulman sensörü      │
│     └── Kablo Set D: Foot force, joint temperature              │
│           └── Route: Bacak kontrolör → Aktüatör, sensörler      │
├─────────────────────────────────────────────────────────────────┤
│  Yük Kaseti (payload cassette)                                  │
│     └── Kablo Set E: Latch micro-actuator (8 adet)              │
│     └── Kablo Set F: Cell presence/lock sensor (8 adet)         │
│     └── Kablo Set G: Arm switch, E-stop                         │
│           └── Route: Şasi → Yük kaseti                          │
├─────────────────────────────────────────────────────────────────┤
│  Sensörler (IMU, kamera, LiDAR/ToF, GNSS, proximity, foot force)│
│     └── Kablo Set H: Sensör verileri ve güç                     │
│           └── Route: Şasi → Sensörler                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Kablo Yolu Tablosu

| Kablo Set | Kaynak | Hedef | Tip | Kalınlık | Konnektör | Koruma |
|-----------|--------|-------|-----|----------|-----------|--------|
| K-01 | Batarya (+) | PDU Ana Fuse | Hava/robot power | 4 mm² | Circular (high current) | Kablo gland, su geçirmez |
| K-02 | Batarya (-) | PDU Ground Bus | Hava/robot power | 4 mm² | Circular (high current) | Kablo gland, su geçirmez |
| K-03 | PDU | DC-DC 12V | Hava/robot power | 2.5 mm² | Circular | Kablo gland |
| K-04 | PDU | DC-DC 5V | Hava/robot power | 1.5 mm² | Circular | Kablo gland |
| K-05 | PDU | DC-DC 3.3V | Hava/robot power | 1.5 mm² | Circular | Kablo gland |
| K-06 | PDU | DC-DC 1.8V | Hava/robot power | 1.0 mm² | Circular | Kablo gland |
| K-07 | MCU board | SoC carrier | CAN-FD + UART | 0.2 mm² × 4 | Circular | EMC korumalı, screened |
| K-08 | MCU board | Bacak kontrolör 1 | CAN-FD | 0.2 mm² × 3 | Circular | EMC korumalı |
| K-09 | MCU board | Bacak kontrolör 2 | CAN-FD | 0.2 mm² × 3 | Circular | EMC korumalı |
| K-10 | MCU board | Bacak kontrolör 3 | CAN-FD | 0.2 mm² × 3 | Circular | EMC korumalı |
| K-11 | MCU board | Bacak kontrolör 4 | CAN-FD | 0.2 mm² × 3 | Circular | EMC korumalı |
| K-12 | MCU board | Bacak kontrolör 5 | CAN-FD | 0.2 mm² × 3 | Circular | EMC korumalı |
| K-13 | MCU board | Bacak kontrolör 6 | CAN-FD | 0.2 mm² × 3 | Circular | EMC korumalı |
| K-14 | Bacak kontrolör 1 | Aktüatör 1-3 (coxa/femur/tibia) | PWM + power | 0.5 mm² × 3 | Circular | Titreşime dayanıklı |
| K-15 | Bacak kontrolör 2 | Aktüatör 4-6 (coxa/femur/tibia) | PWM + power | 0.5 mm² × 3 | Circular | Titreşime dayanıklı |
| K-16 | Bacak kontrolör 3 | Aktüatör 7-9 (coxa/femur/tibia) | PWM + power | 0.5 mm² × 3 | Circular | Titreşime dayanıklı |
| K-17 | Bacak kontrolör 4 | Aktüatör 10-12 (coxa/femur/tibia) | PWM + power | 0.5 mm² × 3 | Circular | Titreşime dayanıklı |
| K-18 | Bacak kontrolör 5 | Aktüatör 13-15 (coxa/femur/tibia) | PWM + power | 0.5 mm² × 3 | Circular | Titreşime dayanıklı |
| K-19 | Bacak kontrolör 6 | Aktüatör 16-18 (coxa/femur/tibia) | PWM + power | 0.5 mm² × 3 | Circular | Titreşime dayanıklı |
| K-20 | MCU board | IMU | I2C | 0.2 mm² × 4 | Circular | Kısa mesafe, screened |
| K-21 | SoC carrier | Kamera | USB/MIPI | USB kablosu | USB hava/robot | 2 m uzunluk |
| K-22 | SoC carrier | LiDAR/ToF | Ethernet/SPI | Ethernet kablosu | Ethernet hava/robot | 1 m uzunluk |
| K-23 | MCU board | GNSS/RTK | UART/UBX | 0.2 mm² × 4 | Circular | 1 m uzunluk |
| K-24 | MCU board | Proximity sensörler | Digital/Analog | 0.2 mm² × 3 | Circular | Safety ring |
| K-25 | Şasi | Yük kaseti (latch micro-actuator ×8) | PWM + power | 0.5 mm² × 3 | Circular | Payload gate, fail-closed |
| K-26 | Şasi | Yük kaseti (cell presence/lock ×8) | Digital | 0.2 mm² × 2 | Circular | Presence/lock sense |
| K-27 | Şasi | Arm switch | Digital | 0.5 mm² × 2 | Direkt wiring | Normally-energized |
| K-28 | Şasi | E-stop | Digital | 1.5 mm² × 2 | Direkt wiring | Dual-channel loop |
| K-29 | BMS | PDU | CAN/CANopen | 0.2 mm² × 3 | Circular | CAN iletişimi |
| K-30 | BMS | MCU board | CAN/CANopen | 0.2 mm² × 3 | Circular | CAN iletişimi |
| K-31 | SoC carrier | Radyo modül (FHSS/sub-GHz/2.4 GHz) | UART/SPI | 0.2 mm² × 4 | Circular | Şifreli bağlantı |
| K-32 | Safety MCU | Tamper switches | Digital | 0.2 mm² × 2 | Direkt wiring | Key zeroization |
| K-33 | Safety MCU | Accelerometer | Analog/Digital | 0.2 mm² × 3 | Direkt wiring | Tamper detection |

---

## 3. Kablo Yolu Kategorileri

| Kategori | Kablolar | Yolu | Koruma |
|----------|----------|------|--------|
| Güç (48V DC) | K-01, K-02 | Batarya → PDU | Boru hattı, kablo kolu |
| Güç (Düşük Gerilim) | K-03 ... K-06 | PDU → DC-DC → Cihazlar | Boru hattı |
| Veri (CAN-FD) | K-07 ... K-13 | MCU ↔ Bacak kontrolörler | EMC korumalı, screened |
| Veri (PWM/Power) | K-14 ... K-19 | Bacak kontrolör → Aktüatörler | Screened, titreşime dayanıklı |
| Veri (Sensör) | K-20 ... K-24 | MCU/SoC → Sensörler | Kısa mesafe, screened |
| Veri (Yük kaseti) | K-25, K-26 | Şasi → Yük kaseti | Payload gate, fail-closed |
| Güvenlik (Direct) | K-27, K-28, K-32, K-33 | Şasi → E-stop, Arm switch, Tamper | Direct wiring, en kısa yol |
| Görüntü/Radyo | K-21, K-22, K-31 | SoC → Kamera, LiDAR, Radyo | USB/Ethernet/RF |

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
| Marine/keyed konnektör | Tüm dış bağlantılar | Sızdırmazlık, korozyon karşıtı |

---

## 5. Kablo Etiketleme

| Etiket | İçerik | Örnek |
|--------|--------|-------|
| Kaynak | Cihaz/PCB adı | "PDU", "MCU", "BMS" |
| Hedef | Cihaz/PCB adı | "Leg-Controller-1", "IMU" |
| Fonksiyon | Kablo işlevi | "48V-Plus", "CAN-H", "PWM-1" |
| Kalınlık | kablo çapı | "4mm2", "0.5mm2" |
| Sıra No | Benzersiz no | "K-01", "K-02" |

Örnek etiket: `K-14 | Leg-Ctrl-1 → Actuator-1-3 | PWM-Power | 0.5mm²`

---

## 6. Kablo Testleri

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Devre continuity | Multimetre | 0 ohm (yaklaşık), kesinti yok |
| İzolasyon | 500V megaohm metre | >10 MΩ (48V bus ile ground arası) |
| Gerçek gerilim | Multimetre (DC) | ±5% tolerans, doğru polarity |
| İletişim | Osciloskop / Logic analizör | CAN-FD, UART paket kaybı yok |
| Sızdırmazlık | Hava basınç testi | Konnektör ve kablo girişlerinde sızdırmazlık |
| Titreşim | Gerçek operasyon koşullarında | Kablo kopması, bağlanma bozulması yok |

---

## 7. Kablo Yolu Diyagramı (Metin)

```
Batarya Paketi (22.2V, 3.0 Ah)
   │
   ├── K-01 (48V+) ── [Class T Fuse] ── PDU
   ├── K-02 (48V-) ─────────────────── PDU Ground
   │
   PDU ── K-03 ── DC-DC 12V ── MCU/SoC
   PDU ── K-04 ── DC-DC 5V ── Sensörler
   PDU ── K-05 ── DC-DC 3.3V ── Logic
   PDU ── K-06 ── DC-DC 1.8V ── Logic
   │
   MCU ── K-07 ── SoC carrier (CAN-FD + UART)
   MCU ── K-08...K-13 ── Bacak kontrolörler 1-6 (CAN-FD)
   Bacak kontrolör ── K-14...K-19 ── Aktüatörler (PWM + power)
   MCU ── K-20 ── IMU (I2C)
   MCU ── K-23 ── GNSS/RTK (UART)
   MCU ── K-29 ── BMS (CAN)
   │
   Şasi ── K-25 ── Yük kaseti (latch micro-actuator ×8)
   Şasi ── K-26 ── Yük kaseti (cell presence/lock ×8)
   Şasi ── K-27 ── Arm switch
   Şasi ── K-28 ── E-stop (dual-channel)
   │
   SoC ── K-21 ── Kamera
   SoC ── K-22 ── LiDAR/ToF
   SoC ── K-31 ── Radyo modül (şifreli)
```

---

## 8. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel kablolama için imalat ve elektrik mühendisi onayı gerekir.
- 48V DC yüksek akım taşıyabilir; kablo kalınlığı ve fuse seçimi dikkatle yapılmalıdır.
- Robot kablolama standartları kontrol edilmelidir.
- Sızdırmazlık testi gerekir.