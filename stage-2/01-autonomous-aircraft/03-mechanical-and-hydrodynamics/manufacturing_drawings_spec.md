# İmalat Çizimi ve GD&T Spesifikasyonu — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (Manufacturing Drawings)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu spesifikasyon imalat çizimi ve GD&T (Geometric Dimensioning and Tolerancing) referansıdır. Fiziksel imalat için hava aracı mühendisi onayı gerekir. Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından ilgili parçalar için çıkarılmalıdır.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 01 Autonomous Hybrid VTOL Aircraft'ın fabrika seviyesinde üretilebilmesi için gerekli 2D imalat çizimi ve GD&T spesifikasyonunu tanımlar. Fabrika, bu depoya (stage-2/01-autonomous-aircraft/03-mechanical-and-hydrodynamics/) sadece bakarak parçaları imal edebilmeli.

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
| **A** | Fuselage merkez hattı (longitudinal) | Tüm çerçeve ve rib pozisyonları |
| **B** | Fuselage yük su hattı (WL0) | Yükseklik referansı (z ekseni) |
| **C** | Transom ekseni (cross-section) | Genişlik referansı (y ekseni) |

Tüm GD&T toleransları bu üç datuma referans verilir.

---

## 5. Parça Bazlı GD&T Spesifikasyonları

### 5.1 Fuselage Plating (Karbon Kompozit / Alüminyum)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Kalınlık | 1.5–3 mm | ±0.1 mm | — |
| Genişlik | 10 m² (toplam) | ±5 mm | — |
| Kaynak çizgi hizalama | Frame'e göre | ±0.5 mm | Position ⌀0.5 mm |
| Yüzey kıvamı | Ra 3.2 µm | — | — |
| Conformal coating kalınlığı | 25–50 µm | ±10 µm | — |
| Hava sızdırmazlık | IP67 | — | Leak test gerekli |

### 5.2 Frame (Kiriş) — 11 adet/fuselage

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Station aralığı | 0.25 m | ±1 mm | Position ⌀0.5 mm |
| Profil boyutu | 50×50×3 mm (alüminyum) | ±0.5 mm | Profile ⌀0.3 mm |
| Plating bağlantı deliği | ⌀6 mm | H7 | Position ⌀0.2 mm |
| Kaynak kenarı | TIG/MIG | — | — |

### 5.3 Kiel (Kılıç)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Kalınlık | 3–5 mm | ±0.2 mm | — |
| Genişlik | ~100 mm | ±2 mm | — |
| Uzunluk | Tam LOA 2.50 m | ±5 mm | — |
| Wear strip monte | Kiel shoe | ±1 mm | — |

### 5.4 Transom (Kuyruk Duvarı)

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Genişlik | ~450 mm | ±3 mm | — |
| Yükseklik | ~600 mm | ±3 mm | — |
| Kalınlık | 4–6 mm | ±0.5 mm | — |
| Thruster montaj deliği | 4 adet, ⌀10 mm | H7 | Position ⌀0.3 mm |
| Açı | ~90° (dikey) | ±0.5° | Perpendicularity 0.5 mm |

### 5.5 Bulkhead (İç Bölme Duvarı) — 3 adet

| Özellik | Değer | Tolerans | GD&T |
|---------|-------|----------|------|
| Bulkhead-1 | S1–S2 | ±2 mm | Position ⌀0.5 mm |
| Bulkhead-2 | S4–S5 | ±2 mm | Position ⌀0.5 mm |
| Bulkhead-3 | S8–S9 | ±2 mm | Position ⌀0.5 mm |
| Malzeme | Kompozit / plywood | — | — |

### 5.6 Kanat Ribleri (Wing Ribs) — 12 adet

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
| Adet | 200 | — | — |
| Sınıf | A2-70 / A4-80 | — | — |
| Montaj torque | Çizimde belirtilir | ±10% | Torque witness mark |
| Threadlocker | Middle strength | — | — |

---

## 6. Montaj GD&T

| Montaj Aşaması | Kritik Boyut | Tolerans | Doğrulama |
|----------------|--------------|----------|-----------|
| Gövde iki yarığı birleştirme | Kielセンター hizalama | ±1 mm | CMM |
| Frame monte | Station pozisyonu | ±0.5 mm | CMM |
| Alt fuselage plating | WL3'e kadar | ±2 mm | Görsel + konta |
| Yan fuselage plating | WL3-WL4 | ±2 mm | Görsel + konta |
| Deck plating | Üst yüzey düzlük | ±1 mm | Düzlük testi |
| Bulwark monte | Deck kenar duvarı | ±2 mm | CMM |
| Transom monte | Thruster hizalama | ±0.5 mm | CMM |
| Kiel shoe monte | İniş/kalkma koruması | ±1 mm | Görsel |

---

## 7. Dosya Listesi (İmalat Çizimleri)

| Dosya | İçerik | Format |
|-------|--------|--------|
| `drawing_fuselage_plating.pdf` | Fuselage plating imalat çizimi | PDF (2D) |
| `drawing_frame_assembly.pdf` | Frame montaj çizimi | PDF (2D) |
| `drawing_keel_assembly.pdf` | Kiel montaj çizimi | PDF (2D) |
| `drawing_transom_assembly.pdf` | Transom montaj çizimi | PDF (2D) |
| `drawing_bulkhead_assembly.pdf` | Bulkhead montaj çizimi | PDF (2D) |
| `drawing_wing_rib.pdf` | Kanat ribi çizimi | PDF (2D) |
| `drawing_wing_spar.pdf` | Kanat spar çizimi | PDF (2D) |
| `drawing_wing_skin.pdf` | Kanat skin çizimi | PDF (2D) |
| `drawing_fastener_schedule.pdf` | Vida/civata planı | PDF |
| `GD&T_schedule.pdf` | GD&T tolerans özeti | PDF |

> **Not:** Bu dosyalar imalat shops tarafından ilgili CAD modellerinden çıkarılmalıdır. Kaynak dosyalar (STEP/IGES) `03-mechanical-and-hydrodynamics/hull/` ve `data/` altında mevcuttur.

---

## 8. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| MD-01 | Tüm parçalar GD&T'ye uygun | Toleranslar içinde | CMM / Ölçüm |
| MD-02 | Datum referansı doğru | A/B/C datumu kullanılmış | Çizim incelemesi |
| MD-03 | Hava sızdırmazlık | IP67/IP68 | Basınç testi |
| MD-04 | Kaynak kalitesi | Kirpik yok, piena uygun | Görsel / NDT |
| MD-05 | Montaj delikleri | H7, position ⌀0.3–0.5 mm | Ölçüm |
| MD-06 | Yüzey kıvamı | Ra 3.2 µm (varsayılan) | Ölçüm |
| MD-07 | Conformal coating | 25–50 µm, tam kapsama | Ölçüm / Görsel |

---

## 9. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için hava aracı mühendisi onaması gerekir.
- Resmi 2D CAD çizimleri (DWG/DXF) imalat shops tarafından çıkarılmalıdır.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- Gerçek uçuş koşullarında elektronik dayanım kanıtı için test gerekir.