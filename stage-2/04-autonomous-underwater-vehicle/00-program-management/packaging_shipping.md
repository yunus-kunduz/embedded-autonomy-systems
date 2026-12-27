# Paketleme ve Nakliye Talimatları — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P0 — Program Management (Packaging & Shipping)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu talimatlar endüstriyel paketleme ve nakliye referansıdır. Fiziksel kargo için lojistik şirketi ve deniz aracı mühendisi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 04 Autonomous Underwater Vehicle'ın fabrika sonundan müşteri/işletme tesisine güvenli şekilde taşınması için gerekli paketleme ve nakliye prosedürünü tanımlar. Fabrika, bu depoya sadece bakarak AUV'yi paketleyip kargolayabilmelidir.

---

## 2. Paketleme Seviyeleri

| Seviye | İçerik | Açıklama |
|--------|--------|----------|
| **Birincil paketleme** | Parça bazlı (PCB, thruster, sensör, batarya, penetrator) | Anti-statik koruma, VPİ, silika jel |
| **İkincil paketleme** | Alt üs bazlı (hull, thrusters, electronics tray, battery pack) | Şişme korumalı kutu |
| **Tersiyer paketleme** | Tam AUV (60 kg, 1.5–2.0 m length, 250–350 mm diameter) | Deniz aracı özel kutu/çerçeve, ISPM-15 ahşap |

---

## 3. Parça Bazlı Paketleme Talimatları

| Parça / Alt Üs | Paketleme Metodu | Koruma | İşaretleme |
|----------------|------------------|--------|------------|
| PCB (STM32H7 real-time, STM32G4 safety, mission computer) | Anti-statik torba + VPİ kutusu | ESD koruma, nem karşıtı | "ESD Hassas", "This Side Up" |
| 50 N-class thrusters (3 adet) | Korumalı kutu + şişme | Titreşim, atéme | "Fragile", "Keeping Dry" |
| ESC'ler (3 adet) | Anti-statik torba + kutuy | ESD koruma | "ESD Hassas" |
| 48V 40 Ah Li-ion batarya paketi | UN 38.3 onaylı batarya kutusu | Yangın koruma, sıcaklık kontrolü | "Lithium Battery", "Cargo Aircraft Only" (IATA) |
| BMS board | Anti-statik torba | ESD koruma | "ESD Hassas" |
| Pressure hull (Al 6061-T6, 10 mm) | ISPM-15 ahşap kutu/çerçeve | Titreşim, hasta kırılma | "Heavy", "Forklift Here", "Pressure Vessel" |
| End caps (hemispherical) | Korumalı kutu | Atéme, kırılma | "Fragile" |
| DVL, sonar, magnetometer, GNSS | Anti-statik + korumalı kutu | ESD, atéme, kırılma | "Fragile", "Precision Instrument" |
| Konnektörler (marine/IP68) | Korumalı torba | Korosyon, atéme | "Waterproof Connectors" |
| Kablo setleri | Sarılmış + etiketli | Atéme, kopma | "Cable Set – Do Not Bend" |
| Penetrator / kablo gland'lar | Korumalı torba | Sızdırmazlık | "Pressure Rated" |

---

## 4. Nakliye Modu ve Kısıtlamaları

| Mod | Uygulama | Kısıtlama | Not |
|-----|----------|-----------|-----|
| Kara (tır) | Fabrika → tesis | Boy/ağırlık sınırı | En yaygın mod |
| Hava | Acil teslimat | Li-ion batarya kısıtlaması (IATA) | Batarya ayrı gönderilmeli |
| Deniz | Büyük parti | Süre uzun, korrosyon riski | Kontrol gereklidir |

**Li-ion batarya nakliyesi:** IATA DGR uygulanır. Batarya paketi %30 şarj seviyesinde nakledilir, UN 3480 / UN 3481 sınıflandırması, "Cargo Aircraft Only" işareti.

---

## 5. Paketleme Kontrol Listesi

| No | Kontrol | Kabul Kriteri | Durum |
|----|---------|---------------|-------|
| PK-01 | Tüm parçalar BOM ile eşleşiyor | Parça no, adet, seri no | ☐ |
| PK-02 | PCB'ler anti-statik korumalı | ESD torba + VPİ | ☐ |
| PK-03 | Batarya paketi UN 38.3 onaylı | Li-ion güvenli paketleme | ☐ |
| PK-04 | Kırılgan parçalar şişme korumalı | Thruster, sensörler, end caps | ☐ |
| PK-05 | Tüm kutular etiketli | Kaynak, hedef, içerik, ağırlık | ☐ |
| PK-06 | AUV kutu ISPM-15 uygun | Ahşap kutu/çerçeve | ☐ |
| PK-07 | Ağırlık dağılımı denetlendi | Merkez ağırlığı merkezi | ☐ |
| PK-08 | Sızdırmazlık kapakları kapalı | Penetrator ve konnektör girişleri | ☐ |
| PK-09 | Nakliye belgesi hazır | Fatură, paketleme listesi, CoC | ☐ |
| PK-10 | Sigorta belgesi hazır | Nakliye sigortası | ☐ |

---

## 6. Nakliye Sonrası İlk Kontroller (Teslim Noktasında)

| No | Kontrol | Yöntem | Kabul Kriteri |
|----|---------|--------|---------------|
| RS-01 | Paket hasar denetimi | Görsel | Kutu hasar yok |
| RS-02 | İçerik sayım kontrolü | Paketleme listesiyle karşılaştırma | Tüm parçalar var |
| RS-03 | Batarya şarj seviyesi | Batarya testeri | %30 (Li-ion güvenli seviye) |
| RS-04 | PCB görsel denetimi | AOI / görsel | ESD hasarı yok |
| RS-05 | Kablo/connector denetimi | Görsel | Kablo kopması yok, konnektör bozuk değil |
| RS-06 | Montaj talimatları mevcut | Paket içinde | `assembly_sequence.md` mevcut |

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel paketleme ve nakliye için lojistik şirketi onayı gerekir.
- Li-ion batarya nakliyesi için ulusal/uluslararası tehlikeli malzeme 규정leri uygulanır.
- Deniz aracı mühendisi onayı gerekir.
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg); hull mimarisi revize edilmeli.