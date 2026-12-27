# Tedarikçi-Onaylı SBOM — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Flight Dynamics and Aerodynamics (BOM/SBOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu SBOM (Software/Supply Bill of Materials) tedarikçi onayı ve güvenlik taraması referansıdır. Fiziksel imalat için tedarikçi sözleşmesi ve onay gerekir. Mevcut BOM analytical roll-up olup supplier-confirmed değil.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 03 Crewed Swarm Aircraft'ın fabrika seviyesinde üretilebilmesi için gerekli tedarikçi-onaylı SBOM'u tanımlar. Fabrika, bu depoya sadece bakarak hangi parçayı, hangi tedarikçiden, hangi parça numarasıyla sipariş edeceğini görür.

Mevcut P3 BOM (40-row material/BOM list) analytical bir roll-up'dur. Bu SBOM o BOM'u baz alır ve her parça için şunları ekler:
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
| Kompozit tedarikçi | Kanat skin, ribler, spar | Planlanıyor | Beklemede | Orta |
| Metal tedarikçi | Frame, kiel, transom, civata | Planlanıyor | Beklemede | Düşük |
| Hava aracı tedarikçi | Bulkhead, fuselage sections | Planlanıyor | Beklemede | Orta |
| Motor tedarikçi | Turbofan (2 adet, 140 kg/s each) | Planlanıyor | Beklemede | Yüksek (lead-time 8-16 hafta) |
| ISG tedarikçi | 2 × 90 kW Integrated Starter Generator | Planlanıyor | Beklemede | Yüksek |
| AESA radar tedarikçi | Civil AESA modes | Planlanıyor | Beklemede | Yüksek (spectrum onayı) |
| u-blox | RTK-GNSS (ZED-F9P) | Planlanıyor | Beklemede | Orta |
| NVIDIA / Raspberry Pi | Mission computer | Planlanıyor | Beklemede | Orta |
| STM / STMicroelectronics | STM32H743 | Planlanıyor | Beklemede | Yüksek (lead-time) |
| Connector supplier | Marine/keyed connectors | Planlanıyor | Beklemede | Düşük |
| Sensör tedarikçi | IMU, air data, visual, ranging, radar | Planlanıyor | Beklemede | Orta |
| Batarya tedarikçi | 6 kWh emergency battery | Planlanıyor | Beklemede | Yüksek (UN 38.3) |

---

## 3. Tedarikçi-Onaylı BOM (Özet)

Mevcut P3 BOM (40 satır, material/BOM list), supplier onay durumu ile genişletilmiştir.

