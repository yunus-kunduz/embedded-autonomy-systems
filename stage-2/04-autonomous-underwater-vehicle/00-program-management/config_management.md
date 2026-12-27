# Konfigürasyon Yönetimi Planı — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P11 — Configuration and Toolchain (Config Management)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Honesty boundary:** Bu plan konfigürasyon yönetimi referansıdır. Fiziksel imalat için mühendislik onayı gerekir.

---

## 1. Amaç ve Kapsam

Bu belge, Proje 04 Autonomous Underwater Vehicle'ın tasarım, imalat ve operasyon sırasında konfigürasyonlarını yönetmek için gerekli prosedürleri tanımlar. Fabrika, bu depoya sadece bakarak hangi versiyonun hangi parçaya uygulandığını görebilir.

---

## 2. Konfigürasyon Öeleri (Configuration Items)

| CI No | Konfigürasyon Öesi | Versiyon | Dosya | Not |
|-------|-------------------|----------|-------|-----|
| CI-01 | Pressure hull CAD/offsets | Rev A | `03-mechanical-and-hydrodynamics/hull/` | Gövde geometrisi |
| CI-02 | BOM (P3/P4 analytical) | Rev A | `03-mechanical-and-hydrodynamics/`, `04-power-and-energy/data/` | Parça listesi |
| CI-03 | Tedarikçi-onaylı SBOM | Rev A | `03-mechanical-and-hydrodynamics/bom/supplier_sbom.md` | Tedarikçi listesi |
| CI-04 | Firmware (C) | Rev A | `05-embedded-control/firmware/src/` | STM32H7/G4 firmware |
| CI-05 | Montaj kılavuzu | Rev A | `05-embedded-control/` | Assembly sequence/checklist |
| CI-06 | Güç ve enerji tasarımı | Rev A | `04-power-and-energy/` | Batarya, BMS, PDU |
| CI-07 | Navigasyon ve sensör | Rev A | `06-navigation-and-fusion/` | ESKF, DVL, depth |
| CI-08 | Rehberlik ve kontrol | Rev A | `07-guidance-and-control/` | Depth cascade, heading, thruster alloc |
| CI-09 | Misyon ve swarm | Rev A | `08-mission-and-swarm/` | Mission state machine, swarm-core |
| CI-10 | Konnektör haritası | Rev A | `05-embedded-control/connector_map.md` | Kablo/konnektör |

---

## 3. Versiyonlama Stratejisi

| Öge | Versiyon Formatı | Örnek |
|-----|-----------------|-------|
| Mekanik CAD/offsets | Rev [A-Z] | Rev A, Rev B |
| BOM | Rev [A-Z] | Rev A |
| SBOM | Rev [A-Z] | Rev A |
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
| Architecture component | BOM part | 1:N | `03-mechanical-and-hydrodynamics/` |
| BOM part | Supplier | 1:1 | `bom/supplier_sbom.md` |
| Firmware module | CI-04 | 1:1 | `05-embedded-control/firmware/` |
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
- **LIM-MASS-01:** 60 kg toplam kütçe hedefi kapatılmıyor; hull mimarisi revize edilmeli.