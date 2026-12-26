# Hull Definition — Proje 05 USV (Catamaran)

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics  
**Durum:** Tasarım (host-reference / plans only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosya hull geometrisi ve offsets içerir; fiziksel inşaat için kesim çizimleri (nesting/CAM) gereklidir.

---

## 1. Genel Hull Parametreleri

| Özellik | Değer | Not |
|---|---|---|
| Hull tipi | Catamaran (twin semi-displacement hulls) | İki simik hull |
| LOA (Length Overall) | 3.50 m | |
| Beam (toplam) | 1.55 m | İki hull arası boşluk dahil |
| Hull beam (tek hull) | ~0.55 m | Yaklaşık |
| Draft (hullborne) | 0.35 m | |
| Draft (appendages ile) | ~0.55 m | Echosounder/transducer pod |
| Displacement (tam yüklü) | ~150 kg | |
| Payload | 15 kg (2 hücre) | |
| Deadrise (transom) | ~12° | Semi-displacement |
| Deadrise (midship) | ~18° | |
| Transom width | ~0.45 m | |
| Bow flare | ~20° | |

---

## 2. Hull Sınıfı ve Kullanım Amacı

- **Sınıf:** Küçük deniz üstü aracı (small craft), <500 GT, SOLAS kapsamı dışı
- **İş alanı:** Liman içi, kıyı sahi, ~3 nm kıyı mesafesi, su derinliği 2–30 m
- **Deniz hali sınırı:** Sea state 3 otonom operasyon, sea state 2 çekme
- **Yapım malzemesi önerisi:** Marine plywood / fiberglass reinforced composite / 5083 aluminium (çizimlere göre seçilmeli)

---

## 3. Dosya Listesi

| Dosya | İçerik |
|---|---|
| `offsets.txt` | Hull offset tablosu (stations × waterlines × buttocks) |
| `lines_plan.md` | Lines plan açıklaması (stations, waterlines, buttock lines) |
| `frames_and_plating.md` | Frame aralıkları ve plating düzeni |
| `keel_and_bulwark.md` | Kiel, transom ve kenar detayları |

---

## 4. Koordinat Sistemi

Tüm offsets `LOCAL_NED` benzeri bir gemi koordinat sisteminde ifade edilmiştir:

- **X (Longitudinal):** Tekne başından (station 0) geminin arkasına doğru (pop, stern) pozitif.
- **Y (Transverse / Buttock):** Merkez ekseninden (kl) sağa ve sola pozitif/negatif. Sol (port) negatif, sağ (starboard) pozitif.
- **Z (Vertical):** Su hattından (WL0) aşağı pozitif (derinlik), yukarı negatif.

Hull merkezi ekseni (keel line): Y = 0, Z = 0 (bu dosyada referans noktası).

---

**Sonraki adım:** `offsets.txt` — stations, waterlines ve buttock koordinatları.