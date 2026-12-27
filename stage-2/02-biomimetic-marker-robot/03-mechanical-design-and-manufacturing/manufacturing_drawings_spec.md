# İmalat Çizimi ve GD&T Spesifikasyonu — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical Design and Manufacturing (Manufacturing Drawings)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu spesifikasyon imalat çizimi ve GD&T referansıdır. Fiziksel imalat için imalat mühendisi onayı gerekir. Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından ilgili parçalar için çıkarılmalıdır. 8 referans SVG çizimi "NOT RELEASED FOR PRODUCTION" olarak işaretlidir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 02 Autonomous Biomimetic Marker Robot'un fabrika seviyesinde üretilebilmesi için gerekli 2D imalat çizimi ve GD&T (Geometric Dimensioning and Tolerancing) spesifikasyonunu tanımlar. Fabrika, bu depoya (stage-2/02-biomimetic-marker-robot/03-mechanical-design-and-manufacturing/) sadece bakarak parçaları imal edebilmeli.

18 STL dosya mevcuttur (watertight, manifold, single shell, outward normals, fit 220×220×250 mm), ancak bunlar prototype için olup üretim için serbest bırakılmamıştır. Üretim için resmi 2D imalat çizimi ve GD&T toleransları gerekir.

---

## 2. Uygulanan Standartlar

| Standart | Kapsam | Not |
|----------|--------|-----|
| ASME Y14.5-2018 / ISO 1101 | GD&T sembolleri, toleranslar, datum | Uluslararası imalat standartları |
| ISO 2768-m | Genel toleranslar (linear, angular) | GD&T yokken varsayılan |
| ISO 1302 | Yüzey kıvamı sembolleri | İşleme yüzeyi kalitesi |
| ISO 9609 | Kesit sembolleri | Teknik çizimler |
| ISO 5459 | Datum sembolleri | Referans çerçeve |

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
| **A** | Robot merkezi eksen (vertical) | Tüm bacak ve şasi pozisyonları |
| **B** | Şasi taban reference (floor contact) | Yükseklik referansı (z ekseni) |
| **C** | Şasi transvers reference (width) | Genişlik referansı (y ekseni) |

Tüm GD&T toleransları bu üç datuma referans verilir.

---

## 5. Parça Bazlı GD&T Spesifikasyonları

### 5.1 Şasi (Chassis) — 7075-T6 CNC, hard anodise

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Kalınlık (upper ring/payload frame) | 1.5–2.0 mm | ±0.1 mm | — |
| Bacak montaj deliği pattern | 6 adet, ⌀6 mm | H7 | Position ⌀0.05–0.10 mm |
| Bearing bore | ⌀12 mm | H7 | Position ⌀0.05 mm |
| Payload latch seat | ⌀10 mm | H7 | Position ⌀0.10 mm |
| Yüzey kıvamı | Ra 1.6 µm | — | — |
| Hard anodise | Type III | — | Maske grounding yüzeylerinde |

### 5.2 Bacak Yapısı (Leg Structure)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| CFRP femur tube | OD 6 mm, ID 5 mm, L 110 mm | ±0.1 mm | — |
| CFRP tibia tube | OD 6 mm, ID 5 mm, L 145 mm | ±0.1 mm | — |
| Leg end-fitting | 7075-T6 | ±0.1 mm | Position ⌀0.1 mm |
| Sealed thin-section bearing | SS 440C, ⌀12 mm | H7 | Position ⌀0.05 mm |
| Foot pad | TPU_95A, 8.171 g | ±0.2 g | — |

### 5.3 Aktüatör (Joint Actuator) — 18 adet

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| BLDC + planetary + encoder | 25 g/unit | ±1 g | — |
| Montaj flansı | ⌀25 mm | ±0.1 mm | Concentricity 0.1 mm |
| Kablo girişi | Su/hava geçirmez | IP67 | — |

### 5.4 Yük Kaseti (Payload Cassette)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Cell guide | PA_CF, 0.936 g | ±0.05 g | — |
| Latch lever | PA_CF, 1.047 g | ±0.05 g | — |
| Latch pin | SS / music wire, 1.0 g | ±0.05 g | — |
| Retention SF | 13.48 (240 N / 17.805 N) | — | — |
| Stored spring energy | 0.05 J | ≤0.05 J | — |

### 5.5 Markör ve Sensör Düğümü (Marker / Sensor Node) — 4+4 adet

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Marker base plate | ASA, 15.752 g | ±0.1 g | — |
| Marker lower body | ASA, 17.263 g | ±0.1 g | — |
| Marker upper mast | ASA, 10.947 g | ±0.1 g | — |
| Sensor node body | ASA, 14.140 g | ±0.1 g | — |
| Sensor node cap | ASA, 1.869 g | ±0.05 g | — |
| Retro-reflective band | UV-stabilised | — | Visibility ≥200 mm |
| Stored energy | ≤0.05 J | — | Fail-closed |

