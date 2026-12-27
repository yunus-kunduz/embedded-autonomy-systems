# Yedek Parçe Listesi — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P0 — Program Management (Spares)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu liste yedek parçe planlama referansıdır. Fiziksel sipariş için tedarikçi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 01 Autonomous Hybrid VTOL Aircraft'ın operasyonel bakım ve onarım için gerekli yedek parçe envanterini tanımlar. Fabrika, bu depoya sadece bakarak hangi yedek parçayı stoğa alacağını görür.

---

## 2. Kritik Yedek Parçalar (Hızlı Değişim)

| Parça No | Parça Adı | Miktar (Stok) | Tedarikçi | Lead Time | Not |
|----------|-----------|---------------|-----------|-----------|-----|
| SP-PR-001 | BLDC thrust motor (VTOL) | 2 adet | T-Motor/EMAX/Custom | 4–10 hafta | Kritik |
| SP-PR-002 | BLDC thrust motor (Forward) | 1 adet | T-Motor/EMAX/Custom | 4–10 hafta | Kritik |
| SP-PR-003 | ESC 48V 60A | 2 adet | T-Motor/Hobbywing/Custom | 2–6 hafta | Kritik |
| SP-PR-004 | Propeller (VTOL) | 4 adet | Propeller supplier | 2–4 hafta | Kırılgan |
| SP-PR-005 | Propeller (Forward) | 2 adet | Propeller supplier | 2–4 hafta | Kırılgan |
| SP-PR-006 | Thruster housing | 2 adet | Hava aracı tedarikçi | 4–8 hafta | — |
| SP-PR-007 | Azimuth mechanism | 1 adet | Metal workshop | 2–4 hafta | — |
| SP-PE-001 | LiPo hücre 3.7V 50Ah | 12 adet (1 paket) | LiPo tedarikçi | 4–12 hafta | Kritik, UN 38.3 |
| SP-PE-004 | BMS 12S CAN | 1 adet | TI BQ76940 based | 2–4 hafta | Kritik |
| SP-PE-006 | PDU 48V | 1 adet | Hava aracı elektrik tedarikçi | 3–6 hafta | Kritik |
| SP-PE-007 | Class T fuse | 4 adet | Fuse tedarikçi | 1 hafta | Tüketim maddesi |
| SP-PE-008 | Contactor | 1 adet | Contactor tedarikçi | 2 hafta | Kritik |
| SP-PE-009 | EPO düğmesi | 1 adet | Güvenlik tedarikçi | 1 hafta | Güvenlik |
| SP-WA-004 | Konnektör seti | 1 set | Connector tedarikçi | 1 hafta | — |
| SP-WA-005 | Kablo bağlayıcı (cable gland) | 10 adet | Cable gland tedarikçi | 1 hafta | — |
| SP-WA-008 | Conformal coating | 1 litre | Kimyasal tedarikçi | 1 hafta | Bakım |
| SP-NS-001 | RTK-GNSS alıcısı | 1 adet | u-blox ZED-F9P | 2–8 hafta | Kritik |
| SP-NS-002 | IMU (9-DOF) | 1 adet | Sensör tedarikçi | 2–4 hafta | Kritik |
| SP-NS-003 | Kompas | 1 adet | Sensör tedarikçi | 2–4 hafta | — |
| SP-NS-006 | Lidar | 1 adet | Lidar tedarikçi | 4–8 hafta | Opsiyonel |
| SP-EL-001 | Flight controller PCB (STM32H743) | 1 adet | PCB üreteci | 3–6 hafta | Kritik |
| SP-EL-002 | Safety MCU PCB (STM32L476) | 1 adet | PCB üreteci | 3–6 hafta | Kritik, güvenlik |
| SP-EL-003 | Mission computer PCB | 1 adet | PCB üreteci | 3–6 hafta | — |
| SP-HM-014 | Civata ve vida seti | 1 set (200 adet) | Hardware tedarikçi | 1–2 hafta | Tüketim maddesi |
| SP-HM-012 | Su sızdırmazlık mastik | 5 tub | Kimyasal tedarikçi | 1–2 hafta | Bakım |
| SP-HM-015 | Fuselage boyası | 1 litre | Boya tedarikçi | 1–2 hafta | Bakım |

---

## 3. Tüketim Maddeleri (Düzenli Değişim)

| Parça No | Parça Adı | Değişim Sıklığı | Miktar | Not |
|----------|-----------|-----------------|--------|-----|
| SP-PE-007 | Class T fuse | Her arızada / yılda 1 | 4 adet | Güvenlik |
| SP-WA-008 | Conformal coating | Yılda 1 | 1 litre | PCB bakımı |
| SP-HM-012 | Su sızdırmazlık mastik | Yılda 1 | 5 tub | Fuselage joint |
| SP-WA-006 | Cable tie | İhtiyaç duyulursa | 100 adet | Kablo düzeni |
| SP-WA-009 | Heat shrink | İhtiyaç duyulursa | 1 set | Kablo izolasyonu |

---

## 4. Yedek Parçe İzlenebilirlik

| Özellik | Değer |
|---------|-------|
| Seri numlama | Tüm kritik parçalar (motor, ESC, BMS, PDU, PCB) seri numaralı |
| Lot takip | Batarya hücreleri, civata, vida lot bazlı takip |
| CoC dosyası | Her kritik parça için materyal sertifikası saklanır |
| Değişiklik kontrolü | Yedek parçe revizyon değişiklikleri ASL üzerinden onaylanır |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel sipariş için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar ve lead time'lar tahmindi.
- LiPo hücreleri UN 38.3 nakliye kısıtlamalarına tabidir.