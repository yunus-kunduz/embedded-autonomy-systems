# Energy Budget Resolution — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P4 — Power and Energy (Design Resolution)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu enerji bütçesi çözümü endüstriyel imalat referansıdır. Fiziksel imalat için elektrik / deniz aracı mühendisi onayı gerekir.

---

## 1. Açık Kısıtlama: Counter-Current Energy

0.5 m/s baştaki akıda yaklaşık 2,475 Wh enerji gerekliyor ancak 48V 40 Ah paket (1,924 Wh) bunu karşılamıyor. Bu durum görev süresini ~3.1 saate düşürüyor (4 h hedef).

---

## 2. Karar: 40 Ah → 60 Ah Batarya Paketi Geçişi

| Parametre | Mevcut (40 Ah) | Yeni (60 Ah) | Not |
|-----------|---------------|--------------|-----|
| Paket kapasitesi | 40 Ah | 60 Ah | |
| Toplam enerji | 1,924 Wh | 2,886 Wh | |
| Kullanılabilir enerji (%85 DoD) | 1,635 Wh | 2,453 Wh | |
| %20 reserve çıkarıldıktan sonra | 1,308 Wh | 1,962 Wh | |
| Counter-current gereksinimi (0.5 m/s) | ~2,475 Wh | ~2,475 Wh | Aynı |
| Counter-current için yeterli mi? | ❌ Hayır | ❌ Henüz yetersiz | 2,475 > 1,962 |
| Nominal misyon (1.5 m/s) | ~4 h | ~6 h | Paket büyüdükçe |
| Ağırlık artışı | 5.3 kg | ~7.9 kg | +2.6 kg |
| Toplam kütçe etkisi | 62.234 kg (−2.234) | ~64.834 kg (−4.834) | LIM-MASS-01 ile birleşmeli |

### Seçilen Çözüm
- **Batarya paketi:** 48V 60 Ah Li-ion (1,924 Wh → 2,886 Wh)
- **Counter-current stratejisi:** Paket büyütülmesiyle birlikte görev planlamasında 0.5 m/s head current koşullarında misyon süresi 4 saatten ~3.5 saate düşürülmesi (operasyonel kısıtlama)
- **Alternatif:** Daha büyük paket (80 Ah) veya çift paket konfigürasyonu CDR'den sonra değerlendirilecek

---

## 3. Açık Eylemler (CDR'den Önce)

| ID | Eylem | Sorumlu | Not |
|----|-------|---------|-----|
| ENER-01 | 60 Ah paket için tedarikçi teklifi ve CoC | Tedarik zinciri | UN 38.3 sertifikatı gerekli |
| ENER-02 | Ağırlık artışının toplam kütçe bütçesine etkisinin yeniden hesaplanması | Sistem mühendisi | LIM-MASS-01 ile birleştirilmeli |
| ENER-03 | Counter-current misyon profili ve görev süresi sınırlaması | Operasyonel plan | 0.5 m/s akıda ~3.5 h hedefleniyor |

---

## 4. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| EB-01 | Paket kapasitesi | ≥ 60 Ah | Tedarikçi belgesi |
| EB-02 | Toplam enerji | ≥ 2,886 Wh | Hesaplama |
| EB-03 | Counter-current enerji yeterliliği | ≥ 2,475 Wh (60 Ah + görev planlaması) | Enerji bütçesi raporu |
| EB-04 | Toplam kütçe | 60 kg hedefi (LIM-MASS-01 ile birlikte) | Ağırlık testi |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için elektrik / deniz aracı mühendisi onayı gerekir.
- 60 Ah paket tedarikçi onayı ve UN 38.3 sertifikası gerekli.
- Counter-current energy tamamen çözülmemiştir; görev süresi kısıtlamasıyla beraber yönetilmeli.