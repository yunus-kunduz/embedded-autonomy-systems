# Gerber Dosyası Notları ve Üretim Talimatları — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control (Elektronik Şema/PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Gerber Dosyası Liste

| Dosya Türü | Uzantı | Açıklama |
|---|---|---|
| Copper top layer | .GTL | Üst katman bakır desenleri |
| Copper bottom layer | .GBL | Alt katman bakır desenleri |
| Solder mask top | .GTS | Üst katman lukenマスク |
| Solder mask bottom | .GBS | Alt katman lukenマスク |
| Silkscreen top | .GTO | Üst katman baskı |
| Silkscreen bottom | .GBO | Alt katman baskı |
| Drill holes | .TXT / .DRL | Delik koordinatları ve boyutları |
| Board outline | .GKO / .GM1 | PCB dış kontur |
| Assembly drawing | .PDF | Montaj çizimi (bileşen yerleşimi) |
| Bill of Materials | .CSV/.PDF | Bileşen listesi (BOM ile eşleşmeli) |

---

## 2. PCB Üretim Parametreleri

| Parametre | Değer | Not |
|---|---|---|
| PCB malzemesi | FR-4, hava aracı grade | Titreşim ve nem karşıtı |
| PCB kalınlığı | 1.6 mm (standart) | 2 katman PCB'ler için |
| Copper kalınlığı | 1 oz (35 µm) | Güç traces için 2 oz önerilir |
| Min. trace genişliği | 0.2 mm (sinyal), 1.0 mm (güç) | 48V bus için geniş trace |
| Min. trace aralığı | 0.2 mm | |
| Min. via boyutu | 0.3 mm delik, 0.6 mm pad | |
| Min. annular ring | 0.1 mm | |
| Surface finish | ENIG (Immersion Gold) | Hava / nem karşıtı, uzun ömürlü |
| Solder mask renk | Yeşil (standart) | |
| Silkscreen renk | Beyaz | |

---

## 3. PCB Üretim Akışı

```
1. Şema çizimi (KiCad/Eagle/Altium) ──►
2. PCB yerleşimi (layout) ─────────────►
3. Design Rule Check (DRC) ───────────►
4. Gerber dosyası üretimi ─────────────►
5. PCB üreteciye gönderimi ───────────►
6. PCB üretimi (fabrication) ─────────►
7. PCB montajı (assembly) ─────────────►
8. Test ve kalibrasyon ────────────────►
```

---

## 4. DRC (Design Rule Check) Kontrol Listesi

| Kontrol | Değer | Not |
|---|---|---|
| Min. trace genişlik kontrolü | 0.2 mm (sinyal), 1.0 mm (güç) | 48V bus için geniş trace |
| Min. trace aralığı | 0.2 mm | |
| Min. via boyut kontrolü | 0.3 mm delik | |
| Copper-küme aralığı | 0.3 mm | PCB kenarına |
| Drill delik aralığı | 0.25 mm | |
| Solder mask açığı | 0.05 mm | Pad üzerinden |
| Silkscreen-pad aralığı | 0.15 mm | Pad üzerine yazı yazılmasın |

---

## 5. Montaj Talimatları

| Adım | Açıklama | Not |
|---|---|---|
| 1 | PCB temizleme | İzolopropil alkol ile |
| 2 | Solder pas uygulanması | Bileşen pad'lerine |
| 3 | Bileşen monte etmesi | Pick-and-place veya el ile |
| 4 | Reflow soldering | 240-260°C (lead-free) |
| 5 | Conformal coating | Paralen/Kapton, hava / nem karşıtı |
| 6 | Görsel kontrol | AOG (Automated Optical Inspection) |
| 7 | Fonksiyonel test | Güç, iletişim, sensörler |
| 8 | Hava sızdırmazlık testi | IP67/IP68 kutu testi |

---

## 6. Üretici Seçimi Kriterleri

| Kriter | Değer | Not |
|---|---|---|
| PCB üreteci deneyimi | Hava aracı / marine deneyimli | |
| Gerber desteği | RS-274X, Gerber X2 | |
| Minimum sipariş | 1-5 adet (prototip) | |
| Üretim süresi | 1-2 hafta (prototip) | |
| Kalite sertifikası | ISO 9001, UL | |
| Fiyat teklifi | Gerber + BOM üzerinden | |

---

## 7. Kullanım

Bu notlar şu amaçlar için kullanılabilir:

1. **PCB üretim emri:** Üreticiye Gerber dosyaları ve bu talimatları göndermek için.
2. **Montaj kılavusu:** PCB monte işlemi için rehber.
3. **Kalite kontrol:** Üretilen PCB'nin standartlara uygunluğunu kontrol etmek için.
4. **Mühendislik onası:** Üretim öncesi son kontrol için temel.

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Gerber dosyaları şema çiziminden üretilmelidir; bu dosya sadece notlar içerir.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- Gerçek uçuş koşullarında elektronik dayanım kanıtı için test gerekir.