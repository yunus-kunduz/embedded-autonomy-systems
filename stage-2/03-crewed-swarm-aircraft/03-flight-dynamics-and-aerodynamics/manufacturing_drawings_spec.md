# İmalat Çizimi ve GD&T Spesifikasyonu — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Flight Dynamics and Aerodynamics (Manufacturing Drawings)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu spesifikasyon imalat çizimi ve GD&T referansıdır. Fiziksel imalat için hava aracı mühendisi onayı gerekir. Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından ilgili parçalar için çıkarılmalıdır. 8 CAD-as-code STL referans parçası üretim için serbest bırakılmamıştır.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 03 Crewed Swarm Aircraft'ın fabrika seviyesinde üretilebilmesi için gerekli 2D imalat çizimi ve GD&T (Geometric Dimensioning and Tolerancing) spesifikasyonunu tanımlar. Fabrika, bu depoya (stage-2/03-crewed-swarm-aircraft/03-flight-dynamics-and-aerodynamics/) sadece bakarak parçaları imal edebilmeli.

8 CAD-as-code binary STL referans parçası / 70 unit mevcuttur (watertight, manifold, single-shell, outward-normal, build-volume fit), ancak bunlar prototype içindir ve üretim için serbest bırakılmamıştır.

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
| Ölçek | 1:5, 1:10, 1:20 (parçaya göre) | Detaylı görünümler 1:1 |
| Katman sistemi | ISO 128 | Çizgi kalınlıkları ve tipleri |
| Font | ISO 3098 | Harf boyutu minimum 2.5 mm |
| Birim | mm (linear), ° (angle) | Tüm boyutlar metrik |
| Tolerans sınıfı | ISO 2768-m (varsayılan) | GD&T belirtilmedikçe |

---

## 4. Datum ve Referans Çerçevesi

| Datum | Açıklama | Uygulama |
|-------|----------|----------|
| **A** | Uçak orta eksen (longitudinal centerline) | Tüm frame ve rib pozisyonları |
| **B** | Referans yük hattı (waterline WL0) | Yükseklik referansı (z ekseni) |
| **C** | Transom ekseni (cross-section centerline) | Genişlik referansı (y ekseni) |

Tüm GD&T toleransları bu üç datuma referans verilir.

---

## 5. Parça Bazlı GD&T Spesifikasyonları

### 5.1 Fuselage Frame (Alüminyum 7075-T6) — 11 adet

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Station aralığı | 0.25 m | ±1 mm | Position ⌀0.5 mm |
| Profil boyutu | 50×50×3 mm | ±0.5 mm | Profile ⌀0.3 mm |
| Plating bağlantı deliği | ⌀6 mm | H7 | Position ⌀0.2 mm |
| Kaynak kenarı | TIG/MIG | — | — |

### 5.2 Fuselage Plating (Karbon Kompozit / Alüminyum)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Kalınlık | 1.5–3 mm | ±0.1 mm | — |
| Genişlik | 78 m² kanat yüzeyi | ±5 mm | — |
| Kaynak çizgi hizalama | Frame'e göre | ±0.5 mm | Position ⌀0.5 mm |
| Yüzey kıvamı | Ra 3.2 µm | — | — |
| Conformal coating kalınlığı | 25–50 µm | ±10 µm | — |

### 5.3 Kiel (Kılıç)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Kalınlık | 3–5 mm | ±0.2 mm | — |
| Genişlik | ~100 mm | ±2 mm | — |
| Uzunluk | Tam LOA | ±5 mm | — |
| Wear strip monte | Kiel shoe | ±1 mm | — |

### 5.4 Transom (Kuyruk Duvarı)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Genişlik | ~450 mm | ±3 mm | — |
| Yükseklik | ~600 mm | ±3 mm | — |
| Kalınlık | 4–6 mm | ±0.5 mm | — |
| Malzeme | Kompozit veya alüminyum | — | — |
| Açı | ~90° (dikey) | ±0.5° | Perpendicularity 0.5 mm |

