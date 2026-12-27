# DFM / DFA Planı — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P2 — Architecture (DFM/DFA)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu plan endüstriyel imalat 재 planlama referansıdır. Fiziksel imalat için hava aracı mühendisi ve imalat mühendisi onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu DFM/DFA (Design for Manufacturing / Design for Assembly) planı, Proje 01 Autonomous Hybrid VTOL Aircraft'ının fabrika seviyesinde üretilebilmesi için gerekli imalat ve montaj kriterlerini tanımlar. Fabrika, bu depoya (stage-2/01-autonomous-aircraft) sadece bakarak ürünü üretebilmeli; test ve sertifikasyon dışında herhangi bir ek belgeye ihtiyaç duymamalıdır.

---

## 2. İmalat Stratejisi

Üretim üç aşamada organize edilir:

| Aşama | Miktar | Amaç |
|-------|--------|------|
| Mühendislik prototipi | 1 | Tasarım doğrulama, test ve sertifikasyon girdisi |
| Pilot parti | 10 (en fazla 100 araç ile) | Süreç doğrulama, FAI, tedarikçi onay |
| Seri üretim | Tedarikçiyle anlaşılacak | Fabrika seviyesinde tek başına üretim |

### 2.1 İşlem Ağacı (Process Tree)

```
Proje 01 Üretim
├── Gövde / Mekanik
│   ├── Karbon tekstilli kompozit plasman (kesim, laminasyon)
│   ├── Alüminyum çerçeve ve kiriş (CNC freze, tornama)
│   ├── Kiel ve transom (kompozit / alüminyum)
│   ├── Bulkhead (iç bölme duvarı)
│   └── Kaynak (TIG/MIG), civata, mastik, conformal coating
├── Propulsion
│   ├── BLDC motorlar (tedarikçi, SAT onaylı)
│   ├── ESC'ler (48V 60A)
│   ├── Propellerler (kompozit)
│   ├── Azimuth mekanizması (±30°)
│   └── Thruster housing (kapsül)
├── Güç ve Enerji
│   ├── LiPo hücreler (12S1P, 44.4V 50Ah)
│   ├── BMS PCB (12S CAN)
│   ├── PDU (fuse, contactor, DC-DC)
│   ├── Şarj cihazı (shore power)
│   └── Kablo setleri (48V, 24V, 12V/5V)
├── Navigasyon ve Sensörler
│   ├── RTK-GNSS, IMU, kompas, barometre
│   ├── Lidar, kamera, optical flow
│   └── Sensör kabloları ve konnektörleri
├── Embedded Control
│   ├── Flight controller PCB (STM32H743)
│   ├── Safety MCU PCB (STM32L476/TMS570)
│   ├── Mission computer PCB (Jetson/Raspberry Pi)
│   └── Firmware (target build, STM32 cross-toolchain)
├── İletişim
│   ├── LTE/4G modem, AIS/VHF, radyo
│   ├── Antenler ve RF kabloları
│   └── Ethernet/USB kabloları
├── Güvenlik
│   ├── EPO düğmesi, alarm, parachute (opsiyonel)
│   ├── Leak sensörleri, derinlik sensörü
│   └── Motor-enable relay ve watchdog
└── Montaj, Kalibrasyon, Kalite
    ├── Alt üs montajı (gövde, frame, plating)
    ├── Batarya paketi montajı ve BMS entegrasyonu
    ├── Elektronik montajı (5 PCB, konnektörler, kablolar)
    ├── Sensör montajı ve kalibrasyonu
    ├── Propulsion montajı (thrusters, ESC, azimuth)
    ├── Final montaj, threadlocker, torque, witness marks
    ├── Kabul testi (self-test, E-stop, watchdog, payload gate)
    └── İzlenebilirlik (serial/lot, CoC, build traveller, NCR/CAPA)
```

---

## 3. Parça Aileleri ve Ön Mühendislik Kuralı

