# Fuselage Hava Sızdırmazlığı — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3-P9 (Mekanik, Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Fuselage Hava Sızdırmazlık Genel Yaklaşımı

Catamaran olmayan hibrit VTOL fuselage'un hava sızdırmazlığı, aşağıdaki bileşenlerin bütünlüğüne bağlıdır:

- Kiel (fuselage kılıcı)
- Fuselage plating (dış yüzey)
- Frame (kiriş) bağlantıları
- Transom (kuyruk duvarı)
- Bulkhead (iç bölme duvarı)
- Açık bağlantılar (kablolar, borular, sensörler, antenler)

---

## 2. Fuselage Kiel (Kılıç)

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Kiel tipi | Flat plate keel (düz kılınç) | Fuselage alt merkez hattı |
| Kiel genişliği | ~0.10 m | Merkez hattında |
| Kiel kalınlığı | 3-5 mm | Karbon tekstilli kompozit veya alüminyum |
| Kiel uzunluğu | Tam LOA (2.50 m) | S0'dan S10'a kadar |
| Kiel proteksiyon | Keel shoe / wear strip | İniş / kalkma sırasında zemin temasına karşı |

**Keil noktaları (her station için):**
- S0: X=0.00, Y=0.00, Z=0.00 (burun kılıcı)
- S5: X=1.25, Y=0.00, Z=0.00 (midship kılıcı)
- S10: X=2.50, Y=0.00, Z=0.00 (kuyruk kılıcı)

---

## 3. Fuselage Plating Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Plating malzemesi | Karbon tekstilli kompozit / alüminyum | Hava koşularına dayanıklı |
| Plating kalınlığı | 1.5-3 mm | Fuselage dış yüzeyi |
| Plating-body bağlantı | Kaynak (TIG/MIG) | Karbon tekstilli kompozit için |
| Plating-frame bağlantı | Kaynak veya civatalı | Hava sızdırmazlık kritik |
| Plating overlap | 10-15 mm | Katmanlı koruma |
| Hava sızdırmazlık metodu | Kaynak + conformal coating | İki katmanlı koruma |

---

## 4. Frame-Plating Bağlantısı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Frame aralığı | 0.25 m | Station aralığı ile aynı |
| Frame-plating bağlantı | Kaynak veya civatalı | Hava sızdırmazlık kritik |
| Frame sayısı | 11 adet/fuselage | S0'dan S10'a |
| Su sızdırmazlık metodu | Kaynak + gasket | İki katmanlı koruma |

---

## 5. Transom Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Transom tipi | Açık transom | VTOL motor montajlı |
| Transom genişlik | ~0.45 m | |
| Transom yükseklik | ~0.60 m | |
| Transom kalınlığı | 4-6 mm | Thruster montajı için güçlü |
| Transom malzeme | Kompozit veya alüminyum | Hava ortamına dayanıklı |
| Thruster montaj noktası | Transom üzerinde, her taraf 1 adet | VTOL azimuth thrusters |
| Transom açıtı | ~90° (dikey) | Hibrit VTOL için standart |

---

## 6. Bulkhead Su Sızdırmazlığı

| Bulkhead | Yer | Açıklama |
|---|---|---|
| Bulkhead-1 | S1–S2 | Burun bölümü iç bölme (payload bayı / sensör kümesi) |
| Bulkhead-2 | S4–S5 | Midship iç bölme (avionik / batarya / işlemci birimi) |
| Bulkhead-3 | S8–S9 | Kuyruk bölümü iç bölme (VTOL motorlar / transition mekanizması) |

**Bulkhead amacı:**
- Fuselage yapısal bütünlüğünü korumak
- Farklı bölümleri ayırmak (payload, avionik, motor)
- Yük dağınığını düzenlemek
- Hava aracı çöküşünde kuyruktan buruna yükTransferini azaltmak

---

## 7. Açık Bağlantı Hava Sızdırmazlığı (Kablolar, Borular, Sensörler)