### 5.5 Bulkhead (İç Bölme Duvarı) — 3 adet

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Bulkhead-1 | S1–S2 | ±2 mm | Position ⌀0.5 mm |
| Bulkhead-2 | S4–S5 | ±2 mm | Position ⌀0.5 mm |
| Bulkhead-3 | S8–S9 | ±2 mm | Position ⌀0.5 mm |
| Malzeme | Kompozit / plywood | — | — |

### 5.6 Kanat Ribleri (Wing Ribs) — 12 adet (kanat başına 6)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Malzeme | Karbon tekstilli kompozit | — | — |
| Adet | Kanat başına 6 | — | — |
| Montaj deliği | Spar'a göre | H7 | Position ⌀0.3 mm |

### 5.7 Kanat Spar (Wing Spar) — 4 adet

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Malzeme | Karbon kompozit / alüminyum | — | — |
| Adet | 4 | — | — |
| Montaj deliği | Fuselage'a göre | H7 | Position ⌀0.5 mm |

### 5.8 Kanat Skin (Wing Skin) — 6 m²

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Malzeme | Karbon tekstilli kompozit | — | — |
| Kalınlık | 1.5–2 mm | ±0.1 mm | — |
| Genişlik | 6 m² | ±5% | — |

### 5.9 Civata ve Vida (Marin Paslanmaz)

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
| Gövde iki yarığı birleştirme | Kiel centerline hizalama | ±1 mm | CMM |
| Frame monte | Station pozisyonu | ±0.5 mm | CMM |
| Alt fuselage plating | WL3'e kadar | ±2 mm | Görsel + konta |
| Yan fuselage plating | WL3-WL4 | ±2 mm | Görsel + konta |
| Deck plating | Üst yüzey düzlük | ±1 mm | Düzlük testi |
| Bulwark monte | Deck kenar duvarı | ±2 mm | CMM |
| Transom monte | Engine mount hizalama | ±0.5 mm | CMM |
| Kiel shoe monte | İniş/kalkma koruması | ±1 mm | Görsel |

---

## 7. Dosya Listesi (İmalat Çizimleri)

| Dosya | İçerik | Format |
|-------|--------|--------|
| `drawing_fuselage_frame.pdf` | Fuselage frame imalat çizimi | PDF (2D) |
| `drawing_fuselage_plating.pdf` | Fuselage plating imalat çizimi | PDF (2D) |
| `drawing_keel_assembly.pdf` | Kiel montaj çizimi | PDF (2D) |
| `drawing_transom_assembly.pdf` | Transom montaj çizimi | PDF (2D) |
| `drawing_bulkhead_assembly.pdf` | Bulkhead montaj çizimi | PDF (2D) |
| `drawing_wing_rib.pdf` | Kanat ribi çizimi | PDF (2D) |
| `drawing_wing_spar.pdf` | Kanat spar çizimi | PDF (2D) |
| `drawing_wing_skin.pdf` | Kanat skin çizimi | PDF (2D) |
| `drawing_fastener_schedule.pdf` | Vida/civata planı | PDF |
| `GD&T_schedule.pdf` | GD&T tolerans özeti | PDF |

> **Not:** 8 CAD-as-code STL referans parçası `exports/stl/` altında mevcuttur. Bu STL'ler prototype içindir; üretim için yukarıdaki 2D çizimler çıkarılmalıdır.

---

## 8. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| MD-01 | Tüm parçalar GD&T'ye uygun | Toleranslar içinde | CMM / Ölçüm |
| MD-02 | Datum referansı doğru | A/B/C datumu kullanılmış | Çizim incelemesi |
| MD-03 | Frame station pozisyonu | ⌀0.5 mm position | CMM |
| MD-04 | Yüzey kıvamı | Ra 3.2 µm (varsayılan) | Ölçüm |
| MD-05 | Conformal coating | 25–50 µm, tam kapsama | Ölçüm / Görsel |
| MD-06 | STL mesh geçerliliği | Watertight, manifold, outward normals | Mesh denetimi |
| MD-07 | Print profilü | Her parça için CSV satırı | Print protokolü |

---

## 9. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için hava aracı mühendisi onayı gerekir.
- Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından çıkarılmalıdır.
- 8 CAD-as-code STL referans parçası prototype içindir, üretim için serbest değildir.
- No wind tunnel, CFD, FEA, CNC, material coupon, HIL, chamber, EMC or flight evidence.