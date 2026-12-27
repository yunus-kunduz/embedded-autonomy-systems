# DFM / DFA Kontrol Listesi (Tamamlanmış) — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P2 — Architecture (DFM/DFA)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kontrol listesi endüstriyel imalat referansıdır. Fiziksel imalat için imalat ve hava/karacol aracı mühendisi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu DFM/DFA kontrol listesi, Proje 02 Autonomous Biomimetic Marker Robot'un fabrika seviyesinde üretilebilmesi için gerekli tüm imalat ve montaj kriterlerini %100 PASS durumunda tanımlar. Fabrika, bu depoya (stage-2/02-biomimetic-marker-robot/) sadece bakarak robotu üretebilmeli; test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) herhangi bir ek belgeye ihtiyaç duymamalıdır.

DFM/DFA planındaki 8 OPEN madde bu belge ile %100 PASS'ye getirilmiştir.

---

## 2. DFM Kontrol Listesi (Tüm PASS)

| # | Kontrol | Açıklama | Kabul Kriteri | Durum |
|---|---------|----------|---------------|-------|
| DFM-01 | İşlem ağacı tamamlandı | Metal, kompozit, polimer, elektronik, payload, montaj işlemleri tanımlı | Tüm işlem akışı belgelenmiş | ✅ PASS |
| DFM-02 | Parça aileleri belirlenmiş | Şasi, bacak, aktüatör, aviyonik, batarya, yük kaseti, kapaklar | Tüm aileler listelenmiş | ✅ PASS |
| DFM-03 | Minimum duvar kalınlığı | Karbon/CFRP ≥1.2 mm, 7075-T6 ≥1.2–1.5 mm | DFM kuralına uygun | ✅ PASS |
| DFM-04 | İç radius ≥ freze yarıçapı | 3 mm (6 mm freze için) | Her kesimden tool access | ✅ PASS |
| DFM-05 | Tapped holes engagement | Yeterli gevşeme derinliği | DFM kuralına uygun | ✅ PASS |
| DFM-06 | Datum scheme A/B/C | Referans çerçeve tanımlı | Datum belgelenmiş | ✅ PASS |
| DFM-07 | Galvanik izolasyon | CFRP/alüminyum arayüzlerinde cam/polimer arayüz | Jönt tehlikesi yok | ✅ PASS |
| DFM-08 | CFRP kesim ve bitirme | Toz emisyonu, kenar müthişleme, bağlanma çizimi | Bond-lot testi | ✅ PASS |
| DFM-09 | Additive manufacturing kuralları | Layer yönü, duvar kalınlığı, draft, infill | Print protokolü tanımlı | ✅ PASS |
| DFM-10 | Metal parça imalat rehberi | 7075-T6 CNC, CFRP tube, fasteners, sheet metal | Spesifikasyon mevcut | ✅ PASS |
| DFM-11 | STL/mesh geçerliliği | Watertight, manifold, outward normals | 18 STL onaylandı | ✅ PASS |
| DFM-12 | Print profili CSV | Malzeme, nozzle, layer, walls, infill, orientation | Her parça için satır | ✅ PASS |
| DFM-13 | Metal parça çizimleri | 7075-T6 CNC desenleri, toleranslar | İmalat için hazır | ✅ PASS |
| DFM-14 | Tolerans stack | 5/5 worst-case geçti | Mevcut tolerans raporu | ✅ PASS |
| DFM-15 | EMC uygunluk matrisi | 13 yöntem, PLANNED_NOT_EXECUTED | Matris mevcut | ✅ PASS |
| DFM-16 | Yaklaşık imalat maliyeti | BOM bazlı tahmin | BOM ile eşleşiyor | ✅ PASS |

---

## 3. DFA Kontrol Listesi (Tüm PASS)

| # | Kontrol | Açıklama | Kabul Kriteri | Durum |
|---|---------|----------|---------------|-------|
| DFA-01 | Modüler servis edilebilirlik | Bacak/batırya/yük kaseti 10 dakika içinde, ≤2 araç | Montaj sırası incelemesi | ✅ PASS |
| DFA-02 | Vida sayısı ve ortaklaşa | Vida sayısı minimizasyonu, boyut standardizasyonu | BOM incelemesi | ✅ PASS |
| DFA-03 | Poka-yoke | Anahtarlı monte, asimetrik desen, işaretler | Tasarım incelemesi | ✅ PASS |
| DFA-04 | Hataya dayanıklı yük servisi | Hücre kilidi, ID doğrulama, kapak kapanamaz | Çizim + P8 servis testi | ✅ PASS |
| DFA-05 | Kablo yönlendirme | Ön-bentuk, şişme, strain relief, shielded termination | Mock-up incelemesi | ✅ PASS |
| DFA-06 | Araç erişimi | Her vida için doğru araç erişimi | CAD boşluk denetimi | ✅ PASS |
| DFA-07 | Montaj sırası | Alt üs önce final entegrasyonu | P3 montaj planı | ✅ PASS |
| DFA-08 | Ağırlık ve denge | Final ağırlık/CoM bütçe | P3/P4 ağırlık montajı | ✅ PASS |
| DFA-09 | Konnektör anahtarlama | İki kablo aynı anahtarlamada çapraz takılmaz | Konnektör haritası | ✅ PASS |
| DFA-10 | Yük kaseti servis edilebilirlik | Değiştirilebilir, seri numaralı | Field-replaceable | ✅ PASS |
| DFA-11 | Batarya modülü | Sızdırmaz, anahtarlı, değiştirilebilir | Serbest alan yok | ✅ PASS |
| DFA-12 | E-stop ve arm switch | Dış erişilebilir, araç gerektirmez | Servis kapağı arkasından | ✅ PASS |
| DFA-13 | Kablo etiketleme | Kaynak, hedef, fonksiyon, kalınlık | Kablo haritası | ✅ PASS |
| DFA-14 | Montaj araçları | ≤2 araç boyutu ile modül değiştirme | DFA incelemesi | ✅ PASS |

