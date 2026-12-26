# Lines Plan — Proje 05 USV Catamaran

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics  
**Durum:** Tasarım (host-reference / plans only)  
**Tarih:** 26 Aralık 2026

---

## 1. Lines Plan Açıklaması

Lines plan, bir gemi hullünün üç boyutlu geometrisini iki boyutlu görünümler halinde temsil eder:

- **Body Plan:** Kırpma kesitleri (stations boyunca)
- **Half-Breadth Plan:** Üst görünüm (buttock lines ve waterlines)
- **Sheer Plan:** Yan görünüm (waterlines ve buttock lines)

Bu dosya, offset tablosu (`offsets.txt`) ile birlikte kullanılarak CAM/CNC kesim veya CAD modellemesi için referans niteliğindedir.

---

## 2. Stations (Kırpma Kesitleri)

| Station | X (m) | Açıklama |
|---|---|---|
| S0 | 0.00 | Bow (tekne başı) |
| S1 | 0.35 | |
| S2 | 0.70 | |
| S3 | 1.05 | |
| S4 | 1.40 | |
| S5 | 1.75 | Midship (en geniş nokta) |
| S6 | 2.10 | |
| S7 | 2.45 | |
| S8 | 2.80 | |
| S9 | 3.15 | |
| S10 | 3.50 | Stern (pop / transom) |

**Toplam station sayısı:** 11  
**Aralık:** 0.35 m (LOA 3.50 m / 10)

---

## 3. Waterlines (Su Hattı Çizgileri)

| Waterline | Z (m) | Açıklama |
|---|---|---|
| WL0 | 0.00 | Keel line (en alt nokta) |
| WL1 | 0.10 | |
| WL2 | 0.20 | |
| WL3 | 0.30 | Yaklaşık design draft (0.35 m) |
| WL4 | 0.40 | Deck seviyesi |

**Tasarım draft:** 0.35 m (hullborne)  
**Appendages ile draft:** ~0.55 m (echosounder/transducer pod)

---

## 4. Buttock Lines (Buttock / Halboard Çizgileri)

| Buttock | Y (m, sağ hull) | Açıklama |
|---|---|---|
| BKL | 0.000 | Keel line (merkez ekseni) |
| B1 | 0.050 | İç hull yüzeyi |
| B2 | 0.150 | Orta hull yüzeyi |
| B3 | 0.275 | Hull dış kenarı (max beam, tek hull) |

**Not:** Sol (port) hull için Y değerleri negatif alınır (ayna).

---

## 5. Hull Özellikleri

| Özellik | Değer |
|---|---|
| Hull tipi | Twin semi-displacement catamaran |
| LOA | 3.50 m |
| Beam (toplam) | 1.55 m |
| Hull beam (tek) | ~0.55 m (B3 = 0.275 m her taraf) |
| İki hull arası boşluk | ~1.00 m |
| Draft (hullborne) | 0.35 m |
| Draft (appendages) | ~0.55 m |
| Deadrise (transom) | ~12° |
| Deadrise (midship) | ~18° |
| Transom width (tek hull) | ~0.45 m |

---

## 6. Kullanım

Bu lines planı şu amaçlar için kullanılabilir:

1. **CAD modellemesi:** Rhino, AutoCAD, FreeCAD veya benzeri marine CAD yazılımlarında hull modellemesi için referans.
2. **CAM/CNC kesim:** Offset tablosu (`offsets.txt`) ile birlikte hull panel kesimi için.
3. **Hidrostatik hesaplama:** Displacement, stability (GM, GZ), drag analizleri için giriş verisi.
4. **Mühendislik onayı:** Marine mühenisi tarafından fiziksel inşaat onayı için temel.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için marine mühenisi onaması ve detaylı mühendislik çizimi gerekir.
- Gerçek deniz koşullarında stabilite ve denizden kullanım kanıtı için deniz deneyi gerekir.