| Bağlantı Türü | Hava Sızdırmazlık Metodu | Açıklama |
|---------------|--------------------------|----------|
| Kablo giriş çıkış | Kablo gland (hava geçirmez) | Tüm dış bağlantılar |
| Sensör giriş | Kablo gland + gasket | Tüm dış sensörler |
| Anten giriş | RF konnektör + gasket | GNSS, VHF antenleri |
| Boru giriş | Flans + gasket | Hava boruları |
| Thruster giriş | Flans + gasket + conta | Thruster montajı |

---

## 8. Hava Sızdırmazlık Testleri

| Test | Yöntem | Kabul Kriteri | Faz |
|------|--------|-------------|-----|
| Fuselage hava sızdırmazlığı | Havaya çıkarma (kontrollü) | Sızdırmazlık yok | P9 |
| Kiel hava sızdırmazlığı | Hava basınç testi | Sızdırmazlık yok | P9 |
| Transom hava sızdırmazlığı | Hava basınç testi | Sızdırmazlık yok | P9 |
| Bulkhead hava sızdırmazlığı | Hava basınç testi | Sızdırmazlık yok | P9 |
| Açık bağlantı testi | Hava basınç testi | Sızdırmazlık yok | P9 |
| Konnektör testi | Hava basınç testi | Sızdırmazlık yok | P9 |
| Kablo gland testi | Hava basınç testi | Sızdırmazlık yok | P9 |

---

## 9. Montaj Sırası (Hava Sızdırmazlık Odaklı)

| Adım | İşlem | Hava Sızdırmazlık Önlemi |
|------|-------|------------------------|
| 1 | Kiel monte edildi | Kaynak + mastik |
| 2 | Frame ler monte edildi | Kaynak + gasket |
| 3 | Alt fuselage plating monte edildi | Kaynak + conformal coating |
| 4 | Yan fuselage plating monte edildi | Kaynak + conformal coating |
| 5 | Deck plating monte edildi | Kaynak + conformal coating |
| 6 | Bulkheadler monte edildi | Kaynak + gasket |
| 7 | Transom monte edildi | Kaynak + gasket + konta |
| 8 | Kiel shoe monte edildi | Plastik / metal contalı |
| 9 | Açık bağlantılar monte edildi | Kablo gland + gasket |
| 10 | Hava sızdırmazlık testi yapıldı | Hava basınç testi, tüm noktalar |

---

## 10. Kritik Hava Sızdırmazlık Noktaları

| Nokta | Risk | Önleme Yöntemi |
|-------|------|----------------|
| Kiel-fuselage bağlantı | En alt nokta, en yüksek rüzgar / yağmur etkisi | Kaynak + mastik + kiel shoe |
| Transom-hull bağlantı | Thruster montajı nedeniyle yüksek stres | Kaynak + gasket + konta |
| Frame-plating bağlantı | Çoklu bağlantı noktası | Kaynak veya civatalı + gasket |
| Kablo giriş çıkış | Hava giriş yolu | Kablo gland + gasket |
| Anten giriş | RF giriş yolu | RF konnektör + gasket |
| Thruster giriş | Mekanik stres | Flans + gasket + conta |

---

## 11. Bakım ve Kontrol

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Fuselage hava sızdırmazlık kontrolü | Her 6 ayda bir | Hava basınç testi, görsel kontrol |
| Kiel koruma kontrolü | Her 6 ayda bir | Kiel shoe aşınması, kaynak bozulması |
| Transom koruma kontrolü | Her 6 ayda bir | Gasket bozulması, kaynak kırılma |
| Konnektör kontrolü | Her 3 ayda bir | Gasket bozulması, korozyon |
| Kablo gland kontrolü | Her 3 ayda bir | Conta bozulması, kablo kopması |
| Conformal coating kontrolü | Her 1 yılda bir | PCB kaplama bozulması |

---

## 12. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için hava aracı mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında dayanım kanıtı için uçuş deneyi gerekir.

---

**Sonraki adım:** `electronics_watertightness.md` — Elektronik kutuları (mission computer, flight controller, safety MCU, BMS, PDU).