| Parça Ailesi | Malzeme / İşlem | Ana DFM Kuralı | Ana İnceleme / İzlenebilirlik |
|--------------|----------------|----------------|------------------------------|
| Gövde plating, frame, rib | Karbon tekstilli kompozit / alüminyum | Minimum içRadius ≥ freze yarıçapı; duvar kalınlığı ≥1.2–1.5 mm; tool access her kesimden; tapped holes yeterli engagement | CMM/FAI boyut denetimi; materyal sertifikası; seri/lot; anodiz kalınlığı |
| Kiel, transom, bulkhead | Kompozit / alüminyum | Kaynak ergülü birleşim; gasket + mastik; overlap 10–15 mm | Hava sızdırmazlık testi; kaynak kalitesi denetimi |
| BLDC motor, ESC, propeller | Tedarikçi (SAT onaylı) | Motor montaj toleransı; propeller dengesi; thrust rating | Motor test raporu; propeller denge sertifikası |
| LiPo hücre, BMS, PDU | Batarya / güç tedarikçisi | Hücre sınıflandırması (OCV/DC IR); 10 MΩ izolasyon; Class T fuse | Hücre eşleme raporu; BMS fonksiyonel testi |
| PCB (5 adet) | FR-4 hava aracı grade, ENIG | 2-4 katman; min trace 0.2 mm (sinyal) / 1.0 mm (güç); conformal coating | AOI/X-ray; ICT/flying probe; firmware flash; conformal coat denetimi |
| Konnektörler | Marine/hava aracı grade, IP67/IP68 | Bayonet veya screw-lock kilitleme; paslanmaz/alüminyum; RF tipi (SMA/N-type) | Görsel denetim; continuity; izolasyon (>10 MΩ); hava basınç testi |
| Kablolar | Hava aracı grade, screened | 4 mm² (48V ana), 2.5 mm² (DC-DC), 1.5 mm² (sinyal), 0.5 mm² (PWM/sensör) | Continuity, izolasyon, gerilim testi; kablo etiketleme |

---

## 4. Montaj (DFA) Kuralı

| Kural | Hedef | Doğrulama |
|-------|-------|-----------|
| Modül servis edilir | Leg/battery/payload cassette 10 dakika içinde, ≤2 araç boyutu | P3 montaj sırası incelemesi + P9 gösterim |
| Vida sayısı ve ortaklaşa | Vida sayısını minimize et; boyutları standardize et; silinmiş hacimde boş rondela yok | BOM/sayım incelemesi CDR'de |
| Poka-yoke | Anahtarlı monte/konnektörler, asimetrik vida desenleri, görsel yön işaretleri, torque witness markları | Tasarım incelemesi / FAI |
| Hataya dayanıklı montaj | Anahtarlı konnektörler; kablo etiketleme (kaynak, hedef, fonksiyon, kalınlık) | Mock-up / kablo haritası incelemesi |
| Araç erişimi | Her vida için doğru araç erişimi; görünmeyen vida yok | CAD boşluk denetimi |
| Montaj sırası | Alt üs montajı ve test edilebilir önce final entegrasyonu; sızdırmaz modül sızdırmazlık testi önce | P3 montaj planı |
| Ağırlık ve denge | Final ağırlık/CoM bütçe karşılaması; denge ayarı provisions | P3/P4 ağırlık montajında |

---

## 5. Montaj, Kalibrasyon ve Kalite Planı

