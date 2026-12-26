# Bill of Materials (BOM) — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (BOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu BOM sıfırdan monte edilebilmek için gerekli malzeme ve parça listesidir. Fiyatlar tahmindi ve tedarikçiye / bölgeye göre değişebilir. Fiziksel inşaat için hava aracı mühendisi onayı gerekir.

---

## 1. BOM Yapısı

| Dosya | İçerik |
|---|---|
| `bom_airframe_mechanical.csv` | Gövde, kanat, kuyruk, frame, rib, plating, su sızdırmazlık malzemeleri |
| `bom_propulsion.csv` | VTOL motorlar, ESC, propeller, azimuth mekanizması |
| `bom_power_energy.csv` | LiPo batarya paketi, BMS, PDU, fuse, contactor, EPO, DC-DC, şarj cihazı |
| `bom_navigation_sensors.csv` | GNSS, IMU, barometre, kamera, Lidar, optical flow |
| `bom_embedded_control.csv` | Flight controller, safety MCU, watchdog, motor-enable relay |
| `bom_communication.csv` | RC/telemetry, LTE/4G, video downlink, antenna |
| `bom_avionics_mission.csv` | Mission computer, kamera, case, edge AI |
| `bom_safety.csv` | Parachute, acil durdurma düğmesi, alarm |
| `bom_wiring_assembly.csv` | Kablolar, konnektörler, kablo bağlayıcıları, conformal coating, montaj malzemesi |
| `bom_summary.md` | Toplam maliyet özeti ve özet |

---

## 2. Para Birimi ve Fiyat Notları

- Tüm fiyatlar **USD** cinsinden tahmindi.
- Tedarikçi isimleri örnek olup, gerçek tedarik zincirine göre değişebilir.
- Kargo, vergi ve gümrük giderleri dahil değildir.
- Toplam maliyet, prototip (tek adet) bazındadır; seri üretimde birim maliyet düşer.

---

## 3. Öncelikli Tedarik Kategorileri

| Öncelik | Kategori | Neden Kritik |
|---|---|---|
| 1 | Gövde / Mekanik | Fiziksel hava aracı olmadan monte işlemi başlayamaz |
| 2 | Güç ve Enerji | Batarya ve güç dağılımı olmadan sistem çalışmaz |
| 3 | Propulsion | Uçuş sağlamak için zorunlu |
| 4 | Navigasyon | Otonom navigasyon için zorunlu |
| 5 | Embedded Control | Gerçek zamanlı kontrol ve güvenlik için zorunlu |
| 6 | İletişim | Ground control link için zorunlu |
| 7 | Avionics / Mission Computer | Görüntü işleme ve misyon planlama için zorunlu |
| 8 | Güvenlik | Fail-safe ve acil durum için zorunlu |
| 9 | Montaj ve Kablolama | Tüm parçaları birleştirmek için zorunlu |

---

## 4. Kullanım

Bu BOM'u kullanarak:

1. Tedarikçilerden teklif alabilirsiniz.
2. Parçaları sırayla sipariş edebilirsiniz.
3. Montaj kılavuzu (`bom_wiring_assembly.csv`) ile parçaları bir araya getirebilirsiniz.
4. Toplam bütcheyi `bom_summary.md` üzerinden takip edebilirsiniz.

---

**Sonraki adım:** `bom_airframe_mechanical.csv` — Gövde ve mekanik parçalar.