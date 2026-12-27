# Fabrika Kabul Testi (FAT) Prosedürü — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P9 — Verification and Validation (Factory Acceptance Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu prosedür fabrika kabul testi referansıdır. Fiziksel test için test laboratuvarı, havuz ve deniz denemesi + mühendislik onayı gerekir. Deniz denemesi ve sertifikasyon dışı (kullanıcının belirttiği tek eksik) her şey bu prosedürle planlanır.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 04 Autonomous Underwater Vehicle'ın fabrika sonundan serbest bırakılmadan önce yapılması gereken fabrika kabul testini (FAT) tanımlar. Fabrika, bu depoya sadece bakarak testi çalıştırabilir ve sonucu belgeleyebilir.

FAT, montaj tamamlandıktan sonra, pool/sea trial öncesi yapılmaktadır. Pool test, sea trial ve sertifikasyon FAT dışında kalır.

---

## 2. FAT Kapsamı

| Test Grubu | Testler | Kabul Kriteri |
|------------|---------|---------------|
| Görsel ve fiziksel inceleme | Hull, thrusters, sensörler, konnektörler | Sızdırmazlık yok, mekanik arıza yok |
| Güç ve enerji | 48V DC bus, fuse, contactor, BMS, batarya | Nominal 48 V, fuse kesilmemiş |
| İletişim | CAN, UART, I2C | Paket kaybı yok |
| Sensörler | IMU, DVL, pressure/depth, GNSS, magnetometer, sonar | Kalibrasyon, değer aralığı |
| Kontrol | Thrusters, depth loop, heading | Yön doğru, fail-safe |
| Fail-safe | Watchdog, motor-enable kilit, E-stop | Güç kesildiğinde thrust = 0, payload locked |
| Payload gate | Tek fail-closed gate, interlock'lar | Tüm interlock'lar reddediyor |
| Sızdırmazlık | Hull, kutu, konnektörler | IP68, sızdırmazlık yok |
| Yazılım | Firmware versiyonu, konfigürasyon | CI-04 Rev A ile uyumlu |

---

## 3. FAT Test Senaryoları

### FT-01: Görsel ve Fiziksel İnceleme

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Hull dış yüzeyini denetle | Kirpik, kırılma, kaynak bozulması yok |
| 2 | Thrusters'ı denetle | Dengeli, kırılma yok |
| 3 | Konnektörleri denetle | Sızdırmazlık, korozyon yok |
| 4 | Kablo etiketlerini denetle | Kaynak, hedef, fonksiyon okunabilir |

### FT-02: Güç ve Enerji Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | 48V DC bus gerilimini ölç | Nominal 48 V |
| 2 | Tüm fuse'ları kontrol et | Kesilmemiş |
| 3 | Kontactor'ı test et | Açık/kapalı düzgün |
| 4 | BMS'yi test et | Hücre voltajı, akım, sıcaklık sensörleri bağlı |
| 5 | DC-DC dönüştürücüleri test et | Gerekli gerilim çıkışı var |

### FT-03: İletişim Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | CAN'ı test et | Real-time Ctrl ↔ Safety MCU ↔ BMS, paket kaybı yok |
| 2 | UART'ı test et | Real-time Ctrl ↔ DVL, veri akışı |
| 3 | I2C'ı test et | IMU, Magnetometer, veri akışı |

### FT-04: Sensör Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | IMU'yı test et | 9-DOF |
| 2 | DVL'yi test et | Dropout 120-180 s modellenmiş |
| 3 | Pressure/depth sensörü test et | 100 m design depth |
| 4 | GNSS fix'i kontrol et (yüzeyde) | ±0.5 m doğruluk |
| 5 | Magnetometer'ı test et | Heading |
| 6 | Forward sonar'ı test et | Engel tespiti |
| 7 | Tüm sensörleri kalibre et | Kalibrasyon tamamlandı |

### FT-05: Kontrol Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Thrusters'ı düşük güçle çalıştır | Yön doğru |
| 2 | Depth loop'ı test et | ±10 cm depth control |
| 3 | Heading autopilot'ı test et | ±2° heading control |

### FT-06: Fail-safe Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Watchdog'ı test et | Heartbeat kesildiğinde motor-enable OFF |
| 2 | EPO'yu test et | Tüm yüksek güç contactorları açık |
| 3 | Motor-enable relay'i test et | Güç kesildiğinde otomatik OFF |
| 4 | Fail-safe zincirini test et | Thrusters to safe state |

### FT-07: Payload Gate Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Interlock testi yap | Tüm interlock'lar reddediyor |
| 2 | Tek fail-closed gate'ı test et | Tek bir serbest bırakma yolu |

### FT-08: Sızdırmazlık Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Hull basınç testi | Sızdırmazlık yok |
| 2 | Kutu basınç testi | IP68 uygun |
| 3 | Konnektör basınç testi | Sızdırmazlık yok |
| 4 | Kablo gland testi | Sızdırmazlık yok |

### FT-09: Yazılım ve Konfigürasyon Denetimi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Firmware versiyonunu kontrol et | CI-04 Rev A |
| 2 | Konfigürasyon dosyasını kontrol et | BOM ile eşleşmeli |
| 3 | Host C testleri çalıştır | 57 checks, 0 failures |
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
| FAT-08 | Sızdırmazlık testi | | | |
| FAT-09 | Yazılım ve konfigürasyon denetimi | | | |

**Genel Sonuç:** ☐ PASS ☐ FAIL

| Rol | İsim | Tarih | İmza | Onay |
|-----|------|-------|------|------|
| Test Mühendisi | | | | ☐ |
| Kalite Kontrol | | | | ☐ |
| Deniz Aracı Mühendisi | | | | ☐ |
| Proje Lideri | | | | ☐ |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel test için test laboratuvarı, havuz ve deniz denemesi + mühendislik onayı gerekir.
- Pool test, sea trial ve sertifikasyon FAT dışında kalır.
- Gerçek deniz koşullarında operasyonel kanıt için deniz denemesi gerekir.
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg); hull mimarisi revize edilmeli.
- **Counter-current energy:** 0.5 m/s head current reduces endurance to ~3.1 h; larger pack or mission limit required.