| BOM ID | Parça ID | Parça Adı | Kategori | Qty | Tedarikçi (Örnek) | MPN | MOQ | Lead Time | Birim (kg) | Toplam (kg) | Onay | CoC | Not |
|--------|-----------|-----------|----------|-----|-------------------|-----|-----|-----------|------------|-------------|------|-----|-----|
| AIR-001 | AIR-001 | Fuselage plating karbon kompozit | AIRFRAME | 10 m² | Kompozit tedarikçi | CT-FP-001 | 1 m² | 4–8 hafta | 6.0 | 60.0 | ⬜ | ⬜ | Karbon tekstilli kompozit |
| AIR-002 | AIR-002 | Fuselage frame alüminyum | AIRFRAME | 11 adet | Metal tedarikçi | MT-FR-002 | 1 adet | 2–4 hafta | 2.5 | 27.5 | ⬜ | ⬜ | 7075-T6 |
| AIR-003 | AIR-003 | Kiel kompozit/alüminyum | AIRFRAME | 1 adet | Hava aracı tedarikçi | HT-KL-003 | 1 adet | 4–8 hafta | 5.0 | 5.0 | ⬜ | ⬜ | Fuselage en alt nokta |
| AIR-004 | AIR-004 | Transom kompozit/alüminyum | AIRFRAME | 1 adet | Hava aracı tedarikçi | HT-TM-004 | 1 adet | 4–8 hafta | 7.0 | 7.0 | ⬜ | ⬜ | Engine mount |
| AIR-005 | AIR-005 | Bulkhead kompozit/plywood | AIRFRAME | 6 adet | Marine/Hava aracı | MT-BH-005 | 1 adet | 3–5 hafta | 3.5 | 21.0 | ⬜ | ⬜ | Bölmeleme |
| AIR-006 | AIR-006 | Longitudinal stiffener | AIRFRAME | 8 m | Metal/Kompozit | MT-LS-006 | 1 m | 3–5 hafta | 1.8 | 14.4 | ⬜ | ⬜ | Uzunlamalı destek |
| AIR-007 | AIR-007 | Transverse stiffener | AIRFRAME | 22 adet | Metal/Kompozit | MT-TS-007 | 1 adet | 3–5 hafta | 1.0 | 22.0 | ⬜ | ⬜ | Transverse destek |
| AIR-008 | AIR-008 | Kanat ribleri (wing ribs) | WING | 12 adet | Kompozit tedarikçi | CT-WR-008 | 1 adet | 4–8 hafta | 3.0 | 36.0 | ⬜ | ⬜ | Her kanat 6 rib |
| AIR-009 | AIR-009 | Kanat spar (wing spar) | WING | 4 adet | Kompozit/Metal tedarikçi | CT-WS-009 | 1 adet | 4–8 hafta | 8.0 | 32.0 | ⬜ | ⬜ | Taşıyıcı eleman |
| AIR-010 | AIR-010 | Kanat skin (wing skin) | WING | 6 m² | Kompozit tedarikçi | CT-WK-010 | 1 m² | 4–8 hafta | 5.0 | 30.0 | ⬜ | ⬜ | Dış yüzey |
| AIR-011 | AIR-011 | Civata ve vida | AIRFRAME | 200 adet | Hardware tedarikçi | HW-FST-011 | 100 adet | 1–2 hafta | 0.8 g | 0.160 | ⬜ | ⬜ | Paslanmaz / hava aracı grade |
| AIR-012 | AIR-012 | Fuselage boyası | AIRFRAME | 5 litre | Boya tedarikçi | PT-FS-012 | 1 litre | 1–2 hafta | — | — | ⬜ | ⬜ | Hava koşularına dayanıklı |
| AIR-013 | AIR-013 | Lifting eye | AIRFRAME | 4 adet | Hardware tedarikçi | HW-LE-013 | 1 adet | 2–4 hafta | 2.0 | 8.0 | ⬜ | ⬜ | Çekme gözü |
| AIR-014 | AIR-014 | Conformal coating | AIRFRAME | 2 litre | Kimyasal tedarikçi | CH-CC-014 | 1 litre | 1 hafta | — | — | ⬜ | ⬜ | Elektronik kutu koruması |
| PRO-001 | PRO-001 | Turbofan motor (2 adet, 140 kg/s) | PROPULSION | 2 adet | Motor tedarikçi | TF-140-001 | 1 adet | 8–16 hafta | 700 | 1400 | ⬜ | ⬜ | BPR 0.5, OPR 30 |
| PRO-002 | PRO-002 | ISG 90 kW (2 adet) | PROPULSION | 2 adet | ISG tedarikçi | ISG-90-002 | 1 adet | 4–8 hafta | 45 | 90 | ⬜ | ⬜ | Integrated Starter Generator |
| PRO-003 | PRO-003 | AESA radar (civil modes) | AVIONICS | 1 set | Radar tedarikçi | AESA-CIV-003 | 1 set | 4–8 hafta | 30 | 30 | ⬜ | ⬜ | Spectrum onayı gerekli |
| PRO-004 | PRO-004 | Emergency battery 6 kWh | POWER | 1 adet | Batarya tedarikçi | EB-6KWH-004 | 1 adet | 2–4 hafta | 40 | 40 | ⬜ | ⬜ | Li-ion, UN 38.3 |
| NAV-001 | NAV-001 | RTK-GNSS ZED-F9P | NAVIGATION | 1 adet | u-blox | UBX-ZED-F9P | 1 adet | 2–8 hafta | 0.1 | 0.1 | ⬜ | ⬜ | RTK correction alıcısı dahil |
| NAV-002 | NAV-002 | IMU 9-DOF | NAVIGATION | 1 adet | Sensör tedarikçi | IMU-9DOF-002 | 1 adet | 2–4 hafta | 0.2 | 0.2 | ⬜ | ⬜ | — |
| AVN-001 | AVN-001 | Mission computer (Jetson/RPi) | AVIONICS | 1 adet | PCB üreteci | PC-MC-001 | 1 adet | 3–6 hafta | 2.0 | 2.0 | ⬜ | ⬜ | — |
| STM-001 | STM-001 | STM32H743 MCU | EMBEDDED | 10 adet | STM / STMicro | STM32H743 | 10 adet | 8–16 hafta | 0.05 | 0.5 | ⬜ | ⬜ | Lead-time yüksek |
| CNT-001 | CNT-001 | Marine konnektör seti | INTERCONNECT | 1 set | Connector tedarikçi | CN-MAR-001 | 1 set | 1 hafta | — | — | ⬜ | ⬜ | IP67/IP68 |

**Toplam airframe mecai (yaklaşık): 8200 kg structure + 4200 propulsion + 2300 systems + 500 furnishings + 700 contingency = 15,900 kg empty**

---

## 4. Güvenlik / Lisans Taraması (Elektronik Bileşenler)

| Bileşen | BOM ID | Vulnerability Scan | Lisans Deneti | Not |
|---------|--------|--------------------|---------------|-----|
| STM32H743 | STM-001 | ⬜ | ⬜ | MCU, firmware lisansı gerekli |
| Jetson Orin Nano / RPi 5 | AVN-001 | ⬜ | ⬜ | SoC, embedded Linux lisansı |
| AESA radar | PRO-003 | ⬜ | ⬜ | Civil modes, spectrum onayı |
| Sensor suite | NAV-001/002 | ⬜ | ⬜ | IMU, air data, visual, ranging, radar |
| Emergency battery | PRO-004 | ⬜ | ⬜ | Li-ion, UN 38.3 |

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
| SB-06 | Mass/CG budget | 26,000 kg MTOW, envelope 24,000–27,500 kg | P4/P5 onayı |

---

## 6. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar tahmindi ve tedarikçiye/bölgeye göre değişir.
- Gerçek fatura ve sipariş tedarikçiden alınmalıdır.
- Engine test cell / altitude chamber / fuel rig / thermal vacuum testi P4/P9 dışında kalır.