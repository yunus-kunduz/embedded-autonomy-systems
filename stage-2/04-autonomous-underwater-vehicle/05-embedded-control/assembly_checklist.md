# Montaj Kontrol Listesi — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026

---

## 1. Montaj Öncesi Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| AC-01 | Pressure hull CAD/offsets mevcut | `03-mechanical-and-hydrodynamics/hull/` | ☐ | |
| AC-02 | Tam BOM tamamlandı | `03-mechanical-and-hydrodynamics/`, `04-power-and-energy/data/` | ☐ | |
| AC-03 | Tedarikçi-onaylı SBOM mevcut | `03-mechanical-and-hydrodynamics/bom/supplier_sbom.md` | ☐ | |
| AC-04 | İmalat çizimi spesifikasyonu mevcut | `manufacturing_drawings_spec.md` | ☐ | |
| AC-05 | PCB tasarım niyeti mevcut | `05-embedded-control/` electronics | ☐ | |
| AC-06 | Kaynak kodu mevcut | `05-embedded-control/firmware/src/` | ☐ | |
| AC-07 | Hedef firmware derleme scripti mevcut | `05-embedded-control/build/target_build.sh` | ☐ | |
| AC-08 | Deniz aracı mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-09 | Elektrik mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-10 | Tüm parçalar BOM ile eşleşiyor | Parça no, adet, tedarikçi | ☐ | |
| AC-11 | Konnektörler sızdırmaz | Marine/IP68, IP67/IP68 | ☐ | |

---

## 2. Pressure Hull Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| HM-01 | Cylinder shell monte edildi | Al 6061-T6, 10 mm wall, 1.5 m | ☐ | |
| HM-02 | End caps monte edildi | 2 × hemispherical, 10 mm wall | ☐ | |
| HM-03 | Bulkheadler monte edildi | İç bölme duvarları | ☐ | |
| HM-04 | Kaynak bağlantısı | Full penetration TIG/MIG | ☐ | |
| HM-05 | NDT testi | Ultrasonic/radiographic | ☐ | |

---

## 3. Thruster Montaj Kontrol Listesi (3 adet)

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| TH-01 | Thruster monte edildi | 50 N-class, 3 adet | ☐ | |
| TH-02 | ESC monte edildi | 3 adet | ☐ | |
| TH-03 | Thruster flush mounting | Düz montaj | ☐ | |
| TH-04 | Thruster testi | Düşük güç, yön doğru | ☐ | |

---

## 4. Güç ve Enerji Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| PE-01 | Li-ion hücreler sınıflandırıldı | OCV/DC IR eşleme | ☐ | |
| PE-02 | Batarya paketi monte edildi | 48V 40 Ah, 1,924 Wh | ☐ | |
| PE-03 | BMS montajı ve kablolama | Hücre voltajı, akım, sıcaklık | ☐ | |
| PE-04 | PDU montajı ve kablolama | Fuse, contactor, DC-DC | ☐ | |
| PE-05 | DC-DC dönüştürücüler monte edildi | 48V → gerekli gerilimler | ☐ | |
| PE-06 | Ana fuse monte edildi | Class T | ☐ | |
| PE-07 | Contactor monte edildi | Magnetic latching | ☐ | |
| PE-08 | BMS izolasyon testi | ≥10 MΩ | ☐ | |

---

## 5. Elektronik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| EL-01 | Real-time controller montajı | STM32H7 | ☐ | |
| EL-02 | Safety MCU montajı | STM32G4 | ☐ | |
| EL-03 | Mission computer montajı | Jetson Orin NX class | ☐ | |
| EL-04 | PCB'ler conformal coating ile kaplandı | Nem ve korozyon karşıtı | ☐ | |
| EL-05 | Tüm PCB konnektörleri monte edildi | Marine/IP68 | ☐ | |
| EL-06 | CAN iletişimi test edildi | RTC ↔ Safety MCU | ☐ | |
| EL-07 | UART iletişimi test edildi | RTC ↔ sensörler | ☐ | |
| EL-08 | I2C iletişimi test etti | IMU, sensörler | ☐ | |
| EL-09 | Watchdog zinciri test edildi | Heartbeat → Motor-enable | ☐ | |
| EL-10 | Elektronik montaj testi yapıldı | Tüm PCB'ler çalışıyor | ☐ | |

