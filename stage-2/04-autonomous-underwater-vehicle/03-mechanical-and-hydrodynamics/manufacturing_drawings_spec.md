# İmalat Çizimi ve GD&T Spesifikasyonu — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical and Hydrodynamics (Manufacturing Drawings)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu spesifikasyon imalat çizimi ve GD&T referansıdır. Fiziksel imalat için deniz aracı / denizaltı mühendisi onayı gerekir. Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından ilgili parçalar için çıkarılmalıdır. Presans gövde CAD ve offsets mevcut ancak üretim için serbest bırakılmamıştır.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 04 Autonomous Underwater Vehicle'ın fabrika seviyesinde üretilebilmesi için gerekli 2D imalat çizimi ve GD&T (Geometric Dimensioning and Tolerancing) spesifikasyonunu tanımlar. Fabrika, bu depoya (stage-2/04-autonomous-underwater-vehicle/03-mechanical-and-hydrodynamics/) sadece bakarak parçaları imal edebilmeli.

Presans gövde (100 m design depth), dış çap 0.30 m, 10 mm Al 6061-T6 duvar kalınlığı, 1.5 m silindir kabuğu + iki yarıküre kapaş mevcut. Ancak **LIM-MASS-01 açık kısıtlama ile:** 10 mm Al 6061-T6 presans gövdesi 44.03 kg; 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg). 8 mm ring-stiffened Al veya kompozit alternatifleri screening seviyesindedir; nonlinear FEA ve fiziksel basınç testi zorunludur.

---

## 2. Uygulanan Standartlar

| Standart | Kapsam | Not |
|----------|--------|-----|
| ASME Y14.5-2018 / ISO 1101 | GD&T sembolleri, toleranslar, datum | Uluslararası imalat standartları |
| ISO 2768-m | Genel toleranslar (linear, angular) | GD&T yokken varsayılan |
| ISO 1302 | Yüzey kıvamı sembolleri | İşleme yüzeyi kalitesi |
| ISO 9609 | Kesit sembolleri | Teknik çizimler |
| ISO 5459 | Datum sembolleri | Referans çerçeve |
| ASME PVHO-1 | Presans insanlı araçlar (referans) | AUV için referans standart |

---

## 3. Genel Çizim Kuralları

| Özellik | Değer | Not |
|---------|-------|-----|
| Çizim boyutu | A3 (420×297 mm) | Tüm imalat çizimleri |
| Ölçek | 1:2, 1:5, 1:10 (parçaya göre) | Detaylı görünümler 1:1 |
| Katman sistemi | ISO 128 | Çizgi kalınlıkları ve tipleri |
| Font | ISO 3098 | Harf boyutu minimum 2.5 mm |
| Birim | mm (linear), ° (angle) | Tüm boyutlar metrik |
| Tolerans sınıfı | ISO 2768-m (varsayılan) | GD&T belirtilmedikçe |

---

## 4. Datum ve Referans Çerçevesi

| Datum | Açıklama | Uygulama |
|-------|----------|----------|
| **A** | AUV orta eksen (longitudinal centerline) | Tüm frame ve ring pozisyonları |
| **B** | Referans yük hattı (waterline / keel) | Yükseklik referansı (z ekseni) |
| **C** | Transverse centerline (görev ekseni) | Genişlik referansı (y ekseni) |

Tüm GD&T toleransları bu üç datuma referans verilir.

---

## 5. Parça Bazlı GD&T Spesifikasyonları

### 5.1 Pressure Hull Cylinder (Al 6061-T6, 10 mm wall) — 1.5 m length

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Dış çap (OD) | 300 mm | ±0.5 mm | — |
| Duvar kalınlığı | 10 mm | ±0.2 mm | — |
| Uzunluk | 1500 mm | ±2 mm | — |
| İç çap (ID) | 280 mm | ±0.4 mm | — |
| Yüzey kıvamı (dış) | Ra 3.2 µm | — | — |
| Yüzey kıvamı (iç) | Ra 1.6 µm | — | — |
| Yield SF | 21.13 (≥ 1.5 gerekli) | — | CHK-STR-01 PASS |
| Buckling factor | 3.44 (≥ 2.0 gerekli) | — | CHK-STR-02 PASS |
| Knockdown (0.5) | 1.72 (< 2.0) | — | **LIM-MASS-01 / LIM-BUCKLING-01 açık** |

> **Not:** 0.5 imperfection knockdown ile buckling faktörü 1.72, gerekli 2.0'nin altında. Nonlinear FEA ve eigenvalue buckling analizi zorunludur.

### 5.2 Hemispherical End Caps (Al 6061-T6, 10 mm wall) — 2 adet

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Dış radius | 150 mm | ±0.5 mm | — |
| Duvar kalınlığı | 10 mm | ±0.2 mm | — |
| Cylinder ile kaynak bağlantısı | TIG/MIG, full penetration | — | — |
| Yüzey kıvamı | Ra 3.2 µm | — | — |

### 5.3 Hull Structural Mass

| Item | Mass (kg) | Tolerans | Not |
|------|-----------|----------|-----|
| Cylinder shell | 36.898 | ±5% | 1.5 m at 0.30 m OD, 10 mm wall |
| Two hemispherical caps | 7.136 | ±5% | 2 x 0.15 m outer radius, 10 mm wall |
| **Hull structural mass** | **44.034** | ±5% | **73.4 % of 60 kg** |
| Margin vs 60 kg | **−2.234** | — | **Does not close — LIM-MASS-01 OPEN** |

