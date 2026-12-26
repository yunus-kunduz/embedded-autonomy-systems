# Frames and Ribs — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (Aircraft Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Frame Düzeni (Gövde Kıyısları)

Frames, fuselage hullünün kaburgalarıdır; dış yüzeyi (plating/skin) destekler ve fuselage şeklini korur.

| Frame | Station | X (m) | Açıklama |
|---|---|---|---|
| F-0 | S0 | 0.00 | Burun kirişi (nose frame) |
| F-1 | S1 | 0.25 | |
| F-2 | S2 | 0.50 | |
| F-3 | S3 | 0.75 | |
| F-4 | S4 | 1.00 | |
| F-5 | S5 | 1.25 | Midship frame (en geniş) |
| F-6 | S6 | 1.50 | |
| F-7 | S7 | 1.75 | |
| F-8 | S8 | 2.00 | |
| F-9 | S9 | 2.25 | |
| F-10 | S10 | 2.50 | Stern frame / transition kuyruk |

**Frame aralığı:** 0.25 m (station aralığı ile aynı)  
**Toplam frame sayısı:** 11 adet

---

## 2. Rib Düzeni (Kanat Kıyısları)

Ribs, kanat dış yüzeyini destekler ve kanat şeklini korur. Her kanat için ayrı ayrı monte edilir.

| Rib | Wing Station | X (m) | Y (m, sağ) | Açıklama |
|---|---|---|---|---|
| R-0 | W0 | 1.25 | 0.275 | Kanat kökü (fuselage dış kenarı) |
| R-1 | W1 | 1.25 | 0.525 | |
| R-2 | W2 | 1.25 | 0.775 | |
| R-3 | W3 | 1.25 | 1.025 | |
| R-4 | W4 | 1.25 | 1.275 | |
| R-5 | W5 | 1.25 | 1.525 | Kanat ucu (yaklaşık) |

**Rib aralığı:** 0.25 m  
**Toplam rib sayısı:** 6 adet (her kanat için)

---

## 3. Stringer (Longitudinal Stiffener)

Stringer, fuselage uzunlamalı destekleridir; plating/skin'i destekler ve fuselage şeklini korur.

| Stringer | Pozisyon | Açıklama |
|---|---|---|
| Stringer-1 (Top) | WL0 (en üst) | Üst fuselage desteği |
| Stringer-2 | WL2 | Orta üst fuselage desteği |
| Stringer-3 | WL4 | Orta alt fuselage desteği |
| Stringer-4 (Bottom) | WL6 (en alt) | Alt fuselage desteği (belly) |

---

## 4. Plating (Hull Dış Yüzeyi / Skin)

Plating, fuselage dış kabuğunu oluşturur.

| Plaka Bölgesi | Station Aralığı | Açıklama |
|---|---|---|
| Plating-Nose | S0–S2 | Burun kısmı (ince, keskin) |
| Plating-Mid | S2–S8 | Orta kısım (en geniş ve stabil bölüm) |
| Plating-Tail | S8–S10 | Kuyruk kısmı (transition kuyruk) |
| Plating-Top | Tüm stations | Üst fuselage (WL0–WL2) |
| Plating-Bottom | Tüm stations | Alt fuselage (WL4–WL6) |
| Plating-Side | Tüm stations | Yan fuselage (sides) |

---

## 5. Önerilen Malzeme ve Kalınlık (Tasarım Önerisi)

| Bileşen | Malzeme Önerisi | Kalınlık | Not |
|---|---|---|---|
| Fuselage plating | Karbon tekstilli kompozit / alüminyum | 1.5–3 mm | Hafif ve dayanıklı olmalı |
| Frame | Karbon tekstilli kompozit / alüminyum | 2–4 mm | Frame aralığı 0.25 m |
| Keel | Karbon tekstilli kompozit / alüminyum | 3–5 mm | En kritik koruma noktası |
| Transom | Kompozit veya alüminyum | 4–6 mm | Thruster montaj noktası |
| Deck | Kompozit deck veya alüminyum | 2–4 mm | Üst fuselage, payload yüzeyi |
| Wing rib | Karbon tekstilli kompozit | 1.5–3 mm | Hafif ve esnek |
| Wing spar | Karbon tekstilli kompozit / alüminyum | 3–6 mm | Kanat taşıyıcı eleman |
| Wing skin | Karbon tekstilli kompozit | 1–2 mm | Kanat dış yüzeyi |

**Not:** Malzeme seçimi, üretim imkanları ve uçuş koşullarına göre hava aracı mühendisi tarafından finalize edilmelidir.

---

## 6. Fuselage İç Yapı (Bulkheads ve Stiffeners)

| Bileşen | Yer | Açıklama |
|---|---|---|
| Bulkhead-1 | S1–S2 | Burun bölümü iç bölme (payload bayı) |
| Bulkhead-2 | S4–S5 | Midship iç bölme (avionik / batarya bölümü) |
| Bulkhead-3 | S8–S9 | Kuyruk bölümü iç bölme (VTOL motorlar) |
| Longitudinal stiffener | Kiel çizgisi boyunca | Alt fuselage gerilme desteği |
| Transverse stiffener | Her frame'de | Yan fuselage desteği |
| Wing spar | Kanat boyunca | Kanat taşıyıcı ana kiriş |
| Wing rib | Her rib noktasında | Kanat dış yüzeyi desteği |

---

## 7. Kullanım

Bu frame ve rib düzeni şu amaçlar için kullanılabilir:

1. **Fuselage montajı:** Frame ler önce monte edilir, ardından plating/skin kaplanır.
2. **Kanat montajı:** Rib ler önce monte edilir, ardından wing skin kaplanır.
3. **Malzeme tahmini:** Plakalar, frame ler, rib ler ve stiffenerlerin miktarı hesaplanır.
4. **Ağırlık tahmini:** Fuselage yapısının ağırlığı displacement hesaplamasına girer.
5. **Mühendislik onası:** Hava aracı mühendisi tarafından yapısal integrite onayı için temel.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için hava aracı mühendisi onaması ve yapısal analiz (FEA) gerekir.
- Titreşim, rüzgar yükleri ve uçuş koşulları için ek analiz gereklidir.
- Sivil hava trajikt kısıtlamaları (UAV/UAS regulations) uygulanır.

---

**Sonraki adım:** `keel_and_bulkhead.md` — Fuselage keel, bulkhead ve transom detayları.