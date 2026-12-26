# Konnektör ve Kablo Giriş Çıkış Hava Sızdırmazlığı — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Konnektör Hava Sızdırmazlık Genel Yaklaşımı

USV'deki tüm dış konnektörler hava aracı grade, hava geçirmez olmalıdır. Hava sızdırmazlık şu katmanlarla sağlanır:

- Konnektör gövdesi: Hava aracı grade alüminyum veya paslanmaz çelik
- Konnektör conta: O-ring, silikon conta
- Kablo giriş: Kablo gland (hava geçirmez)
- Pin izolasyonu: Hava aracı grade izolasyon malzemesi

---

## 2. Konnektör Tipleri ve IP Sınıfları

| Konnektör Türü | IP Sınıfı | Pin Sayısı | Kullanım Alanı |
|----------------|-----------|------------|----------------|
| Circular hava aracı (2-3 pin) | IP68 | 2-3 | Güç (48V DC), motor-enable |
| Circular hava aracı (4-8 pin) | IP67 | 4-8 | CAN-FD, UART, I2C |
| USB hava aracı | IP67 | 4 | Kamera |
| RJ45 hava aracı | IP67 | 8 | Ethernet (AIS/VHF, Shore) |
| RF hava aracı (SMA/N-type) | IP67 | 1-2 | GNSS, VHF anten |
| Direkt kablolama | IP68 | 1-2 | Motor-enable, Leak, Derinlik |

---

## 3. Konnektör Hava Sızdırmazlık Detayları

### Circular Hava Aracı Konnektörler

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / hava aracı alüminyum | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakır | Korozyon karşıtı, iyi iletkenlik |
| Conta tipi | O-ring, silikon conta | Hava sızdırmazlık |
| Conta malzemesi | NBR, Viton, EPDM | Hava koşularına dayanıklı |
| Kilitleme | Bayonet veya screw-lock | Titreşime karşı |
| Hava basınç dayanımı | 0.5 bar, 30 dakika | IP67 uygun |
| Pin sayısı | 2-17 pin | İşleve bağlı |

### USB Hava Aracı Konnektörler

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / hava aracı plastik | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakır | İyi iletkenlik |
| Conta tipi | O-ring, silikon conta | Hava sızdırmazlık |
| Kilitleme | Screw-lock | Titreşime karşı |
| Hava basınç dayanımı | 0.5 bar, 30 dakika | IP67 uygun |
| Pin sayısı | 4 pin | USB 2.0 |

### RJ45 Hava Aracı Konnektörler

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / hava aracı plastik | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakır | İyi iletkenlik |
| Conta tipi | O-ring, silikon conta | Hava sızdırmazlık |
| Kilitleme | Screw-lock veya push-pull | Titreşime karşı |
| Hava basınç dayanımı | 0.5 bar, 30 dakika | IP67 uygun |
| Pin sayısı | 8 pin | Ethernet 100 Mbps |

### RF Hava Aracı Konnektörler (SMA/N-type)

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gövde malzemesi | Paslanmaz çelik / metal | Korozyon karşıtı |
| Pin malzemesi | Paslanmaz çelik / bakır | İyi RF iletkenlik |
| Conta tipi | O-ring, silikon conta | Hava sızdırmazlık |
| Kilitleme | Screw-lock | Titreşime karşı |
| Hava basınç dayanımı | 0.5 bar, 30 dakika | IP67 uygun |
| Pin sayısı | 1-2 pin | RF (GNSS, VHF) |

---

## 4. Kablo Giriş Çıkış Hava Sızdırmazlığı (Kablo Gland)

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Gland tipi | Hava aracı grade, hava geçirmez | PG7, PG9, PG11, PG13.5 |
| Gland malzemesi | Nikelli messing, paslanmaz çelik | Korozyon karşıtı |
| Gland conta | NBR, silikon | Hava sızdırmazlık |
| Kablo çapı | 3-12 mm | Kabloya bağlı |
| Gland conta basıncı | 0.3-0.5 MPa | Hava basıncı karşıtı |
| Gland contası | Silikon conta | Ekstra hava sızdırmazlık |
| Kilitleme | Screw-lock | Titreşime karşı |

---

## 5. Konnektör Montaj Sırası (Hava Sızdırmazlık Odaklı)

| Adım | İşlem | Hava Sızdırmazlık Önlemi |
|------|-------|------------------------|
| 1 | Konnektör gövdesi monte edildi | Kaynak veya civata |
| 2 | Konnektör contası monte edildi | O-ring, silikon conta |
| 3 | Pinler monte edildi | Paslanmaz çelik / bakır pinler |
| 4 | Kablo gland monte edildi | Hava geçirmez gland |
| 5 | Kablo giriş yapıldı | Kablo gland ile sıkı |
| 6 | Kablo gland contası monte edildi | Silikon conta |
| 7 | Konnektör kilitlendi | Bayonet veya screw-lock |
| 8 | Hava sızdırmazlık testi yapıldı | Hava basınç testi, tüm noktalar |

---

## 6. Konnektör Hava Sızdırmazlık Testleri

| Test | Yöntem | Kabul Kriteri | Faz |
|------|--------|-------------|-----|
| Konnektör hava sızdırmazlığı | Hava basınç testi, 0.5 bar, 1 saat | Sızdırmazlık yok | P9 |
| Kablo gland testi | Hava basınç testi | Sızdırmazlık yok | P9 |
| Pin izolasyon testi | 500V megaohm metre | >10 MΩ | P9 |
| Konnektör titreşim testi | Gerçek uçuş koşullarında | Bağlantı bozulması yok | P9 |

---

## 7. Kritik Konnektör Hava Sızdırmazlık Noktaları

| Nokta | Risk | Önleme Yöntemi |
|-------|------|----------------|
| Kablo gland | Hava giriş yolu | Hava aracı gland + conta |
| Konnektör contası | Hava giriş yolu | O-ring + silikon konta |
| Pin izolasyon | Kısa devre | Hava aracı grade izolasyon malzemesi |
| Konnektör kilidi | Bağlantı kopması | Bayonet veya screw-lock |
| Kablo kopma | Hava giriş yolu | Kablo gland + contası |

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
- Fiziksel inşaat için hava aracı mühendisi ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında konnektör dayanım kanıtı için uçuş deneyi gerekir.

---

**Sonraki adım:** `camlama_testi.md` — Hava sızdırmazlık ve camlama testleri.