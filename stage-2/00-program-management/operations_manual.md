# Operasyon ve Kullanım Kılavuzu — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P7 — Mission Autonomy and Failsafe (Operations Manual)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz operasyonel referanstır. Fiziksel uçuş için yetkili operatör, hava alanı onayı ve güvenlik kılıcı gerekir. Bu depo **sertifikalı bir uçak veya gerçek uçuş testini temsil etmez**.

---

## 1. Amaç ve Kapsam

Bu kılavuz, Proje 01 Autonomous Hybrid VTOL Aircraft'ın güvenli operasyonunu tanımlar. Fabrika, bu depoya sadece bakarak ürünü işletebilmeli; test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) herhangi bir ek işletme belgesine ihtiyaç duymamalıdır.

**Güvenlik sınırı:** Bu ürün silahlı değildir. Silah, efektör, mühimmat, ateşleme veya hedefleme işlevi yoktur. Sivil endüstriyel yük bırakma yalnızca doğrulanmış boşaltma bölgesi, kimliklendirilmiş iki adımlı HITL onayı, fail-closed bırakma kilidi ve fizikli safe/arm kilidi ile izinlidir.

---

## 2. Sistem Özeti

| Özellik | Değer |
|---------|-------|
| Platform | Hibrit sabit kanat + VTOL (düşey kalkış/iniş) |
| Ödev | Sivil/endüstriyel BVLOS kargo, inceleme, harita, çevre izleme, SAR destek, af yardım kargo bırakma |
| Kontrol | Uzaktan denetlenmiş otonomi, HITL/HOTL yetkisi, operatör geçişi, geofence/irtifa koridor uyluluğu, detect-and-avoid, deterministic failsafe |
| Yük | Sivil kamera, LiDAR, cargo-lock/mass/CG izleme, HITL onaylı sivil af yardım kargo bırakma |
| Güvenlik | Fail-closed kargo bırakma, motor-enable relay, watchdog, leak sensörü, over-depth/over-altitude koruma |

---

## 3. Operasyon Modları

| Mod | Açıklama | Yetki |
|-----|----------|-------|
| DISARMED | Tüm sistemler kapalı, thrust = 0 | Ground crew |
| ARMED | Sistem hazır, thrust = 0, kontrol aktif | Pilot-in-command |
| HOVER | Düşey uçuş, sabit pozisyon | Pilot / Otonom |
| TRANSITION | Düşey → kanatsal geçiş | Otonom |
| FORWARD_FLIGHT | Kanatsal kruvar uçuş | Otonom / Pilot |
| LANDING | Düşüş ve iniş | Otonom / Pilot |
| EMERGENCY | Acil durum, failsafe devreye girer | Otonom sistem |
| SAFE | Tüm sistemi güvenli duruma getirir | Otonom sistem |

---

## 4. Operasyonel Sınırlar

| Sınır | Değer | Not |
|-------|-------|-----|
| Maksimum irtifa | 120 m | `max_altitude_m` config |
| Minimum hız | 0 m/s | `min_airspeed_mps` |
| Maksimum hız | 30 m/s | `max_airspeed_mps` |
| Maksimum bankaç | 0.785 rad (45°) | `max_bank_rad` |
| Maksimum pitch | 0.524 rad (30°) | `max_pitch_rad` |
| Rüzgar sınırı | < 15 m/s | Uçuş öncesi kontrol |
| Rüzgar rıhtımı | < 20 m/s | Uçuş öncesi kontrol |
| Batarya kritik | %30 → RTH, %20 → hard abort | BMS |
| Payload bırakma | Tek fail-closed gate, HITL iki adımlı onay | `payload_gate` |

---

