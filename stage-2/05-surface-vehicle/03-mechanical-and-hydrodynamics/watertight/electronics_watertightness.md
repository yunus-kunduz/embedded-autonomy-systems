# Elektronik Kutuları Su Sızdırmazlığı — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Elektronik Kutusu Su Sızdırmazlık Genel Yaklaşımı

USV'deki elektronik bileşenler (mission computer, real-time controller, safety MCU, BMS, PDU)IP67/IP68 kutu içinde korunur. Su sızdırmazlık şu katmanlarla sağlanır:

1. **Kutu gövdesi:** Marine grade alüminyum veya kompozit, IP67/IP68
2. **Kutu kapak contası:** O-ring, silikon conta
3. **Kablo giriş çıkış:** Kablo gland (su geçirmez)
4. **PCB kaplaması:** Conformal coating (paralen/Kapton)
5. **Konnektörler:** Marine grade, su geçirmez

---

## 2. Kutular ve IP Sınıfları

| Kutusu | IP Sınıfı | Malzeme | Kalınlık | Konum |
|--------|-----------|---------|----------|-------|
| Mission Computer | IP67 | Alüminyum / kompozit | 3-5 mm | Üst deck altı |
| Real-Time Controller | IP67 | Alüminyum / kompozit | 3-5 mm | Gövde orta |
| Safety MCU | IP68 | Alüminyum / kompozit | 5-8 mm | Gövde merkezi, ayrı kutu |
| BMS | IP67 | Alüminyum / kompozit | 3-5 mm | Batarya paketi içinde |
| PDU | IP67 | Alüminyum / kompozit | 3-5 mm | Güç dağıtım birimi |

---

## 3. Kutu Kapak Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Conta tipi | O-ring, silikon conta | Su geçirmezlik |
| Conta malzemesi | NBR, Viton, EPDM | Deniz suyuna dayanıklı |
| Conta çapı | 3-5 mm | Kutu çapına bağlı |
| Conta basıncı | 0.3-0.5 MPa | Su basıncı karşıtı |
| Konta metodu | Silikon konta | Ekstra su sızdırmazlık |
| Konta renk | Şeffaf / beyaz | Kontrol kolaylığı |

---

## 4. Kablo Giriş Çıkış Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Kablo gland tipi | Marine grade, su geçirmez | PG7, PG9, PG11, PG13.5 |
| Kablo gland malzemesi | Nikelli messing, paslanmaz çelik | Korozyon karşıtı |
| Kablo gland conta | NBR, silikon | Su geçirmezlik |
| Kablo çapı | 3-12 mm | Kabloya bağlı |
| Gland conta basıncı | 0.3-0.5 MPa | Su basıncı karşıtı |
| Gland contası | NBR, silikon | Ekstra su sızdırmazlık |

---

## 5. PCB Su Sızdırmazlığı (Conformal Coating)

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Coating tipi | Paralen (Parylene) / Kapton | Tuzlu su karşıtı |
| Coating kalınlığı | 25-50 µm | PCB bütünü |
| Coating metodu | Spray, dip, brush | Uygulama yöntemi |
| Coating renk | Şeffaf | Kontrol kolaylığı |
| Coating sıcaklık | -60°C ile +150°C | Deniz koşulları |
| Coating iletkenlik | Yalıtıcı | Elektrik izolasyonu |

---

## 6. Konnektör Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Konnektör tipi | Marine grade, circular | IP67/IP68 |
| Konnektör conta | O-ring, silikon | Su geçirmezlik |
| Konnektör kilitleme | Bayonet veya screw-lock | Titreşime karşı |
| Konnektör malzemesi | Paslanmaz çelik / marine alüminyum | Korozyon karşıtı |
| Konnektör pin sayısı | 2-17 pin | İşleve bağlı |
| Konnektör contası | Silikon conta | Ekstra su sızdırmazlık |

---

## 7. Kutu Su Sızdırmazlık Testleri

| Test | Yöntem | Kabul Kriteri | Faz |
|------|--------|-------------|-----|
| Kutu suya indirme | 1 m derinlik, 30 dakika | Sızdırmazlık yok | P9 |
| Kutu basınç testi | 0.5 bar, 1 saat | Sızdırmazlık yok | P9 |
| Kablo gland testi | Su basınç testi | Sızdırmazlık yok | P9 |
| Konnektör testi | Su basınç testi | Sızdırmazlık yok | P9 |
| Conformal coating testi | Görsel + iletişim testi | Tam kapsama | P9 |

---

## 8. Montaj Sırası (Elektronik Kutusu Su Sızdırmazlığı Odaklı)

| Adım | İşlem | Su Sızdırmazlık Önlemi |
|------|-------|----------------------|
| 1 | Kutu gövdesi monte edildi | Kaynak + civata |
| 2 | Kutu kapak contası monte edildi | O-ring, silikon conta |
| 3 | PCB monte edildi | Conformal coating öncesi |
| 4 | PCB conformal coating yapıldı | Paralen/Kapton |
| 5 | Kablo gland'lar monte edildi | Su geçirmez gland |
| 6 | Konnektörler monte edildi | Marine grade, su geçirmez |
| 7 | Kutu kapak kapatıldı | Conta + civata |
| 8 | Su sızdırmazlık testi yapıldı | Su basınç testi, tüm noktalar |

---

## 9. Kritik Su Sızdırmazlık Noktaları (Elektronik)

| Nokta | Risk | Önleme Yöntemi |
|-------|------|----------------|
| Kutu kapak contası | Su giriş yolu | O-ring + silikon konta |
| Kablo gland | Su giriş yolu | Marine grade gland + conta |
| Konnektör | Su giriş yolu | Marine grade konnektör + conta |
| PCB kontak | Kısa devre | Conformal coating |
| Kablo giriş | Su giriş yolu | Kablo gland + contası |

---

## 10. Bakım ve Kontrol

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Kutu contası kontrolü | Her 3 ayda bir | O-ring bozulması, contası |
| Konnektör kontrolü | Her 3 ayda bir | Gasket bozulması, korozyon |
| Kablo gland kontrolü | Her 3 ayda bir | Conta bozulması, kablo kopması |
| Conformal coating kontrolü | Her 1 yılda bir | PCB kaplama bozulması |
| Kutu şeffaflık kontrolü | Her 6 ayda bir | İç görünürlük, kondensasyon |

---

## 11. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için marine müheni ve elektrik mühendisi onayı gerekir.
- Su sızdırmazlık testi ve deniz deneyi gerekir.
- Gerçek deniz koşullarında elektronik dayanım kanıtı için deniz deneyi gerekir.

---

**Sonraki adım:** `connector_watertightness.md` — Konnektör ve kablo giriş çıkış noktaları.