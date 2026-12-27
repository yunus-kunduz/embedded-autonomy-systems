# Fabrika Kabul Testi (FAT) Prosedürü — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P9 — Verification and Validation (Factory Acceptance Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu prosedür fabrika kabul testi referansıdır. Fiziksel test için test laboratuvarı ve mühendislik onayı gerekir. Field test ve sertifikasyon dışı (kullanıcının belirttiği tek eksik) her şey bu prosedürle planlanır.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 02 Autonomous Biomimetic Marker Robot'un fabrika sonundan serbest bırakılmadan önce yapılması gereken fabrika kabul testini (FAT) tanımlar. Fabrika, bu depoya sadece bakarak testi çalıştırabilir ve sonucu belgeleyebilir.

FAT, montaj tamamlandıktan sonra, field test öncesi yapılmaktadır. Field test ve sertifikasyon FAT dışında kalır.

---

## 2. FAT Kapsamı

| Test Grubu | Testler | Kabul Kriteri |
|------------|---------|---------------|
| Görsel ve fiziksel inceleme | Şasi, bacaklar, kapaklar, yük kaseti, konnektörler | Sızdırmazlık yok, mekanik arıza yok |
| Güç ve enerji | 48V DC bus, fuse, contactor, BMS, batarya | 22.2-25.2V, fuse kesilmemiş |
| İletişim | CAN-FD, UART, I2C, SPI | Paket kaybı yok |
| Sensörler | IMU, kamera, LiDAR/ToF, GNSS, proximity, foot force | Kalibrasyon, değer aralığı |
| Kontrol | 18 aktüatör, bacak yürüşü | Yön doğru, 18 joint |
| Fail-safe | Watchdog, motor-enable kilit, E-stop | Güç kesildiğinde thrust = 0, payload locked |
| Payload gate | Tek fail-closed gate, interlock'lar | Tüm interlock'lar reddediyor |
| Yerleştirme | Tek hücre serbest bırakma (fixture ile) | Interlock'lar, HITL onay |
| Sızdırmazlık | Şasi, kapaklar, konnektörler | IP67 (giriş çıkış noktaları) |
| Yazılım | Firmware versiyonu, konfigürasyon | CI-06 Rev A ile uyumlu |

---

## 3. FAT Test Senaryoları

### FT-01: Görsel ve Fiziksel İnceleme

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Şasi dış yüzeyini denetle | Kirpik, kırılma, kaynak bozulması yok |
| 2 | Bacakları denetle | Mekanik bağlanma yok, rulmanlar düzgün |
| 3 | Kapakları denetle | Sızdırmazlık, contalar intact |
| 4 | Yük kasetini denetle | Latch mekanizması düzgün |
| 5 | Konnektörleri denetle | Sızdırmazlık, korozyon yok |

### FT-02: Güç ve Enerji Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | 48V DC bus gerilimini ölç | 22.2-25.2V (6S1P nominal) |
| 2 | Tüm fuse'ları kontrol et | Kesilmemiş |
| 3 | Kontactor'ı test et | Açık/kapalı düzgün |
| 4 | BMS'yi test et | Hücre voltajı, akım, sıcaklık sensörleri bağlı |
| 5 | DC-DC dönüştürücüleri test et | 12V, 5V, 3.3V, 1.8V çıkışı var |

### FT-03: İletişim Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | CAN-FD'yi test et | MCU ↔ Bacak kontrolörler, paket kaybı yok |
| 2 | UART/RS485'yi test et | MCU ↔ SoC, veri akışı |
| 3 | I2C'yi test et | IMU, sensörler, veri akışı |
| 4 | SPI'yi test et | Sensörler, veri akışı |

### FT-04: Sensör Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | IMU'yı test et | 9-DOF, merkez eksenine yakın |
| 2 | Kamerayı test et | Görüntü var, görüş alanı |
| 3 | LiDAR/ToF'yi test et | 3D SLAM, mesafe ölçümü |
| 4 | GNSS fix'i kontrol et | Geofence içinde |
| 5 | Proximity sensörleri test et | Engel/person detection |
| 6 | Foot force sensörleri test et | 200 Hz, değer aralığı |
| 7 | Tüm sensörleri kalibre et | Kalibrasyon tamamlandı |

### FT-05: Kontrol Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | 18 aktüatörü düşük güçle çalıştır | Yön doğru, hepsi hareket eder |
| 2 | Bacak yürüşü test et | Terrain-adaptive gait, static margin ≥30 mm |
| 3 | Azimuth/position'ı test et | Merkeze dönüş |

### FT-06: Fail-safe Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Watchdog'ı test et | Heartbeat kesildiğinde motor-enable OFF |
| 2 | EPO'yu test et | Tüm yüksek güç contactorları açık |
| 3 | Motor-enable relay'i test et | Güç kesildiğinde otomatik OFF |
| 4 | Fail-safe zincirini test et | Actüatörler to safe state |

### FT-07: Payload Gate Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Interlock testi yap | Tüm interlock'lar reddediyor |
| 2 | HITL onay simülasyonu | İki adımlı onay, 30 saniye |
| 3 | Tek fail-closed gate'ı test et | Tek bir yerleştirme yolu |

### FT-08: Yerleştirme Testi (Fixture ile)

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Tek hücre serbest bırakma testi | Fixture ile, interlock'lar kontrol edilir |
| 2 | Retention SF testi | 13.48 (240 N / 17.805 N) |
| 3 | Stored spring energy testi | ≤0.05 J |

### FT-09: Sızdırmazlık Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Şasi basınç testi | Sızdırmazlık yok |
| 2 | Kutu basınç testi | IP67/IP68 uygun |
| 3 | Konnektör basınç testi | Sızdırmazlık yok |
| 4 | Kablo gland testi | Sızdırmazlık yok |

### FT-10: Yazılım ve Konfigürasyon Denetimi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Firmware versiyonunu kontrol et | CI-06 Rev A |
| 2 | Konfigürasyon dosyasını kontrol et | BOM ile eşleşmeli |
| 3 | Host C testleri çalıştır | 4,449 checks / 0 failures |
| 4 | Static analysis çalıştır | 0 warnings, UBSan PASS |

---

## 4. FAT Kabul Belgesi

| No | Test Grubu | Sonuç (PASS/FAIL) | Not | İmza |
|----|------------|-------------------|-----|------|
| FAT-01 | Görsel ve fiziksel inceleme | | | |
| FAT-02 | Güç ve enerji testi | | | |
| FAT-03 | İletişim testi | | | |
| FAT-04 | Sensör testi | | | |
| FAT-05 | Kontrol testi | | | |
| FAT-06 | Fail-safe testi | | | |
| FAT-07 | Payload gate testi | | | |
| FAT-08 | Yerleştirme testi | | | |
| FAT-09 | Sızdırmazlık testi | | | |
| FAT-10 | Yazılım ve konfigürasyon denetimi | | | |

**Genel Sonuç:** ☐ PASS ☐ FAIL

| Rol | İsim | Tarih | İmza | Onay |
|-----|------|-------|------|------|
| Test Mühendisi | | | | ☐ |
| Kalite Kontrol | | | | ☐ |
| İmalat Mühendisi | | | | ☐ |
| Proje Lideri | | | | ☐ |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel test için test laboratuvarı ve mühendislik onayı gerekir.
- Field test ve sertifikasyon FAT dışında kalır.
- Gerçek operasyonel kanıt için field test gerekir.