# Fuselage Kiel, Bulkhead ve Transom — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics (AUV Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Fuselage Kiel (Kil)

Kiel, fuselage alt merkez hattıdır; deniz altı aracının ana referans hattıdır.

| Özellik | Değer | Not |
|---|---|---|
| Kiel tipi | Flat plate keel (düz kılınç) | AUV fuselage için basit ve sağlam |
| Kiel genişliği | ~0.10 m | Merkez hattında |
| Kiel kalınlığı | 3–5 mm | Karbon tekstilli kompozit / alüminyum |
| Kiel yüksekliği (Z) | 0.00 m (referans) | Su hattından ölçülmez, fuselage en alt noktası |
| Kiel uzunluğu | Tam LOA (2.00 m) | S0'dan S10'a kadar |
| Kiel proteksiyon | Keel shoe / wear strip | Yerin / deniz tabanı temasına karşı |

**Kiel noktaları (her station için):**
- S0: X=0.00, Y=0.00, Z=0.00 (burun kılıcı)
- S5: X=1.00, Y=0.00, Z=0.00 (midship kılıcı)
- S10: X=2.00, Y=0.00, Z=0.00 (kuyruk kılıcı)

---

## 2. Fuselage Bulkhead (İç Bölme Duvarı)

Bulkhead, fuselage içindeki bölme duvarıdır; yapısal bütünlük ve bölmeleme sağlar.

| Bulkhead | Yer | Açıklama |
|---|---|---|
| Bulkhead-1 | S1–S2 | Burun bölümü iç bölme (payload bayı / sensör kümesi) |
| Bulkhead-2 | S4–S5 | Midship iç bölme (avionik / batarya / işlemci birimi) |
| Bulkhead-3 | S8–S9 | Kuyruk bölümü iç bölme (thruster motorlar / transition mekanizması) |

**Bulkhead amacı:**
- Fuselage yapısal bütünlüğünü korumak
- Farklı bölümleri ayırmak (payload, avionik, motor)
- Yük dağınığını düzenlemek
- Hava aracı çöküşünde kuyruktan buruna yükTransferini azaltmak

---

## 3. Transom (Kuyruk / Arkaplant)

Transom, fuselage kuyruk kısmındaki dik duvardır; thrusters montaj noktasıdır.

| Özellik | Değer | Not |
|---|---|---|
| Transom tipi | Açık transom | Thruster montajlı |
| Transom genişlik | ~0.40 m | |
| Transom yükseklik | ~0.40 m | Su hattından üstüne kadar |
| Transom kalınlığı | 4–6 mm | Thruster montajı için güçlü |
| Transom malzeme | Kompozit veya alüminyum | Deniz suyuna dayanıklı |
| Thruster montaj noktası | Transom üzerinde, her taraf 1 adet | Azimuth thrusters |
| Transom açıtı | ~90° (dikey) | Hibrit AUV için standart |

---

## 4. Appendages (Eklenti Parçaları)

| Appendage | Yer | Derinlik eklemesi | Açıklama |
|---|---|---|---|
| Transducer pod | Fuselage altı, orta kısım | +0.05 m | Su derinliği ölçümü |
| Transducer fairing | Transducer çevresi | Akismodynamik | Sulama direncini azaltır |
| Keel shoe | Kiel uçları | +0.02 m | Kum / deniz tabanına karşı |

**Toplam appendage draft:** ~0.25 m (0.20 m fuselage + ~0.05 m transducer)

---

## 5. Su / Hava Sızdırmazlık Detayları

| Bileşen | Sızdırmazlık Yöntemi | Not |
|---|---|---|
| Fuselage plating joints | Kaynaklı ya da civatalı (welded) | Karbon tekstilli kompozit için yapıştırmalı kaynak |
| Frame-plating bağlantı | Kaynak veya civatalı | Hava sızdırmazlığı kritik |
| Kiel-fuselage bağlantı | Kaynaklı, sızdırmazlık mastiksiyle | En alt nokta, en kritik |
| Bulkhead-fuselage bağlantı | Kaynaklı veya civatalı | Deck kenarı |
| Transom-fuselage bağlantı | Kaynaklı, gasket ile | Thruster montajı nedeniyle yüksek stres |
| Açık bağlantılar (kablolar, borular, antenler) | Gland / stuffing box ile | Hava sızdırmazlığı için |

---

## 6. Montaj Sırası (Önerilen)

1. **Kiel monte edilir** (ana merkez çizgi)
2. **Frame ler monte edilir** (F-0'dan F-10'a, her fuselage için)
3. **Alt fuselage plating** (keelden WL3'e kadar) monte edilir
4. **Yan fuselage plating** (WL3'ten WL4'e kadar) monte edilir
5. **Deck plating** monte edilir
6. **Bulkheadler** monte edilir
7. **Transom** monte edilir ve thrusters yerleştirilir
8. **Internal bulkheads ve stiffenerler** monte edilir
9. **Su sızdırmazlık testi** yapılır (fuselage suya indirilmeden önce)

---

## 7. Kullanım

Bu dosya şu amaçlar için kullanılabilir:

1. **Fuselage inşaat kılavuzu:** Kiel, frame, plating ve transom montaj sırası için referans.
2. **Malzeme tahmini:** Kiel, transom, bulwark ve plating miktarı hesaplanır.
3. **Hava sızdırmazlık planı:** Hangi bağlantıların nasıl kapatılacağına dair rehber.
4. **Mühendislik onası:** Yapısal integrite ve hava sızdırmazlık onayı için temel.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için deniz aracı mühendisi onaması ve yapısal analiz (FEA) gerekir.
- Hava sızdırmazlık testi ve deniz deneyi gerekir.
- Gerçek deniz koşullarında stabilite kanıtı için deniz deneyi gerekir.

---

**Sonraki adım:** `bom_readme.md` — Tam Bill of Materials (Proje 04).