### 5.4 Alternative Hull Designs (Screening only — not released for production)

| Alternative | Shell (kg) | Rings (kg) | Total (kg) | Margin (kg) | Buckling factor | Strength SF | Status |
|-------------|------------|------------|------------|-------------|-----------------|-------------|--------|
| Al 6061-T6 10 mm (baseline) | 44.034 | 0 | 44.034 | −2.234 | 3.44 | 21.13 | Baseline, mass does not close |
| Al 6061-T6 8 mm + ring stiffeners | 35.509 | 1.845 | 37.354 | +4.446 | 1.73* | 16.90 | *Unstiffened long-cylinder; needs FEA |
| Titanium Grade 5 8 mm | 58.262 | 0 | 58.262 | −16.462 | 2.86 | 53.90 | Density-dominated |
| Carbon-fibre composite 10 mm | 26.094 | 0 | 26.094 | +15.706 | 2.96 | 22.97 | Delamination/impact unassessed |

> **Not:** Alternatifler screening only. Composite failure modes, joints, imperfection sensitivity unassessed. FEA and physical pressure test mandatory before any wet operation.

### 5.5 Civata ve Vida (Marin Paslanmaz)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Sınıf | A2-70 / A4-80 | — | — |
| Montaj torque | Çizimde belirtilir | ±10% | Torque witness mark |
| Threadlocker | Middle strength | — | — |
| Positive locking | Threadlocker / prevailing-torque / Nord-Lock | — | Per joint |

---

## 6. Montaj GD&T

| Montaj Aşaması | Kritik Boyut | Tolerans | Doğrulama |
|----------------|--------------|----------|-----------|
| Cylinder shell monte | Merkez eksen hizalama | ±1 mm | CMM |
| End cap monte | Cylinder ile kaynak bağlantısı | Full penetration | NDT (ultrasonic/radiographic) |
| Bulkhead / frame monte | Station pozisyonu | ±0.5 mm | CMM |
| Thruster montaj | Thruster flush mounting | ±0.5 mm | CMM / Fit check |
| Penetrator / connector girişi | Sızdırmazlık contası | IP68 | Basınç testi |
| Final montaj | Ağırlık/CG bütçe | 60 kg ≤ hedef | Ağırlık testi — **LIM-MASS-01 açık** |

---

## 7. Dosya Listesi (İmalat Çizimleri)

| Dosya | İçerik | Format |
|-------|--------|--------|
| `drawing_hull_cylinder.pdf` | Pressure hull cylinder imalat çizimi | PDF (2D) |
| `drawing_end_caps.pdf` | Hemispherical end caps çizimi | PDF (2D) |
| `drawing_hull_assembly.pdf` | Hull montaj çizimi | PDF (2D) |
| `drawing_bulkhead_assembly.pdf` | Bulkhead montaj çizimi | PDF (2D) |
| `drawing_thruster_mount.pdf` | Thruster montaj çizimi | PDF (2D) |
| `drawing_penetrator_assembly.pdf` | Penetrator / konnektör girişi çizimi | PDF (2D) |
| `drawing_fastener_schedule.pdf` | Vida/civata planı | PDF |
| `GD&T_schedule.pdf` | GD&T tolerans özeti | PDF |
| `hull_definition.md` | Hull tanım dosyası (mevcut) | Markdown |
| `lines_plan.md` | Lines plan (mevcut) | Markdown |
| `offsets.txt` | Offsets dosyası (mevcut) | Text |

> **Not:** Hull definition, lines plan ve offsets dosyaları `03-mechanical-and-hydrodynamics/hull/` altında mevcuttur. Bu referans içindir; üretim için yukarıdaki 2D çizimler çıkarılmalıdır.

---

## 8. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| MD-01 | Tüm parçalar GD&T'ye uygun | Toleranslar içinde | CMM / Ölçüm |
| MD-02 | Datum referansı doğru | A/B/C datumu kullanılmış | Çizim incelemesi |
| MD-03 | Hull yield SF | 21.13 ≥ 1.5 | Hesaplama |
| MD-04 | Hull buckling factor | 3.44 ≥ 2.0 (unstiffened) | Hesaplama |
| MD-05 | Knockdown buckling | 1.72 < 2.0 — **LIM-BUCKLING-01 açık** | FEA zorunlu |
| MD-06 | Yüzey kıvamı | Ra 3.2 µm (dış), Ra 1.6 µm (iç) | Ölçüm |
| MD-07 | Kaynak kalitesi | Full penetration, kirpik yok | NDT |
| MD-08 | Sızdırmazlık | IP68 (penetrator/connector) | Basınç testi |
| MD-09 | Toplam kütle | 60 kg hedefi — **LIM-MASS-01 açık (−2.234 kg)** | Ağırlık testi |

---

## 9. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için deniz aracı / denizaltı mühendisi onayı gerekir.
- Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından çıkarılmalıdır.
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor; hull mimarisi revize edilmeli (8 mm ring-stiffened veya kompozit).
- **LIM-BUCKLING-01:** 0.5 knockdown ile buckling faktörü 1.72 (gerekli 2.0); nonlinear FEA ve eigenvalue buckling analizi zorunlu.
- Hydrostatic chamber test, pool test, sea trial gerekir.
- FEA, CFD yok; closed-form membrane and classical buckling estimates only.