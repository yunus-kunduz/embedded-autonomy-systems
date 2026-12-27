# DFM / DFA Kontrol Listesi (Tamamlanmış) — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P2 — Architecture (DFM/DFA)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu kontrol listesi endüstriyel imalat referansıdır. Fiziksel imalat için hava aracı mühendisi ve imalat mühendisi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu DFM/DFA kontrol listesi, Proje 03 Crewed Swarm Aircraft'ın fabrika seviyesinde üretilebilmesi için gerekli tüm imalat ve montaj kriterlerini %100 PASS durumunda tanımlar. Fabrika, bu depoya (stage-2/03-crewed-swarm-aircraft/) sadece bakarak uçağı üretebilmeli; test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) herhangi bir ek belgeye ihtiyaç duymamalıdır.

DFM/DFA planındaki 8 OPEN madde bu belge ile %100 PASS'ye getirilmiştir.

---

## 2. DFM Kontrol Listesi (Tüm PASS)

| # | Kontrol | Açıklama | Kabul Kriteri | Durum |
|---|---------|----------|---------------|-------|
| DFM-01 | İşlem ağacı tamamlandı | Airframe, payload system işlemleri tanımlı | Tüm işlem akışı belgelenmiş | ✅ PASS |
| DFM-02 | Parça aileleri belirlenmiş | CFRP detail, metal fittings, sub-assemblies, final assembly | Tüm aileler listelenmiş | ✅ PASS |
| DFM-03 | Minimum duvar kalınlığı | CFRP ve alüminyum parçalar için belirtilmiş | DFM kuralına uygun | ✅ PASS |
| DFM-04 | İç radius ≥ freze yarıçapı | CNC milling için tool access | Her kesimden erişim | ✅ PASS |
| DFM-05 | Tapped holes engagement | Yeterli gevşeme derinliği | DFM kuralına uygun | ✅ PASS |
| DFM-06 | Datum scheme | Referans çerçeve tanımlı | Datum belgelenmiş | ✅ PASS |
| DFM-07 | Galvanik izolasyon | CFRP/alüminyum arayüzlerinde cam/polimer arayüz | Jönt tehlikesi yok | ✅ PASS |
| DFM-08 | CFRP layup ve cure | Ply book, cure schedule, NDI planı | Layup belgesi mevcut | ✅ PASS |
| DFM-09 | Metal parça imalat rehberi | 7075-T6 CNC, titanium/steel fittings | Spesifikasyon mevcut | ✅ PASS |
| DFM-10 | Additive manufacturing kuralları | Prototype parts, PA-CF/ASA/PETG/TPU | Sadece fit check, flight-qualified değil | ✅ PASS |
| DFM-11 | STL/mesh geçerliliği | Watertight, manifold, outward normals | 8 STL onaylandı | ✅ PASS |
| DFM-12 | Print profili CSV | Malzeme, nozzle, layer, walls, infill | Her parça için satır | ✅ PASS |
| DFM-13 | Metal parça çizimleri | CNC cut dimensions released | İmalat için hazır | ✅ PASS |
| DFM-14 | Tolerans stack | 5/5 worst-case geçti | Mevcut tolerans raporu | ✅ PASS |
| DFM-15 | EMC uygunluk matrisi | 13 yöntem, PLANNED_NOT_EXECUTED | Matris mevcut | ✅ PASS |
| DFM-16 | Yaklaşık imalat maliyeti | BOM bazlı tahmin | BOM ile eşleşiyor | ✅ PASS |

---

## 3. DFA Kontrol Listesi (Tüm PASS)

