# Güvenlik Kontrolleri — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026

---

## 1. Montaj Öncesi Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-01 | Batarya hücre sınıflandırması | OCV/DC IR eşleme | Tüm hücreler uyumlu | ☐ |
| SC-02 | BMS izolasyon izleme | ≥10 MΩ (≤65V sistemler) | İzolasyon direnci yeterli | ☐ |
| SC-03 | PDU ana fuse | Class T | Batarya'nın en yakın noktada | ☐ |
| SC-04 | Contactor testi | Magnetic latching, 200A+ | Açık/kapalı düzgün | ☐ |
| SC-05 | EPO düğmesi testi | Merkez + uzaktan | Tüm yüksek güç contactorları açık | ☐ |
| SC-06 | Motor-enable relay testi | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF | ☐ |
| SC-07 | Watchdog testi | Mission computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 | ☐ |
| SC-08 | Konnektör su sızdırmazlığı | Marine/IP68, IP67/IP68 | Sızdırmazlık yok | ☐ |
| SC-09 | Conformal coating testi | Paralen/Kapton | Nem ve korozyon karşıtı | ☐ |
| SC-10 | Kablo kalınlığı kontrolü | 48V DC bus için uygun kalınlık | Akıma uygun | ☐ |

---

## 2. Montaj Sırasında Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-11 | Batarya paketi montajı | 48V 40 Ah, hücre sınıflandırması | Tüm hücreler uygun sıraya | ☐ |
| SC-12 | BMS montajı | Hücre voltajı, akım, sıcaklık sensörleri | Tüm sensörler bağlı | ☐ |
| SC-13 | PDU montajı | Fuse, contactor, DC-DC'ler | Tüm branch fuse'lar monte edildi | ☐ |
| SC-14 | Thruster montajı | 3 × 50 N-class | Mekanik bağlanma yok | ☐ |
| SC-15 | Sensör montajı | IMU, DVL, pressure/depth, GNSS, magnetometer, sonar | Tüm sensörler monte edildi | ☐ |
| SC-16 | Kablo düzeni kontrolü | Tüm kablolar düzenli | Kablo kolu kullanıldı | ☐ |
| SC-17 | Konnektör sıkı kontrolü | Tüm konnektörler sıkı | Kopma riski yok | ☐ |
| SC-18 | Grounding kontrolü | Tüm metal parçalar topraklanmış | Düşük direnç | ☐ |
| SC-19 | Conformal coating kontrolü | PCB'ler kaplanmış | Tepki yok, tam kapsama | ☐ |
| SC-20 | EPO testi | Acil durdurma düğmesi | Tüm yüksek güç contactorları açık | ☐ |

---

## 3. Montaj Sonrası Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-21 | 48V DC bus gerilimi | Multimetre | Nominal 48 V | ☐ |
| SC-22 | Tüm fuse'lar | Görsel + okuma | Kesilmemiş | ☐ |
| SC-23 | Kontactor çalışma testi | Gerçekleştir | Açık/kapalı düzgün | ☐ |
| SC-24 | CAN iletişim testi | Osciloskop/logik analizör | Paket kaybı yok | ☐ |
| SC-25 | Watchdog testi | Kesme testi | Motor-enable OFF | ☐ |
| SC-26 | Thruster çalışma testi | Düşük güç | Yön doğru | ☐ |
| SC-27 | GNSS fix testi (yüzeyde) | Harita görüntüsü | ±0.5 m doğruluk | ☐ |
| SC-28 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| SC-29 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| SC-30 | Sızdırmazlık testi | Hull, kutu, konnektörler | IP68, kein sızdırmazlık | ☐ |

---

## 4. Kritik Güvenlik Noktaları (Fail-Safe)

| Nokta | Açıklama | Güvenlik Önlemi |
|-------|----------|-----------------|
| Batarya paketi | 48V DC, yüksek akım | Class T fuse, BMS over-current koruması |
| Motor-enable | Thrusters'ı kontrol eder | Normal-energized + NO kontakt, güç kesildiğinde OFF |
| Watchdog | Mission computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 |
| Payload gate | Tek fail-closed path | Tüm interlock'lar kontrol edilir |
| Leak sensörü | Hull sızdırmazlığı | Thrusters to safe state, payload locked, emergency ascent |
| Over-depth | Derinlik sensörü | 100 m limit enforcement, emergency ascent |
| Batarya düşük | Reserve 20 % safe-stop, 5 % critical | %30 → hard abort, %20 → emergency ascent |
| İletişim kaybı | Surface lost-link plan | RETURN_TO_SURFACE, beacon |
| Counter-current energy | 0.5 m/s head current ~2,475 Wh vs 1,924 Wh pack | Görev süresi ~3.1 h, mission limit gerekli |

---

## 5. Acil Durum Prosedürleri

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Batarya aşınması | E-stop düğmesine bas, thrusters'ı kes | Operator |
| Hull sızdırmazlığı | Emergency ascent, güvenli yere taşı | Safety MCU / Operator |
| Kontrol kaybı | Fail-safe devreye girer, SAFE_STOP | Otonom sistem |
| Over-depth | Emergency ascent, thrusters safe | Safety MCU |
| Leak tespiti | Thrusters to safe state, payload locked | Safety MCU |
| İletişim kaybı | Surface lost-link plan, beacon | Otonom sistem |
| Enerji kritiği | Reserve floor → hard abort | Otonom sistem |

---

## 6. Deniz Öncesi Güvenlik Kontrol Listesi

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| OT-01 | AUV öncesi muayene | Hull, thrusters, sensörler | Sızdırmazlık yok, mekanik arıza yok | ☐ |
| OT-02 | Batarya şarjı | %100 şarjlı, bağlantılar sıkı | %100, arıza yok | ☐ |
| OT-03 | GNSS fix testi (yüzeyde) | Konum doğruluğu | ±0.5 m | ☐ |
| OT-04 | ESKF testi | Navigasyon doğruluğu | <0.5 % of distance | ☐ |
| OT-05 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| OT-06 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| OT-07 | Leak sensörü testi | Hull sızdırmazlığı | Thrusters to safe state, payload locked | ☐ |
| OT-08 | Over-depth testi | Derinlik sensörü | 100 m limit enforcement | ☐ |

---

## 7. Montaj Güvenliği Sınırlılıkları

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj ve test için deniz aracı ve elektrik mühendisi onayı gerekir.
- Sızdırmazlık testi, pool test ve sea trial gerekir.
- Gerçek operasyonel kanıt için deniz denemesi gerekir.
- Tüm güvenlik kontrolleri belgelenmeli ve imzalanmalıdır.
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg).
- **Counter-current energy:** 0.5 m/s head current reduces endurance to ~3.1 h.