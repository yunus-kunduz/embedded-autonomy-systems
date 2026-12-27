# Operasyon ve Kullanım Kılavuzu — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P8 — Mission and Swarm (Operations Manual)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz operasyonel referanstır. Fiziksel operasyon için yetkili operatör, deniz operations onayı ve güvenlik kılıcı gerekir. Bu depo **sertifikalı bir deniz aracı veya gerçek deniz denemesini temsil etmez**.

---

## 1. Amaç ve Kapsam

Bu kılavuz, Proje 04 Autonomous Underwater Vehicle'ın güvenli operasyonunu tanımlar. Fabrika, bu depoya sadece bakarak AUV'yi işletebilmeli; test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) herhangi bir ek işletme belgesine ihtiyaç duymamalıdır.

**Güvenlik sınırı:** Bu AUV silahlı değildir. Silah, efektör, mühimmat, ateşleme veya hedefleme işlevi yoktur. Sivil/endüstriyel deniz altı harita, araştırma ve inceleme için tasarlanmıştır.

---

## 2. Sistem Özeti

| Özellik | Değer |
|---------|-------|
| Platform | Battery-powered, untethered AUV |
| Ödev | Seabed mapping, research, underwater inspection |
| Derinlik | 100 m design depth |
| Görev süresi | 4 hour mission |
| Toplam kütle | 60 kg (5 kg payload) |
| Hız | 1.5 m/s cruise / 2.5 m/s max / 0.5 m/s design current |
| Boyut | 1.5–2.0 m length, 250–350 mm diameter |
| Güç | 48 V nominal DC, 40 Ah pack class, 15–20 % reserve |
| Navigasyon | INS, DVL, pressure/depth, GNSS at surface, magnetometer, forward sonar |
| Kontrol | Distributed embedded control (STM32 real-time + independent safety MCU + mission computer) |
| Doğruluk | ±10 cm depth, ±2° heading, <0.5 % of travelled distance navigation error |
| Swarm | Stage 2 `swarm-core` contract as `UNDERWATER_VEHICLE`, acoustic-link latency (`d/1500 m/s`), surface lost-link plan |

---

## 3. Mimari Özeti

| Bileşen | Sorumluluk | Safety-critical |
|---------|------------|-----------------|
| Mission computer (Jetson Orin NX class) | Perception, mission planning, operator interface | Hayır (advisory only) |
| Real-time controller (STM32H7 class) | Depth/heading control loops, thruster allocation, payload gate | Hayır (safety MCU gate ile) |
| Independent safety MCU (STM32G4 class) | Leak detection, over-depth protection, emergency ascent, motor-enable | Evet (independent) |

---

## 4. Operasyon Modları

| Mod | Açıklama | Yetki |
|-----|----------|-------|
| SAFE | Tüm sistemler kilitli, thrusters safe | Ground crew |
| ARMED | Sistem hazır, thrust = 0, kontrol aktif | Pilot-in-command |
| DIVING | 100 m'ye iniş | Otonom |
| CRUISING | 1.5 m/s kruvar seyahat | Otonom |
| SURVEYING | Deniz tabanı haritası / inceleme | Otonom / HOTL |
| ASCENDING | Güvenli çıkış | Otonom |
| SURFACED | Yüzeyde, GNSS fix, iletişim | Otonom / Pilot |
| EMERGENCY_ASCENT | Kritik arızada acil çıkış | Safety MCU |
| SAFE_STOP | Thrusters to safe state, payload locked | Otonom / Failsafe |

---

## 5. Operasyonel Sınırlar

| Sınır | Değer | Not |
|-------|-------|-----|
| Design depth | 100 m | Absolute pressure 1,106,850 Pa at 100 m |
| Differential pressure | 1,005,525 Pa at 100 m | Internal 1 atm |
| Mission energy | 1,072 Wh required, 1,231 Wh usable | +159 Wh margin (nominal) |
| Counter-current energy | ~2,475 Wh needed at 0.5 m/s head current | Pack 1,924 Wh — **insufficient**, ~3.1 h endurance |
| Max speed | 2.5 m/s | 3 × 50 N thrusters |
| Depth control | ±10 cm | — |
| Heading control | ±2° | — |
| Navigation error | <0.5 % of distance | ESKF |
| Battery reserve | 20 % safe-stop, 5 % critical | — |

---

