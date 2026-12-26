# Hull Su Sızdırmazlığı — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3-P9 (Mekanik, Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Hull Su Sızdırmazlık Genel Yaklaşımı

Catamaran hull'un su sızdırmazlığı, aşağıdaki bileşenlerin bütünlüğüne bağlıdır:

- Kiel (keel)
- Hull plating (dış yüzey)
- Frame (kiriş) bağlantıları
- Transom (pop duvarı)
- Bulwark (deck kenar duvarı)
- Açık bağlantılar (kablolar, borular, sensörler)

---

## 2. Kiel Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Kiel tipi | Flat plate keel | Düz kiel, en kritik nokta |
| Kiel kalınlığı | 6-10 mm | 5083 aluminium veya kompozit |
| Kiel-hull bağlantı | Kaynaklı, sızdırmazlık mastigiyle | En alt nokta, en kritik |
| Kiel shoe | Plastik/metal | Kum, taş koruması |
| Su sızdırmazlık metodu | Kaynak + mastik | İki katmanlı koruma |

---

## 3. Hull Plating Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Plating malzemesi | 5083 aluminium / kompozit | Deniz suyuna dayanıklı |
| Plating kalınlığı | 3-5 mm | Hull dış yüzeyi |
| Plating-body bağlantı | Kaynak (TIG/MIG) | 5083 aluminium için |
| Plating-frame bağlantı | Kaynak veya civatalı | Su sızdırmazlık kritik |
| Plating overlap | 10-15 mm | Katmanlı koruma |
| Su sızdırmazlık metodu | Kaynak + conformal coating | İki katmanlı koruma |

---

## 4. Frame-Plating Bağlantısı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Frame-aralık | 0.35 m | Station aralığı ile aynı |
| Frame-plating bağlantı | Kaynak veya civatalı | Su sızdırmazlık kritik |
| Frame sayısı | 11 adet/hull | S0'dan S10'a |
| Su sızdırmazlık metodu | Kaynak + gasket | İki katmanlı koruma |

---

## 5. Transom Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Transom tipi | Açık transom | Thruster montajlı |
| Transom kalınlığı | 8-12 mm | Thruster montajı için güçlü |
| Transom-hull bağlantı | Kaynaklı, gasket ile | Thruster montajı nedeniyle yüksek stres |
| Transom kalınlığı | 8-12 mm | Kompozit veya aluminium |
| Su sızdırmazlık metodu | Kaynak + gasket + konta | İki katmanlı koruma |

---

## 6. Bulwark Su Sızdırmazlığı

| Özellik | Değer | Açıklama |
|---------|-------|----------|
| Bulwark yüksekliği | ~0.30 m | Deck deniz seviyesinden üzerindedir |
| Bulwark malzemesi | Kompozit veya aluminium | Deck ile aynı malzeme |
| Bulwark kalınlığı | 3-5 mm | Hafif ama dayanıklı |
| Bulwark-deck bağlantı | Kaynaklı veya civatalı | Deck kenarı |
| Su sızdırmazlık metodu | Kaynak + gasket | İki katmanlı koruma |

---

## 7. Açık Bağlantı Su Sızdırmazlığı (Kablolar, Borular, Sensörler)

| Bağlantı Türü | Su Sızdırmazlık Metodu | Açıklama |
|---------------|----------------------|----------|
| Kablo giriş çıkış | Kablo gland (su geçirmez) | Tüm dış bağlantılar |
| Sensör giriş | Kablo gland + gasket | Tüm dış sensörler |
| Anten giriş | RF konnektör + gasket | GNSS, VHF antenleri |
| Boru giriş | Flans + gasket | Su boruları, hava boruları |
| Thruster giriş | Flans + gasket + conta | Thruster montajı |

---

## 8. Su Sızdırmazlık Testleri

| Test | Yöntem | Kabul Kriteri | Faz |
|------|--------|-------------|-----|
| Hull su sızdırmazlığı | Suya indirme (kontrollü) | Sızdırmazlık yok | P9 |
| Kiel su sızdırmazlığı | Su basınç testi | Sızdırmazlık yok | P9 |
| Transom su sızdırmazlığı | Su basınç testi | Sızdırmazlık yok | P9 |
| Bulwark su sızdırmazlığı | Su basınç testi | Sızdırmazlık yok | P9 |
| Açık bağlantı testi | Su basınç testi | Sızdırmazlık yok | P9 |
| Konnektör testi | Su basınç testi | Sızdırmazlık yok | P9 |
| Kablo gland testi | Su basınç testi | Sızdırmazlık yok | P9 |

---

## 9. Montaj Sırası (Su Sızdırmazlık Odaklı)

| Adım | İşlem | Su Sızdırmazlık Önlemi |
|------|-------|----------------------|
| 1 | Kiel monte edildi | Kaynak + mastik |
| 2 | Frame ler monte edildi | Kaynak + gasket |
| 3 | Alt hull plating monte edildi | Kaynak + conformal coating |
| 4 | Yan hull plating monte edildi | Kaynak + conformal coating |
| 5 | Deck plating monte edildi | Kaynak + conformal coating |
| 6 | Bulwark monte edildi | Kaynak + gasket |
| 7 | Transom monte edildi | Kaynak + gasket + konta |
| 8 | Kiel shoe monte edildi | Plastik/metal contalı |
| 9 | Açık bağlantılar monte edildi | Kablo gland + gasket |
| 10 | Su sızdırmazlık testi yapıldı | Su basınç testi, tüm noktalar |

---

## 10. Kritik Su Sızdırmazlık Noktaları

| Nokta | Risk | Önleme Yöntemi |
|-------|------|----------------|
| Kiel-hull bağlantı | En alt nokta, en yüksek su basıncı | Kaynak + mastik + kiel shoe |
| Transom-hull bağlantı | Thruster montajı nedeniyle yüksek stres | Kaynak + gasket + konta |
| Frame-plating bağlantı | Çoklu bağlantı noktası | Kaynak veya civatalı + gasket |
| Kablo giriş çıkış | Su giriş yolu | Kablo gland + gasket |
| Anten giriş | RF giriş yolu | RF konnektör + gasket |
| Thruster giriş | Mekanik stres | Flans + gasket + conta |

---

## 11. Bakım ve Kontrol

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Hull su sızdırmazlık kontrolü | Her 6 ayda bir | Su basınç testi, görsel kontrol |
| Kiel koruma kontrolü | Her 6 ayda bir | Kiel shoe aşınması, kaynak bozulması |
| Transom koruma kontrolü | Her 6 ayda bir | Gasket bozulması, kaynak kırılma |
| Konnektör kontrolü | Her 3 ayda bir | Gasket bozulması, konnektör korozyonu |
| Kablo gland kontrolü | Her 3 ayda bir | Conta bozulması, kablo kopması |
| Conformal coating kontrolü | Her 1 yılda bir | PCB kaplama bozulması |

---

## 12. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel inşaat için marine müheni onayı gerekir.
- Su sızdırmazlık testi ve deniz deneyi gerekir.
- Gerçek deniz koşullarında dayanım kanıtı için deniz deneyi gerekir.

---

**Sonraki adım:** `electronics_watertightness.md` — Elektronik kutuları (mission computer, RTC, safety MCU, BMS, PDU).