### 5.6 Kapaklar ve Sızdırmazlık Parçaları

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Leg controller cover | PA_CF, 1.431 g | ±0.05 g | — |
| Service panel cover | ASA, 15.700 g | ±0.1 g | — |
| E-stop guard ring | PA_CF, 5.366 g | ±0.05 g | — |
| Arm switch guard | PA_CF, 6.064 g | ±0.05 g | — |
| Status light diffuser | PETG, 1.520 g | ±0.05 g | — |
| Payload bay gasket | TPU_95A, 9.478 g | ±0.1 g | Compression set |
| Chassis bumper | TPU_95A, 5.676 g ×2 | ±0.05 g | — |

### 5.7 Civata ve Vida

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Sınıf | SS A2-70 + 17-4PH H900 | — | — |
| Montaj torque | Çizimde belirtilir | ±10% | Torque witness mark |
| Threadlocker | Middle strength | — | — |
| Positive locking | Threadlocker / prevailing-torque / Nord-Lock | — | Per joint |

---

## 6. Montaj GD&T

| Montaj Aşaması | Kritik Boyut | Tolerans | Doğrulama |
|----------------|--------------|----------|-----------|
| Şasi montajı | Bacak montaj pattern pozisyonu | ⌀0.05–0.10 mm | CMM |
| Bacak montajı | Bearing bore hizalama | ⌀0.05 mm | CMM / Fit check |
| Yük kaseti montajı | Latch pin pozisyonu | ⌀0.10 mm | CMM |
| Batarya paketi | Sızdırmazlık contası | IP67 | Basınç testi |
| Elektronik montajı | PCB konnektör hizalama | ±0.5 mm | Görsel |
| Final montaj | Ağırlık/CoM bütçe | 1981.556 g ≤2000 g | Ağırlık testi |

---

## 7. Dosya Listesi (İmalat Çizimleri)

| Dosya | İçerik | Format |
|-------|--------|--------|
| `drawing_chassis_7075.pdf` | Şasi 7075-T6 imalat çizimi | PDF (2D) |
| `drawing_cfrp_tubes.pdf` | CFRP femur/tibia tube çizimi | PDF (2D) |
| `drawing_leg_end_fitting.pdf` | Bacak uç montajı çizimi | PDF (2D) |
| `drawing_payload_cassette.pdf` | Yük kaseti imalat çizimi | PDF (2D) |
| `drawing_marker_assembly.pdf` | Markör montaj çizimi | PDF (2D) |
| `drawing_sensor_node.pdf` | Sensör düğümü çizimi | PDF (2D) |
| `drawing_covers_gaskets.pdf` | Kapak ve conta çizimleri | PDF (2D) |
| `drawing_fastener_schedule.pdf` | Vida/civata planı | PDF |
| `GD&T_schedule.pdf` | GD&T tolerans özeti | PDF |

> **Not:** 18 STL dosyası `exports/stl/` altında mevcuttur. Bu STL'ler prototype içindir; üretim için yukarıdaki 2D çizimler çıkarılmalıdır. 8 referans SVG çizimi "NOT RELEASED FOR PRODUCTION" olarak işaretlidir.

---

## 8. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| MD-01 | Tüm parçalar GD&T'ye uygun | Toleranslar içinde | CMM / Ölçüm |
| MD-02 | Datum referansı doğru | A/B/C datumu kullanılmış | Çizim incelemesi |
| MD-03 | Bacak montaj pattern | ⌀0.05–0.10 mm position | CMM |
| MD-04 | Retention SF | 13.48 ≥ gerekli değer | Hesaplama + test |
| MD-05 | Stored spring energy | ≤0.05 J | Test |
| MD-06 | Yüzey kıvamı | Ra 1.6 µm (7075-T6) | Ölçüm |
| MD-07 | Hard anodise | Type III, maske grounding yüzeyleri | Görsel / Ölçüm |
| MD-08 | STL mesh geçerliliği | Watertight, manifold, outward normals | Mesh denetimi |
| MD-09 | Print profilü | Her parça için CSV satırı | Print protokolü |

---

## 9. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için imalat mühendisi onayı gerekir.
- Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından çıkarılmalıdır.
- 8 referans SVG çizimi "NOT RELEASED FOR PRODUCTION" olarak işaretlidir.
- FEA solver, slicer, prototype print, bench, environmental, EMC, drop, release, or field evidence exists at P3.