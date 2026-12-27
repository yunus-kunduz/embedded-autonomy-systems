# Fabrika Kabul Testi (FAT) Prosedürü — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P9 — Verification and Validation (Factory Acceptance Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu prosedür fabrika kabul testi referansıdır. Fiziksel test için test laboratuvarı ve mühendislik onayı gerekir. Uçuş deneyi ve sertifikasyon dışı (kullanıcının belirttiği tek eksik) her şey bu prosedürle planlanır.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 03 Crewed Swarm Aircraft'ın fabrika sonundan serbest bırakılmadan önce yapılması gereken fabrika kabul testini (FAT) tanımlar. Fabrika, bu depoya sadece bakarak testi çalıştırabilir ve sonucu belgeleyebilir.

FAT, montaj tamamlandıktan sonra, uçuş deneyi öncesi yapılmaktadır. Uçuş deneyi ve sertifikasyon FAT dışında kalır.

---

## 2. FAT Kapsamı

| Test Grubu | Testler | Kabul Kriteri |
|------------|---------|---------------|
| Görsel ve fiziksel inceleme | Fuselage, propeller, control surfaces, konnektörler | Sızdırmazlık yok, mekanik arıza yok |
| Güç ve enerji | 270 V DC bus, fuse, contactor, BMS, batarya | Nominal 270 V, fuse kesilmemiş |
| İletişim | CAN-FD, UART, Ethernet | Paket kaybı yok |
| Sensörler | GNSS, IMU, kompas, barometre, Lidar, kamera, AESA | Kalibrasyon, değer aralığı |
| Kontrol | Thrusters, servo, azimuth | Yön doğru, fail-safe |
| Fail-safe | Watchdog, motor-enable kilit, EPO | Güç kesildiğinde thrust = 0 |
| Payload gate | Tek fail-closed gate, interlock'lar | Tüm interlock'lar reddediyor |
| Hava sızdırmazlık | Fuselage, kutu, konnektörler | IP67/IP68, sızdırmazlık yok |
| Yazılım | Firmware versiyonu, konfigürasyon | CI-07 Rev A ile uyumlu |

---

## 3. FAT Test Senaryoları

### FT-01: Görsel ve Fiziksel İnceleme

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Fuselage dış yüzeyini denetle | Kirpik, kırılma, kaynak bozulması yok |
| 2 | Propellerleri denetle | Dengeli, kırılma yok |
| 3 | Kontrol yüzeylerini denetle | Düzgün hareket, bağlanma yok |
| 4 | Konnektörleri denetle | Sızdırmazlık, korozyon yok |
| 5 | Kablo etiketlerini denetle | Kaynak, hedef, fonksiyon okunabilir |

### FT-02: Güç ve Enerji Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | 270 V DC bus gerilimini ölç | Nominal 270 V |
| 2 | Tüm fuse'ları kontrol et | Kesilmemiş |
| 3 | Kontactor'ı test et | Açık/kapalı düzgün |
| 4 | BMS'yi test et | Hücre voltajı, akım, sıcaklık sensörleri bağlı |
| 5 | DC-DC dönüştürücüleri test et | 28 V, 12 V/5V çıkışı var |

### FT-03: İletişim Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | CAN-FD'yi test et | Mission Computer ↔ Flight Controller, paket kaybı yok |
| 2 | UART/RS485'yi test et | Flight Controller ↔ Safety MCU, veri akışı |
| 3 | Ethernet'i test et | Mission Computer ↔ Communication, 100 Mbps |

### FT-04: Sensör Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | GNSS fix'i kontrol et | ±0.5 m doğruluk |
| 2 | IMU'yı test et | 9-DOF, merkez eksenine yakın |
| 3 | Kompas'ı test et | Manyetik keineden uzak |
| 4 | Barometre'i test et | Hava basıncı sensörü |
| 5 | AESA radar'ı test et (civil modes) | Civil modes, no electronic attack |
| 6 | Kamerayı test et | USB/MIPI/ETH, görüntü var |
| 7 | Tüm sensörleri kalibre et | Kalibrasyon tamamlandı |

### FT-05: Kontrol Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Thrusters'ı düşük güçle çalıştır | Yön doğru |
| 2 | Servo'ları test et | Doğru hareket |
| 3 | Envelope protection'ı test et | Alpha, load factor, roll, airspeed limits |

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
| 2 | Crew approval simülasyonu | İki adımlı onay |
| 3 | Tek fail-closed gate'ı test et | Tek bir serbest bırakma yolu |

### FT-08: Hava Sızdırmazlık Testi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Fuselage basınç testi | Sızdırmazlık yok |
| 2 | Kutu basınç testi | IP67/IP68 uygun |
| 3 | Konnektör basınç testi | Sızdırmazlık yok |
| 4 | Kablo gland testi | Sızdırmazlık yok |

### FT-09: Yazılım ve Konfigürasyon Denetimi

| Adım | İşlem | Kabul Kriteri |
|------|-------|---------------|
| 1 | Firmware versiyonunu kontrol et | CI-07 Rev A |
| 2 | Konfigürasyon dosyasını kontrol et | BOM ile eşleşmeli |
| 3 | Config hash'ini doğrula | FNV-1a hash |
| 4 | C unit testleri çalıştır | 404 checks, 0 failures |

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
| FAT-08 | Hava sızdırmazlık testi | | | |
| FAT-09 | Yazılım ve konfigürasyon denetimi | | | |

**Genel Sonuç:** ☐ PASS ☐ FAIL

| Rol | İsim | Tarih | İmza | Onay |
|-----|------|-------|------|------|
| Test Mühendisi | | | | ☐ |
| Kalite Kontrol | | | | ☐ |
| Hava Aracı Mühendisi | | | | ☐ |
| Proje Lideri | | | | ☐ |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel test için test laboratuvarı ve mühendislik onayı gerekir.
- Uçuş deneyi ve sertifikasyon FAT dışında kalır.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.
- Sertifika tabanı (CS-23/CS-25) onaylanmamış; airworthiness claim yok.