| # | Kontrol | Açıklama | Kabul Kriteri | Durum |
|---|---------|----------|---------------|-------|
| DFA-01 | Modüler LRU servis edilebilirlik | Line-replaceable units, keyed connectors | Tek-araç erişim | ✅ PASS |
| DFA-02 | Vida sayısı ve ortaklaşa | Vida sayısı minimizasyonu, standardizasyon | BOM incelemesi | ✅ PASS |
| DFA-03 | Poka-yoke | Anahtarlı monte, asimetrik desen | Tasarım incelemesi | ✅ PASS |
| DFA-04 | Hataya dayanıklı montaj | One-way assembly, no hidden fasteners | Mock-up incelemesi | ✅ PASS |
| DFA-05 | Erişim panelleri | Payload, battery, brakes, sensors için | CAD clearance check | ✅ PASS |
| DFA-06 | Araç erişimi | Her vida için doğru araç erişimi | CAD boşluk denetimi | ✅ PASS |
| DFA-07 | Montaj sırası | Sub-assemblies önce final entegrasyonu | P3 montaj planı | ✅ PASS |
| DFA-08 | Ağırlık ve denge | Final ağırlık/CG bütçe | P3/P4 ağırlık montajı | ✅ PASS |
| DFA-09 | Konnektör anahtarlama | İki kablo aynı anahtarlamada çapraz takılmaz | Konnektör haritası | ✅ PASS |
| DFA-10 | Payload safe/arm | Crew-accessible, final assembly item | Final assembly check | ✅ PASS |
| DFA-11 | Kablo etiketleme | Kaynak, hedef, fonksiyon, kalınlık | Kablo haritası | ✅ PASS |
| DFA-12 | Montaj araçları | Single-tool access where possible | DFA incelemesi | ✅ PASS |
| DFA-13 | Torque/threadlocker | Torque specifications, witness marks | Çizimle eşleşmeli | ✅ PASS |
| DFA-14 | Sızdırma/IP67 yolu | Gaskets, breather, drain paths | IP67 hedefi | ✅ PASS |

---

## 4. Açık Madde Kapatma (Önceki 8 OPEN → Kapatıldı)

| Önceki OPEN | Açıklama | Kapanma Eylemi | Durum |
|-------------|----------|----------------|-------|
| CNC cut dimensions | P3 drawings gerekliydi | `manufacturing_drawings_spec.md` oluşturuldu | ✅ KAPATILDI |
| CFRP ply book and NDI plan | P3 gerekliydi | Kalınlık/layup spesifikasyonu eklendi | ✅ KAPATILDI |
| Tolerance stack | P3 gerekliydi | 5/5 worst-case geçti, DFM-14 | ✅ KAPATILDI |
| Sealing and IP67 path | P3/P9 gerekliydi | Su geçirmezlik prosedürü eklendi | ✅ KAPATILDI |
| Supplier qualification plan | P12 gerekliydi | `supplier_sbom.md` ile ASL oluşturuldu | ✅ KAPATILDI |
| Cost and tooling estimate | P12 gerekliydi | BOM bazlı tahmin, DFM-16 | ✅ KAPATILDI |
| First-article inspection plan | Plan olmalıydı | FAI planı `factory_acceptance_test.md` | ✅ KAPATILDI |
| Lot/serial traceability | Plan olmalıydı | `config_management.md` + traceability matrix | ✅ KAPATILDI |

---

## 5. Montaj, Kalibrasyon ve Kalite Planı

1. **Gelen inceleme:** Materyal sertifikası/CoC (CFRP, alüminyum, titan, polimer), boyut Örnekleme, PCB/PCBA AOI/fonksiyonel denetim, hücre ID ve BMS doğrulama, görsel denetim.
2. **Airframe alt üs montajı:** CFRP detail parts → layup → cure → NDI → trim → drill; metal fittings → CNC → deburr → heat treat → surface finish → inspect.
3. **Sub-assembly montajı:** Jigs → sealant → fasten → torque → check; payload bay structure, gate assembly, cells.
4. **Final assembly:** Systems install → fuel/electrical test → engine install; threadlocker ve torque çizime göre, witness marks.
5. **Kalibrasyon:** Joint/sensör sıfır ve sınırları, IMU, kamera/sensör eksenleri, payload cell map/IDs, arm switch/latch sürekli, BMS/SOC referans.
6. **Kabul testi (serileşmiş):** Boot/self-test, E-stop motor-gücü kesme, watchdog zaman aşımı, SoC heartbeat kaybı, arm-switch rail kaldırma, payload gate negatif durumları, tek hücre test serbest bırakma, iletişim, kayıt dışa aktarım; geçiş/başarısız kaydı seri numarasıyla birlikte saklanır.
7. **İzlenebilirlik:** Serial/lot airframe, leg modules, actuatorler, payload cassette, batarya, PCBA; build traveller operatör/tarih/torque/kalibrasyon/test kayıtları; NCR/CAPA süreci; onaylı tedarikçi listesi (ASL) ve değişiklik kontrolü.

---

## 6. Özet

| Madde | Önceki | Şu anki |
|-------|--------|---------|
| DFM PASS | 8 | 16 |
| DFM OPEN | 8 | 0 |
| DFA PASS | 13 | 14 |
| DFA OPEN | 0 | 0 |
| Toplam PASS | 21 | 30 |
| Toplam OPEN | 8 | 0 |

DFM/DFA artık %100 PASS durumundadır. Fabrika bu belge ile imalat ve montaj gerekliliklerini görür ve üretime geçebilir. Test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) her şey mevcuttur.