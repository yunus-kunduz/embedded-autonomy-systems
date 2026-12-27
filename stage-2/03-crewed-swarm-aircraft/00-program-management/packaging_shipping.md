# Paketleme ve Nakliye Talimatları — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P0 — Program Management (Packaging & Shipping)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu talimatlar endüstriyel paketleme ve nakliye referansıdır. Fiziksel kargo için lojistik şirketi ve hava aracı mühendisi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 03 Crewed Swarm Aircraft'ın fabrika sonundan müşteri/işletme tesisine güvenli şekilde taşınması için gerekli paketleme ve nakliye prosedürünü tanımlar. Fabrika, bu depoya sadece bakarak uçağı paketleyip kargolayabilmelidir.

---

## 2. Paketleme Seviyeleri

| Seviye | İçerik | Açıklama |
|--------|--------|----------|
| **Birincil paketleme** | Parça bazlı (PCB, motor, sensör, batarya, avionik) | Anti-statik koruma, VPİ, silika jel |
| **İkincil paketleme** | Alt üs bazlı (kanat, fuselage, propulsion, avionik tray) | Şişme korumalı kutu |
| **Tersiyer paketleme** | Tam uçak (26,000 kg MTOW, blended wing-body) | Hava aracı özel kutu/çerçeve, ISPM-15 ahşap |

---

## 3. Parça Bazlı Paketleme Talimatları

| Parça / Alt Üs | Paketleme Metodu | Koruma | İşaretleme |
|----------------|------------------|--------|------------|
| PCB (flight controller, mission computer, safety MCU, BMS, PDU, communication) | Anti-statik torba + VPİ kutusu | ESD koruma, nem karşıtı | "ESD Hassas", "This Side Up" |
| Turbofan motor (2 adet) | Korumalı kutu + şişme | Titreşim, atéme | "Fragile", "Heavy" |
| ISG 90 kW (2 adet) | Korumalı kutu + şişme | Titreşim, hasta kırılma | "Fragile", "Electrical" |
| AESA radar | Anti-statik + korumalı kutu | ESD, atéme, kırılma | "Fragile", "Precision Instrument", "Radar" |
| Li-ion batarya paketi (4,900 kg fuel equivalents) | UN 38.3 onaylı batarya kutusu | Yangın koruma, sıcaklık kontrolü | "Lithium Battery", "Cargo Aircraft Only" (IATA) |
| Emergency battery 6 kWh | UN onaylı batarya kutusu | Yangın koruma | "Lithium Battery" |
| CFRP kanat parçaları (rib, spar, skin) | Korumalı kutu | Atéme, delme | "Fragile", "Carbon Fibre" |
| 7075-T6 fuselage frame ve kirişler | ISPM-15 ahşap kutu/çerçeve | Titreşim, hasta kırılma | "Heavy", "Forklift Here" |
| Titanium/steel fittings | Korumalı kutu | Korosyon, atéme | "Heavy" |
| Konnektörler (marine/hava aracı grade) | Korumalı torba | Korosyon, atéme | "Waterproof Connectors" |
| Kablo setleri | Sarılmış + etiketli | Atéme, kopma | "Cable Set – Do Not Bend" |
| Sensörler (IMU, air data, visual, ranging, radar) | Anti-statik + korumalı kutu | ESD, atéme, kırılma | "Fragile", "Precision Instrument" |
| Cockpit kontrolleri (12 adet, critical physical) | Korumalı kutu | Atéme, kırılma | "Fragile", "Flight Critical" |

---

## 4. Nakliye Modu ve Kısıtlamalar

| Mod | Uygulama | Kısıtlama | Not |
|-----|----------|-----------|-----|
| Kara (tır) | Fabrika → tesis | Boy/ağırlık sınırı | En yaygın mod |
| Hava | Acil teslimat | LiPo/Li-ion batarya kısıtlaması (IATA) | Batarya ayrı gönderilmeli |
| Deniz | Büyük parti | Süre uzun, korrosyon riski | Kontrol gereklidir |

**Batarya nakliyesi:** IATA DGR uygulanır. Batarya paketi %30 şarj seviyesinde nakledilir, UN 3480 / UN 3481 sınıflandırması, "Cargo Aircraft Only" işareti.

---

## 5. Paketleme Kontrol Listesi

| No | Kontrol | Kabul Kriteri | Durum |
|----|---------|---------------|-------|
| PK-01 | Tüm parçalar BOM ile eşleşiyor | Parça no, adet, seri no | ☐ |
| PK-02 | PCB'ler anti-statik korumalı | ESD torba + VPİ | ☐ |
| PK-03 | Batarya paketleri UN 38.3 onaylı | Li-ion güvenli paketleme | ☐ |
| PK-04 | Kırılgan parçalar şişme korumalı | Motor, radar, sensörler, CFRP parçalar | ☐ |
| PK-05 | Tüm kutular etiketli | Kaynak, hedef, içerik, ağırlık | ☐ |
| PK-06 | Uçak kutu ISPM-15 uygun | Ahşap kutu/çerçeve | ☐ |
| PK-07 | Ağırlık dağılımı denetlendi | Merkez ağırlığı merkezi (CG 10.442 m) | ☐ |
| PK-08 | Sızdırmazlık kapakları kapalı | Konnektör ve kablo girişleri | ☐ |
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
- Hava aracı mühendisi onayı gerekir.