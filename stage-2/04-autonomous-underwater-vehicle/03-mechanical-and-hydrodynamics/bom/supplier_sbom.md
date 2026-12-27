# Tedarikçi-Onaylı SBOM — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical and Hydrodynamics (BOM/SBOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu SBOM (Software/Supply Bill of Materials) tedarikçi onayı ve güvenlik taraması referansıdır. Fiziksel imalat için tedarikçi sözleşmesi ve onay gerekir. Mevcut BOM analytical roll-up olup supplier-confirmed değil.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 04 Autonomous Underwater Vehicle'ın fabrika seviyesinde üretilebilmesi için gerekli tedarikçi-onaylı SBOM'u tanımlar. Fabrika, bu depoya sadece bakarak hangi parçayı, hangi tedarikçiden, hangi parça numarasıyla sipariş edeceğini görür.

Mevcut P3/P4 BOM (analytical mass roll-up, subsystem allocations) baz alınır ve her parça için şunları eklenir:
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
| Alüminyum /Metal tedarikçi | Pressure hull (Al 6061-T6) | Planlanıyor | Beklemede | Yüksek (LIM-MASS-01) |
| Kompozit tedarikçi | Alternatif hull (CFRP 10 mm) | Planlanıyor | Beklemede | Yüksek (screening only) |
| Titan tedarikçi | Alternatif hull (Ti-6Al-4V 8 mm) | Planlanıyor | Beklemede | Yüksek |
| Bearing / rulman supplier | Thruster bearings | Planlanıyor | Beklemede | Düşük |
| Thruster tedarikçi | 50 N-class thrusters (3 adet) + ESCs | Planlanıyor | Beklemede | Orta |
| Batarya tedarikçi | 48V 40 Ah Li-ion pack (1,924 Wh) | Planlanıyor | Beklemede | Yüksek (UN 38.3, counter-current energy) |
| BMS tedarikçi | BMS board, fuse, contactor | Planlanıyor | Beklemede | Orta |
| PCB üreteci | MCU board, SoC carrier, power board | Planlanıyor | Beklemede | Yüksek |
| STM / STMicroelectronics | STM32H7, STM32G4 (safety MCU) | Planlanıyor | Beklemede | Yüksek (lead-time) |
| NVIDIA / Raspberry Pi | Mission computer (Jetson Orin NX class) | Planlanıyor | Beklemede | Orta |
| Connector supplier | Marine/IP68 connectors | Planlanıyor | Beklemede | Düşük |
| Sensör tedarikçi | IMU, DVL, pressure/depth, magnetometer, forward sonar | Planlanıyor | Beklemede | Orta |
| GNSS tedarikçi | Surface GNSS | Planlanıyor | Beklemede | Orta |
| Penetrator / kablo gland tedarikçi | Su geçirmez konnektörler | Planlanıyor | Beklemede | Düşük |

---

## 3. Tedarikçi-Onaylı BOM (Özet)

Mevcut P3/P4 analytical allocations, supplier onay durumu ile genişletilmiştir.

