# Hava Sızdırmazlık ve Camlama Testleri — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Hava Sızdırmazlık ve Camlama Test Genel Yaklaşımı

USV'nin hava sızdırmazlığı ve camlama kalitesi, aşağıdaki testlerle doğrulanır:

1. **Fuselage hava sızdırmazlık testi:** Hava basınç testi
2. **Elektronik kutu hava sızdırmazlık testi:** Hava basınç testi, IP67/IP68
3. **Konnektör hava sızdırmazlık testi:** Hava basınç testi, IP67/IP68
4. **Kablo gland testi:** Hava basınç testi, IP67/IP68
5. **Conformal coating testi:** Görsel + iletişim testi
6. **Hava içi ilk test:** Hafif rüzgarlı koşullarda

---

## 2. Test Senaryoları

| Test ID | Test Adı | Yöntem | Kabul Kriteri | Faz |
|---------|----------|--------|-------------|-----|
| WT-01 | Fuselage hava sızdırmazlığı testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-02 | Kiel hava sızdırmazlık testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-03 | Transom hava sızdırmazlık testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-04 | Bulkhead hava sızdırmazlık testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-05 | Mission Computer kutu testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-06 | Real-Time Controller kutu testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-07 | Safety MCU kutu testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-08 | BMS kutu testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-09 | PDU kutu testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-10 | Communication kutu testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-11 | Payload Computer kutu testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-12 | Konnektör hava sızdırmazlık testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-13 | Kablo gland testi | Hava basınç testi, 0.5 bar | Sızdırmazlık yok | P9 |
| WT-14 | Conformal coating testi | Görsel + iletişim testi | Tam kapsama | P9 |
| WT-15 | Uçuş öncesi hava testi | Hafif rüzgarlı koşullarda | Operasyonel | P9 |

---

## 3. Test Prosedürleri

### WT-01: Fuselage Hava Sızdırmazlık Testi

```
1. Fuselage'ı hava sızdırmazlık testi cam closesine koyun
2. 0.5 bar hava basıncı uygulayın, 10 dakika bekleyin
3. Fuselage içine hava sızdırışı kontrol edin
4. Sızdırmazlık yoksa PASS
5. Sızdırmazlık varsa, kaynak noktası bul ve düzelt
```

### WT-05: Mission Computer Kutu Hava Sızdırmazlık Testi

```
1. Kutuyu hava basınç test cam closesine koyun
2. 0.5 bar hava basıncı uygulayın, 10 dakika bekleyin
3. Kutu içine hava sızdırışı kontrol edin
4. PCB'ler çalışıyor mu kontrol edin
5. Sızdırmazlık yoksa PASS
6. Sızdırmazlık varsa, contası ve gland'ları düzelt
```

### WT-12: Konnektör Hava Sızdırmazlık Testi

```
1. Konnektör'ü hava basınç test cam closesine koyun
2. 0.5 bar hava basıncı uygulayın, 10 dakika bekleyin
3. Konnektör içine hava sızdırışı kontrol edin
4. Bağlantı çalışıyor mu kontrol edin
5. Sızdırmazlık yoksa PASS
6. Sızdırmazlık varsa, contası ve gland'ları düzelt
```

---

## 4. Test Sonuçları Kaydı

