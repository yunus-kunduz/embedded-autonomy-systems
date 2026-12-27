# Montaj Kontrol Listesi — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026

---

## 1. Montaj Öncesi Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| AC-01 | Airframe CAD/STL dosyaları mevcut | `03-flight-dynamics-and-aerodynamics/cad/`, `exports/stl/` | ☐ | |
| AC-02 | Tam BOM tamamlandı | 40-row material/BOM list | ☐ | |
| AC-03 | Tedarikçi-onaylı SBOM mevcut | `bom/supplier_sbom.md` | ☐ | |
| AC-04 | DFM/DFA kontrol listesi %100 PASS | `02-architecture/dfm-dfa/dfm_dfa_checklist.md` | ☐ | |
| AC-05 | İmalat çizimi spesifikasyonu mevcut | `manufacturing_drawings_spec.md` | ☐ | |
| AC-06 | PCB tasarım niyeti mevcut | `05-sensors-and-embedded-software/electronics/pcb_design_intent.md` | ☐ | |
| AC-07 | Kaynak kodu mevcut | `05-sensors-and-embedded-software/firmware/` | ☐ | |
| AC-08 | Hedef firmware derleme scripti mevcut | `05-sensors-and-embedded-software/build/target_build.sh` | ☐ | |
| AC-09 | Hava aracı mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-10 | Elektrik mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-11 | Tüm parçalar BOM ile eşleşiyor | Parça no, adet, tedarikçi | ☐ | |
| AC-12 | STL mesh geçerliliği | Watertight, manifold, outward normals | ☐ | |
| AC-13 | Konnektörler sızdırmaz | Marine grade, IP67/IP68 | ☐ | |

---

## 2. Airframe Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| HM-01 | CFRP detail parts layup | Ply book, cure schedule | ☐ | |
| HM-02 | NDI test | Non-destructive inspection | ☐ | |
| HM-03 | Metal fittings CNC | 7075-T6, titanium/steel | ☐ | |
| HM-04 | Heat treat, surface finish | Metal fittings | ☐ | |
| HM-05 | Sub-assembly jigs | Sealant, fasten, torque | ☐ | |
| HM-06 | Final assembly | Systems install, fuel/electrical, engine | ☐ | |

---

## 3. Propulsion Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| PR-01 | Turbofan motorlar monte edildi | 2 adet, 140 kg/s each | ☐ | |
| PR-002 | ISG 90 kW monte edildi | 2 adet | ☐ | |
| PR-003 | AESA radar monte edildi | Civil modes, antenna | ☐ | |
| PR-004 | Emergency battery 6 kWh monte edildi | Li-ion | ☐ | |
| PR-005 | Fuel system 4 tanks / 4,900 kg monte edildi | Collector→wings→aft | ☐ | |

---

## 4. Avionik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| EL-01 | Flight controller montajı | STM32H743 | ☐ | |
| EL-02 | Safety MCU montajı | STM32L476/TMS570 | ☐ | |
| EL-03 | Mission computer montajı | Jetson/Raspberry Pi | ☐ | |
| EL-04 | PDU montajı | Fuse, contactor, DC-DC | ☐ | |
| EL-05 | PCB'ler conformal coating ile kaplandı | Nem ve korozyon karşıtı | ☐ | |
| EL-06 | Tüm PCB konnektörleri monte edildi | Marine grade | ☐ | |
| EL-07 | CAN-FD iletişimi test edildi | RTC ↔ Mission Computer | ☐ | |
| EL-08 | UART/RS485 iletişimi test edildi | RTC ↔ Safety MCU | ☐ | |
| EL-09 | Watchdog zinciri test edildi | Heartbeat → Motor-enable | ☐ | |
| EL-10 | Motor-enable relay test edildi | Güç kesildiğinde OFF | ☐ | |
| EL-11 | Elektronik montaj testi yapıldı | Tüm PCB'ler çalışıyor | ☐ | |

---

