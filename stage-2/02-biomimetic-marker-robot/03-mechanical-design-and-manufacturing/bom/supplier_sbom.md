# Tedarikçi-Onaylı SBOM — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical Design and Manufacturing (BOM/SBOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu SBOM (Software/Supply Bill of Materials) tedarikçi onayı ve güvenlik taraması referansıdır. Fiziksel imalat için tedarikçi sözleşmesi ve onay gerekir. Mevcut BOM analytical roll-up olup "None of the allocated masses is supplier-confirmed." Bu belge supplier-qualified SBOM'a dönüştürür.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 02 Autonomous Biomimetic Marker Robot'un fabrika seviyesinde üretilebilmesi için gerekli tedarikçi-onaylı SBOM'u tanımlar. Fabrika, bu depoya sadece bakarak hangi parçayı, hangi tedarikçiden, hangi parça numarasıyla sipariş edeceğini görür.

Mevcut BOM (`bom_and_mass_budget.md` + `bom.csv`) 48 satır, analytical mass roll-up. Bu SBOM o BOM'u baz alır ve her parça için şunları ekler:
- Tedarikçi adı ve onay durumu (ASL)
- Parça numarası (MPN) ve revizyon
- MOQ (Minimum Order Quantity)
- Lead time
- Birim fiyat (tahmini)
- Materyal sertifikası (CoC) durumu
- Güvenlik/lisans taraması durumu (elektronik bileşenler için)

---

## 2. Tedarikçi Onay Durumu (ASL — Approved Supplier List)

| Tedarikçi | Kategori | Onay Durumu | CoC | Risk |
|-----------|----------|-------------|-----|------|
| Kompozit / Metal tedarikçi | Şasi, bacak, frame | Planlanıyor | Beklemede | Orta |
| 7075-T6 CNC tedarikçi | Şasi bracket, end-fitting | Planlanıyor | Beklemede | Düşük |
| CFRP tube tedarikçi | Femur/tibia tubes | Planlanıyor | Beklemede | Orta |
| Bearing supplier | Sealed thin-section bearing | Planlanıyor | Beklemede | Düşük |
| Aktüatör tedarikçi | BLDC + planetary + encoder | Planlanıyor | Beklemede | Yüksek (OA-02/OA-05) |
| LiPo / Li-SOCl2 tedarikçi | Batarya hücreleri | Planlanıyor | Beklemede | Yüksek |
| BMS tedarikçi | BMS board, fuse | Planlanıyor | Beklemede | Orta |
| PCB üreteci | MCU board, SoC carrier, power board | Planlanıyor | Beklemede | Yüksek |
| STM / STMicroelectronics | STM32H743 | Planlanıyor | Beklemede | Yüksek (lead-time) |
| Connector supplier | Marine/keyed connectors | Planlanıyor | Beklemede | Düşük |
| Sensör tedarikçi | IMU, LiDAR/ToF, GNSS, force | Planlanıyor | Beklemede | Orta |
| Radio modül tedarikçi | FHSS/sub-GHz/2.4 GHz | Planlanıyor | Beklemede | Yüksek (spectrum onayı) |

---

## 3. Tedarikçi-Onaylı BOM (Özet)

Mevcut `bom.csv`'nin 48 satırı, supplier onay durumu ile genişletilmiştir.

