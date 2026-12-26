# Su / Hava Sızdırmazlık ve Camlama Detayları — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3-P9 (Mekanik, Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosyalar hava sızdırmazlık ve camlama tasarım detaylarını içerir; fiziksel inşaat için hava aracı mühendisi onayı gerekir. Sıfırdan monte etmek için bu detayların yanında fuselage CAD, BOM ve PCB dosyaları gereklidir.

---

## 1. Doküman Yapısı

| Dosya | İçerik |
|---|---|
| `watertight_readme.md` | Bu dosya, genel açıklama |
| `fuselage_watertightness.md` | Fuselage hava sızdırmazlığı detayları |
| `electronics_watertightness.md` | Elektronik kutuları (mission computer, flight controller, safety MCU, BMS, PDU) |
| `connector_watertightness.md` | Konnektör ve kablo giriş çıkış noktaları |
| `weatherproofing_test.md` | Hava sızdırmazlık ve camlama testleri |

---

## 2. Hava Sızdırmazlık Genel Yaklaşımı

USV'nin hava sızdırmazlığı üç seviyede sağlanır:

1. **Fuselage seviyesi:** Fuselage dış yüzeyi (kiel, plating, frame, transom)
2. **Elektronik kutu seviyesi:** IP67/IP68 kutu içinde elektronik bileşenler
3. **Konnektör seviyesi:** Marine/hava aracı grade, su / hava geçirmez konnektörler ve kablo gland'lar

---

## 3. Hedef IP Sınıfları

| Bileşen | IP Sınıfı | Açıklama |
|---------|-----------|----------|
| Fuselage (ana gövde) | IP67 | Yağmur ve nem karşıtı |
| Mission Computer kutu | IP67 | Yağmur ve nem karşıtı |
| Real-Time Controller kutu | IP67 | Yağmur ve nem karşıtı |
| Safety MCU kutu | IP68 | Süperkritik, en yüksek koruma |
| BMS kutu | IP67 | Batarya paketi içinde |
| PDU kutu | IP67 | Güç dağıtım birimi |
| Konnektörler | IP67/IP68 | Tüm dış bağlantılar |
| Kablo gland'lar | IP67/IP68 | Kablo giriş çıkış noktaları |

---

## 4. Hava Sızdırmazlık Metodları

| Metod | Uygulama Alanı | Açıklama |
|-------|---------------|----------|
| Kaynak (welding) | Fuselage plating, frame | TIG/MIG kaynak, hava sızdırmazlıklı birleşim |
| Civata + mastik | Plate-frame bağlantı | Gasket + silikon mastik |
| Gasket | Kutu kapakları, konnektörler | O-ring, silikon conta |
| Kablo gland | Kablo giriş çıkış noktaları | Su geçirmez contalı gland |
| Conformal coating | PCB'ler | Paralen/Kapton, nem karşıtı |
| Heat shrink | Kablo birleşimleri | İzolasyon, nem karşıtı |
| Epoxy | Bazı bağlantı noktaları | Kalıcı hava sızdırmazlık |

---

## 5. Test Metodları

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Fuselage hava sızdırmazlığı | Havaya çıkarma (kontrollü) | Sızdırmazlık yok |
| Kutu hava sızdırmazlığı | Hava basınç testi | IP67/IP68 uygun |
| Konnektör hava sızdırmazlığı | Hava basınç testi | Sızdırmazlık yok |
| Kablo gland testi | Hava basınç testi | Sızdırmazlık yok |
| Conformal coating testi | Görsel + iletişim testi | Tam kapsama |

---

**Sonraki adım:** `fuselage_watertightness.md` — Fuselage hava sızdırmazlık detayları.