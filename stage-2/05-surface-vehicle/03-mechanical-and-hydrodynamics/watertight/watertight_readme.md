# Su Sızdırmazlık ve Camlama Detayları — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3-P9 (Mekanik, Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosyalar su sızdırmazlık ve camlama tasarım detaylarını içerir; fiziksel inşaat için marine müheni onayı gerekir. Sıfırdan monte etmek için bu detayların yanında hull CAD, BOM ve PCB dosyaları gereklidir.

---

## 1. Doküman Yapısı

| Dosya | İçerik |
|---|---|
| `watertight_readme.md` | Bu dosya, genel açıklama |
| `hull_watertightness.md` | Hull su sızdırmazlığı detayları |
| `electronics_watertightness.md` | Elektronik kutuları (mission computer, RTC, safety MCU, BMS, PDU) |
| `connector_watertightness.md` | Konnektör ve kablo giriş çıkış noktaları |
| `camlama_testi.md` | Camlama ve su sızdırmazlık testleri |

---

## 2. Su Sızdırmazlık Genel Yaklaşımı

USV'nin su sızdırmazlığı üç seviyede sağlanır:

1. **Hull seviyesi:** Catamaran hull'un su geçirmezliği (kiel, plating, frame, transom)
2. **Elektronik kutu seviyesi:** IP67/IP68 kutu içinde elektronik bileşenler
3. **Konnektör seviyesi:** Marine grade, su geçirmez konnektörler ve kablo gland'lar

---

## 3. Hedef IP Sınıfları

| Bileşen | IP Sınıfı | Açıklama |
|---------|-----------|----------|
| Hull (ana gövde) | IP68 | Sürekli su altında (draft 0.35 m) |
| Mission Computer kutu | IP67 | Geçici suya batma |
| Real-Time Controller kutu | IP67 | Geçici suya batma |
| Safety MCU kutu | IP68 | Süpercritical, en yüksek koruma |
| BMS kutu | IP67 | Batarya paketi içinde |
| PDU kutu | IP67 | Güç dağıtım birimi |
| Konnektörler | IP67/IP68 | Tüm dış bağlantılar |
| Kablo gland'lar | IP67/IP68 | Kablo giriş çıkış noktaları |

---

## 4. Su Sızdırmazlık Metodları

| Metod | Uygulama Alanı | Açıklama |
|-------|---------------|----------|
| Kaynak (welding) | Aluminium hull plating, frame | TIG/MIG kaynak, su sızdırmazlıklı birleşim |
| Civata + mastik | Plate-frame bağlantı | Gasket + silikon mastik |
| Gasket | Kutu kapakları, konnektörler | O-ring, silikon conta |
| Kablo gland | Kablo giriş çıkış noktaları | Su geçirmez contalı gland |
| Conformal coating | PCB'ler | Paralen/Kapton, tuzlu su karşıtı |
| Heat shrink | Kablo birleşimleri | İzolasyon, nem karşıtı |
| Epoxy | Bazı bağlantı noktaları | Kalıcı su sızdırmazlık |

---

## 5. Test Metodları

| Test | Yöntem | Kabul Kriteri |
|------|--------|---------------|
| Hull su sızdırmazlığı | Suya indirme (kontrollü) | Sızdırmazlık yok |
| Kutu su sızdırmazlığı | Su basınç testi | IP67/IP68 uygun |
| Konnektör su sızdırmazlığı | Su basınç testi | Sızdırmazlık yok |
| Kablo gland testi | Su basınç testi | Sızdırmazlık yok |
| Konformal coating testi | Görsel + iletişim testi | Tam kapsama, iletişim yok |

---

**Sonraki adım:** `hull_watertightness.md` — Hull su sızdırmazlığı detayları.