# Frames and Plating — Proje 05 USV Catamaran

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics  
**Durum:** Tasarım (host-reference / plans only)  
**Tarih:** 26 Aralık 2026

---

## 1. Frame Düzeni (Gemi Kıyısları)

Frames, hullün kaburgalarıdır; dış yüzeyi (plating) destekler ve hullün şeklini korur.

| Frame | Station | X (m) | Açıklama |
|---|---|---|---|
| F-0 | S0 | 0.00 | Bow stem / başlangıç kirişi |
| F-1 | S1 | 0.35 | |
| F-2 | S2 | 0.70 | |
| F-3 | S3 | 1.05 | |
| F-4 | S4 | 1.40 | |
| F-5 | S5 | 1.75 | Midship frame (en geniş) |
| F-6 | S6 | 2.10 | |
| F-7 | S7 | 2.45 | |
| F-8 | S8 | 2.80 | |
| F-9 | S9 | 3.15 | |
| F-10 | S10 | 3.50 | Stern frame / transom destek |

**Frame aralığı:** 0.35 m (station aralığı ile aynı)  
**Toplam frame sayısı:** 11 adet (her hull için)

---

## 2. Plating (Hull Dış Yüzeyi / Plakalar)

Plating, hullün dış kabuğunu oluşturur. Catamaran için her hull ayrı ayrı kaplanır.

| Plaka Bölgesi | Station Aralığı | Açıklama |
|---|---|---|
| Plating-Bow | S0–S2 | Tekne başı kısmı (inçe, keskin) |
| Plating-Mid | S2–S8 | Orta kısım (en geniş ve stabil bölüm) |
| Plating-Stern | S8–S10 | Pop kısmı (transom bağlantısı) |
| Plating-Bottom | Tüm stations | Alt hull (denize temas eden) |
| Plating-Side | Tüm stations | Yan hull (sides) |
| Plating-Deck | Tüm stations | Üst deck (gemi üstü) |

---

## 3. Önerilen Malzeme ve Kalınlık (Tasarım Önerisi)

| Bileşen | Malzeme Önerisi | Kalınlık | Not |
|---|---|---|---|
| Hull plating | 5083 Aluminium veya marine plywood / fiberglass composite | 3–5 mm | Deniz suyuna dayanıklı olmalı |
| Frame | 5083 Aluminium veya marine timber | 25–40 mm | Frame aralığı 0.35 m |
| Keel | 5083 Aluminium veya kompozit | 6–10 mm | En kritik koruma noktası |
| Transom | Kompozit veya aluminium | 8–12 mm | Thruster montaj noktası |
| Deck | Kompozit deck veya aluminium | 4–6 mm | Üst yüzey, payload yüzeyi |

**Not:** Malzeme seçimi, üretim imkanları ve deniz koşullarına göre marine müheni tarafından finalize edilmelidir.

---

## 4. Hull İç Yapı (Bulkheads ve Stiffeners)

| Bileşen | Yer | Açıklama |
|---|---|---|
| Bulkhead-1 | S1–S2 | Bow bölümü iç bölme |
| Bulkhead-2 | S4–S5 | Midship iç bölme (batarya/elektronik bölümü) |
| Bulkhead-3 | S8–S9 | Stern bölümü iç bölme |
| Longitudinal stiffener | Keel çizgisi boyunca | Alt hull gerilme desteği |
| Transverse stiffener | Her frame'de | Yan hull desteği |

---

## 5. Kullanım

Bu frame ve plating düzeni şu amaçlar için kullanılabilir:

1. **Hull montajı:** Frame ler önce monte edilir, ardından plating kaplanır.
2. **Malzeme tahmini:** Plakalar, frame ler ve stiffenerlerin miktarı hesaplanır.
3. **Ağırlık tahmini:** Hull yapısının ağırlığı displacement hesaplamasına girer.
4. **Mühendislik onayı:** Marine mühenisi tarafından yapısal integrite onayı için temel.

---

## 6. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için marine mühenisi onaması ve yapısal analiz (FEA) gerekir.
- Titreşim, dalga yükleri ve deniz koşulları için ek analiz gereklidir.