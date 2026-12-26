# Montaj Kontrol Listesi — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Montaj Öncesi Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| AC-01 | Gövde CAD/offsets dosyaları mevcut | `03-mechanical-and-hydrodynamics/hull/` | ☐ | |
| AC-02 | Tam BOM tamamlandı | `03-mechanical-and-hydrodynamics/bom/` | ☐ | |
| AC-03 | PCB şemaları mevcut | `05-embedded-control-and-avionics/pcb/` | ☐ | |
| AC-04 | Kaynak kodu mevcut | `05-embedded-control-and-avionics/`, `06-`, `07-`, `08-` | ☐ | |
| AC-05 | Hava aracı mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-06 | Elektrik mühendisi onayı | Dış yürütme gereklidir | ☐ | |
| AC-07 | Tüm parçalar BOM ile eşleşiyor | Parça no, adet, tedarikçi | ☐ | |
| AC-08 | PCB'ler DRC'den geçti | Design Rule Check | ☐ | |
| AC-09 | Kablo kalınlıkları uygun | 48V DC için 4 mm² minimum | ☐ | |
| AC-10 | Konnektörler hava/su geçirmez | Hava aracı grade, IP67/IP68 | ☐ | |

---

## 2. Gövde Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| HM-01 | Kiel monte edildi | Fuselage en alt nokta | ☐ | |
| HM-02 | Frame ler monte edildi | 11 adet, 0.25 m aralık | ☐ | |
| HM-03 | Alt fuselage plating monte edildi | WL3'e kadar | ☐ | |
| HM-04 | Yan fuselage plating monte edildi | WL3-WL4 | ☐ | |
| HM-05 | Deck plating monte edildi | Üst yüzey | ☐ | |
| HM-06 | Bulwark monte edildi | Deck kenar duvarı | ☐ | |
| HM-07 | Transom monte edildi | Pop duvarı, VTOL motor montajı | ☐ | |
| HM-08 | Kiel shoe monte edildi | İniş / kalkma koruması | ☐ | |
| HM-09 | Fuselage iç kaplama (conformal coating) | Paralen/Kapton | ☐ | |
| HM-10 | Lifting eyes monte edildi | 4 adet, 150 kg kapasite | ☐ | |
| HM-11 | Recovery handles monte edildi | 4 adet, 50 kg kapasite | ☐ | |

---

## 3. Güç ve Enerji Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| PE-01 | LiPo hücreler sınıflandırıldı | OCV/DC IR eşleme | ☐ | |
| PE-02 | Batarya paketi monte edildi | 12S1P, 44.4V, 50Ah | ☐ | |
| PE-03 | BMS montajı ve kablolama | Hücre voltajı, akım, sıcaklık | ☐ | |
| PE-04 | PDU montajı ve kablolama | Fuse, contactor, EPO | ☐ | |
| PE-05 | DC-DC dönüştürücüler monte edildi | 48V→24V/12V/5V/19V | ☐ | |
| PE-06 | Ana fuse (Class T) monte edildi | 58V, 200-400A | ☐ | |
| PE-07 | Contactor monte edildi | Magnetic latching, 200A+ | ☐ | |
| PE-08 | EPO düğmesi monte edildi | Merkez + OCS uzaktan | ☐ | |
| PE-09 | Shore power girişi monte edildi | Conductive / IPT | ☐ | |
| PE-10 | Batarya montaj testi yapıldı | Paket monte testi | ☐ | |

---

## 4. Elektronik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| EL-01 | Mission Computer montajı | Jetson/Raspberry Pi | ☐ | |
| EL-02 | Real-Time Controller montajı | STM32H743 | ☐ | |
| EL-03 | Safety MCU montajı | STM32L476/TMS570 | ☐ | |
| EL-04 | PCB'ler conformal coating ile kaplandı | Tuzlu su ve nem karşıtı | ☐ | |
| EL-05 | Tüm PCB konnektörleri monte edildi | Hava aracı grade | ☐ | |
| EL-06 | CAN-FD iletişimi test edildi | RTC ↔ Mission Computer | ☐ | |
| EL-07 | UART/RS485 iletişimi test edildi | RTC ↔ Safety MCU | ☐ | |
| EL-08 | Watchdog zinciri test edildi | Heartbeat → Motor-enable | ☐ | |
| EL-09 | Motor-enable relay test edildi | Güç kesildiğinde OFF | ☐ | |
| EL-10 | Elektronik montaj testi yapıldı | Tüm PCB'ler çalışıyor | ☐ | |

---

