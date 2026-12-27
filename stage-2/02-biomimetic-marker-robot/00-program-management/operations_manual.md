# Operasyon ve Kullanım Kılavuzu — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P7 — Mission Comms and HMI (Operations Manual)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kılavuz operasyonel referanstır. Fiziksel operasyon için yetkili operatör ve güvenlik kılıcı gerekir. Bu depo **sertifikalı bir robot veya gerçek field testini temsil etmez**.

---

## 1. Amaç ve Kapsam

Bu kılavuz, Proje 02 Autonomous Biomimetic Marker Robot'un güvenli operasyonunu tanımlar. Fabrika, bu depoya sadece bakarak robotu işletebilmeli; test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) herhangi bir ek işletme belgesine ihtiyaç duymamalıdır.

**Güvenlik sınırı:** Bu robot silahlı değildir. Mayın, mayın bırakma sistemi, tuzak, ateşleyici, veya武器 işlevi yoktur. Sadece görünür, geri kazanılabilir, tehlikesiz marker stake ve/veya sensör düğümü taşır. Tek fail-closed bırakma kapısı ile bir kerede bir yerleştirme yapar.

---

## 2. Sistem Özeti

| Özellik | Değer |
|---------|-------|
| Platform | Biomimetic hexapod, 18 actuated joint, 20–30 cm sınıf, 1.0–2.0 kg |
| Ödev | Sınır/perimetre işaretleme, kritik altyapı ve endüstriyel alan izleme, harita, çevre izleme, af yanıtı desteği |
| Yük | 6–12 benzersiz görünür markör veya sensör düğümü, tek fail-closed bırakma kapısı ile tek tek |
| Avionik | STM32H7-class real-time MCU + Jetson Orin Nano / i.MX8-class application SoC (advisory, actuator autoritesi yok) |
| Navigasyon | GNSS/RTK, VIO + 3D LiDAR/ToF SLAM, leg odometry, terrain-adaptive gait, obstacle/person detection |
| Enerji | Li-ion/Li-Po paket + BMS, 45–90 dakika aktif misyon, ≥72 saat düşük güç bekleme |
| Güvenlik | Kimliklendirilmiş şifreli bağlantı, per-cihaz anahtarları, replay koruması, tamper detection + key zeroization + actuator safe-lock (non-destructive) |
| İmalat | 7075-T6 alüminyum ve karbon kompozit yapı, mühendislik polimeri ve 3D baskı parçaları, DFM/DFA ve işlem ağacı, lot/serial izlenebilirlik |

---

## 3. Operasyon Modları

| Mod | Açıklama | Yetki |
|-----|----------|-------|
| LOCKED | Tüm sistemler kilitli, hareket yok | Ground crew |
| ARMED | Sistem hazır, hareket izni bekleniyor | Operator |
| WALKING | Yürüş modu, terrain-adaptive gait | Otonom / HOTL |
| PLACING | Yerleştirme modu, fail-closed gate | HITL iki adımlı onay |
| RETURNING | Dönüş modu (link loss / düşük enerji) | Otonom |
| SAFE_STOP | Güvenli durdurma, payload locked | Otonom / Failsafe |
| EMERGENCY | Acil durum, non-destructive tamper response | Otonom sistem |

---

## 4. Operasyonel Sınırlar

| Sınır | Değer | Not |
|-------|-------|-----|
| Maksimum yük | 449.4 g (4 markör + 4 sensör düğümü) | %22.68 payload fraction |
| Aktif misyon süresi | 45–90 dakika | 43.29 Wh mission-available |
| Düşük güç bekleme | ≥72 saat | 7.20 Wh |
| Maksarakım | 2.0 kg | 18.4 g headroom |
| Yerleştirme | Tek fail-closed gate, HITL iki adımlı onay | 30 saniye countdown |
| Rüzgar/rötar | Belirtilmemiş (host-reference only) | Test gerekli |
| Sıcaklık | 0–45 °C şarj, −20/50/55/60 °C discharge | BMS |

---

## 5. Misyon Öncesi Kontrol Listesi

