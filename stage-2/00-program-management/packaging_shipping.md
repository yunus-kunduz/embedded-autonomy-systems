# Paketleme ve Nakliye Talimatları — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P0 — Program Management (Packaging & Shipping)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu talimatlar endüstriyel paketleme ve nakliye referansıdır. Fiziksel kargo için lojistik şirketi ve hava aracı mühendisi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 01 Autonomous Hybrid VTOL Aircraft'ın fabrika sonundan müşteri/işletme tesisine güvenli şekilde taşınması için gerekli paketleme ve nakliye prosedürünü tanımlar. Fabrika, bu depoya sadece bakarak ürünü paketleyip kargolayabilmelidir.

---

## 2. Paketleme Seviyeleri

| Seviye | İçerik | Açıklama |
|--------|--------|----------|
| **Birincil paketleme** | Parça bazlı (PCB, motor, sensör, bateria) | Anti-statik koruma,VPİ, silika jel |
| **İkincil paketleme** | Alt üs bazlı (gövde kısımı, propulsion, avionik) | Komşu korumalı kutu, şişme koruma |
| **Tersiyer paketleme** | Tam hava aracı (fuselage kanatlı) | Hava aracı özel kutu/çerçeve, ISPM-15 ahşap |

---

## 3. Parça Bazlı Paketleme Talimatları

| Parça / Alt Üs | Paketleme Metodu | Koruma | İşaretleme |
|----------------|------------------|--------|------------|
| PCB (5 adet) | Anti-statik torba + VPİ kutusu | ESD koruma, nem karşıtı | "ESD Hassas", "This Side Up" |
| BLDC motor (6 adet) | Korumalı kutu + şişme | Titreşim, atéme | "Fragile", "Keeping Dry" |
| LiPo batarya paketi | UN 38.3 onaylı batarya kutusu | Yangın koruma, sıcaklık kontrolü | "Lithium Battery", "Cargo Aircraft Only" (IATA) |
| ESC (6 adet) | Anti-statik torba + kutuy | ESD koruma | "ESD Hassas" |
| Propeller (6 adet) | Korumalı kutu | Atéme, kırılma | "Fragile" |
| Gövde parçaları (kompozit/alüminyum) | ISPM-15 ahşap kutu/çerçeve | Titreşim, hasta kırılma | "Heavy", "Forklift Here" |
| Konnektörler | Korumalı torba | Korosyon, atéme | "Waterproof Connectors" |
| Kablo setleri | Sarılmış + etiketli | Atéme, kopma | "Cable Set – Do Not Bend" |
| Sensörler (IMU, GNSS, Lidar, kamera) | Anti-statik + korumalı kutu | ESD, atéme, kırılma | "Fragile", "Precision Instrument" |

---

## 4. Nakliye Modu ve Kısıtlamalar

| Mod | Uygulama | Kısıtlama | Not |
|-----|----------|-----------|-----|
| Kara (tır) | Fabrika → tesis | Boy/ağırlık sınırı | En yaygın mod |
| Hava | Acil teslimat | LiPo batarya kısıtlaması (IATA) | Batarya ayrı gönderilmeli |
| Deniz | Büyük parti | Süre uzun, korrosyon riski | Kontrolü gerekli |

**LiPo batarya nakliyesi:** IATA DGR (Dangerous Goods Regulations) uygulanır. Batarya paketi %30 şarj seviyesinde nakledilir, UN 3480 / UN 3481 sınıflandırması, "Cargo Aircraft Only" işareti.

---

## 5. Paketleme Kontrol Listesi

| No | Kontrol | Kabul Kriteri | Durum |
|----|---------|---------------|-------|
| PK-01 | Tüm parçalar BOM ile eşleşiyor | Parça no, adet, seri no | ☐ |
| PK-02 | PCB'ler anti-statik korumalı | ESD torba + VPİ | ☐ |
| PK-03 | Batarya paketi UN 38.3 onaylı | LiPo güvenli paketleme | ☐ |
| PK-04 | Kırılgan parçalar şişme korumalı | Motor, propeller, sensörler | ☐ |
| PK-05 | Tüm kutular etiketli | Kaynak, hedef, içerik, ağırlık | ☐ |
| PK-06 | Hava aracı kutu ISPM-15 uygun | Ahşap kutu/çerçeve | ☐ |
| PK-07 | Ağırlık dağılımı denetlendi | Merkez ağırlığı merkezi | ☐ |
| PK-08 | Sızdırmazlık kapakları kapalı | Konnektör ve kablo girişleri | ☐ |
| PK-09 | Nakliye belgesi hazır | Fatură, paketleme listesi, CoC | ☐ |
| PK-10 | Sigorta belgesi hazır | Nakliye sigortası | ☐ |

---

## 6. Nakliye Sonrası İlk Kontroller (Teslim Noktasında)

| No | Kontrol | Yöntem | Kabul Kriteri |
|----|---------|--------|---------------|
| RS-01 | Paket hasar denetimi | Görsel | Kutu hasar yok |
| RS-02 | İçerik sayım kontrolü | Paketleme listesiyle karşılaştırma | Tüm parçalar var |
| RS-03 | Batarya şarj seviyesi | Batarya testeri | %30 (LiPo güvenli seviye) |
| RS-04 | PCB görsel denetimi | AOI / görsel | ESD hasarı yok |
| RS-05 | Kablo/connector denetimi | Görsel | Kablo kopması yok, konnektör bozuk değil |
| RS-06 | Montaj talimatları mevcut | Paket içinde | `assembly_sequence.md` mevcut |

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel paketleme ve nakliye için lojistik şirketi onayı gerekir.
- LiPo batarya nakliyesi için ulusal/uluslararası tehlikeli malzeme 규정leri uygulanır.
- Hava aracı mühendisi onayı gerekir.