# Bill of Materials — Toplam Maliyet Özeti

**Proje:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics (BOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Para Birimi:** USD (tahmindi, tedarikçiye göre değişebilir)

---

## 1. Kategori Bazlı Maliyet Dağılımı

| Kategori | Dosya | Toplam (USD) |
|---|---|---|
| Hull / Mekanik | `bom_hull_mechanical.csv` | 5,996 |
| Propulsion | `bom_propulsion.csv` | 1,348 |
| Güç / Enerji | `bom_power_energy.csv` | 2,093 |
| Navigasyon / Sensörler | `bom_navigation_sensors.csv` | 1,543 |
| Embedded Control | `bom_embedded_control.csv` | 446 |
| İletişim | `bom_communication.csv` | 748 |
| Edge AI / Mission Computer | `bom_edge_ai_mission.csv` | 645 |
| Güvenlik | `bom_safety.csv` | 269 |
| Montaj / Kablolama | `bom_wiring_assembly.csv` | 695 |
| **GENEL TOPLAM** | | **13,783** |

---

## 2. Kritik Parça Listesi (Tedarik Zamanı Uzun Olanlar)

| Parça | Tahmini Tedarik Zamanı | Not |
|---|---|---|
| LiFePO4 hücre 50Ah (16 adet) | 4–12 hafta | İkinci kaynak önerilir |
| STM32H743 / STM32L476 MCU | 8–16 hafta | BMS MCU ile birlikte |
| NVIDIA Jetson Orin Nano | 2–6 hafta | Prototip için Raspberry Pi 5 alternatifi |
| RTK-GNSS (u-blox ZED-F9P) | 2–8 hafta | RTK correction alıcısı dahil |
| Marine thrusters (BLDC 300W) | 4–10 hafta | Özel marine thruster montajı uzun lead-time |
| ESCs (48V 60A) | 2–6 hafta | Roboteq sınıfı mevcut |

---

## 3. Tedarik Zinciri Riski

| Risk | Etki | Önlem |
|---|---|---|
| LFP hücre allocated lead-time | Yüksek | İkinci kaynak hücre teslimini güvenle |
| BMS MCU uzun ömürlü | Yüksek | Critical component stajı |
| Deniz sınıfı bileşen sayısı sınırlı | Orta | Marine distributörlerden erken teklif |
| Kargo/gümrük giderleri | Orta | Toplam maliyete %15-20 ekleme önerilir |

---

## 4. Notlar

- Fiyatlar proto-tip (tek adet) bazındadır. Seri üretimde birim maliyet %30-50 düşebilir.
- Kargo, vergi ve gümrük giderleri dahil değildir.
- Fiziksel inşaat için marine müheni onaması gerekir.
- Tüm dosyalar host-reference / plans onlydır; gerçek fatura ve sipariş tedarikçiden alınmalıdır.

---

## 5. Dosya Listesi

| Dosya | Açıklama |
|---|---|
| `bom_readme.md` | BOM açıklaması ve kullanım kılavuzu |
| `bom_hull_mechanical.csv` | Hull ve mekanik parçalar |
| `bom_propulsion.csv` | Propulsion parçaları |
| `bom_power_energy.csv` | Güç ve enerji parçaları |
| `bom_navigation_sensors.csv` | Navigasyon ve sensörler |
| `bom_embedded_control.csv` | Embedded control parçaları |
| `bom_communication.csv` | İletişim parçaları |
| `bom_edge_ai_mission.csv` | Edge AI / Mission computer |
| `bom_safety.csv` | Güvenlik parçaları |
| `bom_wiring_assembly.csv` | Montaj ve kablolama |
| `bom_summary.md` | Bu dosya (toplam maliyet özeti) |

---

**Sonraki adım:** `b03_electronics_pcb.md` — Elektronik şemaları ve PCB dosyaları.