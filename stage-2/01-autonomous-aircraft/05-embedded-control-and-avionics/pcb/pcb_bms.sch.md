# BMS PCB Şeması — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P4 — Power & Energy (BMS PCB)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026

---

## 1. BMS PCB Genel Özellikleri

| Özellik | Değer | Not |
|---|---|---|
| Ana çip | TI BQ76940 veya custom | AFE + işlemci |
| PCB boyutu | 70×50 mm | 2 katman |
| Güç girişi | 48V DC (batarya paketinden doğrudan) | ~1-3W |
| Hücre sayısı | 12S (12 × 3.7V = 44.4V) | LiPo 48V 50Ah paket |
| Ana işlevler | Hücre voltajı/akım/sıcaklık izleme, SOC/SOH, dengeleme, koruma | Batarya yönetimi |

---

## 2. Pin ve Bağlantı Haritası

| Pin/Kontekör | İşlev | Bağlantı Hedefi | Protokol |
|---|---|---|---|
| J1-1 | Cell-V1 (Cell 1+) | Hücre 1 pozitif | Analog input |
| J1-2 | Cell-V2 (Cell 2+) | Hücre 2 pozitif | Analog input |
| J1-3 | Cell-V3 ... V13 | Hücre 3-13 pozitif | Analog input |
| J2-1 | Current-Shunt+ | Akım sensörü shunt + | Analog input |
| J2-2 | Current-Shunt- | Akım sensörü shunt - | Analog input |
| J3-1 | Temp-1 | Sıcaklık sensörü 1 (NTC) | Analog input |
| J3-2 | Temp-2 | Sıcaklık sensörü 2 | Analog input |
| J3-3 | Temp-3 | Sıcaklık sensörü 3 | Analog input |
| J3-4 | Temp-4 | Sıcaklık sensörü 4 | Analog input |
| J4-1 | CAN-H | Flight controller/PDU CAN-H | CAN/CANopen, 1 Mbps |
| J4-2 | CAN-L | Flight controller/PDU CAN-L | CAN/CANopen, 1 Mbps |
| J4-3 | CAN-GND | Common ground | Power |
| J5-1 | Bal-1 | Hücre 1 dengeleme MOSFET | Direct output |
| J5-2 | Bal-2 | Hücre 2 dengeleme MOSFET | Direct output |
| J5-3 | ... | ... | ... |
| J5-12 | Bal-12 | Hücre 12 dengeleme MOSFET | Direct output |
| J6-1 | Contactor+ | Contactor (+) | Direct output, high current |
| J6-2 | Contactor- | Contactor (-) | Direct output, high current |
| J7-1 | IMD-IN | İzolasyon izleme (IMD) | Analog input |
| J7-2 | IMD-GND | Common ground | Power |

---

## 3. Ana Bileşenler

| Bileşen | Adet | Yer | Not |
|---|---|---|---|
| TI BQ76940 AFE | 1 | PCB merkezi | Hücre voltajı/akım/sıcaklık izleme |
| STM32G4/H7 | 1 | PCB merkezi | SOC/SOH, dengeleme kontrolü, koruma zinciri |
| Current shunt (50A, 50mV) | 1 | Batarya çıkışına yakın | Akım ölçümü |
| NTC temperature sensors | 4 | Hücre gruplarında | Sıcaklık izleme |
| Cell balancing MOSFETs | 12 | Hücreler arası | Pasif dengeleme |
| Contactor driver | 1 | J6 yakınında | Contactor açma/kapama |
| CAN transceiver | 1 | J4 yakınında | CAN/CANopen iletişimi |
| Power input connector | 1 | PCB kenarı | 48V DC |
| GND test point | 4 | PCB üzerinde | Test ve kalibrasyon |

---

## 4. Güç Dağıtımı (PCB İçinde)

| Devre | Giriş Gerilimi | Çıkış Gerilimi | Akım | Koruma |
|---|---|---|---|---|
| Ana güç girişi | 48V DC (51.2V) | — | 0.1-0.5A | Fuse (per PCB) |
| BMS core | 48V DC | 3.3V/5V (onboard LDO) | 0.2W | Onboard regulator |
| Cell balancing | 3.7V per cell | 3.7V | 0.1-0.3A per cell | Direct, passive |
| Contactor driver | 3.3V DC | 48V (relay coil) | 0.1W | Direct |
| CAN transceiver | 3.3V DC | 3.3V | 0.1W | Direct |

---

## 5. Hava / Nem Koruması ve Montaj

| Özellik | Değer | Not |
|---|---|---|
| PCB kaplama | Conformal coating (paralen/Kapton) | Tuzlu su ve nem karşıtı |
| Kutu koruma | IP67 | BMS kutu, batarya paketi içinde |
| Konnektör | Marine grade, su geçirmez | Tüm dış bağlantılar |
| Montaj | Batarya paketi içinde, fiziksel ayrım | 48V DC bus ile aynı kutu |

---

## 6. Kullanım

Bu şema şu amaçlar için kullanılabilir:

1. **PCB şema çizimi:** KiCad, Eagle, Altium'da BMS PCB'si için referans.
2. **Montaj kılavusu:** Hangi pinin nereye bağlanacağını gösterir.
3. **Test ve kalibrasyon:** Test point'ler ve güç girişleri için rehber.
4. **Mühendislik onası:** Hava aracı mühendisi tarafından devre onayı için temel.
5. **Batarya güvenliği:** Hücre dengeleme ve koruma zinciri için güvenlik incelemesi.

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel PCB üretimi için hava aracı mühendisi onaması ve Gerber dosyaları gerekir.
- EMC testi ve hava sızdırmazlık testi gereklidir.
- BMS'nin uygunluğu için dış onay gereklidir.
- 48V DC bus yüksek akım taşıyabilir; fuse ve contactor seçimi dikkatli yapılmalıdır.