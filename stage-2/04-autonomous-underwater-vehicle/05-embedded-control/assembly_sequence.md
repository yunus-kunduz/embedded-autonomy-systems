# Montaj Sırası — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz fiziksel montaj adımlarını içerir; gerçek inşaat için deniz aracı ve elektrik mühendisi onayı gerekir. Sıfırdan monte etmek için bu kılavuzun yanında CAD, BOM ve PCB dosyaları gereklidir.

---

## 1. Montaj Sırası (Adım Adım)

| Adım | Açıklama | Bileşenler | Kritik Nokta |
|------|----------|------------|--------------|
| 1 | Pressure hull montajı | Al 6061-T6 cylinder, end caps, bulkheadler | **LIM-MASS-01 açık** — ağırlık bütçesi kapatılmıyor (−2.23 kg) |
| 2 | Thruster montajı | 3 × 50 N-class thrusters + ESCs | Thruster flush mounting |
| 3 | Batarya paketi montajı | 48V 40 Ah Li-ion (1,924 Wh), BMS | Hücre sınıflandırması, BMS izolasyon |
| 4 | BMS montajı ve kablolama | BMS PCB, fuse, contactor | Galvanik izolasyon, ≥10 MΩ |
| 5 | PDU montajı ve kablolama | PDU, fuse, contactor, DC-DC | Ana fuse, contactor |
| 6 | DC-DC dönüştürücü montajı | 48V → gerekli gerilimler | İzolasyon, fuse |
| 7 | Real-time controller montajı | STM32H7 PCB | Depth loop, thruster allocation |
| 8 | Safety MCU montajı | STM32G4 PCB | Leak detection, over-depth, emergency ascent |
| 9 | Mission computer montajı | Jetson Orin NX class PCB | Advisory, no thruster/payload authority |
| 10 | Sensör montajı | IMU, DVL, pressure/depth, GNSS, magnetometer, sonar | Kalibrasyon, değer aralığı |
| 11 | Elektronik montajı | PCB'ler, konnektörler, conformal coating | Conformal coating tam kapsama |
| 12 | Konnektör montajı | Marine/IP68, IP67/IP68 | Hava sızdırmazlık, continuity |
| 13 | Kablo yönlendirme (tüm sistem) | 48V, signal, sensor | Kablo eşleme, etiketleme |
| 14 | Kapak ve conta montajı | Hull kapaşları, kontalar | Conta sıkı, IP68 |
| 15 | E-stop ve acil çıkış montajı | E-stop, emergency ascent | Dış erişilebilir |
| 16 | Güç testi (yükせず) | 48V DC bus, fuse, contactor, BMS | Kısa devre testi |
| 17 | İletişim testi | CAN, UART, I2C | Paket kaybı yok |
| 18 | Sensör testi | Tüm sensörler | Kalibrasyon, değer aralığı |
| 19 | Kontrol testi | Thrusters, depth loop, heading | Yön, güç, fail-safe |
| 20 | Fail-safe testi | Watchdog, motor-enable kilit, E-stop | Güç kesildiğinde thrust = 0, payload locked |
| 21 | Payload gate testi | Tek fail-closed gate | Interlock'lar reddediyor |
| 22 | Sızdırmazlık testi | Hull, kutu, konnektörler | IP68, sızdırmazlık yok |

---

## 2. Kritik Montaj Noktaları

| Nokta | Açıklama | Önlem |
|-------|----------|-------|
| Pressure hull | Al 6061-T6, 10 mm wall, 100 m depth | **LIM-MASS-01 açık**, hull mimarisi revize gerekli |
| Hull buckling | 0.5 knockdown ile 1.72 (gerekli 2.0) | Nonlinear FEA zorunlu |
| Batarya hücre | 48V 40 Ah, 1,924 Wh | Hücre sınıflandırması (OCV/DC IR) |
| BMS izolasyon | ≥10 MΩ (≤65V sistemler) | İzolasyon direnci testi |
| PDU ana fuse | Class T | Batarya'nın en yakındaki noktada |
| Motor-enable relay | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF |
| Watchdog zinciri | Mission computer ↔ Safety MCU | Timeout → thrust = 0 |
| Konnektör sızdırmazlığı | Marine/IP68, IP67/IP68 | Kablo giriş çıkış noktaları |
| Conformal coating | Paralen/Kapton | Nem ve korozyon karşıtı |
| Counter-current energy | 0.5 m/s head current ~2,475 Wh vs 1,924 Wh pack | Daha büyük paket veya görev sınırı gerekli |

---

## 3. Montaj Süresi Tahmini

| Kategori | Süre (saat) | Not |
|----------|-------------|-----|
| Pressure hull montajı | 12-18 | Cylinder, end caps, bulkheadler |
| Thruster montajı | 4-6 | 3 × 50 N thrusters + ESCs |
| Batarya/BMS/PDU | 8-12 | 48V 40 Ah paket, BMS montajı |
| Elektronik montajı | 8-12 | 3 PCB, konnektörler, conformal coating |
| Sensör montajı | 4-6 | IMU, DVL, pressure, GNSS, magnetometer, sonar |
| Kablolama | 8-12 | Tüm sistem, etiketleme, test |
| Test ve kalibrasyon | 8-12 | Güç, iletişim, sensör, fail-safe |
| **Toplam** | **52-78** | Bir kişi, 1-2 hafta |

---

## 4. Montaj Sonrası İlk Kontroller

| Kontrol | Yöntem | Kabul Kriteri |
|---------|--------|---------------|
| Hull düzlük ve hizalama | CMM / Ölçüm | Pressure hull toleransı |
| 48V DC bus gerilimi | Multimetre | 48 V nominal |
| Tüm fuse'lar | Görsel + okuma | Kesilmemiş |
| Kontactor çalışması | Gerçekleştir | Açık/kapalı düzgün |
| CAN iletişimi | Osciloskop / Logic analizör | Paket kaybı yok |
| Watchdog çalışması | Kesme testi | Motor-enable OFF |
| Thrusters çalışma | Düşük güç | Yön doğru |
| GNSS fix (yüzeyde) | Harita görüntüsü | ±0.5 m doğruluk |
| Payload gate | Interlock testi | Tüm interlock'lar reddediyor |
| Sızdırmazlık | Hava basınç testi | IP68, sızdırmazlık yok |

---

## 5. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel montaj için deniz aracı ve elektrik mühendisi onayı gerekir.
- Sızdırmazlık testi ve deniz denemesi gerekir.
- Gerçek operasyonel kanıt için deniz denemesi gerekir.
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg).
- **Counter-current energy:** 0.5 m/s head current reduces endurance to ~3.1 h.