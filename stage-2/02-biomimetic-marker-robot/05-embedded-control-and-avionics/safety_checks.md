# Güvenlik Kontrolleri — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026

---

## 1. Montaj Öncesi Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-01 | Batarya hücre sınıflandırması | OCV/DC IR eşleme | Tüm hücreler uyumlu | ☐ |
| SC-02 | BMS izolasyon izleme | ≥10 MΩ (≤65V sistemler) | İzolasyon direnci yeterli | ☐ |
| SC-03 | PDU ana fuse | Class T (58V, 200-400A) | Batarya'nın en yakın noktada | ☐ |
| SC-04 | Contactor testi | Magnetic latching, 200A+ | Açık/kapalı düzgün | ☐ |
| SC-05 | EPO düğmesi testi | Merkez + uzaktan | Tüm yüksek güç contactorları açık | ☐ |
| SC-06 | Motor-enable relay testi | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF | ☐ |
| SC-07 | Watchdog testi | SoC ↔ MCU heartbeat | Heartbeat kesildiğinde thrust = 0 | ☐ |
| SC-08 | Konnektör su/hava sızdırmazlığı | Marine grade, IP67/IP68 | Sızdırmazlık yok | ☐ |
| SC-09 | Conformal coating testi | Paralen/Kapton | Nem ve korozyon karşıtı | ☐ |
| SC-10 | Kablo kalınlığı kontrolü | 48V DC bus için 4 mm² minimum | Akıma uygun | ☐ |

---

## 2. Montaj Sırasında Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-11 | Batarya paketi montajı | 6S1P, hücre sınıflandırması | Tüm hücreler uygun sıraya | ☐ |
| SC-12 | BMS montajı | Hücre voltajı, akım, sıcaklık sensörleri | Tüm sensörler bağlı | ☐ |
| SC-13 | PDU montajı | Fuse, contactor, DC-DC'ler | Tüm branch fuse'lar monte edildi | ☐ |
| SC-14 | Aktüatör montajı | 18 adet, 25 g/unit | Mekanik bağlanma yok | ☐ |
| SC-15 | Sensör montajı | IMU, kamera, LiDAR, GNSS, foot force | Tüm sensörler monte edildi | ☐ |
| SC-16 | Kablo düzeni kontrolü | Tüm kablolar düzenli | Kablo kolu kullanıldı | ☐ |
| SC-17 | Konnektör sıkı kontrolü | Tüm konnektörler sıkı | Kopma riski yok | ☐ |
| SC-18 | Grounding kontrolü | Tüm metal parçalar topraklanmış | Düşük direnç | ☐ |
| SC-19 | Conformal coating kontrolü | PCB'ler kaplanmış | Tepki yok, tam kapsama | ☐ |
| SC-20 | EPO testi | Acil durdurma düğmesi | Tüm yüksek güç contactorları açık | ☐ |

---

## 3. Montaj Sonrası Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-21 | 48V DC bus gerilimi | Multimetre | 22.2-25.2V (6S1P nominal) | ☐ |
| SC-22 | Tüm fuse'lar | Görsel + okuma | Kesilmemiş | ☐ |
| SC-23 | Kontactor çalışma testi | Gerçekleştir | Açık/kapalı düzgün | ☐ |
| SC-24 | CAN-FD iletişim testi | Osciloskop/logik analizör | Paket kaybı yok | ☐ |
| SC-25 | Watchdog testi | Kesme testi | Motor-enable OFF | ☐ |
| SC-26 | Aktüatör çalışma testi | Düşük güç | Yön doğru, 18 joint | ☐ |
| SC-27 | GNSS fix testi | Harita görüntüsü | Geofence içinde | ☐ |
| SC-28 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| SC-29 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| SC-30 | Sızdırmazlık testi | Şasi, kutu, konnektörler | IP67/IP68, kein sızdırmazlık | ☐ |

---

## 4. Kritik Güvenlik Noktaları (Fail-Safe)

| Nokta | Açıklama | Güvenlik Önlemi |
|-------|----------|-----------------|
| Batarya paketi | 22.2V DC, yüksek akım | Class T fuse, BMS over-current koruması |
| Motor-enable | Aktüatörleri kontrol eder | Normal-energized + NO kontakt, güç kesildiğinde OFF |
| Watchdog | SoC ↔ MCU heartbeat | Heartbeat kesildiğinde thrust = 0 |
| Payload gate | Tek fail-closed path | Tüm interlock'lar kontrol edilir, HITL onay gerekli |
| E-stop | Acil durdurma | Tüm yüksek güç contactorları açık |
| Arm switch | Anahtar kilidi | Anahtarlı, dış erişilebilir |
| Tamper response | Non-destructive | Key zeroization + safe-lock (≤1 s) |
| Batarya düşük | Reserve floor 13.32 Wh | %20 → hard abort, %30 → RETURNING |
| İletişim kaybı | Lost-link planı | RETURNING / SAFE_STOP_AND_BEACON |

---

## 5. Acil Durum Prosedürleri

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Batarya aşınması | E-stop düğmesine bas, motor gücü kes | Operator |
| Robot zarar/sızdırmazlık | Robotu durdur, güvenli yere taşı | Operator |
| Kontrol kaybı | Fail-safe devreye girer, SAFE_STOP | Otonom sistem |
| Tamper tespiti | FAULT_LOCKED, zeroization, safe-lock | Otonom sistem |
| Aşırı yük/engel | Obstacle/person avoidance, safe stop | Otonom sistem |
| İletişim kaybı | Lost-link planı devreye girer | Otonom sistem |
| Enerji kritiği | Reserve floor → RETURNING | Otonom sistem |

---

## 6. Operasyon Öncesi Güvenlik Kontrol Listesi

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| OT-01 | Robot öncesi muayene | Bacaklar, kapaklar, yük kaseti | Sızdırmazlık yok, mekanik arıza yok | ☐ |
| OT-02 | Batarya şarjı | %100 şarjlı, bağlantılar sıkı | %100, arıza yok | ☐ |
| OT-03 | RC/şifreli link testi | Uzakdan kontrol testi | %100 bağlantı | ☐ |
| OT-04 | GNSS fix testi | Konum doğruluğu | Geofence içinde | ☐ |
| OT-05 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| OT-06 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |

---

## 7. Montaj Güvenliği Sınırlılıkları

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj ve test için imalat ve mühendislik onayı gerekir.
- Sızdırmazlık testi ve field deneyi gerekir.
- Gerçek operasyonel kanıt için field test gerekir.
- Tüm güvenlik kontrolleri belgelenmeli ve imzalanmalıdır.