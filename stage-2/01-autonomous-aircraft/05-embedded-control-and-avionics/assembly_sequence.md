# Montaj Sırası — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P9 (Montaj, Entegrasyon, Test)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. Montaj Sırası (Adım Adım)

| Adım | Açıklama | Bileşenler | Kritik Nokta |
|------|----------|------------|--------------|
| 1 | Gövde iki yarığını birleştirme | Kiel, fuselage plating, frame | Hava sızdırmazlık (IP67/IP68) |
| 2 | Frame lerin monte edilmesi | Frame (11 adet/fuselage) | Düzlük ve hizalama |
| 3 | Alt fuselage plating'in monte edilmesi | Plating (WL3'e kadar) | Kaynak kaynağı, kıvam |
| 4 | Yan fuselage plating'in monte edilmesi | Plating (WL3-WL4) | Hava sızdırmazlık |
| 5 | Deck plating'in monte edilmesi | Deck plakaları | Ağırlık dağılımı |
| 6 | Bulwark'in monte edilmesi | Deck kenar duvarı | Güvenlik (düşüş önleme) |
| 7 | Transom'un monte edilmesi | Pop duvarı, VTOL motor montaj noktası | Thruster hizalama |
| 8 | Kiel shoe / wear strip'in monte edilmesi | Kiel koruması | İniş / kalkma sırasında zemin teması |
| 9 | Batarya paketi montajı | LiPo 12S1P (44.4V 50Ah), BMS | Hücre sınıflandırması, seri/paralel |
| 10 | BMS montajı ve kablolama | BMS PCB, hücre voltajı sensörleri | Galvanik izolasyon |
| 11 | PDU montajı ve kablolama | PDU, fuse, contactor, EPO | Ana fuse (Class T), contactor |
| 12 | DC-DC dönüştürücü montajı | 48V→24V/12V/5V/19V | İzolasyon, fuse |
| 13 | Real-Time Controller montajı | STM32H743 PCB | CAN-FD, UART, PWM |
| 14 | Safety MCU montajı | STM32L476/TMS570 PCB | Motor-enable relay, watchdog |
| 15 | Mission Computer montajı | Jetson/Raspberry Pi PCB | Ethernet, USB, GPIO |
| 16 | RTK-GNSS montajı | GNSS alıcısı, anten | Gökten görünürlük |
| 17 | IMU montajı | 9-DOF IMU | Merkez eksenine yakın |
| 18 | Kompas montajı | Elektronik kompas | Manyetik keineden uzak |
| 19 | Speed log montajı | Hız sensörü | Hava akışına açı |
| 20 | Echosounder montajı | Transducer pod | Appendage draft (+0.20 m) |
| 21 | Kamera montajı | USB/MIPI/ETH kamera | Görüş alanı, ışık |
| 22 | AIS/VHF montajı | Transponder, radyo, anten | 156-162 MHz, lisans |
| 23 | Radyo modem montajı | LTE/4G/5G modem | Kıyısel link |
| 24 | Kablolama (tüm sistem) | Tüm kablolar, konnektörler | Kablo eşleme, etiketleme |
| 25 | Güç testi (yükせず) | 48V DC bus, fuse, contactor | Kısa devre testi |
| 26 | İletişim testi | CAN-FD, UART, Ethernet | Paket kaybı, gecikme |
| 27 | Sensör testi | Tüm sensörler | Kalibrasyon, değer aralığı |
| 28 | Kontrol testi | Thrusters, servo | Yön, güç, fail-safe |
| 29 | Fail-safe testi | Watchdog, motor-enable kilit | Güç kesildiğinde thrust = 0 |
| 30 | Payload gate testi | Tek fail-closed gate | Interlock'lar, crew approval |
| 31 | Hava sızdırmazlık testi | Fuselage, kutu, konnektörler | İp67/IP68, kein sızdırmazlık |
| 32 | Hava içi ilk test | Hafif rüzgarlı koşullarda | Operasyonel 테스트 |

---

## 5. Kritik Montaj Noktaları

| Nokta | Açıklama | Önlem |
|-------|----------|-------|
| Batarya hücre seri/paralel | 12S1P (12 × 3.7V = 44.4V) | Hücre sınıflandırması (OCV/DC IR) |
| BMS izolasyon izleme | ≥10 MΩ (≤65V sistemler) | İzolasyon direnci testi |
| PDU ana fuse | Class T (58V, 200-400A) | Batarya'nın en yakındaki noktada |
| Motor-enable relay | Normal-energized + NO kontakt | Güç kesildiğinde otomatik OFF |
| Watchdog zinciri | Mission Computer ↔ Safety MCU | Heartbeat kesildiğinde thrust = 0 |
| Konnektör su sızdırmazlığı | Marine grade, IP67/IP68 | Kablo giriş çıkış noktaları |
| Conformal coating | Paralen/Kapton | Nem ve korozyon karşıtı |
| Thruster azimuth hizalama | ±30° döngü | Mekanik bağlanma yok |
| Transducer pod draft | +0.20 m (eğer varsa) | Zemine temas yok |

---

## 6. Montaj Süresi Tahmini

| Kategori | Süre (saat) | Not |
|----------|-------------|-----|
| Gövde montajı | 30-40 | İki fuselage, frame, plating |
| Mekanik montaj | 15-25 | Transom, VTOL motor montajı |
| Batarya/BMS/PDU | 12-18 | Hücre spakleme, BMS montajı |
| Elektronik montaj | 12-20 | 5 PCB, konnektörler, kablolar |
| Sensör montajı | 6-10 | GNSS, IMU, kompas, Lidar, kamera |
| Kablolama | 20-30 | Tüm sistem, etiketleme, test |
| Test ve kalibrasyon | 12-20 | Güç, iletişim, sensör, fail-safe |
| **Toplam** | **105-160** | İki kişi, 2-3 hafta |

---

## 7. Gereken Araçlar

| Alet | Kullanım |
|------|----------|
| Kaynak makinesi (TIG/MIG) | Aluminium fuselage kaynak |
| Delme makinesi | Frame ve plating delikleri |
| Tornavida seti | Elektronik montajı |
| Çapana | Kablo kesme |
| Multimetre | Voltaj/akım ölçümü |
| Isı katlayıcı | Heat shrink kablo birleşimleri |
| Conformal coating spreyi | PCB koruması |
| Hava sızdırmazlık testi pompası | Fuselage sızdırmazlık testi |
| Kalibre edilmiş ağırlık | Payload testi |

---

## 8. Montaj Sonrası İlk Kontroller

| Kontrol | Yöntem | Kabul Kriteri |
|---------|--------|---------------|
| Fuselage hava sızdırmazlığı | Havaya çıkarma (kontrollü) | Sızdırmazlık yok |
| 48V DC bus gerilimi | Multimetre | 44.4-50.4V (LiPo nominal) |
| Tüm fuse'lar | Görsel + okuma | Kesilmemiş |
| Kontactor çalışması | Gerçekleştir | Açık/kapalı düzgün |
| CAN-FD iletişimi | Osciloskop/lalog | Paket kaybı yok |
| Watchdog çalışması | Kesme testi | Motor-enable OFF |
| Thrusters çalışma | Düşük güç | Yön doğru, azimut ±30° |
| GNSS fix | Harita görüntüsü | ±0.5 m doğruluk |
| Payload gate | Interlock testi | Tüm interlock'lar reddediyor |

---

## 8. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel montaj için hava aracı mühendisi ve elektrik mühendisi onayı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.

---

**Sonraki adım:** `cable_routing.md` — Kablo yollarını ve koruma.