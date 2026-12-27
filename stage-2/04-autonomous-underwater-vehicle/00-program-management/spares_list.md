# Yedek Parçe Listesi — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P0 — Program Management (Spares)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu liste yedek parçe planlama referansıdır. Fiziksel sipariş için tedarikçi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 04 Autonomous Underwater Vehicle'ın operasyonel bakım ve onarım için gerekli yedek parçe envanterini tanımlar. Fabrika, bu depoya sadece bakarak hangi yedek parçayı stoğa alacağını görür.

---

## 2. Kritik Yedek Parçalar (Hızlı Değişim)

| Parça No | Parça Adı | Miktar (Stok) | Tedarikçi | Lead Time | Not |
|----------|-----------|---------------|-----------|-----------|-----|
| SP-THR-001 | 50 N-class thruster | 1 adet | Thruster tedarikçi | 4–8 hafta | Kritik |
| SP-THR-002 | Thruster ESC | 1 adet | ESC tedarikçi | 2–4 hafta | — |
| SP-PWR-001 | 48V 40 Ah Li-ion pack (1,924 Wh) | 1 paket | Batarya tedarikçi | 4–12 hafta | Kritik, UN 38.3 |
| SP-PWR-002 | BMS board + fuse + contactor | 1 adet | BMS tedarikçi | 2–4 hafta | Kritik |
| SP-EMB-001 | STM32H7 real-time MCU | 1 adet | STM / STMicro | 8–16 hafta | Kritik |
| SP-EMB-002 | STM32G4 safety MCU | 1 adet | STM / STMicro | 8–16 hafta | Kritik, güvenlik |
| SP-EMB-003 | Mission computer (Jetson Orin NX class) | 1 adet | PCB üreteci | 3–6 hafta | — |
| SP-NAV-001 | IMU | 1 adet | Sensör tedarikçi | 2–4 hafta | — |
| SP-NAV-002 | DVL | 1 adet | DVL tedarikçi | 4–8 hafta | Kritik, dropout modeli |
| SP-NAV-003 | Pressure/depth sensor | 1 adet | Sensör tedarikçi | 1–2 hafta | — |
| SP-NAV-004 | GNSS (surface) | 1 adet | u-blox | 2–8 hafta | — |
| SP-NAV-005 | Magnetometer | 1 adet | Sensör tedarikçi | 1–2 hafta | — |
| SP-NAV-006 | Forward sonar | 1 adet | Sonar tedarikçi | 4–8 hafta | — |
| SP-CNT-001 | Marine/IP68 connector set | 1 set | Connector tedarikçi | 1 hafta | — |
| SP-HULL-001 | Pressure hull cylinder (Al 6061-T6, 10 mm) | 1 adet | Alüminyum tedarikçi | 4–8 hafta | Kritik, LIM-MASS-01 |
| SP-HULL-002 | Hemispherical end caps | 1 set | Alüminyum tedarikçi | 4–8 hafta | — |
| SP-MISC-001 | Seals, gaskets, breather | 1 set | Kimyasal/Polimer | 1 hafta | — |

---

## 3. Tüketim Maddeleri (Düzenli Değişim)

| Parça No | Parça Adı | Değişim Sıklığı | Miktar | Not |
|----------|-----------|-----------------|--------|-----|
| SP-MISC-001 | Seals, gaskets, breather | Yılda 1 | 1 set | Sızdırmazlık |
| SP-CNT-001 | Kablo tie | İhtiyaç duyulursa | 100 adet | Kablo düzeni |
| SP-CNT-002 | Heat shrink | İhtiyaç duyulursa | 1 set | Kablo izolasyonu |
| SP-CNT-003 | Conformal coating | Yılda 1 | 1 litre | PCB bakımı |

---

## 4. Yedek Parçe İzlenebilirlik

| Özellik | Değer |
|---------|-------|
| Seri numlama | Tüm kritik parçalar (thruster, BMS, PCB, batarya, MCU) seri numaralı |
| Lot takip | Batarya hücreleri, civata, vida lot bazlı takip |
| CoC dosyası | Her kritik parça için materyal sertifikası saklanır |
| Değişiklik kontrolü | Yedek parçe revizyon değişiklikleri ASL üzerinden onaylanır |

---

## 5. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel sipariş için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar ve lead time'lar tahmindi.
- Li-ion hücreleri UN 38.3 nakliye kısıtlamalarına tabidir.
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg); hull mimarisi revize edilmeli.
- **Counter-current energy:** 0.5 m/s head current needs ~2,475 Wh vs 1,924 Wh pack; larger pack or mission limit required.