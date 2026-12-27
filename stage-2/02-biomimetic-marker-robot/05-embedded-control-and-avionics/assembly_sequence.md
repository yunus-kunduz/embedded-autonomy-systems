# Montaj Sırası — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz fiziksel montaj adımlarını içerir; gerçek inşaat için imalat ve mühendislik onayı gerekir. Sıfırdan monte etmek için bu kılavuzun yanında CAD, BOM ve PCB dosyaları gereklidir.

---

## 1. Montaj Sırası (Adım Adım)

| Adım | Açıklama | Bileşenler | Kritik Nokta |
|------|----------|------------|--------------|
| 1 | Şasi montajı | 7075-T6 lower shear plate, coxa bracketler, upper ring, payload frame | Düzlük ve hizalama, ⌀0.05–0.10 mm pattern toleransı |
| 2 | Bacak modül montajı (6 adet) | Aktüatör, rulman, enkoder, femur/tibia CFRP tüpeleri, foot pad | Bearing bore hizalama, ⌀0.05 mm |
| 3 | Bacak kontrolör montajı | Leg controller PCB, konnektörler | Konnektör hizalama, ±0.5 mm |
| 4 | Şasi-bacak entegrasyonu | 6 bacak modülü şasiye monte | Torque çizime göre, threadlocker |
| 5 | Yük kaseti montajı | Cell guide, latch lever, latch pin, spring set, micro-actuatorlar | Latch pin pozisyonu, ⌀0.10 mm |
| 6 | Yük kaseti şasi entegrasyonu | Payload cassette şasıya monte | Torque, threadlocker, witness marks |
| 7 | Batarya paketi montajı | 6S1P LiPo, BMS, fuse, contactor, case | Hücre sınıflandırması, seri/paralel, BMS izolasyon |
| 8 | BMS montajı ve kablolama | BMS PCB, hücre voltajı sensörleri | Galvanik izolasyon, ≥10 MΩ |
| 9 | PDU montajı ve kablolama | PDU, fuse, contactor, DC-DC | Ana fuse (Class T), contactor |
| 10 | DC-DC dönüştürücü montajı | 48V→12V/5V/3.3V/1.8V | İzolasyon, fuse |
| 11 | MCU board montajı | STM32H7 + secure element, QSPI flash, CAN-FD transceiver | CAN-FD, UART, SPI |
| 12 | SoC carrier montajı | Jetson Orin Nano / i.MX8 modülü, kamera CSI, LiDAR/ToF | Advisory compute, actuator autoritesi yok |
| 13 | Sensör montajı | IMU, kamera, LiDAR/ToF, GNSS/RTK, proximity, foot force | Kalibrasyon, değer aralığı |
| 14 | Elektronik tavla montajı | 5 PCB, konnektörler, conformal coating | Conformal coating tam kapsama |
| 15 | Konnektör montajı | Marine/keyed, IP67/IP68 | Hava sızdırmazlık, continuity (>0 ohm yaklaşık) |
| 16 | Kablo yönlendirme (tüm sistem) | 48V, 24V, 12V/5V, CAN-FD, UART, I2C, PWM | Kablo eşleme, etiketleme, strain relief |
| 17 | Kapak ve conta montajı | Leg controller cover, service panel, E-stop guard, arm switch guard | Conta sıkı, IP67 |
| 18 | E-stop ve arm switch montajı | E-stop düğmesi, keyed arm switch | Dış erişilebilir, araç gerektirmez |
| 19 | Güç testi (yükせず) | 48V DC bus, fuse, contactor, BMS | Kısa devre testi, 44.4–50.4V |
| 20 | İletişim testi | CAN-FD, UART, I2C, SPI | Paket kaybı yok |
| 21 | Sensör testi | Tüm sensörler | Kalibrasyon, değer aralığı |
| 22 | Kontrol testi | 18 aktüatör, bacak yürüşü | Yön, güç, fail-safe |
| 23 | Fail-safe testi | Watchdog, motor-enable kilit, E-stop | Güç kesildiğinde thrust = 0, payload locked |
| 24 | Payload gate testi | Tek fail-closed gate, interlock'lar | Tüm interlock'lar reddediyor |
| 25 | Yerleştirme testi | Tek hücre serbest bırakma (fixture ile) | Interlock'lar, HITL onay |
| 26 | Sızdırmazlık testi | Şasi, kapaklar, konnektörler | IP67 (giriş çıkış noktaları) |