| BOM ID | Parça ID | Parça Adı | Kategori | Qty | Tedarikçi (Örnek) | MPN | MOQ | Lead Time | Birim (kg) | Toplam (kg) | Onay | CoC | Not |
|--------|-----------|-----------|----------|-----|-------------------|-----|-----|-----------|------------|-------------|------|-----|-----|
| HULL-001 | HULL-001 | Pressure hull cylinder (Al 6061-T6, 10 mm) | MECHANICAL | 1 | Alüminyum tedarikçi | AL-6061-10MM-1500 | 1 adet | 4–8 hafta | 36.898 | 36.898 | ⬜ | ⬜ | 1.5 m, OD 300 mm |
| HULL-002 | HULL-002 | Hemispherical end caps (Al 6061-T6, 10 mm) | MECHANICAL | 2 adet | Alüminyum tedarikçi | AL-6061-10MM-CAP | 1 adet | 4–8 hafta | 3.568 | 7.136 | ⬜ | ⬜ | 0.15 m outer radius |
| HULL-003 | HULL-003 | Bulkhead / internal frames | MECHANICAL | 1 set | Alüminyum tedarikçi | AL-BH-003 | 1 set | 2–4 hafta | — | — | ⬜ | ⬜ | İç bölme |
| HULL-004 | HULL-004 | Alternative: Al 6061-T6 8 mm + ring stiffeners | MECHANICAL | 1 set | Alüminyum tedarikçi | AL-8MM-STIFF-004 | 1 set | 6–10 hafta | 37.354 | 37.354 | ⬜ | ⬜ | Screening only, needs FEA |
| HULL-005 | HULL-005 | Alternative: Titanium Grade 5 8 mm | MECHANICAL | 1 set | Titan tedarikçi | TI-5-8MM-005 | 1 set | 8–12 hafta | 58.262 | 58.262 | ⬜ | ⬜ | Density-dominated |
| HULL-006 | HULL-006 | Alternative: Carbon-fibre composite 10 mm | MECHANICAL | 1 set | Kompozit tedarikçi | CFRP-10MM-006 | 1 set | 8–12 hafta | 26.094 | 26.094 | ⬜ | ⬜ | Delamination unassessed |
| PRO-001 | PRO-001 | 50 N-class thruster | PROPULSION | 3 adet | Thruster tedarikçi | TH-50N-001 | 1 adet | 4–8 hafta | 1.3 | 3.9 | ⬜ | ⬜ | 3 × 50 N = 150 N installed |
| PRO-002 | PRO-002 | Thruster ESC | PROPULSION | 3 adet | ESC tedarikçi | ESC-50N-002 | 1 adet | 2–4 hafta | — | — | ⬜ | ⬜ | — |
| PWR-001 | PWR-001 | 48V 40 Ah Li-ion pack (1,924 Wh) | POWER | 1 paket | Batarya tedarikçi | LI-48V-40AH-001 | 1 paket | 4–12 hafta | 5.3 | 5.3 | ⬜ | ⬜ | UN 38.3, counter-current energy insufficient |
| PWR-002 | PWR-002 | BMS board + fuse + contactor | POWER | 1 adet | BMS tedarikçi | BM-BMS-002 | 1 adet | 2–4 hafta | — | — | ⬜ | ⬜ | — |
| PWR-003 | PWR-003 | DC-DC converters | POWER | 1 set | Güç tedarikçi | PW-DCDC-003 | 1 set | 2–4 hafta | — | — | ⬜ | ⬜ | — |
| PWR-004 | PWR-004 | Shore power connector | POWER | 1 set | Hava aracı tedarikçi | HT-SP-004 | 1 set | 2 hafta | — | — | ⬜ | ⬜ | Conductive / IPT |
| NAV-001 | NAV-001 | IMU | NAVIGATION | 1 adet | Sensör tedarikçi | IMU-9DOF-001 | 1 adet | 2–4 hafta | 0.2 | 0.2 | ⬜ | ⬜ | — |
| NAV-002 | NAV-002 | DVL | NAVIGATION | 1 adet | DVL tedarikçi | DVL-002 | 1 adet | 4–8 hafta | — | — | ⬜ | ⬜ | Dropout 120-180 s modeled |
| NAV-003 | NAV-003 | Pressure/depth sensor | NAVIGATION | 1 adet | Sensör tedarikçi | PRS-003 | 1 adet | 1–2 hafta | 0.1 | 0.1 | ⬜ | ⬜ | — |
| NAV-004 | NAV-004 | GNSS (surface) | NAVIGATION | 1 adet | u-blox | UBX-ZED-F9P | 1 adet | 2–8 hafta | 0.1 | 0.1 | ⬜ | ⬜ | Surface only |
| NAV-005 | NAV-005 | Magnetometer | NAVIGATION | 1 adet | Sensör tedarikçi | MAG-005 | 1 adet | 1–2 hafta | 0.05 | 0.05 | ⬜ | ⬜ | — |
| NAV-006 | NAV-006 | Forward sonar | NAVIGATION | 1 adet | Sonar tedarikçi | SONAR-006 | 1 adet | 4–8 hafta | — | — | ⬜ | ⬜ | — |
| EMB-001 | EMB-001 | STM32H7 real-time MCU | EMBEDDED | 1 adet | STM / STMicro | STM32H743 | 1 adet | 8–16 hafta | 0.05 | 0.05 | ⬜ | ⬜ | Lead-time yüksek |
| EMB-002 | EMB-002 | STM32G4 safety MCU | EMBEDDED | 1 adet | STM / STMicro | STM32G4 | 1 adet | 8–16 hafta | 0.05 | 0.05 | ⬜ | ⬜ | Leak, over-depth, emergency ascent |
| EMB-003 | EMB-003 | Mission computer (Jetson Orin NX class) | EMBEDDED | 1 adet | PCB üreteci | PC-MC-003 | 1 adet | 3–6 hafta | 1.0 | 1.0 | ⬜ | ⬜ | Advisory only |
| CNT-001 | CNT-001 | Marine/IP68 connector set | INTERCONNECT | 1 set | Connector tedarikçi | CN-MAR-001 | 1 set | 1 hafta | — | — | ⬜ | ⬜ | IP67/IP68 |
| CAB-001 | CAB-001 | Kablo setleri (48V, signal, sensor) | INTERCONNECT | 1 set | Cable tedarikçi | CB-SET-001 | 1 set | 1 hafta | — | — | ⬜ | ⬜ | 1.07 % cable drop |
| MISC-001 | MISC-001 | Seals, gaskets, breather | MECHANICAL | 1 set | Kimyasal/Polimer | CH-SEAL-001 | 1 set | 1 hafta | — | — | ⬜ | ⬜ | — |

**Estimated total (baseline): 62.234 kg — Margin vs 60 kg: −2.234 kg (LIM-MASS-01 OPEN)**

---

## 4. Güvenlik / Lisans Taraması (Elektronik Bileşenler)

| Bileşen | BOM ID | Vulnerability Scan | Lisans Deneti | Not |
|---------|--------|--------------------|---------------|-----|
| STM32H743 | EMB-001 | ⬜ | ⬜ | Real-time MCU, firmware lisansı |
| STM32G4 | EMB-002 | ⬜ | ⬜ | Safety MCU, leak/over-depth/emergency ascent |
| Jetson Orin NX class | EMB-003 | ⬜ | ⬜ | Mission computer, advisory only |
| DVL | NAV-002 | ⬜ | ⬜ | Dropout modeling only |
| Forward sonar | NAV-006 | ⬜ | ⬜ | — |
| 48V Li-ion pack | PWR-001 | ⬜ | ⬜ | UN 38.3, UN 3480/3481 |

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
| SB-06 | Toplam kütle | 60 kg hedefi — **LIM-MASS-01 açık (−2.234 kg)** | Ağırlık testi |

---

## 6. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar tahmindi ve tedarikçiye/bölgeye göre değişir.
- Gerçek fatura ve sipariş tedarikçiden alınmalıdır.
- Counter-current energy (0.5 m/s head current needs ~2,475 Wh vs 1,924 Wh pack) — P4 açık kısıtlama, daha büyük paket veya görev sınırı gerekli.
- Hull buckling imperfection sensitivity — nonlinear FEA ve fiziksel basınç testi zorunlu.