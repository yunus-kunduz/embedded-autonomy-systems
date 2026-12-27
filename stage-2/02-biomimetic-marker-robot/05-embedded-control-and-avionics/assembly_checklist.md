# Montaj Kontrol Listesi — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026

---

## 1. Montaj Öncesi Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| AC-01 | Şasi CAD/STL dosyaları mevcut | `03-mechanical-design-and-manufacturing/cad/`, `exports/stl/` | ☐ | |
| AC-02 | Tam BOM tamamlandı | `03-mechanical-design-and-manufacturing/bom/bom.csv` | ☐ | |
| AC-03 | Tedarikçi-onaylı SBOM mevcut | `03-mechanical-design-and-manufacturing/bom/supplier_sbom.md` | ☐ | |
| AC-04 | DFM/DFA kontrol listesi %100 PASS | `02-architecture/dfm-dfa/dfm_dfa_checklist.md` | ☐ | |
| AC-05 | İmalat çizimi spesifikasyonu mevcut | `03-mechanical-design-and-manufacturing/manufacturing_drawings_spec.md` | ☐ | |
| AC-06 | PCB tasarım niyeti mevcut | `05-embedded-control-and-avionics/electronics/pcb_design_intent.md` | ☐ | |
| AC-07 | Kaynak kodu mevcut | `05-embedded-control-and-avionics/firmware/` | ☐ | |
| AC-08 | Hedef firmware derleme scripti mevcut | `05-embedded-control-and-avionics/build/target_build.sh` | ☐ | |
| AC-09 | İmalat mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-10 | Elektrik mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-11 | Tüm parçalar BOM ile eşleşiyor | Parça no, adet, tedarikçi | ☐ | |
| AC-12 | STL mesh geçerliliği | Watertight, manifold, outward normals | ☐ | |
| AC-13 | Konnektörler sızdırmaz | Marine grade, IP67/IP68 | ☐ | |

---

## 2. Şasi Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| HM-01 | Lower shear plate monte edildi | Şasi en alt nokta | ☐ | |
| HM-02 | Coxa bracketler monte edildi | 6 adet, 7075-T6 | ☐ | |
| HM-03 | Upper chassis ring monte edildi | Payload frame | ☐ | |
| HM-04 | Payload cassette frame monte edildi | Yük kaseti çerçevesi | ☐ | |
| HM-05 | Fastener ve joint-pin kit monte edildi | SS A2-70 + 17-4PH | ☐ | |
| HM-06 | Şasi iç konformal kaplama | Conformal coating | ☐ | |
| HM-07 | Lifting/recovery noktaları monte edildi | Erişilebilirlik | ☐ | |

---

## 3. Bacak Modülü Montaj Kontrol Listesi (6 adet)

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| LM-01 | Aktüatör monte edildi | BLDC + planetary + encoder, 25 g | ☐ | |
| LM-02 | Rulman monte edildi | Sealed thin-section, SS 440C | ☐ | |
| LM-03 | Enkoder monte edildi | Joint position feedback | ☐ | |
| LM-04 | CFRP femur tube monte edildi | OD 6 mm, ID 5 mm, L 110 mm | ☐ | |
| LM-05 | CFRP tibia tube monte edildi | OD 6 mm, ID 5 mm, L 145 mm | ☐ | |
| LM-06 | Leg end-fitting monte edildi | 7075-T6 | ☐ | |
| LM-07 | Foot pad monte edildi | TPU_95A, 8.171 g | ☐ | |
| LM-08 | Bacak kontrolör monte edildi | Leg controller PCB | ☐ | |
| LM-09 | Bacak şasiya monte edildi | Torque, threadlocker, witness mark | ☐ | |

---

