# Bill of Materials (BOM) — Proje 05 USV

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics (BOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu BOM sıfırdan monte edilebilmek için gerekli malzeme ve parça listesidir. Fiyatlar tahmineldir ve tedarikçiye / bölgeye göre değişebilir. Fiziksel inşaat için marine müheni onayı gerekir.

---

## 1. BOM Yapısı

| Dosya | İçerik |
|---|---|
| `bom_hull_mechanical.csv` | Hull, frame, plating, transom, kiel, bulwark, su sızdırmazlık malzemeleri |
| `bom_propulsion.csv` | 2× azimuth thruster, ESC, motor, propeller, azimuth mekanizması |
| `bom_power_energy.csv` | LiFePO4 48V 50Ah paket, BMS, PDU, fuse, contactor, EPO, DC-DC, şarj cihazı |
| `bom_navigation_sensors.csv` | RTK-GNSS, IMU, kompas, speed log, echosounder, kamera, AIS, VHF |
| `bom_embedded_control.csv` | STM32H7, STM32L4/TMS570, RTOS kartı, watchdog, motor-enable relay |
| `bom_communication.csv` | Radio modem, LTE/4G/5G, AIS transponder, VHF, antenna |
| `bom_edge_ai_mission.csv` | Mission computer (Jetson/Raspberry Pi), kamera, case, edge AI |
| `bom_safety.csv` | Leak sensörü, derinlik sensörü, acil durdurma düğmesi, alarm |
| `bom_wiring_assembly.csv` | Kablolar, konnektörler, kablo bağlayıcıları, conformal coating, montaj malzemesi |
| `bom_summary.md` | Toplam maliyet özeti ve özet |

---

## 2. Para Birimi ve Fiyat Notları

- Tüm fiyatlar **USD** cinsinden tahmindi.
- Tedarikçi isimleri örnek olup, gerçek tedarik zincirine göre değişebilir.
- Kargo, vergi ve gümrük giderleri dahil değildir.
- Toplam maliyet, proto-tip (tek adet) bazındadır; seri üretimde birim maliyet düşer.

---

## 3. Öncelikli Tedarik Kategorileri

| Öncelik | Kategori | Neden Kritik |
|---|---|---|
| 1 | Hull / Mekanik | Fiziksel gemi olmadan monte işlemi başlayamaz |
| 2 | Güç ve Enerji | Batarya ve güç dağılımı olmadan sistem çalışmaz |
| 3 | Propulsion | Hareket sağlamak için zorunlu |
| 4 | Navigasyon | Otonom navigasyon için zorunlu |
| 5 | Embedded Control | Gerçek zamanlı kontrol ve güvenlik için zorunlu |
| 6 | İletişim | Swarm ve shore link için zorunlu |
| 7 | Edge AI / Mission Computer | Görüntü işleme ve misyon planlama için zorunlu |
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

**Sonraki adım:** `bom_hull_mechanical.csv` — hull ve mekanik parçalar.