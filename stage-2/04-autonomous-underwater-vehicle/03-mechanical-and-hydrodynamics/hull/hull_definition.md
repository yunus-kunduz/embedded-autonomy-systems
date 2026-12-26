# AUV Hull Definition — Proje 04 Autonomous Underwater Vehicle

**Proje:** 04 — Autonomous Underwater Vehicle, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics (Hull Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosya AUV hull geometrisini içerir; fiziksel inşaat için deniz aracı mühendisi onayı gerekir. Sıfırdan monte etmek için bu detayların yanında BOM, PCB ve kaynak kodu gereklidir.

---

## 1. AUV Hull Temel Parametreleri

| Özellik | Değer | Not |
|---|---|---|
| AUV tipi | Otonom Deniz Altı Aracı (AUV) | Tek gövdeli, torpedo tarzı |
| LOA (Length Overall) | 2.00 m | Gövde uzunluğu |
| Beam (Genişlik) | 0.40 m | Maksimum gemiyi genişliği |
| Height (Yükseklik) | 0.40 m | Gövde yüksekliği |
| Draft (Derinlik) | 0.40 m | Su altı ortamı, tüm boyutta aynı |
| Displacement (Süme) | ~120 kg | Tam yüklü |
| Payload kapasitesi | ~10 kg | Sensör, kamera, echosounder |
| MTOW (Maksimum çıkış ağırlığı) | ~130 kg | Güvenlik marjı ile |
| Hız (Cruise) | 1.5–2.0 m/s | Su altı seyahat hızı |
| Maksimum hızı | 2.5–3.0 m/s | Kısa süreli hızlı ilerleme |
| Derinlik sınırı | 100 m | Operasyonel derinlik |
| Endurance | 4–6 h | Batarya kapasitesine bağlı |
| İniş / Kalkma | Düşey, otomatik | AUV standart operasyon |
| Deniz hali sınırı | Deniz hali 3 | Otonom operasyon limiti |

---

## 2. AUV Sınıfı ve Kullanım Amacı

- **Sınıf:** Küçük deniz altı aracı (small AUV), <500 kg, civil/endüstriyel
- **İş alanı:** Deniz altı haritalama, araştırma, deniz altı inceleme, perimetre işareti
- **Derinlik sınırı:** 100 m (operasyonel)
- **Yapım malzemesi önerisi:** Karbon tekstilli kompozit, alüminyum, titanium (çizimlere göre)

---

## 3. Dosya Listesi

| Dosya | İçerik |
|---|---|
| `hull_definition.md` | Bu dosya, temel parametreler ve sınıflandırma |
| `offsets.txt` | Hull offset tablosu (stations × waterlines × buttocks) |
| `lines_plan.md` | Body plan, half-breadth plan, sheer plan |
| `frames_and_bulkheads.md` | Gövde frames, bulkheadler, stringer düzeni |
| `keel_and_ballast.md` | Kiel, lastik kılç, lastik kutu |

---

## 4. Koordinat Sistemi

Tüm offsets `LOCAL_NED` benzeri bir deniz aracı koordinat sisteminde ifade edilmiştir:

- **X (Longitudinal):** Burun (nose) kirişinden (station 0) geminin kuyruğuna (stern) doğru pozitif.
- **Y (Transverse / Buttock):** Merkez ekseninden (kl) sağa ve sola pozitif/negatif. Sol (port) negatif, sağ (starboard) pozitif.
- **Z (Vertical):** Su hattından (WL0) aşağı pozitif (derinlik), yukarı negatif. Su altı aracı için: su hattından aşağı pozitif, yukarı negatif.

AUV merkezi ekseni (hull centerline): Y = 0, Z = 0 (referans noktası).

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için deniz aracı mühendisi onayı gerekir.
- Deniz deneyi ve sertifikasyon gereklidir.
- Sivil deniz trajikt kısıtlamaları (underwater vehicle regulations) uygulanır.

---

**Sonraki adım:** `offsets.txt` — hull stations, waterlines, buttock koordinatları.