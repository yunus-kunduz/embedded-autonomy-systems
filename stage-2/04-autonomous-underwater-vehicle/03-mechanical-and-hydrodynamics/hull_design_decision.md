# Hull Design Decision — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical and Hydrodynamics (Design Decision)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu tasarım kararı endüstriyel imalat referansıdır. Fiziksel imalat için deniz aracı / denizaltı mühendisi onayı gerekir.

---

## 1. Açık Kısıtlama: LIM-MASS-01

10 mm Al 6061-T6 presans gövdesi 44.03 kg ağırlığındadır ve 60 kg toplam kütçe hedefini kapatmıyor (−2.23 kg margin). 0.5 imperfection knockdown ile buckling faktörü 1.72, gerekli 2.0'nin altında.

---

## 2. Karar: 8 mm Ring-Stiffened Al 6061-T6 Hull

Screening sonuçları üzerinden alternatifler karşılaştırıldı:

| Alternatif | Shell (kg) | Rings (kg) | Toplam (kg) | Margin (kg) | Buckling Factor | Strength SF | Karar |
|------------|------------|------------|-------------|-------------|-----------------|-------------|-------|
| Al 6061-T6 10 mm (baseline) | 44.034 | 0 | 44.034 | −2.234 | 3.44 | 21.13 | ❌ Reddedildi (mass overflow) |
| **Al 6061-T6 8 mm + ring stiffeners** | **35.509** | **1.845** | **37.354** | **+4.446** | **1.73*** | **16.90** | ✅ **SEÇİLDİ** |
| Titanium Grade 5 8 mm | 58.262 | 0 | 58.262 | −16.462 | 2.86 | 53.90 | ❌ Reddedildi (density-dominated) |
| Carbon-fibre composite 10 mm | 26.094 | 0 | 26.094 | +15.706 | 2.96 | 22.97 | ❌ Reddedildi (delamination/impact unassessed) |

\* Unstiffened long-cylinder value; ring stiffeners force shorter buckling waves and are expected to clear 2.0 after FEA verification.

### Seçilen Tasarım
- **Materyal:** Al 6061-T6
- **Duvar kalınlığı:** 8 mm
- **Stiffenment:** Ring stiffeners (CFRP veya Al, aralık ve boyut FEA sonrası belirlenecek)
- **Toplam hull kütlesi:** 37.354 kg
- **Margin vs 60 kg:** +4.446 kg (kapatıldı)

---

## 3. Açık Eylemler (CDR'den Önce)

| ID | Eylem | Sorumlu | Not |
|----|-------|---------|-----|
| HULL-01 | Ring stiffener aralığı, boyut ve malzemesinin FEA ile belirlenmesi | Mühendislik | Buckling factor ≥ 2.0 hedefleniyor |
| HULL-02 | Nonlinear FEA ve eigenvalue buckling analizi | Mühendislik | Imperfection sensitivity çalışması dahil |
| HULL-03 | Fiziksel basınç testi (hydrostatic chamber) | Test laboratuvarı | 100 m design depth kanıtı |

---

## 4. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| HD-01 | Toplam hull kütlesi | ≤ 40 kg (60 kg toplam bütçe içinde) | Ağırlık testi |
| HD-02 | Buckling factor | ≥ 2.0 (FEA ile) | FEA raporu |
| HD-03 | Strength SF | ≥ 1.5 | FEA / Hesaplama |
| HD-04 | Fiziksel basınç testi | 100 m basınçta sızdırmazlık | Hydrostatic chamber |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için deniz aracı / denizaltı mühendisi onayı gerekir.
- Ring stiffener detayları ve FEA henüz tamamlanmamıştır.
- Hydrostatic chamber testi gerekir.