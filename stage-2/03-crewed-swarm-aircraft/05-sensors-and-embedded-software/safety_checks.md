# Güvenlik Kontrolleri — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026

---

## 1. Montaj Öncesi Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-01 | Batarya hücre sınıflandırması | OCV/DC IR eşleme | Tüm hücreler uyumlu | ☐ |
| SC-02 | BMS izolasyon izleme | ≥10 MΩ (≤270V sistemler) | İzolasyon direnci yeterli | ☐ |
| SC-03 | PDU ana fuse | Class T (270V 200-400A) | Batarya'nın en yakın noktada | ☐ |
| SC-04 | Contactor testi | Magnetic latching, 200A+ | Açık/kapalı düzgün | ☐ |
| SC-05 | EPO düğmesi testi | Merkez + uzaktan | Tüm yüksek güç contactorları açık | ☐ |
| SC-06 | Motor-enable relay testi | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF | ☐ |
| SC-07 | Watchdog testi | Mission Computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 | ☐ |
| SC-08 | Konnektör su/hava sızdırmazlığı | Marine grade, IP67/IP68 | Sızdırmazlık yok | ☐ |
| SC-09 | Conformal coating testi | Paralen/Kapton | Nem ve korozyon karşıtı | ☐ |
| SC-10 | Kablo kalınlığı kontrolü | 270 V DC bus için uygun kalınlık | Akıma uygun | ☐ |

---

## 2. Montaj Sırasında Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-11 | Batarya paketi montajı | Hücre sınıflandırması | Tüm hücreler uygun sıraya | ☐ |
| SC-12 | BMS montajı | Hücre voltajı, akım, sıcaklık sensörleri | Tüm sensörler bağlı | ☐ |
| SC-13 | PDU montajı | Fuse, contactor, DC-DC'ler | Tüm branch fuse'lar monte edildi | ☐ |
| SC-14 | Motor montajı | Turbofan, thrust | Mekanik bağlanma yok | ☐ |
| SC-15 | Sensör montajı | GNSS, IMU, kompas, AESA, kamera | Tüm sensörler monte edildi | ☐ |
| SC-16 | Kablo düzeni kontrolü | Tüm kablolar düzenli | Kablo kolu kullanıldı | ☐ |
| SC-17 | Konnektör sıkı kontrolü | Tüm konnektörler sıkı | Kopma riski yok | ☐ |
| SC-18 | Grounding kontrolü | Tüm metal parçalar topraklanmış | Düşük direnç | ☐ |
| SC-19 | Conformal coating kontrolü | PCB'ler kaplanmış | Tepki yok, tam kapsama | ☐ |
| SC-20 | EPO testi | Acil durdurma düğmesi | Tüm yüksek güç contactorları açık | ☐ |

---

## 3. Montaj Sonrası Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-21 | 270 V DC bus gerilimi | Multimetre | Nominal 270 V | ☐ |
| SC-22 | Tüm fuse'lar | Görsel + okuma | Kesilmemiş | ☐ |
| SC-23 | Kontactor çalışma testi | Gerçekleştir | Açık/kapalı düzgün | ☐ |
| SC-24 | CAN-FD iletişim testi | Osciloskop/logik analizör | Paket kaybı yok | ☐ |
| SC-25 | Watchdog testi | Kesme testi | Motor-enable OFF | ☐ |
| SC-26 | Motor çalışma testi | Düşük güç | Yön doğru | ☐ |
| SC-27 | GNSS fix testi | Harita görüntüsü | ±0.5 m doğruluk | ☐ |
| SC-28 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| SC-29 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| SC-30 | Hava sızdırmazlık testi | Fuselage, kutu, konnektörler | IP67/IP68, kein sızdırmazlık | ☐ |

---

## 4. Kritik Güvenlik Noktaları (Fail-Safe)

| Nokta | Açıklama | Güvenlik Önlemi |
|-------|----------|-----------------|
| Batarya paketi | 270 V DC, yüksek akım | Class T fuse, BMS over-current koruması |
| Motor-enable | Thrusters'ı kontrol eder | Normal-energized + NO kontakt, güç kesildiğinde OFF |
| Watchdog | Mission Computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 |
| Payload gate | Tek fail-closed path | Tüm interlock'lar kontrol edilir, crew approval gerekli |
| E-stop | Acil durdurma | Tüm yüksek güç contactorları açık |
| Arm switch | Anahtar kilidi | Anahtarlı, dış erişilebilir |
| AESA radar | Civil modes only | No electronic attack, spectrum lisansı |
| Batarya düşük | RTH / hard abort | SOC %30 → RTH, %20 → hard abort |
| İletişim kaybı | Lost-link planı | HOLD veya RETURN_HOME, beacon |

---

## 5. Acil Durum Prosedürleri

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Batarya aşınması | EPO düğmesine bas, thrusters'ı kes | Pilot / Operatör |
| Fuselage sızdırmazlığı | Uçak'ı hemen indir, güvenli yere indir | Pilot / Operatör |
| Kontrol kaybı | Fail-safe devreye girer, HOLD/RETURN_HOME | Otonom sistem |
| Aşırı rüzgar | Uçuşu durdur, güvenli yere in | Pilot / Operatör |
| İletişim kaybı | Lost-link planı devreye girer | Otonom sistem |
| Enerji kritiği | RTH / hard abort | Otonom sistem |

---

## 6. Uçuş Öncesi Güvenlik Kontrol Listesi

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| FT-01 | Uçuş öncesi muayene | Fuselage, propeller, control surfaces | Sızdırmazlık yok, mekanik arıza yok | ☐ |
| FT-02 | Batarya şarjı | %100 şarjlı, bağlantılar sıkı | %100, arıza yok | ☐ |
| FT-03 | RC link testi | Uzakdan kontrol testi | %100 bağlantı | ☐ |
| FT-04 | GNSS fix testi | Rakım ve konum doğruluğu | ±0.5 m | ☐ |
| FT-05 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| FT-06 | Hava koşulu kontrolü | Rüzgar <15 m/s, rıhtım <20 m/s | Uçabilecek koşullar | ☐ |

---

## 7. Montaj Güvenliği Sınırlılıkları

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj ve test için hava aracı ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.
- Tüm güvenlik kontrolleri belgelenmeli ve imzalanmalıdır.