## 4. Yük Kaseti Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| PC-01 | Cell guide monte edildi | PA_CF, 8 adet | ☐ | |
| PC-02 | Latch lever monte edildi | PA_CF, 8 adet | ☐ | |
| PC-03 | Latch pin monte edildi | SS / music wire | ☐ | |
| PC-04 | Return spring monte edildi | Music wire | ☐ | |
| PC-05 | Guide spring monte edildi | Music wire | ☐ | |
| PC-06 | Latch micro-actuator monte edildi | 8 adet, 3.8 g | ☐ | |
| PC-07 | Cell presence/lock sensor monte edildi | Hall/optical + harness | ☐ | |
| PC-08 | Yük kaseti şasiya monte edildi | Torque, threadlocker | ☐ | |
| PC-09 | Retention SF testi | 13.48 (240 N / 17.805 N) | ☐ | |
| PC-10 | Stored spring energy testi | ≤0.05 J | ☐ | |

---

## 5. Güç ve Enerji Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| PE-01 | LiPo hücreler sınıflandırıldı | OCV/DC IR eşleme | ☐ | |
| PE-02 | Batarya paketi monte edildi | 6S1P, 22.2V, 3.0 Ah | ☐ | |
| PE-03 | BMS montajı ve kablolama | Hücre voltajı, akım, sıcaklık | ☐ | |
| PE-04 | PDU montajı ve kablolama | Fuse, contactor, DC-DC | ☐ | |
| PE-05 | DC-DC dönüştürücüler monte edildi | 48V→12V/5V/3.3V/1.8V | ☐ | |
| PE-06 | Ana fuse (Class T) monte edildi | 58V, 200-400A | ☐ | |
| PE-07 | Contactor monte edildi | Magnetic latching, 200A+ | ☐ | |
| PE-08 | BMS izolasyon testi | ≥10 MΩ | ☐ | |

---

## 6. Elektronik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| EL-01 | MCU board montajı | STM32H7 + secure element | ☐ | |
| EL-02 | SoC carrier montajı | Jetson Orin Nano / i.MX8 | ☐ | |
| EL-03 | PDU board montajı | Güç dağıtım birimi | ☐ | |
| EL-04 | Leg controller board montajı | 6 adet | ☐ | |
| EL-05 | PCB'ler conformal coating ile kaplandı | Nem ve korozyon karşıtı | ☐ | |
| EL-06 | Tüm PCB konnektörleri monte edildi | Marine/keyed | ☐ | |
| EL-07 | CAN-FD iletişimi test edildi | MCU ↔ SoC | ☐ | |
| EL-08 | UART/RS485 iletişimi test edildi | MCU ↔ sensörler | ☐ | |
| EL-09 | I2C iletişimi test edildi | IMU, sensörler | ☐ | |
| EL-10 | SPI iletişimi test edildi | Sensörler | ☐ | |
| EL-11 | Watchdog zinciri test edildi | Heartbeat → Motor-enable | ☐ | |
| EL-12 | Elektronik montaj testi yapıldı | Tüm PCB'ler çalışıyor | ☐ | |

---

## 7. Navigasyon ve Sensör Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| NS-01 | IMU montajı | 9-DOF, merkez eksenine yakın | ☐ | |
| NS-02 | Kamera montajı | USB/MIPI/ETH | ☐ | |
| NS-03 | LiDAR/ToF montajı | 3D SLAM | ☐ | |
| NS-04 | GNSS/RTK montajı | Alıcısı + anten | ☐ | |
| NS-05 | Proximity sensör montajı | Engel/person detection | ☐ | |
| NS-06 | Foot force sensör montajı | 200 Hz | ☐ | |
| NS-07 | Joint enkoder montajı | 18 joint | ☐ | |
| NS-08 | Sensör kalibrasyonu yapıldı | Tüm sensörler | ☐ | |

---

## 8. Güvenlik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| SF-01 | E-stop düğmesi monte edildi | Dış erişilebilir | ☐ | |
| SF-02 | Arm switch monte edildi | Anahtarlı, dış erişilebilir | ☐ | |
| SF-03 | Alarm (LED/izmarit) monte edildi | İç ve dış | ☐ | |
| SF-04 | Güvenlik kablolama yapıldı | Direct wiring, fail-safe | ☐ | |
| SF-05 | Güvenlik konnektörler monte edildi | Sızdırmaz | ☐ | |
| SF-06 | Güvenlik montaj testi yapıldı | Sensör ve alarm | ☐ | |