| BOM ID | Parça ID | Parça Adı | Kategori | Qty | Tedarikçi (Örnek) | MPN | MOQ | Lead Time | Birim (g) | Toplam (g) | Onay | CoC | Not |
|--------|-----------|-----------|----------|-----|-------------------|-----|-----|-----------|-----------|------------|------|-----|-----|
| BOM-001 | PRT-MET-001 | Chassis lower shear plate | CHASSIS | 1 | Kompozit tedarikçi | CT-CSP-001 | 1 adet | 4–8 hafta | 58.0 | 58.0 | ⬜ | ⬜ | CFRP quasi-isotropic |
| BOM-002 | PRT-MET-002 | Coxa mounting bracket | CHASSIS | 6 | 7075-T6 tedarikçi | MT-CB-002 | 1 adet | 2–4 hafta | 9.0 | 54.0 | ⬜ | ⬜ | 7075-T6 |
| BOM-003 | PRT-MET-003 | Upper chassis ring | CHASSIS | 1 | 7075-T6 tedarikçi | MT-UR-003 | 1 adet | 3–6 hafta | 28.0 | 28.0 | ⬜ | ⬜ | 7075-T6 |
| BOM-004 | PRT-MET-004 | Payload cassette frame | CHASSIS | 1 | 7075-T6 tedarikçi | MT-PF-004 | 1 adet | 3–6 hafta | 18.0 | 18.0 | ⬜ | ⬜ | 7075-T6 |
| BOM-005 | PRT-MET-005 | Fastener and joint-pin kit | CHASSIS | 1 | Hardware tedarikçi | HW-FK-005 | 1 set | 1–2 hafta | 18.0 | 18.0 | ⬜ | ⬜ | SS A2-70 + 17-4PH |
| BOM-006 | PRT-MET-006 | CFRP femur tube | LEG_STRUCTURE | 6 | CFRP tedarikçi | CF-FT-006 | 1 adet | 4–8 hafta | 5.89 | 35.34 | ⬜ | ⬜ | Roll-wrapped |
| BOM-007 | PRT-MET-007 | CFRP tibia tube | LEG_STRUCTURE | 6 | CFRP tedarikçi | CF-TT-007 | 1 adet | 4–8 hafta | 7.76 | 46.56 | ⬜ | ⬜ | Roll-wrapped |
| BOM-008 | PRT-MET-008 | Leg end-fitting set | LEG_STRUCTURE | 6 | 7075-T6 tedarikçi | MT-EF-008 | 1 set | 2–4 hafta | 3.95 | 23.7 | ⬜ | ⬜ | 7075-T6 |
| BOM-009 | PRT-MET-009 | Sealed thin-section joint bearing | LEG_STRUCTURE | 18 | Bearing tedarikçi | BS-SS-009 | 1 set | 1–2 hafta | 1.4 | 25.2 | ⬜ | ⬜ | SS 440C / PTFE |
| BOM-010 | PRT-001 | Foot pad | LEG_STRUCTURE | 6 | TPU tedarikçi | TPU-FP-010 | 1 adet | 1 hafta | 8.171 | 49.026 | ⬜ | ⬜ | TPU_95A |
| BOM-011 | PRT-ACT-001 | Joint actuator unit | ACTUATORS | 18 | Aktüatör tedarikçi | AC-BLDC-011 | 1 adet | 4–10 hafta | 25.0 | 450.0 | ⬜ | ⬜ | OA-02/OA-05 açık |
| BOM-012 | PRT-AVN-001 | MCU board | AVIONICS | 1 | PCB üreteci | PCB-MCU-012 | 1 adet | 3–6 hafta | 16.0 | 16.0 | ⬜ | ⬜ | STM32H7 + secure element |
| BOM-013 | PRT-AVN-002 | SoC module + carrier | AVIONICS | 1 | PCB üreteci | PCB-SOC-013 | 1 adet | 3–6 hafta | 62.0 | 62.0 | ⬜ | ⬜ | Jetson Orin Nano / i.MX8 |
| BOM-014 | PRT-AVN-003 | Encrypted radio module | AVIONICS | 1 | Radio tedarikçi | RM-ENC-014 | 1 adet | 4–8 hafta | 11.0 | 11.0 | ⬜ | ⬜ | Spectrum onayı gerekli |
| BOM-015 | PRT-AVN-004 | Sensor suite | AVIONICS | 1 | Sensör tedarikçi | SS-SUITE-015 | 1 set | 2–4 hafta | 88.0 | 88.0 | ⬜ | ⬜ | IMU, LiDAR/ToF, GNSS, force |
| BOM-016 | PRT-AVN-005 | PDU + harness + connectors | AVIONICS | 1 | Güç tedarikçi | PW-PDU-016 | 1 adet | 3–6 hafta | 45.0 | 45.0 | ⬜ | ⬜ | — |
| BOM-017 | PRT-AVN-006 | Security/tamper board | AVIONICS | 1 | Güvenlik tedarikçi | SC-TB-017 | 1 adet | 3–6 hafta | 10.0 | 10.0 | ⬜ | ⬜ | Backup cell dahil |
| BOM-018 | PRT-AVN-007 | Leg controller board | AVIONICS | 6 | PCB üreteci | PCB-LC-018 | 1 set | 3–6 hafta | 5.0 | 30.0 | ⬜ | ⬜ | 6 adet |
| BOM-019 | PRT-AVN-008 | Thermal pads, standoffs | AVIONICS | 1 | Kimyasal tedarikçi | CH-TP-019 | 1 set | 1 hafta | 8.0 | 8.0 | ⬜ | ⬜ | — |
| BOM-020 | PRT-BAT-001 | 6S1P Li-ion cell | BATTERY | 6 | Batarya tedarikçi | LP-6S-020 | 12 adet | 4–12 hafta | 47.0 | 282.0 | ⬜ | ⬜ | 18650-class, 3.0 Ah |
| BOM-021 | PRT-BAT-002 | BMS board, fuse, connector | BATTERY | 1 | BMS tedarikçi | BM-BMS-021 | 1 adet | 2–4 hafta | 10.0 | 10.0 | ⬜ | ⬜ | — |
| BOM-022 | PRT-BAT-003 | Battery case, thermal pad | BATTERY | 1 | Enclosure tedarikçi | EN-BC-022 | 1 adet | 2–4 hafta | 8.0 | 8.0 | ⬜ | ⬜ | Polymer / silicone / aluminum |
| BOM-023 | PRT-008 | Payload cell guide | PAYLOAD_CASSETTE | 8 | PA_CF tedarikçi | PC-CG-023 | 1 adet | 1 hafta | 0.936 | 7.488 | ⬜ | ⬜ | — |
| BOM-024 | PRT-009 | Payload latch lever | PAYLOAD_CASSETTE | 8 | PA_CF tedarikçi | PC-LL-024 | 1 adet | 1 hafta | 1.047 | 8.376 | ⬜ | ⬜ | — |
| BOM-025 | PRT-PAY-001 | Low-power latch micro-actuator | PAYLOAD_CASSETTE | 8 | Mikro aktüatör tedarikçi | AC-LA-025 | 1 adet | 2–4 hafta | 3.8 | 30.4 | ⬜ | ⬜ | Copper / steel / polymer |
| BOM-026 | PRT-PAY-002 | Cell presence + lock sensor | PAYLOAD_CASSETTE | 8 | Sensör tedarikçi | SN-CP-026 | 1 adet | 1 hafta | 1.5 | 12.0 | ⬜ | ⬜ | Hall/optical + harness |
| BOM-027 | PRT-PAY-003 | Latch pin, spring set | PAYLOAD_CASSETTE | 8 | YAY supplier | SP-LS-027 | 1 set | 1 hafta | 1.0 | 8.0 | ⬜ | ⬜ | SS / music wire |
| BOM-028 | PRT-002 | Leg controller cover | COVERS_SEALS_MISC | 6 | PA_CF tedarikçi | PC-LC-028 | 1 adet | 1 hafta | 1.431 | 8.586 | ⬜ | ⬜ | — |
| BOM-029 | PRT-003 | Service panel cover | COVERS_SEALS_MISC | 1 | ASA tedarikçi | ASA-SP-029 | 1 adet | 1 hafta | 15.7 | 15.7 | ⬜ | ⬜ | — |
| BOM-030 | PRT-004 | E-stop guard ring | COVERS_SEALS_MISC | 1 | PA_CF tedarikçi | PC-ES-030 | 1 adet | 1 hafta | 5.366 | 5.366 | ⬜ | ⬜ | — |
| BOM-031 | PRT-005 | Arm switch guard | COVERS_SEALS_MISC | 1 | PA_CF tedarikçi | PC-AS-031 | 1 adet | 1 hafta | 6.064 | 6.064 | ⬜ | ⬜ | — |
| BOM-032 | PRT-006 | Status light diffuser | COVERS_SEALS_MISC | 1 | PETG tedarikçi | PETG-SL-032 | 1 adet | 1 hafta | 1.520 | 1.520 | ⬜ | ⬜ | — |
| BOM-033 | PRT-007 | Payload bay gasket | COVERS_SEALS_MISC | 1 | TPU tedarikçi | TPU-PG-033 | 1 adet | 1 hafta | 9.478 | 9.478 | ⬜ | ⬜ | TPU_95A |
| BOM-034 | PRT-017 | Chassis bumper | COVERS_SEALS_MISC | 2 | TPU tedarikçi | TPU-CB-034 | 2 adet | 1 hafta | 5.676 | 11.352 | ⬜ | ⬜ | — |
| BOM-035 | PRT-EST-001 | E-stop switch + contact block | COVERS_SEALS_MISC | 1 | Endüstriyel switch | SW-EST-035 | 1 adet | 1 hafta | 12.0 | 12.0 | ⬜ | ⬜ | — |
| BOM-036 | PRT-EST-002 | Keyed arm switch + hardware | COVERS_SEALS_MISC | 1 | Anahtarlı switch | SW-AS-036 | 1 adet | 1 hafta | 8.0 | 8.0 | ⬜ | ⬜ | — |
| BOM-037 | PRT-MISC-001 | Seals, breather, labels | COVERS_SEALS_MISC | 1 | Kimyasal/Polimer | CH-SEAL-037 | 1 set | 1 hafta | 12.0 | 12.0 | ⬜ | ⬜ | Silicone / ePTFE / polymer |
| BOM-038 | PRT-010 | Marker base plate | PAYLOAD | 4 | ASA tedarikçi | ASA-MB-038 | 4 adet | 1 hafta | 15.752 | 63.008 | ⬜ | ⬜ | — |
| BOM-039 | PRT-011 | Marker lower body | PAYLOAD | 4 | ASA tedarikçi | ASA-ML-039 | 4 adet | 1 hafta | 17.263 | 69.052 | ⬜ | ⬜ | — |
| BOM-040 | PRT-012 | Marker upper mast | PAYLOAD | 4 | ASA tedarikçi | ASA-MM-040 | 4 adet | 1 hafta | 10.947 | 43.788 | ⬜ | ⬜ | — |
| BOM-041 | PRT-PAY-004 | Marker hardware kit | PAYLOAD | 4 | Metal/Polimer | HW-MK-041 | 4 kit | 1 hafta | 8.04 | 32.16 | ⬜ | ⬜ | SS / spring steel / reflective |
| BOM-042 | PRT-013 | Sensor node body | PAYLOAD | 4 | ASA tedarikçi | ASA-SB-042 | 4 adet | 1 hafta | 14.140 | 56.56 | ⬜ | ⬜ | — |
| BOM-043 | PRT-014 | Sensor node cap | PAYLOAD | 4 | ASA tedarikçi | ASA-SC-043 | 4 adet | 1 hafta | 1.869 | 7.476 | ⬜ | ⬜ | — |
| BOM-044 | PRT-015 | Sensor node mast lower | PAYLOAD | 4 | ASA tedarikçi | ASA-SM-044 | 4 adet | 1 hafta | 4.951 | 19.804 | ⬜ | ⬜ | — |
| BOM-045 | PRT-016 | Sensor node mast upper | PAYLOAD | 4 | ASA tedarikçi | ASA-SU-045 | 4 adet | 1 hafta | 6.470 | 25.880 | ⬜ | ⬜ | — |
| BOM-046 | PRT-018 | Sensor node cap gasket | PAYLOAD | 4 | TPU tedarikçi | TPU-SG-046 | 4 adet | 1 hafta | 0.298 | 1.192 | ⬜ | ⬜ | TPU_95A |
| BOM-047 | PRT-BAT-004 | Li-SOCl2 ER14505 cell | PAYLOAD | 4 | Batarya tedarikçi | LS-ER14505-047 | 4 adet | 2–4 hafta | 19.0 | 76.0 | ⬜ | ⬜ | Primary cell |
| BOM-048 | PRT-PAY-005 | Sensor-node electronics | PAYLOAD | 4 | PCB/RF tedarikçi | PCB-SN-048 | 4 adet | 2–4 hafta | 13.62 | 54.48 | ⬜ | ⬜ | PCB assembly / RF / SS |

