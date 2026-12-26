# Lines Plan — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics (AUV Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Lines Plan Açıklaması

Lines plan, bir deniz altı aracı (AUV) hullünün üç boyutlu geometrisini iki boyutlu görünümler halinde temsil eder:

- **Body Plan:** Kırpma kesitleri (stations boyunca)
- **Half-Breadth Plan:** Üst görünüm (buttock lines ve waterlines)
- **Sheer Plan:** Yan görünüm (waterlines ve buttock lines)

Bu dosya, offset tablosu (`offsets.txt`) ile birlikte kullanılarak CAD modellemesi veya CAM/CNC kesim için referans niteliğindedir.

---

## 2. Fuselage Stations (Kırpma Kesitleri)

| Station | X (m) | Açıklama |
|---|---|---|
| S0 | 0.00 | Burun (nose tip) |
| S1 | 0.20 | |
| S2 | 0.40 | |
| S3 | 0.60 | |
| S4 | 0.80 | |
| S5 | 1.00 | Midship (en geniş nokta) |
| S6 | 1.20 | |
| S7 | 1.40 | |
| S8 | 1.60 | |
| S9 | 1.80 | |
| S10 | 2.00 | Kuyruk (stern / tail cone) |

**Toplam station sayısı:** 11  
**Aralık:** 0.20 m (LOA 2.00 m / 10)

---

## 3. Waterlines (Su / Referans Hattı Çizgileri)

| Waterline | Z (m) | Açıklama |
|---|---|---|
| WL0 | 0.200 | Kiel line (en alt nokta) |
| WL1 | 0.150 | |
| WL2 | 0.100 | |
| WL3 | 0.050 | Yaklaşık design draft (0.40 m) |
| WL4 | 0.000 | Fuselage orta nokta |
| WL5 | -0.050 | Fuselage üst nokta |

**Tasarım draft:** 0.40 m (tüm derinlikte aynı, deniz altı aracı)

---

## 4. Buttock Lines (Buttock / Halboard Çizgileri)

| Buttock | Y (m, sağ hull) | Açıklama |
|---|---|---|
| BKL | 0.000 | Kiel line (merkez ekseni) |
| B1 | 0.100 | İç hull yüzeyi |
| B2 | 0.200 | Orta hull yüzeyi |
| B3 | 0.200 | Hull dış kenarı (max beam, tek hull) |

**Not:** Sol (port) hull için Y değerleri negatif alınır (ayna).

---

## 5. Hava Aracı Özellikleri (USV'den farklı olarak AUV)

| Özellik | Değer |
|---|---|
| Gövde tipi | Torpedo tipi tek gövde |
| LOA | 2.00 m |
| Beam (toplam) | 0.40 m |
| Gövde beam (tek) | 0.40 m (B3 = 0.200 m her taraf) |
| Draft (hullborne) | 0.40 m (tüm boyutta aynı) |
| Displacement | ~120 kg |
| Payload capacity | 10 kg |
| Deadrise (transom) | ~0° (düz kuyruk) |
| Transom width | ~0.40 m |

---

## 6. Kullanım

Bu lines planı şu amaçlar için kullanılabilir:

1. **CAD modellemesi:** Rhino, AutoCAD, FreeCAD veya benzeri deniz aracı / hava aracı CAD yazılımlarında hull modellemesi için referans.
2. **CAM/CNC kesim:** Offset tablosu (`offsets.txt`) ile birlikte hull panel kesimi için.
3. **Hidrostatik hesaplama:** Displacement, stability, drag analizleri için giriş verisi.
4. **Mühendislik onayı:** Deniz aracı mühendisi tarafından fiziksel inşaat onayı için temel.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için deniz aracı mühendisi onaması ve detaylı mühendislik çizimi gerekir.
- Gerçek deniz koşullarında stabilite ve denizden kullanım kanıtı için deniz deneyi gerekir.

---

**Sonraki adım:** `frames_and_bulkheads.md` — Frames ve bulkheadler.