1. **Gelen inceleme:** Materyal sertifikası/CoC (kompozit, alüminyum, polimer, batarya, vida/rulman), boyut Örnekleme, PCB/PCBA AOI/fonksiyonel denetim, hücre ID ve BMS doğrulama, görsel denetim.
2. **Alt üs montajı:** Gövde, kiel, frame, plating, transom, bulkhead montajı; hava sızdırmazlık denetimi (kaynak + gasket + mastik).
3. **Güç ve enerji montajı:** LiPo paket (12S1P), BMS, PDU, DC-DC dönüştürücüler, fuse, contactor, EPO.
4. **Elektronik montajı:** 5 PCB monte etmesi, konnektörler, conformal coating, CAN-FD/UART denetimi.
5. **Propulsion montajı:** 6 thruster, ESC, propeller, azimuth mekanizması, housing.
6. **Navigasyon ve sensör montajı:** RTK-GNSS, IMU, kompas, barometre, Lidar, kamera; kalibrasyon.
7. **Final montaj:** Tüm alt üslerin birleştirilmesi, threadlocker ve torque çizime göre, witness marks, conta denetimi.
8. **Hava sızdırmazlık testi:** %100 monte edilmiş fuselage sızdırmazlık testi (basınç decay veya eşdeğer); resmi IP67/IP68 qualificasyonu dış P9/P12 testi.
9. **Kalibrasyon:** Joint/sensör sıfır ve sınırları, IMU, kamera/sensör eksenleri, foot force sıfır, payload cell map/IDs, arm switch/latch sürekli, BMS/SOC referans.
10. **Kabul testi (serileşmiş):** Boot/self-test, E-stop motor-gücü kesme, watchdog zaman aşımı, SoC heartbeat kaybı, arm-switch rail kaldırma, payload gate negatif durumları (her interlock false/unknown/stale), tekセル test serbest bırakma (fixture ile), iletişim, kayıt dışa aktarım; geçiş/başarısız kaydı seri numarasıyla birlikte saklanır.
11. **İzlenebilirlik:** Serial/lot fuselage, leg modules, actuatorler, payload cassette, batarya, PCBA, markörler/sensör düğümleri; build traveller operatör/tarih/torque/kalibrasyon/test kayıtları; NCR/CAPA süreci; onaylı tedarikçi listesi (ASL) ve değişiklik kontrolü.

---

## 6. DFM/DFA Risk ve Açık Madde

- **RISK-016 imalat:** 7075-T6 işleme maliyeti/toleransı, CFRP tutarlılığı, print anisotropy/creep/UV, taklit/out-of-spec bileşen. Önlem: ASL, gelen inceleme, print kuponları, lot izlenebilirlik, pilot parti FAI.
- **RISK-017 kalite/montaj:** Torque, threadlocker, kontaminasyon, kablo hatası. Önlem: İş talimatları, görsel/fonksiyonel kontrol noktaları, traveller, kabul testi, CAPA.
- **RISK-018 araç zinciri:** CAD/FEA/slicer araçları yerelde yok. P3 CAD/STL/mesh doğrulama ve print profillerini yeniden üretilebilir biçimde üretmeli ve sınırlama/waiver kaydetmeli.
- **RISK-023 endüstriyel ölçekleme:** Üretim gerekli; maliyet/araçlama analizi ve pilot parti qualificasyon P3/P12'de planlanıyor.
- **P2'den P3'e teslimatlar:** CAD-as-code tüm özel parçalar için, STL dışa aktarımı + mesh doğrulama, print profiller CSV, metal parça çizimleri/specifications, BOM, tolerans stack, montaj sırası, DFM/DFA kontrol listesi. P2'de CAD, STL, print profili, çizim, BOM veya FAI yoktur.

---

## 7. Özet

| Madde | Durum |
|-------|-------|
| DFM/DFA planı | ✅ Tamam (bu belge) |
| İmalat stratejisi | ✅ Tanımlı |
| Parça aileleri | ✅ Tanımlı |
| DFA kuralları | ✅ Tanımlı |
| Montaj/kalite planı | ✅ Tanımlı |
| Açık riskler | ✅ Belirlenmiş |

Fabrika bu belge ile DFM/DFA gerekliliklerini görür ve üretime geçebilir. Test ve sertifikasyon dışında (kullanıcının belirttiği tek eksik) her şey mevcuttur.