# Elektronik Kutuları Hava Sızdırmazlığı — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Elektronik Kutusu Hava Sızdırmazlık Genel Yaklaşımı

USV'deki elektronik bileşenler (mission computer, real-time controller, safety MCU, BMS, PDU) IP67/IP68 kutu içinde korunur. Hava sızdırmazlık şu katmanlarla sağlanır:

1. **Kutu gövdesi:** Hava aracı grade alüminyum veya kompozit, IP67/IP68
2. **Kutu kapak contası:** O-ring, silikon conta
3. **Kablo giriş çıkış:** Kablo gland (hava geçirmez)
4. **PCB kaplaması:** Conformal coating (paralen/Kapton)
5. **Konnektörler:** Hava aracı grade, su / hava geçirmez

---

## 2. Kutular ve IP Sınıfları

| Kutusu | IP Sınıfı | Malzeme | Kalınlık | Konum |
|--------|-----------|---------|----------|-------|
| Mission Computer | IP67 | Alüminyum / kompozit | 3-5 mm | Üst deck altı |
| Real-Time Controller | IP67 | Alüminyum / kompozit | 3-5 mm | Gövde orta |
| Safety MCU | IP68 | Alüminyum / kompozit | 5-8 mm | Gövde merkezi, ayrı kutu |
| BMS | IP67 | Alüminyum / kompozit | 3-5 mm | Batarya paketi içinde |
| PDU | IP67 | Alüminyum / kompozit | 3-5 mm | Güç dağıtım birimi |
| Communication | IP67 | Alüminyum / kompozit | 3-5 mm | Gövde üstü, anten yakınında |
| Payload Computer | IP67 | Alüminyum / kompozit | 3-5 mm | Gövde üstü, payload bayı |

---

## 3. Kutu Kapak Hava Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Conta tipi | O-ring, silikon conta | Hava sızdırmazlık |
| Conta malzemesi | NBR, Viton, EPDM | Hava koşularına dayanıklı |
| Conta çapı | 3-5 mm | Kutu çapına bağlı |
| Konta metodu | Silikon konta | Ekstra hava sızdırmazlık |

---

## 4. Kablo Giriş Çıkış Hava Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Kablo gland tipi | Hava aracı grade, hava geçirmez | PG7, PG9, PG11, PG13.5 |
| Kablo gland malzemesi | Nikelli messing, paslanmaz çelik | Korozyon karşıtı |
| Kablo gland conta | NBR, silikon | Hava sızdırmazlık |
| Kablo çapı | 3-12 mm | Kabloya bağlı |
| Gland conta basıncı | 0.3-0.5 MPa | Hava basıncı karşıtı |
| Gland contası | Silikon conta | Ekstra hava sızdırmazlık |

---

## 5. PCB Hava Sızdırmazlığı (Conformal Coating)

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Coating tipi | Paralen (Parylene) / Kapton | Nem ve korozyon karşıtı |
| Coating kalınlığı | 25-50 µm | PCB bütünü |
| Coating metodu | Spray, dip, brush | Uygulama yöntemi |
| Coating renk | Şeffaf | Kontrol kolaylığı |
| Coating sıcaklık | -60°C ile +150°C | Hava koşulları |
| Coating iletkenlik | Yalıtıcı | Elektrik izolasyonu |

---

## 6. Konnektör Hava Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Konnektör tipi | Hava aracı grade, circular | IP67/IP68 |
| Konnektör conta | O-ring, silikon conta | Hava sızdırmazlık |
| Konnektör kilitleme | Bayonet veya screw-lock | Titreşime karşı |
| Konnektör malzemesi | Paslanmaz çelik / hava aracı alüminyum | Korozyon karşıtı |
| Konnektör pin sayısı | 2-17 pin | İşleve bağlı |
| Konnektör contası | Silikon conta | Ekstra hava sızdırmazlık |

---

## 7. Kutu Hava Sızdırmazlık Testleri

| Test | Yöntem | Kabul Kriteri | Faz |
|------|--------|-------------|-----|
| Kutu hava sızdırmazlığı | 1 m derinlik / hava basınç, 30 dakika | Sızdırmazlık yok | P9 |
| Kablo gland testi | Hava basınç testi | Sızdırmazlık yok | P9 |
| Konnektör testi | Hava basınç testi | Sızdırmazlık yok | P9 |
| Conformal coating testi | Görsel + iletişim testi | Tam kapsama | P9 |

---

## 8. Montaj Sırası (Elektronik Kutusu Hava Sızdırmazlığı Odaklı)

| Adım | İşlem | Hava Sızdırmazlık Önlemi |
|------|-------|------------------------|
| 1 | Kutu gövdesi monte edildi | Kaynak + civata |
| 2 | Kutu kapak contası monte edildi | O-ring, silikon conta |
| 3 | PCB monte edildi | Conformal coating öncesi |
| 4 | PCB conformal coating yapıldı | Paralen/Kapton |
| 5 | Kablo gland'lar monte edildi | Hava geçirmez gland |
| 6 | Konnektörler monte edildi | Hava aracı grade, su / hava geçirmez |
| 7 | Kutu kapak kapatıldı | Conta + civata |
| 8 | Hava sızdırmazlık testi yapıldı | Hava basınç testi, tüm noktalar |

---

## 9. Kritik Hava Sızdırmazlık Noktaları (Elektronik)

| Nokta | Risk | Önleme Yöntemi |
|-------|------|----------------|
| Kutu kapak contası | Hava giriş yolu | O-ring + silikon konta |
| Kablo gland | Hava giriş yolu | Hava aracı gland + conta |
| Konnektör | Hava giriş yolu | Hava aracı konnektör + conta |
| PCB kontak | Kısa devre | Conformal coating |
| Kablo giriş | Hava giriş yolu | Kablo gland + contası |

---

## 10. Bakım ve Kontrol

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Kutu konta kontrolü | Her 3 ayda bir | O-ring bozulması, contası |
| Konnektör kontrolü | Her 3 ayda bir | Gasket bozulması, korozyon |
| Kablo gland kontrolü | Her 3 ayda bir | Conta bozulması, kablo kopması |
| Conformal coating kontrolü | Her 1 yılda bir | PCB kaplama bozulması |
| Kutu şeffaflık kontrolü | Her 6 ayda bir | İç görünürlük, kondensasyon |

---

## 11. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için hava aracı mühendisi ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında elektronik dayanım kanıtı için uçuş deneyi gerekir.

---

**Sonraki adım:** `connector_watertightness.md` — Konnektör ve kablo giriş çıkış noktaları.