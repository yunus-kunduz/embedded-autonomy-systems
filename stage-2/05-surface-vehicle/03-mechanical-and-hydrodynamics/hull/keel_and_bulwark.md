# Keel, Bulwark and Transom — Proje 05 USV Catamaran

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics  
**Durum:** Tasarım (host-reference / plans only)  
**Tarih:** 26 Aralık 2026

---

## 1. Keel (Kiel)

Keel, hullün alt merkez hattıdır; denize temas eden ilk ve en kritik noktadır.

| Özellik | Değer | Not |
|---|---|---|
| Keel tipi | Flat plate keel (düz kiel) | Catamaran hull için basit ve sağlam |
| Keel genişliği | ~0.10 m | Merkez hattında |
| Keel kalınlığı | 6–10 mm | 5083 aluminium veya kompozit |
| Keel derinliği (Z) | 0.00 m (referans) | Su hattından ölçülmez, hull en alt noktası |
| Keel uzunluğu | Tam LOA (3.50 m) | S0'dan S10'a kadar |
| Keel proteksiyon | Keel shoe / wear strip | Kum, taş, deniz tabanına karşı |

**Keel noktaları (her station için):**
- S0: X=0.00, Y=0.00, Z=0.00 (bow keel)
- S5: X=1.75, Y=0.00, Z=0.00 (midship keel)
- S10: X=3.50, Y=0.00, Z=0.00 (stern keel)

---

## 2. Bulwark (Deck Kenar Koruma Duvarı)

Bulwark, deck kenarında denize düşmeyi engelleyen ve bölgeyi kaplayan duvar çevresidir.

| Özellik | Değer | Not |
|---|---|---|
| Bulwark yüksekliği | ~0.30 m | Deck deniz seviyesinden üzerindedir |
| Bulwark malzemesi | Kompozit veya aluminium | Deck ile aynı malzeme önerilir |
| Bulwark kalınlığı | 3–5 mm | Hafif ama dayanıklı |
| Bulwark konumu | Tüm deck çevresi | Ön, yan ve pop |
| Bulwark aralıkları | Her frame'de desteklenir | F-0'dan F-10'a kadar |

**Bulwark amacı:**
- Personel ve payload'ın denize düşmesini engellemek
- Deck üzerindeki ekipmanları korumak
- Deniz fırtınasında dalga geçmesini azaltmak

---

## 3. Transom (Pop / Arkaplant)

Transom, geminin pop kısmındaki dik duvardır; thrusters ve rudder montaj noktasıdır.

| Özellik | Değer | Not |
|---|---|---|
| Transom tipi | Açık transom (thruster montajlı) | Azimuth thrusters monte edilir |
| Transom genişlik (tek hull) | ~0.45 m | |
| Transom yükseklik | ~0.60 m | Su hattından üstüne kadar |
| Transom kalınlık | 8–12 mm | Thruster montajı için güçlü olmalı |
| Transom malzeme | Kompozit veya aluminium | Deniz suyuna dayanıklı |
| Thruster montaj noktası | Transom üzerinde, her hull için 1 adet | Azimuth thruster |
| Transom açıtı | ~90° (dikey) | Semi-displacement için standart |

---

## 4. Appendages (Eklenti Parçaları)

| Appendage | Yer | Derinlik eklemesi | Açıklama |
|---|---|---|---|
| Echosounder transducer pod | Hull altı, orta kısım | +0.20 m | Su derinliği ölçümü |
| Transducer fairing | Transducer çevresi | Akismodynamik | Sulama direncini azaltır |
| Keel shoe | Keel uçları | +0.02 m | Kum/taş koruması |

**Toplam appendage draft:** ~0.55 m (0.35 m hull + ~0.20 m transducer)

---

## 5. Su Geçirmezlik / Sızdırmazlık Detayları

| Bileşen | Sızdırmazlık Yöntemi | Not |
|---|---|---|
| Hull plating joints | Rivatli ya da kaynaşık (welded) | 5083 aluminium için TIG/MIG kaynak |
| Frame-plating bağlantı | Kaynak veya civatalı | Su sızdırmazlığı kritik |
| Keel-hull bağlantı | Kaynaklı, sızdırmazlık mastiksiyle | En alt nokta, en kritik |
| Bulwark-deck bağlantı | Kaynaklı veya civatalı | Deck kenarı |
| Transom-hull bağlantı | Kaynaklı, gasket ile | Thruster montajı nedeniyle yüksek stres |
| Açık bağlantılar (kablolar, borular) | Gland / stuffing box ile | Su geçirmezlik için |

---

## 6. Montaj Sırası (Önerilen)

1. **Keel monte edilir** (ana merkez çizgi)
2. **Frame ler monte edilir** (F-0'dan F-10'a, her hull için)
3. **Alt hull plating** (keelden WL3'e kadar) monte edilir
4. **Yan hull plating** (WL3'ten WL4'e kadar) monte edilir
5. **Deck plating** monte edilir
6. **Bulwark** monte edilir
7. **Transom** monte edilir ve thrusters yerleştirilir
8. **Internal bulkheads ve stiffenerler** monte edilir
9. **Su sızdırmazlık testi** yapılır (hull suya indirilmeden önce)

---

## 7. Kullanım

Bu dosya şu amaçlar için kullanılabilir:

1. **Hull inşaat kılavuzu:** Kiel, frame, plating ve transom montaj sırası için referans.
2. **Malzeme tahmini:** Kiel, transom, bulwark ve plating miktarı hesaplanır.
3. **Su sızdırmazlık planı:** Hangi bağlantıların nasıl kapatılacağına dair rehber.
4. **Mühendislik onayı:** Yapısal integrite ve su sızdırmazlık onayı için temel.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için marine mühenisi onaması ve yapısal analiz (FEA) gerekir.
- Su sızdırmazlık testi ve deniz deneyi gerekir.
- Gerçek deniz koşullarında stabilite kanıtı için deniz deneyi gerekir.