**TOTAL MASS: 1981.556 g (≤2000 g ✅)**

---

## 4. Güvenlik / Lisans Taraması (Elektronik Bileşenler)

| Bileşen | BOM ID | Vulnerability Scan | Lisans Deneti | Not |
|---------|--------|--------------------|---------------|-----|
| STM32H743 | BOM-012 | ⬜ | ⬜ | MCU, firmware lisansı gerekli |
| Jetson Orin Nano / i.MX8 | BOM-013 | ⬜ | ⬜ | SoC, embedded Linux lisansı |
| Encrypted radio module | BOM-014 | ⬜ | ⬜ | Spectrum onayı (ülke bazlı) |
| Sensor suite | BOM-015 | ⬜ | ⬜ | LiDAR/ToF, IMU, GNSS |
| Security/tamper board | BOM-017 | ⬜ | ⬜ | Backup cell, tamper logic |
| Leg controller board | BOM-018 | ⬜ | ⬜ | 6 adet PCB |
| Sensor-node electronics | BOM-048 | ⬜ | ⬜ | PCB assembly / RF |

> **Not:** ⬜ = Henüz tamamlanmamış. Tedarikçi onayı ve güvenlik/lisans taraması imalat öncesi tamamlanmalıdır.

---

## 5. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| SB-01 | Tüm parçalar ASL'de listeli | %100 kapsama | ASL karşılaştırması |
| SB-02 | Tedarikçi onay durumu | ⬜ → ✅ (iltifa) | Tedarikçi sözleşmesi |
| SB-03 | CoC mevcut | Kritik parçalar için %100 | Tedarikçi belgeleri |
| SB-04 | MOQ ve lead time belirtilmiş | Tüm parçalar | BOM karşılaştırması |
| SB-05 | Güvenlik/lisans tarama | Elektronik bileşenler için | Tarama raporu |
| SB-06 | Toplam kütle | 1981.556 g ≤ 2000 g | BOM roll-up |

---

## 6. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar tahmindi ve tedarikçiye/bölgeye göre değişir.
- Gerçek fatura ve sipariş tedarikçiden alınmalıdır.
- Aktüatör mass/torque confirmation (OA-02/OA-05) CDR'den önce zorunludur.