---

## 2. Kritik Montaj Noktaları

| Nokta | Açıklama | Önlem |
|-------|----------|-------|
| Bacak montaj pattern | 6 adet, ⌀6 mm delik | ⌀0.05–0.10 mm position toleransı |
| Bearing bore | SS 440C, ⌀12 mm | H7, ⌀0.05 mm position |
| Yük kaseti latch pin | SS / music wire | ⌀0.10 mm position, retention SF 13.48 |
| Batarya hücre seri/paralel | 6S1P (6 × 3.7V = 22.2V nominal) | Hücre sınıflandırması (OCV/DC IR) |
| BMS izolasyon izleme | ≥10 MΩ (≤65V sistemler) | İzolasyon direnci testi |
| PDU ana fuse | Class T (58V, 200-400A) | Batarya'nın en yakındaki noktada |
| Motor-enable relay | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF |
| Watchdog zinciri | SoC ↔ MCU heartbeat | Timeout → thrust = 0 |
| Konnektör sızdırmazlığı | Marine grade, IP67/IP68 | Kablo giriş çıkış noktaları |
| Conformal coating | Paralen/Kapton | Nem ve korozyon karşıtı |
| Aktüatör torque | 1.8346 N·m peak (exceeds 1.2 N·m continuous target) | OA-05, actuator selection gerekli |
| Thigh/calf clearance | 65.0 mm link clearance | Mekanik bağlanma yok |

---

## 3. Montaj Süresi Tahmini

| Kategori | Süre (saat) | Not |
|----------|-------------|-----|
| Şasi montajı | 8-12 | Plate, bracketler, upper ring |
| Bacak modül montajı (6×) | 24-36 | Aktüatör, rulman, enkoder, tüpeler |
| Şasi-bacak entegrasyon | 6-10 | 6 bacak, torque, threadlocker |
| Yük kaseti montajı | 4-6 | Cell guide, latch, micro-actuatorlar |
| Batarya/BMS/PDU | 8-12 | Hücre spakleme, BMS montajı |
| Elektronik montajı | 8-12 | 5 PCB, konnektörler, conformal coating |
| Sensör montajı | 4-6 | IMU, kamera, LiDAR, GNSS, foot force |
| Kablolama | 10-15 | Tüm sistem, etiketleme, test |
| Test ve kalibrasyon | 8-12 | Güç, iletişim, sensör, fail-safe, payload gate |
| **Toplam** | **80-115** | Bir kişi, 2 hafta |

---

## 4. Montaj Sonrası İlk Kontroller

| Kontrol | Yöntem | Kabul Kriteri |
|---------|--------|---------------|
| Şasi düzlük ve hizalama | CMM / Ölçüm | Bacak pattern ⌀0.05–0.10 mm |
| 48V DC bus gerilimi | Multimetre | 22.2-25.2V (6S1P nominal) |
| Tüm fuse'lar | Görsel + okuma | Kesilmemiş |
| Kontactor çalışması | Gerçekleştir | Açık/kapalı düzgün |
| CAN-FD iletişimi | Osciloskop / Logic analizör | Paket kaybı yok |
| Watchdog çalışması | Kesme testi | Motor-enable OFF |
| Aktüatör çalışma | Düşük güç | Yön doğru, 18 joint |
| GNSS fix | Harita görüntüsü | Geofence içinde |
| Payload gate | Interlock testi | Tüm interlock'lar reddediyor |
| Sızdırmazlık | Hava basınç testi | IP67, sızdırmazlık yok |

---

## 5. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel montaj için imalat ve mühendislik onayı gerekir.
- Sızdırmazlık testi ve field deneyi gerekir.
- Gerçek operasyonel kanıt için field test gerekir.