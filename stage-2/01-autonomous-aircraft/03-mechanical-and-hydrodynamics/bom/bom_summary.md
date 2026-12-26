# Bill of Materials — Toplam Maliyet Özeti

**Proje:** 01 — Autonomous Hybrid VTOL Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (BOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Para Birimi:** USD (tahmindi, tedarikçiye göre değişebilir)

---

## 1. Kategori Bazlı Maliyet Dağılımı

| Kategori | Dosya | Toplam (USD) |
|---|---|---|
| Hull / Mekanik | `bom_airframe_mechanical.csv` | 3.635 |
| Propulsion | `bom_propulsion.csv` | 2.520 |
| Güç / Enerji | `bom_power_energy.csv` | 1.993 |
| Navigasyon / Sensörler | `bom_navigation_sensors.csv` | 1.571 |
| Embedded Control | `bom_embedded_control.csv` | 430 |
| İletişim | `bom_communication.csv` | 728 |
| Edge AI / Mission Computer | `bom_avionics_mission.csv` | 606 |
| Güvenlik | `bom_safety.csv` | 315 |
| Montaj / Kablolama | `bom_wiring_assembly.csv` | 655 |
| **GENEL TOPLAM** | | **12.503** |

---

## 2. Kritik Parça Listesi (Tedarik Zamanı Uzun Olanlar)

| Parça | Tahmini Tedarik Zamanı | Not |
|---|---|---|
| LiPo hücre 50Ah (12 adet) | 4–12 hafta | İkinci kaynak önerilir |
| STM32H743 / STM32L476 MCU | 8–16 hafta | BMS MCU ile birlikte |
| NVIDIA Jetson Orin Nano | 2–6 hafta | Prototip için Raspberry Pi 5 alternatifi |
| RTK-GNSS (u-blox ZED-F9P) | 2–8 hafta | RTK correction alıcısı dahil |
| BLDC motorlar (VTOL + forward) | 4–10 hafta | Özel hava aracı motor montajı uzun lead-time |
| ESCs (48V 60A) | 2–6 hafta | T-Motor sınıfı mevcut |
| Lidar (düşük menzili) | 4–8 hafta | Engel önleme / SAR için opsiyonel |

---

## 3. Tedarik Zinciri Riski

| Risk | Etki | Önlem |
|---|---|---|
| LiPo hücre allocated lead-time | Yüksek | İkinci kaynak hücre teslimini güvenle |
| BMS MCU uzun ömürlü | Yüksek | Critical component stajı |
| Hava aracı sınıfı bileşen sayısı sınırlı | Orta | Hava aracı distributörlerden erken teklif |
| Kargo, vergi ve gümrük giderleri | Orta | Toplam maliyete %15-20 ekleme önerilir |

---

## 4. Notlar

- Fiyatlar prototip (tek adet) bazındadır. Seri üretimde birim maliyet %30-50 düşebilir.
- Kargo, vergi ve gümrük giderleri dahil değildir.
- Fiziksel inşaat için hava aracı mühendisi onayı gerekir.
- Tüm dosyalar host-reference / plans onlydır; gerçek fatura ve sipariş tedarikçiden alınmalıdır.

---

## 5. Dosya Listesi

| Dosya | Açıklama |
|---|---|
| `bom_readme.md` | BOM açıklaması ve kullanım kılavuzu |
| `bom_airframe_mechanical.csv` | Gövde ve mekanik parçalar |
| `bom_propulsion.csv` | Propulsion parçaları |
| `bom_power_energy.csv` | Güç ve enerji parçaları |
| `bom_navigation_sensors.csv` | Navigasyon ve sensörler |
| `bom_embedded_control.csv` | Embedded control parçaları |
| `bom_communication.csv` | İletişim parçaları |
| `bom_avionics_mission.csv` | Edge AI / Mission computer |
| `bom_safety.csv` | Güvenlik parçaları |
| `bom_wiring_assembly.csv` | Montaj ve kablolama |
| `bom_summary.md` | Bu dosya (toplam maliyet özeti) |

---

**Sonraki adım:** `b03_electronics_pcb.md` — Elektronik şemaları ve PCB dosyaları.