## 5. Navigasyon ve Sensör Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| NS-01 | RTK-GNSS montajı | Alıcısı + anten | ☐ | |
| NS-02 | IMU montajı | 9-DOF, merkez eksenine yakın | ☐ | |
| NS-03 | Kompas montajı | Elektronik, manyetik keineden uzak | ☐ | |
| NS-04 | Barometre montajı | Hava basıncı sensörü | ☐ | |
| NS-05 | AESA radar montajı | Civil modes, antenna | ☐ | |
| NS-06 | Kamera montajı | USB/MIPI/ETH | ☐ | |
| NS-07 | AIS montajı | Transponder, Class B | ☐ | |
| NS-08 | VHF montajı | Radyo, 156-162 MHz | ☐ | |
| NS-09 | Radyo modem montajı | LTE/4G/5G | ☐ | |
| NS-10 | Sensör kalibrasyonu yapıldı | Tüm sensörler | ☐ | |

---

## 6. Güvenlik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| SF-01 | EPO düğmesi monte edildi | Merkez + uzaktan | ☐ | |
| SF-02 | Motor-enable relay monte edildi | Normal-energized + NO kontakt | ☐ | |
| SF-03 | Watchdog montajı | Mission Computer ↔ Safety MCU | ☐ | |
| SF-04 | Alarm (LED/izmarit) monte edildi | İç ve dış | ☐ | |
| SF-05 | Safety kablolama yapıldı | Direct wiring, fail-safe | ☐ | |
| SF-06 | Safety konnektörler monte edildi | Sızdırmaz | ☐ | |
| SF-07 | Safety montaj testi yapıldı | Sensör ve alarm | ☐ | |

---

## 7. Cockpit Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| CK-01 | 12 cockpit kontrolü monte edildi | Max reach 650 mm ≤700 mm | ☐ | |
| CK-02 | Critical controls physical | Guarded/dedicated | ☐ | |
| CK-03 | Crew station layout | Human-engineering standards | ☐ | |
| CK-04 | Payload safe/arm montajı | Final assembly item | ☐ | |

---

## 8. Kablolama Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| WA-01 | 270 V ana kablo monte edildi | Batarya → PDU | ☐ | |
| WA-02 | Thruster kabloları monte edildi | 48V DC | ☐ | |
| WA-03 | DC-DC kabloları monte edildi | 3 adet | ☐ | |
| WA-04 | Sensör kabloları monte edildi | Tüm sensörler | ☐ | |
| WA-05 | CAN-FD/UART kabloları monte edildi | RTC ↔ Mission Computer | ☐ | |
| WA-06 | Konnektörler monte edildi | Tüm PCB'ler | ☐ | |
| WA-07 | Kablo gland'lar monte edildi | Tüm kutu giriş çıkışları | ☐ | |
| WA-08 | Conformal coating yapıldı | PCB'ler | ☐ | |
| WA-09 | Kablo etiketleme tamamlandı | Sıra no, kaynak, hedef, fonksiyon | ☐ | |
| WA-10 | Kablolama testi yapıldı | Continuity, izolasyon, gerilim | ☐ | |

---

## 9. Test Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| TE-01 | Güç testi (yükせず) | 270 V DC bus, fuse, contactor | ☐ | |
| TE-02 | İletişim testi | CAN-FD, UART, Ethernet | ☐ | |
| TE-03 | Sensör testi | Tüm sensörler | ☐ | |
| TE-04 | Kontrol testi | Thrusters, servo | ☐ | |
| TE-05 | Fail-safe testi | Watchdog, motor-enable kilit | ☐ | |
| TE-06 | Payload gate testi | Tek fail-closed gate | ☐ | |
| TE-07 | Hava sızdırmazlık testi | Fuselage, kutu, konnektörler | ☐ | |

---

## 10. Montaj Tamamlama Onayı

| Rol | İsim | Tarih | İmza | Onay |
|-----|------|-------|------|------|
| Montaj Mühendisi | | | | ☐ |
| Elektrik Mühendisi | | | | ☐ |
| Hava Aracı Mühendisi | | | | ☐ |
| Kalite Kontrol | | | | ☐ |
| Proje Lideri | | | | ☐ |

---

## 11. Sınırlılıklar

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj için hava aracı ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.