## 5. Propulsion Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| PR-01 | Thruster motorlar monte edildi | 4× VTOL + 2× Forward, BLDC | ☐ | |
| PR-02 | ESC'ler monte edildi | 6 adet, 48V 60A | ☐ | |
| PR-03 | Propellerlar monte edildi | 6 adet | ☐ | |
| PR-04 | Azimuth mekanizması monte edildi | ±30° döngü | ☐ | |
| PR-05 | Thruster housing monte edildi | Hava geçirmez kapsül | ☐ | |
| PR-06 | Thruster ESC kablolama yapıldı | 4 mm², circular hava aracı | ☐ | |
| PR-07 | Thruster testi yapıldı | Düşük güç, yön doğru | ☐ | |
| PR-08 | Azimuth testi yapıldı | ±30° döngü, bağlanma yok | ☐ | |

---

## 6. Navigasyon ve Sensör Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| NS-01 | RTK-GNSS montajı | Alıcısı + anten | ☐ | |
| NS-02 | IMU montajı | 9-DOF, merkez eksenine yakın | ☐ | |
| NS-03 | Kompas montajı | Elektronik, manyetik keineden uzak | ☐ | |
| NS-04 | Barometre montajı | Hava basıncı sensörü | ☐ | |
| NS-05 | Optical flow sensörü montajı | Düşük rakım hız ölçümü | ☐ | |
| NS-06 | Lidar montajı | Engel önleme / SAR | ☐ | |
| NS-07 | Kamera montajı | USB/MIPI/ETH | ☐ | |
| NS-08 | AIS montajı | Transponder, Class B | ☐ | |
| NS-09 | VHF montajı | Radyo, 156-162 MHz | ☐ | |
| NS-10 | Radyo modem montajı | LTE/4G/5G | ☐ | |
| NS-11 | Sensör kalibrasyonu yapıldı | Tüm sensörler | ☐ | |

---

## 7. Güvenlik Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| SF-01 | Leak sensörleri monte edildi | 3 adet, fuselage kompartmanları | ☐ | |
| SF-02 | Derinlik sensörü monte etti | Over-depth protection | ☐ | |
| SF-03 | EPO düğmesi monte edildi | Merkez + OCS uzaktan | ☐ | |
| SF-04 | Alarm (LED/izmarit) monte edildi | İç ve dış | ☐ | |
| SF-05 | Safety kablolama yapıldı | Direct wiring, fail-safe | ☐ | |
| SF-06 | Safety konnektörler monte edildi | Hava / su geçirmez | ☐ | |
| SF-07 | Safety montaj testi yapıldı | Sensör ve alarm | ☐ | |

---

## 8. Kablolama Montaj Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| WA-01 | 48V ana kablo monte edildi | Batarya → PDU | ☐ | |
| WA-02 | Thruster kabloları monte edildi | 6 adet, 4 mm² | ☐ | |
| WA-03 | DC-DC kabloları monte edildi | 3 adet | ☐ | |
| WA-04 | Sensör kabloları monte edildi | Tüm sensörler | ☐ | |
| WA-05 | CAN-FD/UART kabloları monte edildi | RTC ↔ Mission Computer | ☐ | |
| WA-06 | Konnektörler monte edildi | Tüm PCB'ler | ☐ | |
| WA-07 | Kablo gland'lar monte edildi | Tüm kutu giriş çıkışları | ☐ | |
| WA-08 | Conformal coating yapıldı | PCB'ler | ☐ | |
| WA-09 | Kablo etiketleme tamamlandı | Sıra no, kaynak, hedef, fonksiyon | ☐ | |
| WA-10 | Kablolama testi yapıldı | Continuity, izolasyon, gerilim | ☐ | |

---

## 9. Test Kontrol Listesi

| No | Kontrol | Açıklama | Durum | Not |
|----|---------|----------|-------|-----|
| TE-01 | Güç testi (yükせず) | 48V DC bus, fuse, contactor | ☐ | |
| TE-02 | İletişim testi | CAN-FD, UART, Ethernet | ☐ | |
| TE-03 | Sensör testi | Tüm sensörler | ☐ | |
| TE-04 | Kontrol testi | Thrusters, servo | ☐ | |
| TE-05 | Fail-safe testi | Watchdog, motor-enable kilit | ☐ | |
| TE-06 | Payload gate testi | Tek fail-closed gate | ☐ | |
| TE-07 | Hava sızdırmazlık testi | Fuselage, kutu, konnektörler | ☐ | |
| TE-08 | Hava içi ilk test | Hafif rüzgarlı koşullarda | ☐ | |

---

## 10. Montaj Tamamlama Onayı

| Rol | İsim | Tarih | İmza | Onay |
|-----|------|-------|------|------|
| Montaj Mühendisi | | | | ☐ |
| Elektrik Mühendisi | | | | ☐ |
| Hava Aracı Mühendisi | | | | ☐ |
| Kalite Kontrol | | | | ☐ |
| Proje Lideri | | | | ☐ |

---

## 11. Sınırlılıklar

- Bu kontrol listesi host-reference / plans onlydır.
- Fiziksel montaj için hava aracı mühendisi ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.

---

**Sonraki adım:** `safety_checks.md` — Montaj öncesi ve sonrası güvenlik kontrolleri.