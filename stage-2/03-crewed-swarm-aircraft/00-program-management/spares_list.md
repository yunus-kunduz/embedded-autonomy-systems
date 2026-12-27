# Yedek Parçe Listesi — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P0 — Program Management (Spares)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu liste yedek parçe planlama referansıdır. Fiziksel sipariş için tedarikçi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 03 Crewed Swarm Aircraft'ın operasyonel bakım ve onarım için gerekli yedek parçe envanterini tanımlar. Fabrika, bu depoya sadece bakarak hangi yedek parçayı stoğa alacağını görür.

---

## 2. Kritik Yedek Parçalar (Hızlı Değişim)

| Parça No | Parça Adı | Miktar (Stok) | Tedarikçi | Lead Time | Not |
|----------|-----------|---------------|-----------|-----------|-----|
| SP-PRO-001 | Turbofan motor (2 engines, 140 kg/s each) | 1 adet | Motor tedarikçi | 8–16 hafta | Kritik |
| SP-PRO-002 | ISG 90 kW (Integrated Starter Generator) | 1 adet | ISG tedarikçi | 4–8 hafta | Kritik |
| SP-AVN-001 | AESA radar module (civil modes) | 1 adet | Radar tedarikçi | 4–8 hafta | Kritik, spectrum onayı |
| SP-AVN-002 | Mission computer (Jetson/RPi PCB) | 1 adet | PCB üreteci | 3–6 hafta | — |
| SP-EMB-001 | STM32H743 MCU | 5 adet | STM / STMicro | 8–16 hafta | Kritik, lead-time yüksek |
| SP-EMB-002 | Safety MCU (STM32L476/TMS570) | 2 adet | STM / STMicro | 8–16 hafta | Kritik, güvenlik |
| SP-NAV-001 | RTK-GNSS ZED-F9P | 1 adet | u-blox | 2–8 hafta | — |
| SP-NAV-002 | IMU 9-DOF | 1 adet | Sensör tedarikçi | 2–4 hafta | — |
| SP-PWR-001 | Emergency battery 6 kWh | 1 adet | Batarya tedarikçi | 2–4 hafta | Kritik, UN 38.3 |
| SP-PWR-002 | BMS board + fuse + contactor | 1 adet | BMS tedarikçi | 2–4 hafta | Kritik |
| SP-PWR-003 | Class T fuse (58V 200-400A) | 4 adet | Fuse tedarikçi | 1 hafta | Tüketim maddesi |
| SP-PWR-003 | Contactor (magnetic latching) 48V | 2 adet | Contactor tedarikçi | 2 hafta | Kritik |
| SP-CNT-001 | Marine konnektör seti | 1 set | Connector tedarikçi | 1 hafta | — |
| SP-HM-014 | Civata ve vida seti | 1 set (200 adet) | Hardware tedarikçi | 1–2 hafta | Tüketim maddesi |
| SP-HM-012 | Su sızdırmazlık mastik | 5 tub | Kimyasal tedarikçi | 1–2 hafta | Bakım |
| SP-HM-015 | Fuselage boyası | 1 litre | Boya tedarikçi | 1–2 hafta | Bakım |

---

## 3. Tüketim Maddeleri (Düzenli Değişim)

| Parça No | Parça Adı | Değişim Sıklığı | Miktar | Not |
|----------|-----------|-----------------|--------|-----|
| SP-PWR-003 | Class T fuse | Her arızada / yılda 1 | 4 adet | Güvenlik |
| SP-HM-012 | Su sızdırmazlık mastik | Yılda 1 | 5 tub | Fuselage joint |
| SP-HM-015 | Fuselage boyası | Yılda 1 | 1 litre | Bakım |
| SP-CNT-001 | Kablo tie | İhtiyaç duyulursa | 100 adet | Kablo düzeni |
| SP-CNT-002 | Heat shrink | İhtiyaç duyulursa | 1 set | Kablo izolasyonu |
| SP-CNT-003 | Conformal coating | Yılda 1 | 1 litre | PCB bakımı |

---

## 4. Yedek Parçe İzlenebilirlik

| Özellik | Değer |
|---------|-------|
| Seri numlama | Tüm kritik parçalar (motor, ISG, AESA, BMS, PCB, batarya) seri numaralı |
| Lot takip | Batarya hücreleri, civata, vida lot bazlı takip |
| CoC dosyası | Her kritik parça için materyal sertifikası saklanır |
| Değişiklik kontrolü | Yedek parçe revizyon değişiklikleri ASL üzerinden onaylanır |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel sipariş için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar ve lead time'lar tahmindi.
- Li-ion hücreleri UN 38.3 nakliye kısıtlamalarına tabidir.
- Sertifika tabanı (CS-23/CS-25) onaylanmamış; operasyonel serbest bırakma yapılamaz.