---

## 9. Yük Düğümü (Markör/Sensör) Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| PD-01 | Markör base plate monte edildi | ASA, 4 adet | ☐ | |
| PD-02 | Markör lower body monte edildi | ASA, 4 adet | ☐ | |
| PD-03 | Markör upper mast monte edildi | ASA, 4 adet | ☐ | |
| PD-04 | Markör hardware kit monte edildi | Hinge pin, springs, reflective band, ID label | ☐ | |
| PD-05 | Sensör node body monte edildi | ASA, 4 adet | ☐ | |
| PD-06 | Sensör node cap monte edildi | ASA, 4 adet | ☐ | |
| PD-07 | Sensör node mast lower monte edildi | ASA, 4 adet | ☐ | |
| PD-08 | Sensör node mast upper monte edildi | ASA, 4 adet | ☐ | |
| PD-09 | Sensör node cap gasket monte edildi | TPU_95A, 4 adet | ☐ | |
| PD-10 | Li-SOCl2 hücre monte edildi | ER14505-class, 4 adet | ☐ | |
| PD-11 | Sensör node electronics monte edildi | PCB/RF, 4 adet | ☐ | |

---

## 10. Kablolama Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| WA-01 | 48V ana kablo monte edildi | Batarya → PDU | ☐ | |
| WA-02 | Aktüatör kabloları monte edildi | 18 adet | ☐ | |
| WA-03 | DC-DC kabloları monte edildi | 4 adet | ☐ | |
| WA-04 | Sensör kabloları monte edildi | Tüm sensörler | ☐ | |
| WA-05 | CAN-FD/UART kabloları monte edildi | MCU ↔ SoC, sensörler | ☐ | |
| WA-06 | Konnektörler monte edildi | Tüm PCB'ler | ☐ | |
| WA-07 | Kablo gland'lar monte edildi | Tüm kutu giriş çıkışları | ☐ | |
| WA-08 | Conformal coating yapıldı | PCB'ler | ☐ | |
| WA-09 | Kablo etiketleme tamamlandı | Sıra no, kaynak, hedef, fonksiyon | ☐ | |
| WA-10 | Kablolama testi yapıldı | Continuity, izolasyon, gerilim | ☐ | |

---

## 11. Test Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| TE-01 | Güç testi (yükせず) | 48V DC bus, fuse, contactor | ☐ | |
| TE-02 | İletişim testi | CAN-FD, UART, I2C, SPI | ☐ | |
| TE-03 | Sensör testi | Tüm sensörler | ☐ | |
| TE-04 | Kontrol testi | 18 aktüatör, bacak yürüşü | ☐ | |
| TE-05 | Fail-safe testi | Watchdog, motor-enable kilit | ☐ | |
| TE-06 | Payload gate testi | Tek fail-closed gate | ☐ | |
| TE-07 | Yerleştirme testi | Tek hücre (fixture ile) | ☐ | |
| TE-08 | Sızdırmazlık testi | Şasi, kutu, konnektörler | ☐ | |

---

## 12. Montaj Tamamlama Onayı

| Rol | İsim | Tarih | İmza | Onay |
|-----|------|-------|------|------|
| Montaj Mühendisi | | | | ☐ |
| Elektrik Mühendisi | | | | ☐ |
| İmalat Mühendisi | | | | ☐ |
| Kalite Kontrol | | | | ☐ |
| Proje Lideri | | | | ☐ |

---

## 13. Sınırlılıklar

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj için imalat ve mühendislik onayı gerekir.
- Sızdırmazlık testi ve field deneyi gerekir.
- Gerçek operasyonel kanıt için field test gerekir.