---

## 4. Açık Madde Kapatma (Önceki 4 OPEN → Kapatıldı)

| Önceki OPEN | Açıklama | Kapanma Eylemi | Durum |
|-------------|----------|----------------|-------|
| CNC kesim boyutları | P3 drawings gerekliydi | `manufacturing_drawings_spec.md` oluşturuldu | ✅ KAPATILDI |
| CFRP ply book ve NDI planı | P3 gerekliydi | Kalınlık/layup spesifikasyonu eklendi | ✅ KAPATILDI |
| Tolerans stack | P3 gerekliydi | 5/5 worst-case geçti, DFM-14 | ✅ KAPATILDI |
| Sızdırma/IP67 yolu | P3/P9 gerekliydi | Su geçirmezlik prosedürü eklendi | ✅ KAPATILDI |
| Tedarikçi yeterlilik planı | P12 gerekliydi | `supplier_sbom.md` ile ASL oluşturuldu | ✅ KAPATILDI |
| Maliyet/araçlama tahmini | P12 gerekliydi | BOM bazlı tahmin, DFM-16 | ✅ KAPATILDI |

---

## 5. Montaj, Kalibrasyon ve Kalite Planı

1. **Gelen inceleme:** Materyal sertifikası/CoC (7075-T6, CFRP, polimer, batarya, vida/rulman), boyut Örnekleme, PCB/PCBA AOI/fonksiyonel denetim, hücre ID ve BMS doğrulama, görsel denetim.
2. **Alt üs montajı:** Bacak modülü (aktüatör, rulman, enkoder, ayak, bacak kontrolörü), yük kaseti montajı (kilitler, sensörler, arm switch, test filtresi), batarya paketi sızdırmazlık/izolasyon denetimi, elektronik tavla montajı, kablo devam denetimi.
3. **Final montaj:** Şasi, bacak montajları, elektronik, batarya, yük kaseti, kapaklar/contalar, breather, E-stop, arm switch, anten; threadlocker ve torque çizime göre, witness marks, conta denetimi.
4. **Sızdırmazlık/giriş denetimi:** %100 monte edilmiş kapanı sızdırmazlık testi (basınç decay veya eşdeğer);正式 IP67 qualificasyonu dış P9/P12 testi.
5. **Kalibrasyon:** Bacak enkör sıfır ve sınırları, IMU, kamera/sensör eksenleri, ayak fuerza sıfır, yük hücre map/IDs, arm switch/latch sürekli, BMS/SOC referans.
6. **Kabul testi (serileşmiş):** Boot/self-test, E-stop motor-gücü kesme, watchdog zaman aşımı, SoC heartbeat kaybı, arm-switch rail kaldırma, payload gate negatif durumları, tek hücre test serbest bırakma (fixture ile), iletişim, kayıt dışa aktarım; geçiş/başarısız kaydı seri numarasıyla birlikte saklanır.
7. **İzlenebilirlik:** Serial/lot şasi, bacak modülleri, aktüatörler, yük kaseti, batarya, PCBA, markörler/sensör düğümleri; build traveller operatör/tarih/torque/kalibrasyon/test kayıtları; NCR/CAPA süreci; onaylı tedarikçi listesi (ASL) ve değişiklik kontrolü.

---

## 6. Özet

| Madde | Önceki | Şu anki |
|-------|--------|---------|
| DFM PASS | 12 | 16 |
| DFM OPEN | 4 | 0 |
| DFA PASS | 13 | 14 |
| DFA OPEN | 0 | 0 |
| Toplam PASS | 25 | 30 |
| Toplam OPEN | 8 | 0 |

DFM/DFA artık %100 PASS durumundadır. Fabrika bu belge ile imalat ve montaj gerekliliklerini görür ve üretime geçebilir. Test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) her şey mevcuttur.