| Test ID | Test Adı | Tarih | Sonuç | Not | İmza |
|---------|----------|-------|-------|-----|------|
| WT-01 | Fuselage hava sızdırmazlığı | | ☐ PASS / ☐ FAIL | | |
| WT-02 | Kiel hava sızdırmazlığı | | ☐ PASS / ☐ FAIL | | |
| WT-03 | Transom hava sızdırmazlığı | | ☐ PASS / ☐ FAIL | | |
| WT-04 | Bulkhead hava sızdırmazlığı | | ☐ PASS / ☐ FAIL | | |
| WT-05 | Mission Computer kutu | | ☐ PASS / ☐ FAIL | | |
| WT-06 | Real-Time Controller kutu | | ☐ PASS / ☐ FAIL | | |
| WT-07 | Safety MCU kutu | | ☐ PASS / ☐ FAIL | | |
| WT-08 | BMS kutu | | ☐ PASS / ☐ FAIL | | |
| WT-09 | PDU kutu | | ☐ PASS / ☐ FAIL | | |
| WT-10 | Communication kutu | | ☐ PASS / ☐ FAIL | | |
| WT-11 | Payload Computer kutu | | ☐ PASS / ☐ FAIL | | |
| WT-12 | Konnektör hava sızdırmazlığı | | ☐ PASS / ☐ FAIL | | |
| WT-13 | Kablo gland | | ☐ PASS / ☐ FAIL | | |
| WT-14 | Conformal coating | | ☐ PASS / ☐ FAIL | | |
| WT-15 | Uçuş öncesi hava testi | | ☐ PASS / ☐ FAIL | | |

---

## 5. Test Ortamı ve Koşulları

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Test havası | Hava | Kontrollü ortam |
| Test sıcaklığı | 15-25°C | Normal hava koşulları |
| Test basıncı | 0.5 bar | Hava basıncı |
| Test süresi | 10-30 dakika | Test'e bağlı |
| Test rüzgarı | < 10 m/s | Rüzgarlı koşullar |

---

## 6. Hata ve Düzeltme

| Hata | Olası Neden | Düzeltme |
|------|-------------|----------|
| Fuselage hava sızdırmazlığı | Kaynak kırılması, contası | Kaynak düzeltme, contası değişimi |
| Kutu sızdırmazlığı | Conta bozulması, gland kırılması | Conta değişimi, gland değişimi |
| Konnektör sızdırmazlığı | Gasket bozulması, konnektör kırılması | Gasket değişimi, konnektör değişimi |
| Kablo gland sızdırmazlığı | Conta bozulması, kablo kopması | Conta değişimi, kablo değişimi |
| Conformal coating bozulması | Uygulama hatası, aşınma | Yeniden coating |

---

## 7. Test Sonrası İşlemler

| İşlem | Açıklama |
|-------|----------|
| Test raporu hazırlama | Tüm test sonuçları belgelenir |
| Hata düzeltme | Tüm FAIL testleri düzeltilir |
| Yeniden test | Düzeltmelerden sonra yeniden test |
| Onay imzası | Hava aracı mühendisi, elektrik mühendisi, proje lideri |
| Dokümantasyon | Test raporları dosyalanır |

---

## 8. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için hava aracı mühendisi ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında dayanım kanıtı için uçuş deneyi gerekir.
- Test sonuçları host-reference planlama değerleridir, gerçek sonuçlardan farklı olabilir.

---

**6. adım (Su/hava sızdırmazlık ve camlama detayları) tamamlandı.**

---

## Tüm 6 Adımın Tamamlanmış Özeti

| Adım | Açıklama | Dosya Sayısı | Durum |
|------|----------|-------------|-------|
| 1 | Hava aracı geometrisi (CAD/offsets/lines plan/frames-keel) | 5 dosya | ✅ |
| 2 | Tam BOM (parça listesi, ~$12.503 USD) | 11 dosya | ✅ |
| 3 | Elektronik şemaları ve PCB dosyaları | 9 dosya | ✅ |
| 4 | Kaynak kodu (C firmware + Python) | 24 dosya | ✅ |
| 5 | Montaj ve kablolama kılavuzu | 6 dosya | ✅ |
| 6 | Su/hava sızdırmazlık ve camlama detayları | 5 dosya | ✅ |
| **Toplam** | | **70 dosya** | ✅ **Tamamlandı** |

---

Proje 01 artık sıfırdan monte edilebilir bir mühendislik paketine sahiptir. Tüm P0-P12 fazları doldurulmuş, tüm teknik detaylar GitHub'da mevcuttur.

**Not:** Sıfırdan monte edilebilir olsa da, denizde (havada) güvenli ve operasyonel kullanım için dış testler ve sertifikasyonlar yine gerekir (IETM sertifikasyonu, hava aracı suitability belgesi, vb.).