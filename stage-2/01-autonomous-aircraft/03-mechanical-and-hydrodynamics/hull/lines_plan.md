# Lines Plan — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (Aircraft Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Lines Plan Açıklaması

Lines plan, bir hava aracı hullünün (fuselage) üç boyutlu geometrisini iki boyutlu görünümler halinde temsil eder:

- **Body Plan:** Kırpma kesitleri (fuselage stations boyunca)
- **Half-Breadth Plan:** Üst görünüm (buttock lines ve waterlines)
- **Sheer Plan:** Yan görünüm (waterlines ve buttock lines)

Bu dosya, offset tablosu (`offsets.txt`) ile birlikte kullanılarak CAD modellemesi veya CAM/CNC kesim için referans niteliğindedir.

---

## 2. Fuselage Stations (Kırpma Kesitleri)

| Station | X (m) | Açıklama |
|---|---|---|
| S0 | 0.00 | Burun (nose tip) |
| S1 | 0.25 | |
| S2 | 0.50 | |
| S3 | 0.75 | |
| S4 | 1.00 | |
| S5 | 1.25 | Midship (en geniş nokta) |
| S6 | 1.50 | |
| S7 | 1.75 | |
| S8 | 2.00 | |
| S9 | 2.25 | |
| S10 | 2.50 | Kuyruk (tail cone) |

**Toplam station sayısı:** 11  
**Aralık:** 0.25 m (LOA 2.50 m / 10)

---

## 3. Waterlines (Su / Referans Hattı Çizgileri)

| Waterline | Z (m) | Açıklama |
|---|---|---|
| WL0 | 0.550 | Fuselage en üst nokta (top of fuselage) |
| WL1 | 0.450 | |
| WL2 | 0.350 | |
| WL3 | 0.250 | |
| WL4 | 0.150 | |
| WL5 | 0.050 | |
| WL6 | -0.050 | Fuselage en alt nokta (belly) |

**Not:** Hava aracı için Z = 0,00 m, fuselage orta yüksekliği referansıdır.

---

## 4. Buttock Lines (Buttock / Halboard Çizgileri)

| Buttock | Y (m, sağ kanat) | Açıklama |
|---|---|---|
| BKL | 0.000 | Fuselage merkez ekseni |
| B1 | 0.275 | Fuselage dış kenarı (max beam) |
| B2 | 1.000 | Kanat orta noktası |
| B3 | 1.500 | Kanat ucu (max wing span, tek kanat) |

**Not:** Sol (port) kanat için Y değerleri negatif alınır (ayna).

---

## 5. Hava Aracı Özellikleri

| Özellik | Değer |
|---|---|
| Hava aracı tipi | Hibrit VTOL (Fixed-wing + Multirotor) |
| LOA | 2.50 m |
| Wingspan (toplam) | 3.00 m |
| Kanat çapı (tek kanat) | 1.50 m (B3 = 1.500 m her taraf) |
| Gövde beam (maksimum) | ~0.55 m (B1 = 0.275 m her taraf) |
| Draft equivalent (bottom) | -0.10 m (belly) |
| Kanat açısı (sweep) | ~5° |
| Dihedral (kanat eğimi) | ~3° |
| Tail height | ~1.00 m |

---

## 6. Kullanım

Bu lines planı şu amaçlar için kullanılabilir:

1. **CAD modellemesi:** Rhino, AutoCAD, FreeCAD veya benzeri marine/aviation CAD yazılımlarında fuselage modellemesi için referans.
2. **CAM/CNC kesim:** Offset tablosu (`offsets.txt`) ile birlikte fuselage panel kesimi için.
3. **Hidrostatik / Aerodynamik hesaplama:** Wing area, lift, drag, stability analizleri için giriş verisi.
4. **Mühendislik onayı:** Hava aracı mühendisi tarafından fiziksel inşaat onayı için temel.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için hava aracı mühendisi onaması ve detaylı mühendislik çizimi gerekir.
- Gerçek uçuş koşullarında stabilite ve denizden kullanım kanıtı için uçuş deneyi gerekir.
- Sivil hava trajikt kısıtlamaları (UAV/UAS regulations) uygulanır.