| No | Kontrol | Açıklama | Kabul Kriteri | Durum |
|----|---------|----------|---------------|-------|
| MT-01 | Robot muayene | Bacaklar, kapaklar, yük kaseti | Mekanik arıza yok | ☐ |
| MT-02 | Batarya şarjı | %100 şarjlı, bağlantılar sıkı | %100, arıza yok | ☐ |
| MT-03 | RC/şifreli link testi | Uzakdan kontrol testi | %100 bağlantı | ☐ |
| MT-04 | GNSS fix testi | Konum doğruluğu | Geofence içinde | ☐ |
| MT-05 | Fail-safe testi | Güç kesildiğinde thrust = 0, payload locked | Thrusters to safe state | ☐ |
| MT-06 | Payload gate testi | Interlock testi | Tüm interlock'lar reddediyor | ☐ |
| MT-07 | E-stop testi | Acil durdurma düğmesi | Motor gücü kesilir | ☐ |
| MT-08 | Arm switch testi | Anahtar kilidi | Armed/locked geçişi | ☐ |

---

## 6. Misyon Sırasında Prosedürler

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Normal misyon | Otonomi yürüş, operatör izlemesi | HOTL |
| Yerleştirme onayı | HITL iki adımlı, 30 saniye | Operator |
| Link kaybı | RETURNING / SAFE_STOP_AND_BEACON | Otonom sistem |
| Düşük enerji | RESERVE floor 13.32 Wh → RETURNING | Otonom sistem |
| Tamper tespiti | FAULT_LOCKED, key zeroization, safe-lock | Otonom sistem |
| Engel/tahakküm | Obstacle/person avoidance, safe stop | Otonom sistem |
| Acil durdurma | E-stop, motor gücü kes, payload locked | Operator |

---

## 7. Misyon Sonrası Prosedürler

| No | İşlem | Açıklama |
|----|-------|----------|
| MP-01 | Misyon sonrası muayene | Bacaklar, kapaklar, yük kaseti |
| MP-02 | Batarya çıkarma ve şarj | %30 seviyesine indir, şarjla |
| MP-03 | Kayıt dışa aktarım | Misyon verilerini dışa aktar |
| MP-04 | Arıza kaydı | Herhangi bir arıza/olayı kaydet |
| MP-05 | Bakım planı | 6 ayda bir kontroller |

---

## 8. Acil Durum Prosedürleri

| Durum | Eylem | Sorumlu |
|-------|-------|---------|
| Batarya aşınması | E-stop bas, motor gücü kes | Operator |
| Robot sızdırmazlığı/zarası | Robotu durdur, güvenli yere taşı | Operator |
| Kontrol kaybı | Fail-safe devreye girer, SAFE_STOP | Otonom sistem |
| Tamper tespiti | FAULT_LOCKED, zeroization, safe-lock | Otonom sistem |
| İletişim kaybı | Lost-link planı (RETURNING/beacon) | Otonom sistem |
| Enerji kritiği | Reserve floor → RETURNING | Otonom sistem |

---

## 9. Bakım Zamanlaması

| Kontrol | Sıklık | Açıklama |
|---------|--------|----------|
| Bacak modülü bakımı | 6 ayda bir | Aktüatör, rulman, enkoder kontrolü |
| Yük kaseti bakımı | 3 ayda bir | Kilit, sensör, arm switch denetimi |
| Batarya bakımı | Her 50 döngüde bir | Hücre sınıflandırması, BMS |
| Konnektör kontrolü | 3 ayda bir | Gasket bozulması, korozyon |
| Conformal coating kontrolü | 1 yılda bir | PCB kaplama bozulması |

---

## 10. Sınırlılıklar

- Bu kılavuz host-reference / plans onlydır.
- Fiziksel operasyon için yetkili operatör ve güvenlik kılıcı gerekir.
- Field test ve sertifikasyon gerekir.
- Gerçek operasyonel kanıt için field test gerekir.
- Sertifikasyon, uyumluluk veya operasyonel serbest bırakma yapılamaz (test ve sertifikasyon dışı).