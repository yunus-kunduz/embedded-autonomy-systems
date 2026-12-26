# Frames and Bulkheads — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics (AUV Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Frame Düzeni (Gövde Kıyısları)

Frames, fuselage hullünün kaburgalarıdır; dış yüzeyi (plating/skin) destekler ve fuselage şeklini korur.

| Frame | Station | X (m) | Açıklama |
|---|---|---|---|
| F-0 | S0 | 0.00 | Burun kirişi (nose frame) |
| F-1 | S1 | 0.20 | |
| F-2 | S2 | 0.40 | |
| F-3 | S3 | 0.60 | |
| F-4 | S4 | 0.80 | |
| F-5 | S5 | 1.00 | Midship frame (en geniş) |
| F-6 | S6 | 1.20 | |
| F-7 | S7 | 1.40 | |
| F-8 | S8 | 1.60 | |
| F-9 | S9 | 1.80 | |
| F-10 | S10 | 2.00 | Kuyruk kirişi (tail frame) |

**Frame aralığı:** 0.20 m (station aralığı ile aynı)  
**Toplam frame sayısı:** 11 adet

---

## 2. Plating (Hull Dış Yüzeyi / Skin)

Plating, fuselage dış kabuğunu oluşturur.

| Plaka Bölgesi | Station Aralığı | Açıklama |
|---|---|---|
| Plating-Nose | S0–S2 | Burun kısmı (ince, keskin) |
| Plating-Mid | S2–S8 | Orta kısım (en geniş ve stabil bölüm) |
| Plating-Tail | S8–S10 | Kuyruk kısmı (transom bağlantısı) |
| Plating-Top | Tüm stations | Üst fuselage (WL0–WL2) |
| Plating-Bottom | Tüm stations | Alt fuselage (WL4–WL6) |
| Plating-Side | Tüm stations | Yan fuselage (sides) |

---

## 3. Önerilen Malzeme ve Kalınlık (Tasarım Önerisi)

| Bileşen | Malzeme Önerisi | Kalınlık | Not |
|---|---|---|---|
| Fuselage plating | Karbon tekstilli kompozit / alüminyum | 2–4 mm | Deniz suyuna dayanıklı, hafif |
| Frame | Karbon tekstilli kompozit / alüminyum | 2–4 mm | Frame aralığı 0.20 m |
| Keel | Karbon tekstilli kompozit / alüminyum | 3–5 mm | En kritik koruma noktası |
| Transom | Kompozit veya alüminyum | 4–6 mm | Thruster montaj noktası |
| Deck | Kompozit deck veya alüminyum | 2–4 mm | Üst fuselage, payload yüzeyi |

**Not:** Malzeme seçimi, üretim imkanları ve deniz koşullarına göre deniz aracı mühendisi tarafından finalize edilmelidir.

---

## 4. Fuselage İç Yapı (Bulkheads ve Stiffeners)

| Bileşen | Yer | Açıklama |
|---|---|---|
| Bulkhead-1 | S1–S2 | Burun bölümü iç bölme (payload bayı) |
| Bulkhead-2 | S4–S5 | Midship iç bölme (avionik / batarya bölümü) |
| Bulkhead-3 | S8–S9 | Kuyruk bölümü iç bölme (VTOL motorlar / transition mekanizması) |
| Longitudinal stiffener | Kiel çizgisi boyunca | Alt fuselage gerilme desteği |
| Transverse stiffener | Her frame'de | Yan fuselage desteği |

---

## 5. Kullanım

Bu frame ve plate düzeni şu amaçlar için kullanılabilir:

1. **Fuselage montajı:** Frame ler önce monte edilir, ardından plating kaplanır.
2. **Malzeme tahmini:** Plakalar, frame ler ve stiffenerlerin miktarı hesaplanır.
3. **Ağırlık tahmini:** Fuselage yapısının ağırlığı displacement hesaplamasına girer.
4. **Mühendislik onası:** Deniz aracı mühendisi tarafından yapısal integrite onayı için temel.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için deniz aracı mühendisi onaması ve yapısal analiz (FEA) gerekir.
- Titreşim, dalga yükleri ve deniz koşulları için ek analiz gerekir.

---

**Sonraki adım:** `keel_and_ballast.md` — Fuselage kiel, bulkhead ve transom detayları.