---

## 6. Navigasyon ve Sensör Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| NS-01 | IMU montajı | 9-DOF | ☐ | |
| NS-02 | DVL montajı | Dropout 120-180 s modellenmiş | ☐ | |
| NS-03 | Pressure/depth sensör montajı | 100 m design depth | ☐ | |
| NS-04 | GNSS montajı (yüzeyde) | Alıcısı + anten | ☐ | |
| NS-05 | Magnetometer montajı | Heading | ☐ | |
| NS-06 | Forward sonar montajı | Engel tespiti | ☐ | |
| NS-07 | Sensör kalibrasyonu yapıldı | Tüm sensörler | ☐ | |

---

## 7. Güvenlik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| SF-01 | E-stop düğmesi monte edildi | Dış erişilebilir | ☐ | |
| SF-02 | Emergency ascent montajı | Safety MCU | ☐ | |
| SF-03 | Alarm (LED/izmarit) monte edildi | İç ve dış | ☐ | |
| SF-04 | Safety kablolama yapıldı | Direct wiring, fail-safe | ☐ | |
| SF-05 | Safety konnektörler monte edildi | Sızdırmaz | ☐ | |
| SF-06 | Safety montaj testi yapıldı | Sensör ve alarm | ☐ | |

---

## 8. Kablolama Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| WA-01 | 48V ana kablo monte edildi | Batarya → PDU | ☐ | |
| WA-02 | Thruster kabloları monte edildi | 3 adet | ☐ | |
| WA-03 | DC-DC kabloları monte edildi | 3 adet | ☐ | |
| WA-04 | Sensör kabloları monte edildi | Tüm sensörler | ☐ | |
| WA-05 | CAN/UART kabloları monte edildi | RTC ↔ Safety MCU, sensörler | ☐ | |
| WA-06 | Konnektörler monte edildi | Tüm PCB'ler | ☐ | |
| WA-07 | Kablo gland'lar monte edildi | Tüm kutu giriş çıkışları | ☐ | |
| WA-08 | Conformal coating yapıldı | PCB'ler | ☐ | |
| WA-09 | Kablo etiketleme tamamlandı | Sıra no, kaynak, hedef, fonksiyon | ☐ | |
| WA-10 | Kablolama testi yapıldı | Continuity, izolasyon, gerilim | ☐ | |

---

## 9. Test Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| TE-01 | Güç testi (yükせず) | 48V DC bus, fuse, contactor | ☐ | |
| TE-02 | İletişim testi | CAN, UART, I2C | ☐ | |
| TE-03 | Sensör testi | Tüm sensörler | ☐ | |
| TE-04 | Kontrol testi | Thrusters, depth loop, heading | ☐ | |
| TE-05 | Fail-safe testi | Watchdog, motor-enable kilit | ☐ | |
| TE-06 | Payload gate testi | Tek fail-closed gate | ☐ | |
| TE-07 | Sızdırmazlık testi | Hull, kutu, konnektörler | ☐ | |

---

## 10. Montaj Tamamlama Onayı

| Rol | İsim | Tarih | İmza | Onay |
|-----|------|-------|------|------|
| Montaj Mühendisi | | | | ☐ |
| Elektrik Mühendisi | | | | ☐ |
| Deniz Aracı Mühendisi | | | | ☐ |
| Kalite Kontrol | | | | ☐ |
| Proje Lideri | | | | ☐ |

---

## 11. Sınırlılıklar

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj için deniz aracı ve elektrik mühendisi onayı gerekir.
- Sızdırmazlık testi ve deniz denemesi gerekir.
- Gerçek operasyonel kanıt için deniz denemesi gerekir.
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg).