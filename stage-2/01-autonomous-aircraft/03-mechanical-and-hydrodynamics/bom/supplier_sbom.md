# Tedarikçi-Onaylı SBOM — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Aerodynamics (BOM/SBOM)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu SBOM (Software/Supply Bill of Materials) tedarikçi onayı ve güvenlik taraması referansıdır. Fiziksel imalat için tedarikçi sözleşmesi ve onay gerekir. Tüm parça numaraları örnek olup gerçek tedarik zincirine göre değişebilir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 01 Autonomous Hybrid VTOL Aircraft'ın fabrika seviyesinde üretilebilmesi için gerekli tedarikçi-onaylı SBOM'u tanımlar. Fabrika, bu depoya sadece bakarak hangi parçaları, hangi tedarikçiden, hangi parça numarasıyla sipariş edeceğini görür.

SBOM, BOM ile eşleşir ve her parça için şunları içerir:
- Tedarikçi adı ve onay durumu
- Parça numarası (MPN) ve revizyon
- MOQ (Minimum Order Quantity)
- Lead time
- Birim fiyat (tahmini)
- Materyal sertifikası (CoC) durumu
- Güvenlik/lisans taraması durumu (elektronik bileşenler için)

---

## 2. Tedarikçi Onay Durumu (ASL — Approved Supplier List)

| Tedarikçi | Kategori | Onay Durumu | CoC | Risk |
|-----------|----------|-------------|-----|------|
| Kompozit Tedarikçi | Gövde plating, kanat skin | Planlanıyor | Beklemede | Orta |
| Metal Tedarikçi | Frame, kiel, civata | Planlanıyor | Beklemede | Düşük |
| Hava Aracı Tedarikçi | Transom, thrust housing | Planlanıyor | Beklemede | Orta |
| T-Motor / EMAX / Custom | BLDC motor, ESC | Planlanıyor | Beklemede | Yüksek (lead-time 4-10 hafta) |
| LiPo Tedarikçi | Batarya hücreleri | Planlanıyor | Beklemede | Yüksek (lead-time 4-12 hafta) |
| TI BQ76940 / Custom | BMS | Planlanıyor | Beklemede | Orta |
| u-blox | RTK-GNSS (ZED-F9P) | Planlanıyor | Beklemede | Orta |
| NVIDIA / Raspberry Pi | Mission computer | Planlanıyor | Beklemede | Orta |
| STM / STMicroelectronics | STM32H743, STM32L476 | Planlanıyor | Beklemede | Yüksek (lead-time 8-16 hafta) |
| Amphenol LTW / M12 | Konnektörler | Planlanıyor | Beklemede | Düşük |

---

## 3. Tedarikçi-Onaylı BOM (Özet)

Aşağıdaki tablo, `bom_*.csv` dosyalarının tüm parçasını birleştirir ve tedarikçi onay durumu ekler.

| BOM ID | Parça No | Parça Adı | Tedarikçi (Örnek) | MPN | Adet | MOQ | Lead Time | Birim (USD) | Toplam (USD) | Onay | CoC | Not |
|--------|----------|-----------|-------------------|-----|------|-----|-----------|-------------|--------------|------|-----|-----|
| HM-001 | HM-001 | Fuselage plating kompozit | Kompozit tedarikçi | CT-FP-2MM | 10 m² | 1 m² | 4–8 hafta | 60 | 600 | ⬜ | ⬜ | Fuselage dış yüzeyi |
| HM-002 | HM-002 | Fuselage plating alüminyum | Metal tedarikçi | MT-AP-2MM | 10 m² | 1 m² | 2–4 hafta | 40 | 400 | ⬜ | ⬜ | Kompozit alternatifi |
| HM-003 | HM-003 | Fuselage frame | Metal/Kompozit tedarikçi | MT-FR-11 | 11 adet | 1 adet | 3–6 hafta | 25 | 275 | ⬜ | ⬜ | 11 station |
| HM-004 | HM-004 | Kiel | Hava aracı tedarikçi | HT-KL-01 | 1 adet | 1 adet | 4–8 hafta | 50 | 50 | ⬜ | ⬜ | En alt nokta |
| HM-005 | HM-005 | Transom | Hava aracı tedarikçi | HT-TM-01 | 1 adet | 1 adet | 4–8 hafta | 70 | 70 | ⬜ | ⬜ | VTOL motor montajı |
| HM-006 | HM-006 | Bulkhead | Marine/Hava aracı tedarikçi | MT-BH-06 | 6 adet | 1 adet | 3–5 hafta | 35 | 210 | ⬜ | ⬜ | Bölmeleme |
| HM-007 | HM-007 | Longitudinal stiffener | Metal/Kompozit tedarikçi | MT-LS-08 | 8 m | 1 m | 3–5 hafta | 18 | 144 | ⬜ | ⬜ | Uzunlamalı destek |
| HM-008 | HM-008 | Transverse stiffener | Metal/Kompozit tedarikçi | MT-TS-22 | 22 adet | 1 adet | 3–5 hafta | 10 | 220 | ⬜ | ⬜ | Transverse destek |
| HM-009 | HM-009 | Kanat ribleri | Kompozit tedarikçi | CT-WR-12 | 12 adet | 1 adet | 4–8 hafta | 30 | 360 | ⬜ | ⬜ | Her kanat 6 rib |
| HM-010 | HM-010 | Kanat spar | Kompozit/Metal tedarikçi | CT-WS-04 | 4 adet | 1 adet | 4–8 hafta | 80 | 320 | ⬜ | ⬜ | Taşıyıcı eleman |
| HM-011 | HM-011 | Kanat skin | Kompozit tedarikçi | CT-WS-6M2 | 6 m² | 1 m² | 4–8 hafta | 50 | 300 | ⬜ | ⬜ | Dış yüzey |
| HM-012 | HM-012 | Su sızdırmazlık mastik | Kimyasal tedarikçi | CH-SEAL-05 | 5 tub | 1 tub | 1–2 hafta | 15 | 75 | ⬜ | ⬜ | Joint ve bağlantılar |
| HM-013 | HM-013 | Kaynak maddesi | Kaynak tedarikçi | WD-FILL-01 | 1 paket | 1 paket | 1 hafta | 70 | 70 | ⬜ | ⬜ | Hull kaynak işlemleri |
| HM-014 | HM-014 | Civata ve vida | Hardware tedarikçi | HW-FST-200 | 200 adet | 100 adet | 1–2 hafta | 0.80 | 160 | ⬜ | ⬜ | Plakalama ve frame montajı |
| HM-015 | HM-015 | Fuselage boyası | Boya tedarikçi | PT-FS-5L | 5 litre | 1 litre | 1–2 hafta | 30 | 150 | ⬜ | ⬜ | Hava koşularına dayanıklı |
| HM-016 | HM-016 | Lifting eye | Hardware tedarikçi | HW-LE-04 | 4 adet | 1 adet | 2–4 hafta | 20 | 80 | ⬜ | ⬜ | Çekme gözü |
| HM-017 | HM-017 | Montaj labor | Local workshop | LW-AS-01 | 1 iş | 1 iş | 1 hafta | 180 | 180 | ⬜ | ⬜ | Montaj işçiliği |
| HM-018 | HM-018 | Conformal coating | Kimyasal tedarikçi | CH-CC-2L | 2 litre | 1 litre | 1 hafta | 25 | 50 | ⬜ | ⬜ | Elektronik kutu koruması |
| HM-019 | HM-019 | Kanat uçucu (winglet) | Kompozit/Metal tedarikçi | CT-WW-02 | 2 adet | 1 adet | 4–8 hafta | 40 | 80 | ⬜ | ⬜ | Kanat uç aerodynamiği |
| HM-020 | HM-020 | Dikey kuyruk kanadı | Kompozit/Metal tedarikçi | CT-VS-02 | 2 adet | 1 adet | 4–8 hafta | 60 | 120 | ⬜ | ⬜ | Yön stabilizedasyonu |
| HM-021 | HM-021 | Yatay kuyruk kanadı | Kompozit/Metal tedarikçi | CT-HS-02 | 2 adet | 1 adet | 4–8 hafta | 50 | 100 | ⬜ | ⬜ | Pitch stabilizedasyonu |
| PR-001 | PR-001 | VTOL thrust motor BLDC | T-Motor/EMAX/Custom | TM-BLDC-300W | 4 adet | 1 adet | 4–10 hafta | 90 | 360 | ⬜ | ⬜ | Düşey kalkma/iniş |
| PR-002 | PR-002 | Forward thrust motor BLDC | T-Motor/EMAX/Custom | TM-BLDC-500W | 2 adet | 1 adet | 4–10 hafta | 110 | 220 | ⬜ | ⬜ | İleri hareket |
| PR-003 | PR-003 | ESC 48V 60A | T-Motor/Hobbywing/Custom | TM-ESC-60A | 6 adet | 1 adet | 2–6 hafta | 80 | 480 | ⬜ | ⬜ | Motor sürücü |
| PR-004 | PR-004 | Propeller (VTOL) | Propeller supplier | PP-VTOL-04 | 4 adet | 1 adet | 2–4 hafta | 35 | 140 | ⬜ | ⬜ | Düşey hareket |
| PR-005 | PR-005 | Propeller (Forward) | Propeller supplier | PP-FWD-02 | 2 adet | 1 adet | 2–4 hafta | 40 | 80 | ⬜ | ⬜ | İleri hareket |
| PR-005b| PR-005b| Propeller guard | Metal workshop | MW-PG-06 | 6 adet | 1 adet | 1 hafta | 25 | 150 | ⬜ | ⬜ | Güvenlik |
| PR-006 | PR-006 | Thruster housing | Hava aracı tedarikçi | HT-TH-06 | 6 adet | 1 adet | 4–8 hafta | 45 | 270 | ⬜ | ⬜ | Su/hava geçirmez kapsül |
| PR-007 | PR-007 | Azimuth mechanism | Metal workshop | MW-AZ-04 | 4 adet | 1 adet | 2–4 hafta | 90 | 360 | ⬜ | ⬜ | ±30° yönlendirme |
| PR-008 | PR-008 | Coupling | Mechanical supplier | MC-CP-06 | 6 adet | 1 adet | 1 hafta | 20 | 120 | ⬜ | ⬜ | Motor-propeller bağlantı |
| PR-009 | PR-009 | Bearing set | Bearing supplier | BS-SS-12 | 12 adet | 1 set | 1–2 hafta | 15 | 180 | ⬜ | ⬜ | Motor ve azimuth |
| PR-010 | PR-010 | Thruster kablosu 48V | Cable supplier | CB-48V-30M | 30 m | 5 m | 1 hafta | 6 | 180 | ⬜ | ⬜ | ESC'ten thruster'a |
| PR-011 | PR-011 | Thruster konnektör | Connector supplier | CN-TH-12 | 12 adet | 1 adet | 1 hafta | 12 | 144 | ⬜ | ⬜ | 6 thruster × 2 uç |
| PR-012 | PR-012 | Thruster montaj labor | Local workshop | LW-TM-01 | 1 iş | 1 iş | 1 hafta | 200 | 200 | ⬜ | ⬜ | Thruster monte işçiliği |
| PE-001 | PE-001 | LiPo hücre 3.7V 50Ah | LiPo tedarikçi | LP-3V7-50AH | 12 adet | 12 adet | 4–12 hafta | 45 | 540 | ⬜ | ⬜ | 12S1P |
| PE-002 | PE-002 | Busbar | Battery tedarikçi | BT-BB-01 | 1 set | 1 set | 1 hafta | 35 | 35 | ⬜ | ⬜ | Hücre bağlantıları |
| PE-003 | PE-003 | Hull kasa IP67 | Enclosure tedarikçi | EN-IP67-01 | 1 adet | 1 adet | 2–4 hafta | 140 | 140 | ⬜ | ⬜ | Batarya paketi kutu |
| PE-004 | PE-004 | BMS 12S CAN | CUSTOM/TI BQ76940 | TI-BQ76940-12S | 1 adet | 1 adet | 2–4 hafta | 180 | 180 | ⬜ | ⬜ | SOC/SOH, dengeleme |
| PE-005 | PE-005 | BMS kablosu CAN | Cable tedarikçi | CB-CAN-5M | 5 m | 1 m | 1 hafta | 4 | 20 | ⬜ | ⬜ | BMS-ESC/PDU |
| PE-006 | PE-006 | PDU 48V | Hava aracı elektrik tedarikçi | HT-PDU-01 | 1 adet | 1 adet | 3–6 hafta | 110 | 110 | ⬜ | ⬜ | Fuse, contactor, DC-DC |
| PE-007 | PE-007 | Class T fuse | Fuse tedarikçi | FS-CT-02 | 2 adet | 1 adet | 1 hafta | 25 | 50 | ⬜ | ⬜ | Ana fuse |
| PE-008 | PE-008 | Contactor | Contactor tedarikçi | CT-ML-02 | 2 adet | 1 adet | 2 hafta | 45 | 90 | ⬜ | ⬜ | Batarya-bus bağlantısı |
| PE-009 | PE-009 | EPO düğmesi | Güvenlik tedarikçi | SF-EPO-02 | 2 adet | 1 adet | 1 hafta | 15 | 30 | ⬜ | ⬜ | Merkez + OCS |
| PE-010 | PE-010 | DC-DC 48V→24V | Power tedarikçi | PW-24V-200W | 1 adet | 1 adet | 2 hafta | 55 | 55 | ⬜ | ⬜ | Thruster/servo |
| PE-011 | PE-011 | DC-DC 48V→12V/5V | Power tedarikçi | PW-12V-100W | 1 adet | 1 adet | 2 hafta | 38 | 38 | ⬜ | ⬜ | Elektronikler |
| PE-012 | PE-012 | DC-DC 48V→19V/12V | Power tedarikçi | PW-19V-150W | 1 adet | 1 adet | 2 hafta | 48 | 48 | ⬜ | ⬜ | Mission computer |
| PE-013 | PE-013 | Kablo 48V ana | Cable tedarikçi | CB-48V-5M | 5 m | 1 m | 1 hafta | 8 | 40 | ⬜ | ⬜ | Bataryadan PDU'ya |
| PE-014 | PE-014 | Kablo 12V/24V house | Cable tedarikçi | CB-12V-10M | 10 m | 5 m | 1 hafta | 4 | 40 | ⬜ | ⬜ | House yükleri |
| PE-015 | PE-015 | Fuse holder | Fuse tedarikçi | FS-FH-06 | 6 adet | 1 adet | 1 hafta | 8 | 48 | ⬜ | ⬜ | Her DC-DC ve thruster hattı |
| PE-016 | PE-016 | Shore power connector | Hava aracı tedarikçi | HT-SP-01 | 1 set | 1 set | 2 hafta | 55 | 55 | ⬜ | ⬜ | Kablolu şarj girişi |
| PE-017 | PE-017 | Onboard charger AC/DC | Power tedarikçi | PW-CH-48V | 1 adet | 1 adet | 2–4 hafta | 95 | 95 | ⬜ | ⬜ | Shore power şarjı (opsiyonel) |
| PE-018 | PE-018 | Batarya montaj labor | Local workshop | LW-BM-01 | 1 iş | 1 iş | 1 hafta | 170 | 170 | ⬜ | ⬜ | Paket monte işçiliği |
| WA-001 | WA-001 | Kablo 48V ana | Cable tedarikçi | CB-48V-10M | 10 m | 5 m | 1 hafta | 7 | 60 | ⬜ | ⬜ | Bataryadan PDU'ya |
| WA-002 | WA-002 | Kablo 24V house | Cable tedarikçi | CB-24V-15M | 15 m | 5 m | 1 hafta | 5 | 60 | ⬜ | ⬜ | House yükleri |
| WA-003 | WA-003 | Kablo 12V/5V logic | Cable tedarikçi | CB-12V-10M | 10 m | 5 m | 1 hafta | 3 | 30 | ⬜ | ⬜ | Mantık seviyesi |
| WA-004 | WA-004 | Konnektör seti | Connector tedarikçi | CN-SET-01 | 1 set | 1 set | 1 hafta | 60 | 60 | ⬜ | ⬜ | Tüm cihaz bağlantıları |
| WA-005 | WA-005 | Kablo bağlayıcı | Cable gland tedarikçi | CG-WP-20 | 20 adet | 10 adet | 1 hafta | 3 | 60 | ⬜ | ⬜ | Kutu giriş çıkışları |
| WA-006 | WA-006 | Cable tie | Hardware tedarikçi | HW-CT-100 | 100 adet | 100 adet | 1 hafta | 0.10 | 10 | ⬜ | ⬜ | Kablo düzeni |
| WA-007 | WA-007 | Cable wrap | Cable tedarikçi | CW-SP-5M | 5 m | 5 m | 1 hafta | 4 | 20 | ⬜ | ⬜ | Kablo koruması |
| WA-008 | WA-008 | Conformal coating | Kimyasal tedarikçi | CH-CC-1L | 1 litre | 1 litre | 1 hafta | 25 | 25 | ⬜ | ⬜ | PCB koruması |
| WA-009 | WA-009 | Heat shrink | Electrical tedarikçi | EL-HS-01 | 1 set | 1 set | 1 hafta | 15 | 15 | ⬜ | ⬜ | Kablo birleşim noktaları |
| WA-010 | WA-010 | Montaj labor | Local workshop | LW-WA-01 | 1 iş | 1 iş | 1 hafta | 240 | 240 | ⬜ | ⬜ | Tüm kablolama ve montaj |
| WA-011 | WA-011 | Multimeter | Test tedarikçi | TE-MM-01 | 1 adet | 1 adet | 1 hafta | 40 | 40 | ⬜ | ⬜ | Voltaj/akım ölçümü |
| WA-012 | WA-012 | Battery tester | Test tedarikçi | TE-BT-01 | 1 adet | 1 adet | 1 hafta | 55 | 55 | ⬜ | ⬜ | Batarya sağlığı testi |

**Genel Toplam: 12.503 USD (prototip bazında)**

---

## 4. Güvenlik / Lisans Taraması (Elektronik Bileşenler)

| Bileşen | BOM ID | Vulnerability Scan | Lisans Deneti | Not |
|---------|--------|--------------------|---------------|-----|
| STM32H743 | PE-004 (BMS), firmware | ⬜ | ⬜ | MCU, firmware lisansı gerekli |
| STM32L476 | Safety MCU | ⬜ | ⬜ | Safety MCU, sertifikalı SW gerekli |
| Jetson Orin Nano / RPi 5 | Mission computer | ⬜ | ⬜ | Embedded Linux, lisans deneti gerekli |
| BQ76940 | PE-004 | ⬜ | ⬜ | BMS IC, tedarikçi datasheet gerekli |
| u-blox ZED-F9P | Navigasyon | ⬜ | ⬜ | GNSS modülü, sertifikasyon gerekli |
| LTE/4G modem | İletişim | ⬜ | ⬜ | Spectrum lisansı gerekli (ülke bazlı) |

> **Not:** ⬜ = Henüz tamamlanmamış. Tedarikçi onayı ve güvenlik/lisans taraması imalat öncesi tamamlanmalıdır.

---

## 5. Kabul Kriterleri

| No | Kontrol | Kabul Kriteri | Yöntem |
|----|---------|---------------|--------|
| SB-01 | Tüm parçalar ASL'de listeli | %100 kapsama | ASL karşılaştırması |
| SB-02 | Tedarikçi onay durumu | ⬜ → ✅ (iltifa) | Tedarikçi sözleşmesi |
| SB-03 | CoC mevcut | Kritik parçalar için %100 | Tedarikçi belgeleri |
| SB-04 | MOQ ve lead time belirtilmiş | Tüm parçalar | BOM karşılaştırması |
| SB-05 | Güvenlik/lisans tarama | Elektronik bileşenler için | Tarama raporu |

---

## 6. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için tedarikçi onayı ve sözleşmesi gerekir.
- Tüm fiyatlar tahmindi ve tedarikçiye/bölgeye göre değişir.
- Gerçek fatura ve sipariş tedarikçiden alınmalıdır.