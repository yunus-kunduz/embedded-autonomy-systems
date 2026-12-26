# Montaj ve Kablolama Kılavuzu — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu kılavuz fiziksel montaj adımlarını içerir; gerçek inşaat için hava aracı mühendisi ve elektrik mühendisi onayı gerekir. Sıfırdan monte etmek için bu kılavuzun yanında hull CAD, BOM ve PCB dosyaları gereklidir.

---

## 1. Kılavuz Yapısı

| Dosya | İçerik |
|---|---|
| `assembly_readme.md` | Bu dosya, genel açıklama |
| `assembly_sequence.md` | Montaj sırası (adım adım) |
| `cable_routing.md` | Kablo yollarını ve koruma |
| `connector_map.md` | Tüm konnektörlerin pin ve konum haritası |
| `assembly_checklist.md` | Montaj kontrol listesi (her adım için onay) |
| `safety_checks.md` | Montaj öncesi ve sonrası güvenlik kontrolleri |

---

## 2. Genel Montaj Mimarisi

```
USV Montaj Katmanları (en alttan üste):
┌─────────────────────────────────────────┐
│  Üst Deck (Kamera, Lidar, Sensörler)    │
├─────────────────────────────────────────┤
│  Mission Computer (Jetson/Raspberry Pi) │
├─────────────────────────────────────────┤
│  Real-Time Controller (STM32H743)       │
├─────────────────────────────────────────┤
│  Safety MCU (STM32L476/TMS570)          │
├─────────────────────────────────────────┤
│  BMS (Batarya Yönetim Sistemi)          │
├─────────────────────────────────────────┤
│  PDU (Güç Dağtım Birimi)                │
├─────────────────────────────────────────┤
│  LiPo 44.4V 50Ah Batarya Paketi         │
├─────────────────────────────────────────┤
│  Fuselage (Hibrit VTOL, 2.5m LOA)       │
└─────────────────────────────────────────┘
```

---

## 3. Ön Koşullar (Montaja Başlamadan Önce)

| Ön Koşul | Durum | Not |
|---|---|---|
| Gövde CAD/offsets dosyaları hazır | ✅ | `03-mechanical-and-hydrodynamics/hull/` |
| Tam BOM (parça listesi) hazır | ✅ | `03-mechanical-and-hydrodynamics/bom/` |
| PCB şemaları ve kablolama haritası hazır | ✅ | `05-embedded-control-and-avionics/pcb/` |
| Kaynak kodu (firmware + Python) hazır | ✅ | `05-embedded-control-and-avionics/`, `06-`, `07-`, `08-` |
| Hava aracı mühendisi onayı | ❌ | Dış yürütme gereklidir |
| Elektrik mühendisi onayı | ❌ | Dış yürütme gereklidir |

---

## 4. Montaj Öncesi Kontroller

| Kontrol | Açıklama |
|---|---|
| Tüm parçalar BOM ile eşleşiyor mu? | Parça no, adet, tedarikçi kontrolü |
| PCB'ler DRC'den geçti mi? | Design Rule Check yapıldı mı? |
| Kablo kalınlıkları akıma uygun mu? | 48V DC bus için 4 mm² minimum |
| Konnektörler hava / su geçirmez mi? | Marine grade, IP67/IP68 |
| Batarya hücreleri sınıflandırıldı mı? | OCV/DC IR eşleme |

---

**Sonraki adım:** `assembly_sequence.md` — Montaj sırası (adım adım).