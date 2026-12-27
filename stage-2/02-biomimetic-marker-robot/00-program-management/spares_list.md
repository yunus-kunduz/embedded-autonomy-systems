# Yedek Parçe Listesi — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P0 — Program Management (Spares)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu liste yedek parçe planlama referansıdır. Fiziksel sipariş için tedarikçi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 02 Autonomous Biomimetic Marker Robot'un operasyonel bakım ve onarım için gerekli yedek parçe envanterini tanımlar. Fabrika, bu depoya sadece bakarak hangi yedek parçayı stoğa alacağını görür.

---

## 2. Kritik Yedek Parçalar (Hızlı Değişim)

| Parça No | Parça Adı | Miktar (Stok) | Tedarikçi | Lead Time | Not |
|----------|-----------|---------------|-----------|-----------|-----|
| SP-ACT-001 | Joint actuator unit (BLDC + planetary + encoder) | 2 adet | Aktüatör tedarikçi | 4–10 hafta | Kritik, OA-02/OA-05 |
| SP-MET-002 | Coxa mounting bracket (7075-T6) | 2 adet | 7075-T6 tedarikçi | 2–4 hafta | — |
| SP-MET-006 | CFRP femur tube | 2 adet | CFRP tedarikçi | 4–8 hafta | — |
| SP-MET-007 | CFRP tibia tube | 2 adet | CFRP tedarikçi | 4–8 hafta | — |
| SP-MET-008 | Leg end-fitting set | 2 set | 7075-T6 tedarikçi | 2–4 hafta | — |
| SP-MET-009 | Sealed thin-section joint bearing | 4 adet | Bearing tedarikçi | 1–2 hafta | — |
| SP-001 | Foot pad (TPU_95A) | 4 adet | TPU tedarikçi | 1 hafta | Tüketim maddesi |
| SP-AVN-001 | MCU board (STM32H7 + secure element) | 1 adet | PCB üreteci | 3–6 hafta | Kritik |
| SP-AVN-002 | SoC module + carrier + heat spreader | 1 adet | PCB üreteci | 3–6 hafta | — |
| SP-AVN-003 | Encrypted radio module + antenna | 1 adet | Radio tedarikçi | 4–8 hafta | Kritik, spectrum onayı |
| SP-AVN-004 | Sensor suite (IMU, cameras, LiDAR/ToF, GNSS, force, proximity) | 1 set | Sensör tedarikçi | 2–4 hafta | Kritik |
| SP-AVN-005 | PDU + harness + connectors | 1 adet | Güç tedarikçi | 3–6 hafta | — |
| SP-AVN-006 | Security/tamper board + backup cell | 1 adet | Güvenlik tedarikçi | 3–6 hafta | Kritik, güvenlik |
| SP-AVN-007 | Leg controller board | 2 adet | PCB üreteci | 3–6 hafta | — |
| SP-BAT-001 | 6S1P Li-ion cell (18650-class, 3.0 Ah) | 6 adet (1 paket) | Batarya tedarikçi | 4–12 hafta | Kritik, UN 38.3 |
| SP-BAT-002 | BMS board, fuse, sealed connector | 1 adet | BMS tedarikçi | 2–4 hafta | Kritik |
| SP-BAT-004 | Li-SOCl2 ER14505-class primary cell | 4 adet | Batarya tedarikçi | 2–4 hafta | Kritik, yük düğümleri |
| SP-PAY-001 | Low-power latch micro-actuator | 2 adet | Mikro aktüatör tedarikçi | 2–4 hafta | — |
| SP-PAY-002 | Cell presence + lock sensor and harness | 2 adet | Sensör tedarikçi | 1 hafta | — |
| SP-PAY-003 | Latch pin, return spring, guide spring set | 4 set | YAY supplier | 1 hafta | — |
| SP-002 | Leg controller cover (PA_CF) | 2 adet | PA_CF tedarikçi | 1 hafta | — |
| SP-003 | Service panel cover (ASA) | 1 adet | ASA tedarikçi | 1 hafta | — |
| SP-004 | E-stop guard ring (PA_CF) | 1 adet | PA_CF tedarikçi | 1 hafta | — |
| SP-005 | Arm switch guard (PA_CF) | 1 adet | PA_CF tedarikçi | 1 hafta | — |
| SP-006 | Status light diffuser (PETG) | 1 adet | PETG tedarikçi | 1 hafta | — |
| SP-007 | Payload bay gasket (TPU_95A) | 2 adet | TPU tedarikçi | 1 hafta | Tüketim maddesi |
| SP-017 | Chassis bumper (TPU_95A) | 2 adet | TPU tedarikçi | 1 hafta | — |
| SP-EST-001 | E-stop switch + contact block | 1 adet | Endüstriyel switch | 1 hafta | Güvenlik |
| SP-EST-002 | Keyed arm switch + hardware | 1 adet | Anahtarlı switch | 1 hafta | Güvenlik |
| SP-MISC-001 | Seals, breather membrane, labels, witness marks | 1 set | Kimyasal/Polimer | 1 hafta | — |