## 6. Misyon Öncesi Kontrol Listesi

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|---------------|-------|
| MT-01 | AUV muayene | Hull, thrusters, sensörler | Sızdırmazlık yok, mekanik arıza yok | ☐ |
| MT-02 | Batarya şarjı | %100 şarjlı, bağlantılar sıkı | %100, arıza yok | ☐ |
| MT-03 | BMS testi | Hücre voltajı, akım, sıcaklık | Tüm sensörler bağlı | ☐ |
| MT-04 | GNSS fix testi (yüzeyde) | Konum doğruluğu | ±0.5 m | ☐ |
| MT-05 | ESKF testi | Navigasyon doğruluğu | <0.5 % of distance | ☐ |
| MT-06 | Fail-safe testi | Watchdog, motor-enable kilit | Güç kesildiğinde thrust = 0 | ☐ |
| MT-07 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| MT-08 | Leak sensörü testi | Hull sızdırmazlığı | Thrusters to safe state, payload locked | ☐ |
| MT-09 | Over-depth testi | Derinlik sensörü | 100 m limit enforcement | ☐ |
| MT-10 | Hava sızdırmazlık testi | Hull, kutu, konnektörler | IP68, sızdırmazlık yok | ☐ |

---

## 7. Misyon Sırasında Prosedürler

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Normal misyon | Otonomi seyahat, operatör izlemesi | HOTL |
| Derinlik sınırı aşımı | Emergency ascent (if safe) | Safety MCU |
| Sızdırmazlık tespiti | Thrusters to safe state, payload locked, emergency ascent | Safety MCU |
| Batarya düşük (%20) | Hard abort, güvenli çıkış | Otonom sistem |
| Batarya crítico (%5) | Drift, beacon only | Otonom sistem |
| DVL dropout | ESKF warns, dead-reckoning grows, mission manager warned | Otonom sistem |
| Link kaybı (sualtı) | Acoustic-link latency, surface lost-link plan | Otonom sistem |
| Acil durdurma | Thrusters to safe state, payload locked | Otonom sistem / Safety MCU |

---

## 8. Misyon Sonrası Prosedürler

| No | İşlem | Açıklama |
|----|-------|----------|
| MP-01 | Misyon sonrası muayene | Hull, thrusters, sensörler, konnektörler |
| MP-02 | Batarya çıkarma ve şarj | %30 seviyesine indir, şarjla |
| MP-03 | Kayıt dışa aktarım | Misyon verilerini dışa aktar |
| MP-04 | Arıza kaydı | Herhangi bir arıza/olayı kaydet |
| MP-05 | Bakım planı | 6 ayda bir hull sızdırmazlık kontrolü |

---

## 9. Acil Durum Prosedürleri

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Hull sızdırmazlığı | Emergency ascent, güvenli yere taşı | Safety MCU / Operator |
| Batarya aşınması | Emergency ascent / hard abort | Otonom sistem |
| Kontrol kaybı | Fail-safe devreye girer, SAFE_STOP | Otonom sistem |
| Over-depth | Emergency ascent, thrusters safe | Safety MCU |
| Leak tespiti | Thrusters to safe state, payload locked | Safety MCU |
| İletişim kaybı | Surface lost-link plan, beacon | Otonom sistem |
| Enerji kritiği | Reserve floor → hard abort | Otonom sistem |

---

## 10. Bakım Zamanlaması

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Hull sızdırmazlık kontrolü | 6 ayda bir | Basınç testi, görsel kontrol |
| Thruster bakımı | 6 ayda bir | Propeller, motor, housing kontrolü |
| Batarya bakımı | Her 50 döngüde bir | Hücre sınıflandırması, BMS |
| Konnektör kontrolü | 3 ayda bir | Gasket bozulması, korozyon |
| Conformal coating kontrolü | 1 yılda bir | PCB kaplama bozulması |
| Safety MCU testi | 6 ayda bir | Watchdog, leak, over-depth, emergency ascent |

---

## 11. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel operasyon için yetkili operatör ve deniz operations onayı gerekir.
- Pool test, sea trial, pressure chamber testi gerekir.
- Gerçek operasyonel kanıt için deniz denemesi gerekir.
- Sertifikasyon, deniz navigatebilirliği veya operasyonel serbest bırakma yapılamaz (test ve sertifikasyon dışı).
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor (−2.23 kg); hull mimarisi revize edilmeli.
- **Counter-current energy:** 0.5 m/s head current reduces endurance to ~3.1 h; larger pack or mission limit required.