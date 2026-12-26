# Güvenlik Kontrolleri — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Montaj Öncesi Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-01 | Batarya hücre sınıflandırması | OCV/DC IR eşleme | Tüm hücreler uyumlu | ☐ |
| SC-02 | BMS izolasyon izleme | ≥10 MΩ (≤65V sistemler) | İzolasyon direnci yeterli | ☐ |
| SC-03 | PDU ana fuse | Class T (58V, 200-400A) | Batarya'nın en yakın noktada | ☐ |
| SC-04 | Contactor testi | Magnetic latching, 200A+ | Açık/kapalı düzgün | ☐ |
| SC-05 | EPO düğmesi testi | Merkez + OCS uzaktan | Tüm yüksek güç contactorları açık | ☐ |
| SC-06 | Motor-enable relay testi | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF | ☐ |
| SC-07 | Watchdog testi | Mission Computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 | ☐ |
| SC-08 | Konnektör su / hava sızdırmazlığı | Hava aracı grade, IP67/IP68 | Sızdırmazlık yok | ☐ |
| SC-09 | Conformal coating testi | Paralen/Kapton | Nem ve korozyon karşıtı | ☐ |
| SC-10 | Kablo kalınlığı kontrolü | 48V DC bus için 4 mm² minimum | Akıma uygun | ☐ |

---

## 2. Montaj Sırasında Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-11 | Batarya paketi montajı | 12S1P, hücre sınıflandırması | Tüm hücreler uygun sıraya | ☐ |
| SC-12 | BMS montajı | Hücre voltajı, akım, sıcaklık sensörleri | Tüm sensörler bağlı | ☐ |
| SC-13 | PDU montajı | Fuse, contactor, DC-DC'ler | Tüm branch fuse'lar monte edildi | ☐ |
| SC-14 | Thruster montajı | 6 adet, azimuth ±30° | Mekanik bağlanma yok | ☐ |
| SC-15 | Sensor montajı | GNSS, IMU, kompas, Lidar, kamera | Tüm sensörler monte edildi | ☐ |
| SC-16 | Kablo kirlenti kontrolü | Tüm kablolar düzenli | Kablo kolu kullanıldı | ☐ |
| SC-17 | Konnektör sıkı kontrolü | Tüm konnektörler sıkı | Kopma riski yok | ☐ |
| SC-18 | Grounding kontrolü | Tüm metal parçalar topraklanmış | Düşük direnç | ☐ |
| SC-19 | Conformal coating kontrolü | PCB'ler kaplanmış | Tepki yok, tam kapsama | ☐ |
| SC-20 | EPO testi | Acil durdurma düğmesi | Tüm yüksek güç contactorları açık | ☐ |

---

## 3. Montaj Sonrası Güvenlik Kontrolleri

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| SC-21 | 48V DC bus gerilimi | Multimetre | 44.4-50.4V (LiPo nominal) | ☐ |
| SC-22 | Tüm fuse'lar | Görsel + okuma | Kesilmemiş | ☐ |
| SC-23 | Kontactor çalışma testi | Gerçekleştir | Açık/kapalı düzgün | ☐ |
| SC-24 | CAN-FD iletişim testi | Osciloskop/lalog | Paket kaybı yok | ☐ |
| SC-25 | Watchdog testi | Kesme testi | Motor-enable OFF | ☐ |
| SC-26 | Thrusters çalışma testi | Düşük güç | Yön doğru, azimut ±30° | ☐ |
| SC-27 | GNSS fix testi | Harita görüntüsü | ±0.5 m doğruluk | ☐ |
| SC-28 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| SC-29 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| SC-30 | Hava sızdırmazlık testi | Fuselage, kutu, konnektörler | İp67/IP68, kein sızdırmazlık | ☐ |

---

## 4. Kritik Güvenlik Noktaları (Fail-Safe)

| Nokta | Açıklama | Güvenlik Önlemi |
|-------|----------|-----------------|
| Batarya paketi | 48V DC, yüksek akım | Class T fuse, BMS over-current koruması |
| Motor-enable | Thrusters'ı kontrol eder | Normal-energized + NO kontakt, güç kesildiğinde OFF |
| Watchdog | Mission Computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 |
| Payload gate | Tek fail-closed path | Tüm interlock'lar kontrol edilir, crew approval gerekli |
| Leak sensörü | Fuselage sızdırmazlığı | Thrusters to safe state, payload locked |
| Derinlik sensörü | Over-depth koruması | Draft limit enforcement, return-home |
| Batarya düşük | RTH / hard abort | SOC %30 → RTH, %20 → hard abort, 44.4V → BMS cut-off |
| İletişim kaybı | Lost-link planı | HOLD veya RETURN_HOME, beacon |
| Hava uçuş kuralı | Çarpışma önleme | Give-way action, erken eylem |

---

## 5. Acil Durum Prosedürleri

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Batarya aşınması | EPO düğmesine bas, thrusters'ı kes | Pilot / Operatör |
| Fuselage sızdırmazlığı | Uçak'ı hemen indir, güvenli yere indir | Pilot / Operatör |
| Kontrol kaybı | Fail-safe devreye girer, HOLD/RETURN_HOME | Ötonom sistem |
| Aşırı rüzgar | Uçuşu durdur, güvenli yere in | Pilot / Operatör |
| İletişim kaybı | Lost-link planı devreye girer | Ötonom sistem |
| Enerji kritiği | RTH / hard abort | Ötonom sistem |

---

## 6. Uçuş Öncesi Güvenlik Kontrol Listesi

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| FT-01 | Uçuş öncesi muayene | Fuselage, propeller, control surfaces | Sızdırmazlık yok, mekanik arıza yok | ☐ |
| FT-02 | Batarya şarjı | %100 şarjlı, bağlantılar sıkı | %100, keinen arıza | ☐ |
| FT-03 | RC link testi | Uzakdan kontrol testi | %100 bağlantı | ☐ |
| FT-04 | GNSS fix testi | Rakım ve konum doğruluğu | ±0.5 m | ☐ |
| FT-05 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| FT-06 | Hava koşulu kontrolü | Rüzgar <15 m/s, rüzgar rıhtımı <20 m/s | Uçabilecek koşullar | ☐ |

---

## 7. Montaj Güvenliği Sınırlılıkları

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj ve test için hava aracı mühendisi ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.
- Tüm güvenlik kontrolleri belgelenmeli ve imzalanmalıdır.

---

**Montaj kılavuzu tamamlandı.**

Bu kılavuz ile birlikte önceki adımlar (hull CAD, BOM, PCB, kaynak kodu) sıfırdan bir UAV monte etmek için gerekli tüm dokümantasyonu sağlar.

---

## Tamamlanan Adımlar Özeti

| Adım | Açıklama | Dosya Sayısı |
|------|----------|-------------|
| 1 | Hava aracı geometrisi (CAD/offsets/lines plan/frames-keel) | 5 dosya |
| 2 | Tam BOM (parça listesi) | 11 dosya |
| 3 | Elektronik şemaları ve PCB dosyaları | 9 dosya |
| 4 | Kaynak kodu (firmware + Python) | 24 dosya |
| 5 | Montaj ve kablolama kılavuzu | 6 dosya |

**Bir sonraki (son) adım: Su / hava sızdırmazlık ve camlama detayları.**