# P5 — Safety MCU — Proje 03 Crewed Swarm Aircraft

**Proje:** 03 — Crewed Swarm Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5 — Embedded Control  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 27 Aralık 2026  
**Uygulama:** Safety MCU tasarımı (watchdog, fail-safe, motor-enable)  
**Honesty boundary:** Host-reference planlama seulement. Fiziksel Safety MCU yapılmadı.

---

## 1. Amaç

Proje 03 Crewed Swarm Aircraft Safety MCU tasarımını tanımlar. Bağımsız safety MCU sorumlulukları, watchdog zinciri, fail-safe durumları ve motor-enable güvenlik interlock'ını IEC 61508 güvenlik prensipleri ile belirtir.

---

## 2. Safety MCU Sorumlulukları

| Sorumluluk | Açıklama | Güvenlik-kritik |
|------------|----------|-----------------|
| Sızdırmazlık algılama | Hull sızdırmazlık sensörü izleme | Evet |
| Over-depth protection | Maksimum derinlik sınırı zorlama | Evet |
| Aşırı yük koruması | Maksimum yük sınırı zorlama | Evet |
| Acil durdurma | Kritik arızada güvenli durdurma | Evet |
| Motor-enable relay | Fiziksel motor gücü kesme | Evet (fiziksel kesme) |
| Bağımsız watchdog | Mission computer heartbeat izleme | Evet |
| Payload gate interlock | Tek fail-closed path kilidi | Evet |

---

## 3. Watchdog Zinciri

```
Mission computer heartbeat ─────────────► Safety MCU watchdog
                                           │
                                           ├─ Heartbeat OK → Motor-enable ON
                                           │
                                           └─ Heartbeat lost → Motor-enable OFF
                                                     │
                                                     ▼
                                               Thrusters to safe state (thrust = 0)
```

- Mission computer, Safety MCU'ye heartbeat gönderir.
- Safety MCU, heartbeat ile watchdog'u yeniler.
- Watchdog zaman aşımında, Safety MCU fiziksel olarak motor-enable relay'i keser (normal-energized signal + normally-open contact).

---

## 4. Fail-safe Durumları

| Durum | Tanım |
|-------|-------|
| Thrusters-to-safe-state | Thrust = 0; azimuth/position to centre |
| Payload locked | Tek fail-closed gate kapalı; kullanılan hücre latched out |
| Return-home | Navigate to surface rally point; beacon; hold |
| Hold | Station-keep at current position; beacon |
| Drift/beacon | Critical battery: thrusters safe; drift; beacon only |

---

## 5. Motor-Enable Güvenlik Interlock

| Özellik | Değer | Notlar |
|---------|-------|--------|
| Kontrol | Safety MCU only | Fiziksel olarak motor-enable relay'i keser |
| Sinyal tipi | Normal-energized + Normally-open contact | Güç kaybı = otomatik kesme |
| Yalnızca yazılım | Yetersiz | Fiziksel relay gerekli |
| Watchdog bağımlılığı | Mission computer'dan heartbeat | Zaman aşımı → kesme |

---

## 6. SIL Hedefleri (Planlama Seviyesinde)

| Fonksiyon | SIL hedefi | PFDavg aralığı | RRF aralığı |
|-----------|-----------|----------------|-------------|
| Motor-enable / acil durdurma | SIL 2 / PL d-e | 10⁻³ – 10⁻² | >100 – ≤1000 |
| Sızdırmazlık / over-depth / aşırı yük | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 |

**Not:** SIL seviyeleri planlama hedefidir. Uygunluk değerlendirmesi yapılana kadar hiçbir SIL claim yapılmaz.

---

**Honesty boundary:** Safety MCU tasarımı host-reference only. Fiziksel Safety MCU yapılmadı; hiçbir SIL sertifikasyonu yok.