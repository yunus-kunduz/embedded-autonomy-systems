# Aircraft Definition — Proje 01 (Autonomous Hybrid VTOL Aircraft)

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (Aircraft Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosya hava aracı geometrisini içerir; fiziksel inşaat için hava aracı mühendisi onayı gerekir. Sıfırdan monte etmek için bu detayların yanında BOM, PCB ve kaynak kodu gereklidir.

---

## 1. Genel Hava Aracı Parametreleri

| Özellik | Değer | Not |
|---|---|---|
| Hava aracı tipi | Hibrit VTOL (Fixed-wing + Multirotor) | Helicopter, transition, ve cruise aşamaları |
| Kanat çapı (Wingspan) | 3.00 m | İki kanat, simetrik |
| Gövde uzunluğu (Length) | 2.50 m | Burun (nose) transition kuyruktan (tail) |
| Gövde yüksekliği (Height) | 1.00 m | Landinge indirildiğinde |
| Kanat alanı (Wing area) | ~1.8 m² | Her kanat ~0.9 m² |
| Kanat ilişkisi (Aspect ratio) | ~5.0 | Geniş kanat, yüksek verim |
| Tam yüklü ağırlık | ~25 kg | Hem fixed-wing hem VTOL modunda |
| Payload kapasitesi | ~5 kg | Kamera, sensör, payload drop |
| MTOW (Maksimum çıkış ağırlığı) | ~30 kg | Güvenlik marjı ile |
| Cruise hızı | 15–20 m/s | Fixed-wing modunda |
| Maksimum hızı | 25–30 m/s | Düşüş / transition |
| Direnüş hızı (Stall speed) | ~8–10 m/s | Güvenli iniş için |
| Menzil | ~50–100 km | Batarya ve senaryoya bağlı |
| Endurance | ~2–3 saat | Fixed-wing cruise modunda |
| VTOL indirme / kalkma | Düşey, otomatik | Hibrit mod |
| Geçiş hızı (Transition) | ~12–15 m/s | VTOL → Fixed-wing |

---

## 2. Hava Aracı Sınıfı ve Kullanım Amacı

- **Sınıf:** Küçük otonom uçak (small UAV), <150 kg, civil/endüstriyel
- **İş alanı:** Liman içi, kıyı sahi, çevresel izleme, harita, SAR, perimetre işareti
- **Deniz hali / rüzgar sınırı:** Rüzgar hızı <15 m/s, rüzgar rıhtımı <20 m/s
- **Operasyonelsenk:** 0–4000 m rakım (DA), düşük sıcaklık ve nem koşulları
- **Yapım malzemesi önerisi:** Karbon tekstilli kompozit, alüminyum, ahşap kompozit (çizimlere göre)

---

## 3. Dosya Listesi

| Dosya | İçerik |
|---|---|
| `aircraft_definition.md` | Bu dosya, genel parametreler ve sınıflandırma |
| `offsets.txt` | Fuselage stations, wing stations, waterlines, buttock koordinatları |
| `lines_plan.md` | Body plan, half-breadth plan, sheer plan (hava aracı versiyonu) |
| `frames_and_ribs.md` | Gövde frames, kanat ribleri, stringer düzeni |
| `keel_and_bulkhead.md` | Gövde kılıcı, bulkheadler, wing sparlar |

---

## 4. Koordinat Sistemi

Tüm offsets `LOCAL_NED` benzeri bir havacılık koordinat sisteminde ifade edilmiştir:

- **X (Longitudinal):** Burun (nose) kirişinden (station 0) geminin kuyruğuna (tail) doğru pozitif.
- **Y (Transverse / Buttock):** Merkez ekseninden (kl) sağa ve sola pozitif/negatif. Sol (port) negatif, sağ (starboard) pozitif.
- **Z (Vertical):** Su hattından (WL0) aşağı pozitif (derinlik), yukarı negatif. Hava aracı için: zemin referansından aşağı negatif, yukarı pozitif (alternatif olarak havacılık standartında Z aşağı pozitif olabilir).

Hava aracı merkezi ekseni (fuselage centerline): Y = 0, Z = 0 (referans noktası).

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için hava aracı mühendisi onayı gerekir.
- Uçuş deneyi ve hava kadastrosu izni gereklidir.
- Sivil hava trajikt kısıtlamaları (UAV/UAS regulations) uygulanır.

---

**Sonraki adım:** `offsets.txt` — fuselage stations, wing stations, waterlines ve buttock koordinatları.