# Konnektör ve Kablo Giriş Çıkış Su Sızdırmazlığı — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Konnektör Su Sızdırmazlık Genel Yaklaşımı

USV'deki tüm dış konnektörler marine grade, su geçirmez olmalıdır. Su sızdırmazlık şu katmanlarla sağlanır:

- Konnektör gövdesi: Marine grade alüminyum veya paslanmaz çelik
- Konnektör conta: O-ring, silikon conta
- Kablo giriş: Kablo gland (su geçirmez)
- Pin izolasyonu: Marine grade izolasyon malzemesi

---

## 2. Konnektör Tipleri ve IP Sınıfları

| Konnektör Türü | IP Sınıfı | Pin Sayısı | Kullanım Alanı |
|----------------|-----------|------------|----------------|
| Circular marine (2-3 pin) | IP68 | 2-3 | Güç (48V DC), motor-enable |
| Circular marine (4-8 pin) | IP67 | 4-8 | CAN-FD, UART, I2C |
| USB marine | IP67 | 4 | Kamera |
| RJ45 marine | IP67 | 8 | Ethernet (AIS/VHF, Shore) |
| RF marine (SMA/N-type) | IP67 | 1-2 | GNSS, VHF anten |
| Direct wiring | IP68 | 1-2 | Motor-enable, Leak, Derinlik |

---

## 3. Konnektör Su Sızdırmazlık Detayları

### Circular Marine Konnektörler

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / marine alüminyum | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakın | Korozyon karşıtı, iyi iletkenlik |
| Conta tipi | O-ring, silikon conta | Su geçirmezlik |
| Conta malzemesi | NBR, Viton, EPDM | Deniz suyuna dayanıklı |
| Kilitleme | Bayonet veya screw-lock | Titreşime karşı |
| Su basınç dayanımı | 1 bar, 1 saat | IP68 uygun |
| Pin sayısı | 2-17 pin | İşleve bağlı |

### USB Marine Konnektörler

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / marine plastik | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakın | İyi iletkenlik |
| Conta tipi | O-ring, silikon conta | Su geçirmezlik |
| Kilitleme | Screw-lock | Titreşime karşı |
| Su basınç dayanımı | 0.5 bar, 30 dakika | IP67 uygun |
| Pin sayısı | 4 pin | USB 2.0 |

### RJ45 Marine Konnektörler

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / marine plastik | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakın | İyi iletkenlik |
| Conta tipi | O-ring, silikon conta | Su geçirmezlik |
| Kilitleme | Screw-lock veya push-pull | Titreşime karşı |
| Su basınç dayanımı | 0.5 bar, 30 dakika | IP67 uygun |
| Pin sayısı | 8 pin | Ethernet 100 Mbps |

### RF Marine Konnektörler (SMA/N-type)

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / metal | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakın | İyi RF iletkenliği |
| Conta tipi | O-ring, silikon conta | Su geçirmezlik |
| Kilitleme | Screw-lock | Titreşime karşı |
| Su basınç dayanımı | 0.5 bar, 30 dakika | IP67 uygun |
| Pin sayısı | 1-2 pin | RF (GNSS, VHF) |

---

## 4. Kablo Giriş Çıkış Su Sızdırmazlığı (Kablo Gland)

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gland tipi | Marine grade, su geçirmez | PG7, PG9, PG11, PG13.5 |
| Gland malzemesi | Nikelli messing, paslanmaz çelik | Korozyon karşıtı |
| Gland conta | NBR, silikon | Su geçirmezlik |
| Kablo çapı | 3-12 mm | Kabloya bağlı |
| Gland conta basıncı | 0.3-0.5 MPa | Su basıncı karşıtı |
| Gland contası | Silikon conta | Ekstra su sızdırmazlık |
| Kilitleme | Screw-lock | Titreşime karşı |

---

## 5. Konnektör Montaj Sırası (Su Sızdırmazlık Odaklı)

| Adım | İşlem | Su Sızdırmazlık Önlemi |
|------|-------|----------------------|
| 1 | Konnektör gövdesi monte edildi | Kaynak veya civata |
| 2 | Konnektör contası monte edildi | O-ring, silikon conta |
| 3 | Pinler monte edildi | Paslanmaz çelik / bakın pinler |
| 4 | Kablo gland monte edildi | Su geçirmez gland |
| 5 | Kablo giriş yapıldı | Kablo gland ile sıkı |
| 6 | Kablo gland contası monte edildi | Silikon conta |
| 7 | Konnektör kilitlendi | Bayonet veya screw-lock |
| 8 | Su sızdırmazlık testi yapıldı | Su basınç testi, tüm noktalar |

---

## 6. Konnektör Su Sızdırmazlık Testleri

| Test | Yöntem | Kabul Kriteri | Faz |
|------|--------|-------------|-----|
| Konnektör suya indirme | 1 m derinlik, 30 dakika | Sızdırmazlık yok | P9 |
| Konnektör basınç testi | 0.5 bar, 1 saat | Sızdırmazlık yok | P9 |
| Kablo gland testi | Su basınç testi | Sızdırmazlık yok | P9 |
| Pin izolasyon testi | 500V megaohm metre | >10 MΩ | P9 |
| Konnektör titreşim testi | Gerçek deniz koşulları | Bağlantı bozulması yok | P9 |

---

## 7. Kritik Konnektör Su Sızdırmazlık Noktaları

| Nokta | Risk | Önleme Yöntemi |
|-------|------|----------------|
| Kablo gland | Su giriş yolu | Marine grade gland + conta |
| Konnektör conta | Su giriş yolu | O-ring + silikon konta |
| Pin izolasyon | Kısa devre | Marine grade izolasyon |
| Konnektör kilidi | Bağlantı kopması | Bayonet veya screw-lock |
| Kablo kopma | Su giriş yolu | Kablo gland + contası |

---

## 8. Bakım ve Kontrol

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Konnektör contası kontrolü | Her 3 ayda bir | Gasket bozulması, korozyon |
| Kablo gland kontrolü | Her 3 ayda bir | Conta bozulması, kablo kopması |
| Konnektör kilidi kontrolü | Her 6 ayda bir | Bayonet veya screw-lock sıkı mı? |
| Pin izolasyon kontrolü | Her 1 yılda bir | >10 MΩ izolasyon direnci |
| Konnektör korozyon kontrolü | Her 6 ayda bir | Paslanmaz çelik bozulması |

---

## 9. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için marine müheni ve elektrik mühendisi onayı gerekir.
- Su sızdırmazlık testi ve deniz deneyi gerekir.
- Gerçek deniz koşullarda konnektör dayanım kanıtı için deniz deneyi gerekir.

---

**Sonraki adım:** `camlama_testi.md` — Camlama ve su sızdırmazlık testleri.