## 5. Uçuş Öncesi Kontrol Listesi

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|-------------|-------|
| FT-01 | Uçuş öncesi muayene | Fuselage, propeller, control surfaces | Sızdırmazlık yok, mekanik arıza yok | ☐ |
| FT-02 | Batarya şarjı | %100 şarjlı, bağlantılar sıkı | %100, arıza yok | ☐ |
| FT-03 | RC link testi | Uzakdan kontrol testi | %100 bağlantı | ☐ |
| FT-04 | GNSS fix testi | Rakım ve konum doğruluğu | ±0.5 m | ☐ |
| FT-05 | Fail-safe testi | Güç kesildiğinde thrust = 0 | Thrusters to safe state | ☐ |
| FT-06 | Hava koşulu kontrolü | Rüzgar <15 m/s, rıhtım <20 m/s | Uçabilecek koşullar | ☐ |
| FT-07 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| FT-08 | Watchdog testi | Heartbeat kesildiğinde motor OFF | Motor-enable OFF | ☐ |

---

## 6. Uçuş Sırasında Prosedürler

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Normal uçuş | Otonomi modu, operatör izlemesi | Pilot-in-command |
| Geofence ihlali | Otomatik RETURN_HOME | Otonom sistem |
| İletişim kaybı | HOLD veya RETURN_HOME, beacon | Otonom sistem |
| Batarya düşük (%30) | RTH | Otonom sistem |
| Batarya kritik (%20) | Hard abort, güvenli iniş | Otonom sistem |
| Motor arızası | Failsafe, thrust = 0, safe state | Otonom sistem |
| Leak tespiti | Thrusters to safe state, payload locked | Safety MCU |
| Acil durdurma (EPO) | Tüm yüksek güç contactorları açık | Pilot / Operatör |

---

## 7. Uçuş Sonrası Prosedürler

| No | İşlem | Açıklama |
|----|-------|----------|
| PF-01 | Uçuş sonrası muayene | Fuselage, propeller, kontrol yüzeyleri |
| PF-02 | Batarya çıkarma ve şarj | %30 seviyesine indir, şarjla |
| PF-03 | Kayıt dışa aktarım | Uçuş verilerini dışa aktar |
| PF-04 | Arıza kaydı | Herhangi bir arıza/olayı kaydet |
| PF-05 | Bakım planı | 6 ayda bir fuselage sızdırmazlık kontrolü |

---

## 8. Acil Durum Prosedürleri

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Batarya aşınması | EPO düğmesine bas, thrusters'ı kes | Pilot / Operatör |
| Fuselage sızdırmazlığı | Uçak'ı hemen indir, güvenli yere indir | Pilot / Operatör |
| Kontrol kaybı | Fail-safe devreye girer, HOLD/RETURN_HOME | Otonom sistem |
| Aşırı rüzgar | Uçuşu durdur, güvenli yere in | Pilot / Operatör |
| İletişim kaybı | Lost-link planı devreye girer | Otonom sistem |
| Enerji kritiği | RTH / hard abort | Otonom sistem |

---

## 9. Bakım Zamanlaması

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Fuselage hava sızdırmazlık kontrolü | 6 ayda bir | Basınç testi, görsel kontrol |
| Kiel koruma kontrolü | 6 ayda bir | Kiel shoe aşınması, kaynak bozulması |
| Transom koruma kontrolü | 6 ayda bir | Gasket bozulması, kaynak kırılma |
| Konnektör kontrolü | 3 ayda bir | Gasket bozulması, korozyon |
| Kablo gland kontrolü | 3 ayda bir | Conta bozulması, kablo kopması |
| Conformal coating kontrolü | 1 yılda bir | PCB kaplama bozulması |
| Batarya hücre sınıflandırması | Her 50 döngüde bir | OCV/DC IR eşleme |

---

## 10. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel uçuş için yetkili operatör, hava alanı onayı ve güvenlik kılıcı gerekir.
- Hava sızdırmazlık testi ve uçuş deneyi gerekir.
- Gerçek uçuş koşullarında operasyonel kanıt için uçuş deneyi gerekir.
- Sertifikasyon, hava navigatebilirliği veya operasyonel serbest bırakma yapılamaz (test ve sertifikasyon dışı).