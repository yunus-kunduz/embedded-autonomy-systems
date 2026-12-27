# P5 — RTOS — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Uygulama:** RTOS portu ve konfigürasyonu (Zephyr/FreeRTOS/SAFERTOS)  
**Honesty boundary:** Host-reference planlama seulement.

---

## 1. Amaç

Proje 04 AUV embedded control için RTOS seçimi ve konfigürasyonunu tanımlar. Alt seviye başına RTOS seçenekleri, port gereksinimleri ve sertifikasyon değerlendirmesi (IEC 61508 uyumlu).

---

## 2. RTOS Seçenekleri (Seviye Bazlı)

| Seviye | RTOS seçenekleri (prototip) | RTOS seçenekleri (seri) | Notlar |
|--------|---------------------------|------------------------|--------|
| Safety MCU | SAFERTOS / VxWorks Cert | SAFERTOS / VxWorks Cert | IEC 61508 SIL 2/SIL3 kanıtı |
| Real-time controller | Zephyr LTS | FreeRTOS / Zephyr | Zephyr devicetree/Kconfig prototip için |
| Mission computer | PREEMPT_RT Linux (Yocto) | PREEMPT_RT Linux (Yocto) | Embedded Linux perception/AI için |

---

## 3. RTOS Konfigürasyon Gereksinimleri

| Gereksinim | Değer | Notlar |
|------------|-------|--------|
| Determinizm | Hard real-time için 100 Hz kontrol döngüsü | Düşük jitter |
| Bellek koruması | MPU port (user mode) | Görev izolasyonu |
| Tickless idle | Devre dışı | Kontrol döngüsü için determinizm |
| WCET analizi | Gerekli | Worst-Case Execution Time target üzerinde |
| MC/DC coverage | %100 hedef | IEC 61508 (DO-178C Level A inspired) |

---

## 4. RTOS Alternatif Karşılaştırması

| RTOS | Lisans | Güvenlik sertifikasyonu | Deniz aracı uygunluğu |
|------|--------|------------------------|---------------------|
| FreeRTOS | MIT | SAFERTOS (ticari) | Düşük maliyet, yaygın |
| Zephyr | Apache-2.0 | IEC 61508 SIL 3 devam ediyor | İyi sürücü modeli, aktif topluluk |
| VxWorks Cert | Ticari | DO-178C, IEC 61508, ISO 26262 | En güçlü güvenlik kanıtı, ticari maliyet |
| RTEMS | BSD-2/GPL | Uzay/miras mirası | Sınırlı deniz aracı BSP/ekosistemi |

---

## 5. Kapsam Dışı (RTOS)

- Sertifikalı RTOS seçilmedi (host-reference).
- WCET analizi henüz yapılmadı.
- MC/DC coverage henüz ölçülmedi.

---

**Honesty boundary:** RTOS konfigürasyonu host-reference planlama. Hiçbir portlama veya sertifikasyon yapılmadı.