---

## 3. Yük Düğümü Yedek Parçaları (Markör ve Sensör Düğümü)

| Parça No | Parça Adı | Miktar (Stok) | Tedarikçi | Lead Time | Not |
|----------|-----------|---------------|-----------|-----------|-----|
| SP-010 | Marker base plate (ASA) | 4 adet | ASA tedarikçi | 1 hafta | — |
| SP-011 | Marker lower body (ASA) | 4 adet | ASA tedarikçi | 1 hafta | — |
| SP-012 | Marker upper mast (ASA) | 4 adet | ASA tedarikçi | 1 hafta | — |
| SP-PAY-004 | Marker hardware kit (hinge pin, springs, reflective band, ID label, feet) | 4 kit | Metal/Polimer | 1 hafta | — |
| SP-013 | Sensor node body (ASA) | 4 adet | ASA tedarikçi | 1 hafta | — |
| SP-014 | Sensor node cap (ASA) | 4 adet | ASA tedarikçi | 1 hafta | — |
| SP-015 | Sensor node mast lower (ASA) | 4 adet | ASA tedarikçi | 1 hafta | — |
| SP-016 | Sensor node mast upper (ASA) | 4 adet | ASA tedarikçi | 1 hafta | — |
| SP-018 | Sensor node cap gasket (TPU_95A) | 4 adet | TPU tedarikçi | 1 hafta | — |
| SP-PAY-005 | Sensor-node electronics, antenna, screws, seal | 4 adet | PCB/RF tedarikçi | 2–4 hafta | — |

---

## 4. Tüketim Maddeleri (Düzenli Değişim)

| Parça No | Parça Adı | Değişim Sıklığı | Miktar | Not |
|----------|-----------|-----------------|--------|-----|
| SP-001 | Foot pad (TPU_95A) | Aşınmaya göre | 4 adet | Yürüş yüzeyi |
| SP-007 | Payload bay gasket (TPU_95A) | Yılda 1 | 2 adet | Sızdırmazlık |
| SP-018 | Sensor node cap gasket (TPU_95A) | Yılda 1 | 4 adet | Sızdırmazlık |
| SP-WA-006 | Cable tie | İhtiyaç duyulursa | 100 adet | Kablo düzeni |
| SP-WA-009 | Heat shrink | İhtiyaç duyulursa | 1 set | Kablo izolasyonu |
| SP-WA-008 | Conformal coating | Yılda 1 | 1 litre | PCB bakımı |

---

## 5. Yedek Parçe İzlenebilirlik

| Özellik | Değer |
|---------|-------|
| Seri numlama | Tüm kritik parçalar (aktüatör, BMS, PCB, batarya) seri numaralı |
| Lot takip | Batarya hücreleri, civata, vida lot bazlı takip |
| CoC dosyası | Her kritik parça için materyal sertifikası saklanır |
| Değişiklik kontrolü | Yedek parçe revizyon değişiklikleri ASL üzerinden onaylanır |

---

## 6. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel sipariş için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar ve lead time'lar tahmindi.
- LiPo/Li-SOCl2 hücreleri UN 38.3 nakliye kısıtlamalarına tabidir.
- Aktüatör mass/torque confirmation (OA-02/OA-05) CDR'den önce zorunludur.