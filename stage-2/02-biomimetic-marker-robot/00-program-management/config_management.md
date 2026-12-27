# Konfigürasyon Yönetimi Planı — Proje 02 Autonomous Biomimetic Marker Robot

**Proje:** 02 — Biomimetic Marker Robot, Stage 2 Embedded Autonomy Systems  
**Faz:** P11 — Configuration and Toolchain (Config Management)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu plan konfigürasyon yönetimi referansıdır. Fiziksel imalat için mühendislik onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 02 Autonomous Biomimetic Marker Robot'un tasarım, imalat ve operasyon sırasında konfigürasyonlarını yönetmek için gerekli prosedürleri tanımlar. Fabrika, bu depoya sadece bakarak hangi versiyonun hangi parçaya uygulandığını görebilir.

---

## 2. Konfigürasyon Öeleri (Configuration Items)

| CI No | Konfigürasyon Öesi | Versiyon | Dosya | Not |
|-------|-------------------|----------|-------|-----|
| CI-01 | Şasi CAD/STL | Rev A | `03-mechanical-design-and-manufacturing/cad/`, `exports/stl/` | Şasi geometrisi |
| CI-02 | Bacak CAD/STL | Rev A | `03-mechanical-design-and-manufacturing/cad/`, `exports/stl/` | Bacak yapısı |
| CI-03 | BOM (bom.csv) | Rev A | `03-mechanical-design-and-manufacturing/bom/bom.csv` | Parça listesi |
| CI-04 | Tedarikçi-Onaylı SBOM | Rev A | `03-mechanical-design-and-manufacturing/bom/supplier_sbom.md` | Tedarikçi listesi |
| CI-05 | PCB tasarım niyeti | Rev A | `05-embedded-control-and-avionics/electronics/pcb_design_intent.md` | Elektronik |
| CI-06 | Firmware (C11) | Rev A | `05-embedded-control-and-avionics/firmware/src/` | STM32H7 firmware |
| CI-07 | Montaj kılavuzu | Rev A | `05-embedded-control-and-avionics/` | Assembly sequence/checklist |
| CI-08 | DFM/DFA planı | Rev A | `02-architecture/dfm-dfa/` | İmalat/montaj |
| CI-09 | Güç ve enerji tasarımı | Rev A | `04-power-and-energy/` | Batarya, BMS, PDU |
| CI-10 | Güvenlik ve siber güvenlik | Rev A | `08-payload-and-cyber-security/` | Güvenlik, şifreleme |
| CI-11 | Konnektör haritası | Rev A | `05-embedded-control-and-avionics/connector_map.md` | Kablo/konnektör |

---

## 3. Versiyonlama Stratejisi

| Öge | Versiyon Formatı | Örnek |
|-----|-----------------|-------|
| Mekanik CAD/STL | Rev [A-Z] | Rev A, Rev B |
| BOM | Rev [A-Z] | Rev A |
| SBOM | Rev [A-Z] | Rev A |
| PCB | Rev [A-Z] | Rev A |
| Firmware | Major.Minor.Patch | 1.0.0, 1.0.1 |
| Konfigürasyon dosyası | Tarih bazlı | 2026-12-27 |
| Doküman (MD) | Tarih bazlı | 2026-12-27 |

---

## 4. Değişiklik Kontrolü (Change Control)

| Adım | İşlem | Sorumlu | Araç |
|------|-------|---------|------|
| 1 | Değişiklik talebi (ECR) | Mühendislik | ECR formu |
| 2 | Etki analizi | Sistem mühendisi | Traceability matrix |
| 3 | Onay | Proje lideri, mühendislik onayı | İmzalı onay |
| 4 | Uygulama | Mühendislik takımı | Dosya güncellemesi |
| 5 | Doğrulama | Kalite kontrol | Test ve inceleme |
| 6 | Kapatma | Proje lideri | ECR kapatma belgesi |

---

## 5. İzlenebilirlik (Traceability)

| Kaynak | Hedef | Bağlantı Türü | Dosya |
|--------|-------|---------------|-------|
| SYS requirement | SWR requirement | 1:N | `01-requirements/traceability/` |
| SWR requirement | Architecture component | 1:N | `02-architecture/` |
| Architecture component | BOM part | 1:N | `03-mechanical-design-and-manufacturing/bom/bom.csv` |
| BOM part | Supplier | 1:1 | `bom/supplier_sbom.md` |
| Firmware module | CI-06 | 1:1 | `05-embedded-control-and-avionics/firmware/` |
| Test case | Requirement | N:1 | `09-verification-and-validation/tests/` |

---

## 6. Yapılandırma Denetimi (Configuration Audit)

| Denetim | Sıklık | Açıklama | Kabul Kriteri |
|---------|--------|----------|---------------|
| CA-01 | Her revizyonda | BOM ve CAD eşleşmesi | %100 uyum |
| CA-02 | Her revizyonda | PCB ve şema eşleşmesi | %100 uyum |
| CA-03 | Her revizyonda | Firmware ve header eşleşmesi | %100 uyum |
| CA-04 | Yılda 1 | Tam konfigürasyon denetimi | Tüm CI'ler revize edilmiş |

---

## 7. Sınırlılıklar

- Bu dosya host-reference / plans onlydır.
- Fiziksel imalat için konfigürasyon onayı gerekir.
- ECR süreci dış yürütme gerektirir (mühendislik, kalite, proje lideri onayı).