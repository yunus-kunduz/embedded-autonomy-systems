# Konfigürasyon Yönetimi Planı — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P11 — Configuration and Toolchain (Config Management)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu plan konfigürasyon yönetimi referansıdır. Fiziksel imalat için mühendislik onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 01 Autonomous Hybrid VTOL Aircraft'ın tasarım, imalat ve operasyon sırasında konfigürasyonlarını yönetmek için gerekli prosedürleri tanımlar. Fabrika, bu depoya sadece bakarak hangi versiyonun hangi parçaya uygulandığını görebilir.

---

## 2. Konfigürasyon Öeleri (Configuration Items)

| CI No | Konfigürasyon Öesi | Versiyon | Dosya | Not |
|-------|-------------------|----------|-------|-----|
| CI-01 | Fuselage CAD/offsets | Rev A | `03-mechanical-and-hydrodynamics/hull/` | Gövde geometrisi |
| CI-02 | BOM (tüm CSV) | Rev A | `03-mechanical-and-hydrodynamics/bom/` | Parça listesi |
| CI-03 | PCB şemaları | Rev A | `05-embedded-control-and-avionics/pcb/` | 5 PCB şeması |
| CI-04 | Firmware (C) | Rev A | `05-embedded-control-and-avionics/firmware/` | STM32H743/L476 |
| CI-05 | Embedded software (P8) | Rev A | `08-embedded-software/` | C11 FCC library |
| CI-06 | Montaj kılavuzu | Rev A | `05-embedded-control-and-avionics/` | Assembly sequence/checklist |
| CI-07 | Su sızdırmazlık detayları | Rev A | `03-mechanical-and-hydrodynamics/watertight/` | IP67/IP68 |
| CI-08 | RTOS planı | Rev A | `05-embedded-control-and-avionics/rtos/` | RTOS seçimi |
| CI-09 | Safety-MCU tasarımı | Rev A | `05-embedded-control-and-avionics/safety-mcu/` | Watchdog, motor-enable |
| CI-10 | DFM/DFA planı | Rev A | `02-architecture/dfm-dfa/` | İmalat/montaj |

---

## 3. Versiyonlama Stratejisi

| Öge | Versiyon Formatı | Örnek |
|-----|-----------------|-------|
| Mekanik CAD | Rev [A-Z] | Rev A, Rev B |
| BOM | Rev [A-Z] | Rev A |
| PCB | Rev [A-Z] | Rev A |
| Firmware | Major.Minor.Patch | 1.0.0, 1.0.1 |
| Konfigürasyon dosyası (INI) | schema_version.config_version | 1.1 |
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
| Architecture component | BOM part | 1:N | `03-mechanical-and-hydrodynamics/bom/bom.csv` |
| BOM part | Supplier | 1:1 | `bom/supplier_sbom.md` |
| Firmware module | CI-04 | 1:1 | `05-embedded-control-and-avionics/firmware/` |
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