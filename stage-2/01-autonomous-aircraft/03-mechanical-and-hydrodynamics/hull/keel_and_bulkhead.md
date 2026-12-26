# Fuselage Keel, Bulkhead and Transom — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (Aircraft Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Fuselage Keel (Kılıç)

Keel, fuselage alt merkez hattıdır; inşaatın ana referans hattıdır.

| Özellik | Değer | Not |
|---|---|---|
| Keel tipi | Flat plate keel (düz kılıç) | Hibrit VTOL fuselage için basit ve sağlam |
| Keel genişliği | ~0.10 m | Merkez hattında |
| Keel kalınlığı | 3–5 mm | Karbon tekstilli kompozit veya alüminyum |
| Keel yüksekliği (Z) | 0.00 m (referans) | Fuselage orta yüksekliği referansı |
| Keel uzunluğu | Tam LOA (2.50 m) | S0'dan S10'a kadar |
| Keel proteksiyon | Keel shoe / wear strip | İniş / kalkma sırasında zemin temasına karşı |

**Keel noktaları (her station için):**
- S0: X=0.00, Y=0.00, Z=0.00 (burun kılıcı)
- S5: X=1.25, Y=0.00, Z=0.00 (midship kılıcı)
- S10: X=2.50, Y=0.00, Z=0.00 (kuyruk kılıcı)

---

## 2. Fuselage Bulkhead (İç Bölme Duvarı)

Bulkhead, fuselage içindeki bölme duvarıdır; yapısal bütünlük ve bölmeleme sağlar.

| Bulkhead | Yer | Açıklama |
|---|---|---|
| Bulkhead-1 | S1–S2 | Burun bölümü iç bölme (payload bayı / sensör kümesi) |
| Bulkhead-2 | S4–S5 | Midship iç bölme (avionik / batarya / işlemci birimi) |
| Bulkhead-3 | S8–S9 | Kuyruk bölümü iç bölme (VTOL motorlar / transition mekanizması) |

**Bulkhead amacı:**
- Fuselage yapısal bütünlüğünü korumak
- Farklı bölümleri ayırmak (payload, avionik, motor)
- Yük dağınığını düzenlemek
- Hava aracı çöküşünde kuyruktan buruna yükTransferini azaltmak

---

## 3. Transom (Kuyruk / Arkaplant)

Transom, fuselage kuyruk kısmındaki dik duvardır; VTOL motorlar ve transition mekanizması monte edilir.

| Özellik | Değer | Not |
|---|---|---|
| Transom tipi | Açık transom | VTOL motorları ve transition mekanizması monte edilir |
| Transom genişlik | ~0.45 m | |
| Transom yükseklik | ~0.60 m | Su hattından üstüne kadar |
| Transom kalınlığı | 4–6 mm | Thruster montajı için güçlü olmalı |
| Transom malzeme | Kompozit veya alüminyum | Hava ortamına dayanıklı |
| Thruster montaj noktası | Transom üzerinde, her taraf 1 adet | VTOL azimuth thrusters |
| Transom açıtı | ~90° (dikey) | Hibrit VTOL için standart |

---

## 4. Appendages (Eklenti Parçaları)

| Appendage | Yer | Etki | Açıklama |
|---|---|---|---|
| Kanat kökü (wing root) | Fuselage yanları | ~0.275 m her taraf | Kanat-gövde geçişi |
| VTOL motor pod | Kuyruk yanları | ~0.15 m her taraf | Düşey kalkma / iniş motorları |
| Tail fin (dikey kuyruk kanadı) | Kuyruk üstü | ~0.30 m | Yön stabilizedasyonu |
| Horizontal stabilizer (yatay kuyruk kanadı) | Kuyruk altı | ~0.20 m | Pitch stabilizedasyonu |
| Antenna pod | Gövde üstü | ~0.10 m | GNSS / VHF / LTE anten |

**Toplam appendage etkisi:** ~0.30 m (kanat kökü + VTOL motor pod)

---

## 5. Su / Hava Sızdırmazlık Detayları (Weatherproofing)

| Bileşen | Sızdırmazlık Yöntemi | Not |
|---|---|---|
| Fuselage plating joints | Kaynaklı ya da civatalı (riveted) | Karbon tekstilli kompozit için yapıştırmalı kaynak |
| Frame-plating bağlantı | Kaynak veya civatalı | Hava sızdırmazlığı kritik |
| Keel-hull bağlantı | Kaynaklı, sızdırmazlık mastiksiyle | En alt nokta, en kritik |
| Bulwark-deck bağlantı | Kaynaklı veya civatalı | Deck kenarı |
| Transom-hull bağlantı | Kaynaklı, gasket ile | Thruster montajı nedeniyle yüksek stres |
| Açık bağlantılar (kablolar, borular, antenler) | Gland / stuffing box ile | Hava sızdırmazlığı için |

---

## 6. Montaj Sırası (Önerilen)

1. **Kiel (fuselage keel) monte edilir** (ana merkez çizgi)
2. **Frame ler monte edilir** (F-0'dan F-10'a)
3. **Alt fuselage plating** (keelden WL4'e kadar) monte edilir
4. **Yan fuselage plating** (WL4'ten WL0'a kadar) monte edilir
5. **Deck plating** monte edilir
6. **Bulkheadler** monte edilir
7. **Transom** monte edilir ve VTOL motorları yerleştirilir
8. **Kanat ribleri ve wing sparları** monte edilir
9. **Wing skin** monte edilir
10. **Hava sızdırmazlık testi** yapılır (hava aracı montajından önce)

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
- Fiziksel inşaat için hava aracı mühendisi onaması ve yapısal analiz (FEA) gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında stabilite ve denetim kanıtı için uçuş deneyi gerekir.
- Sivil hava trajikt kısıtlamaları (UAV/UAS regulations) uygulanır.

---

**Sonraki adım:** `bom_readme.md` — Tam Bill of Materials (Proje 01).