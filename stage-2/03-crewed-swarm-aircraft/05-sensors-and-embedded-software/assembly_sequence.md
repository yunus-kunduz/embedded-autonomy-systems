# Montaj Sırası — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz fiziksel montaj adımlarını içerir; gerçek inşaat için hava aracı ve elektrik mühendisi onayı gerekir. Sıfırdan monte etmek için bu kılavuzun yanında CAD, BOM ve PCB dosyaları gereklidir.

---

## 1. Montaj Sırası (Adım Adım)

| Adım | Açıklama | Bileşenler | Kritik Nokta |
|------|----------|------------|--------------|
| 1 | Airframe alt üs montajı | CFRP detail parts, layup, cure, NDI, trim, drill | CFRP ply book, NDI planı |
| 2 | Metal fitting montajı | 7075-T6 CNC, titanium/steel fittings | Heat treat, surface finish |
| 3 | Sub-assembly montajı | Jigs, sealant, fasten, torque, check | Torque çizime göre |
| 4 | Final assembly | Systems install, fuel/electrical test, engine install | Threadlocker, witness marks |
| 5 | Payload bay montajı | Bay structure, door rig, lock check | Payload safe/arm final assembly item |
| 6 | Gate assembly | Non-pyrotechnic actuator, latch test, safe/arm interlock | Tek fail-closed path |
| 7 | Cells montajı | Serialise, mass check, install, inventory test | Lot/serial traceability |
| 8 | Batarya paketi montajı | 4,900 kg fuel equivalent, 6 kWh emergency battery | Hücre sınıflandırması |
| 9 | BMS montajı ve kablolama | BMS PCB, hücre voltajı sensörleri | Galvanik izolasyon |
| 10 | PDU montajı ve kablolama | PDU, fuse, contactor, DC-DC | Ana fuse, contactor |
| 11 | DC-DC dönüştürücü montajı | 270 V DC → 28 V DC essential + emergency | İzolasyon, fuse |
| 12 | Flight controller montajı | STM32H743 PCB | CAN-FD, UART, PWM |
| 13 | Safety MCU montajı | STM32L476/TMS570 PCB | Motor-enable relay, watchdog |
| 14 | Mission computer montajı | Jetson/Raspberry Pi PCB | Ethernet, USB, GPIO |
| 15 | RTK-GNSS montajı | GNSS alıcısı, anten | Gökten görünürlük |
| 16 | IMU montajı | 9-DOF IMU | Merkez eksenine yakın |
| 17 | Kompas montajı | Elektronik kompas | Manyetik keineden uzak |
| 18 | AESA radar montajı | Civil modes, antenna | 156-162 MHz, lisans |
| 19 | Kamera montajı | USB/MIPI/ETH kamera | Görüş alanı, ışık |
| 20 | AIS/VHF montajı | Transponder, radyo, anten | 156-162 MHz, lisans |
| 21 | Radyo modem montajı | LTE/4G/5G modem | Kıyısel link |
| 22 | Kablolama (tüm sistem) | Tüm kablolar, konnektörler | Kablo eşleme, etiketleme |
| 23 | Güç testi (yükせず) | 270 V DC bus, fuse, contactor | Kısa devre testi |
| 24 | İletişim testi | CAN-FD, UART, Ethernet | Paket kaybı, gecikme |
| 25 | Sensör testi | Tüm sensörler | Kalibrasyon, değer aralığı |
| 26 | Kontrol testi | Thrusters, servo | Yön, güç, fail-safe |
| 27 | Fail-safe testi | Watchdog, motor-enable kilit | Güç kesildiğinde thrust = 0 |
| 28 | Payload gate testi | Tek fail-closed gate | Interlock'lar, crew approval |
| 29 | Hava sızdırmazlık testi | Fuselage, kutu, konnektörler | IP67/IP68, kein sızdırmazlık |

---

## 2. Kritik Montaj Noktaları

| Nokta | Açıklama | Önlem |
|-------|----------|-------|
| CFRP layup | Ply book ve cure schedule | NDI planı, cure records |
| Metal fittings | CNC → deburr → heat treat → surface finish | First-article measurement |
| Sub-assembly torque | Torque specifications, threadlocker | Witness marks |
| Payload safe/arm | Crew-accessible, final assembly item | Final assembly check |
| Batarya hücre seri/paralel | 4,900 kg fuel, 6 kWh emergency | Hücre sınıflandırması (OCV/DC IR) |
| BMS izolasyon izleme | ≥10 MΩ (≤270V sistemler) | İzolasyon direnci testi |
| PDU ana fuse | Class T (270V, 200-400A) | Batarya'nın en yakındaki noktada |
| Motor-enable relay | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF |
| Watchdog zinciri | Mission Computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 |
| Konnektör su sızdırmazlığı | Marine grade, IP67/IP68 | Kablo giriş çıkış noktaları |
| Conformal coating | Paralen/Kapton | Nem ve korozyon karşıtı |
| AESA radar | Civil modes only, no electronic attack | Spectrum lisansı |

---

## 3. Montaj Süresi Tahmini

| Kategori | Süre (saat) | Not |
|----------|-------------|-----|
| Airframe montajı | 40-60 | CFRP layup, cure, NDI, metal fittings |
| Sub-assembly | 20-30 | Jigs, sealant, fasten, torque |
| Final assembly | 30-40 | Systems install, fuel/electrical, engine |
| Batarya/BMS/PDU | 12-18 | 4,900 kg fuel equivalent, 6 kWh emergency |
| Elektronik montajı | 12-20 | 6 PCB, konnektörler, kablolar |
| Sensör montajı | 8-12 | GNSS, IMU, kompas, AESA, kamera |
| Kablolama | 20-30 | Tüm sistem, etiketleme, test |
| Test ve kalibrasyon | 12-20 | Güç, iletişim, sensör, fail-safe |
| **Toplam** | **154-230** | İki kişi, 3-4 hafta |

---

## 4. Montaj Sonrası İlk Kontroller

| Kontrol | Yöntem | Kabul Kriteri |
|---------|--------|---------------|
| Airframe düzlük ve hizalama | CMM / Ölçüm | CFRP layup toleransı |
| 270 V DC bus gerilimi | Multimetre | 270 V nominal |
| Tüm fuse'lar | Görsel + okuma | Kesilmemiş |
| Kontactor çalışması | Gerçekleştir | Açık/kapalı düzgün |
| CAN-FD iletişimi | Osciloskop / Logic analizör | Paket kaybı yok |
| Watchdog çalışması | Kesme testi | Motor-enable OFF |
| Thrusters çalışma | Düşük güç | Yön doğru |
| GNSS fix | Harita görüntüsü | ±0.5 m doğruluk |
| Payload gate | Interlock testi | Tüm interlock'lar reddediyor |
| Sızdırmazlık | Hava basınç testi | IP67/IP68, sızdırmazlık yok |

---

## 5. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel montaj için hava aracı ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.