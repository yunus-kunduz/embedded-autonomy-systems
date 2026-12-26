# Kaynak Kodu — Proje 01 Autonomous Hybrid VTOL Aircraft

**Proje:** 01 — Autonomous Aircraft, Stage 2 Embedded Autonomy Systems  
**Faz:** P5-P8 (Embedded Control, Navigation, Guidance & Control, Mission & Swarm)  
**Durum:** Tasarım / Host-reference simulation (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu kodlar host-reference simulation ve derlenebilir C/Python yapısıdır; fiziksel donanıma yüklenebilir hale getirmek için cross-compile ve donanım testi gereklidir. Fiziksel inşaat için hava aracı mühendisi onayı gerekir.

---

## 1. Kod Paketi Yapısı

| Dosya / Klasör | İçerik |
|---|---|
| `code_readme.md` | Bu dosya, kod paketi açıklaması |
| `firmware/src/main_flight_controller.c` | Flight controller (STM32H743) ana döngü |
| `firmware/src/main_safety.c` | Safety MCU (STM32L476) ana döngü |
| `firmware/src/esckf.c` | ESKF sensör füzionu (C kodu) |
| `firmware/src/thruster_alloc.c` | Thruster allocation (VTOL + forward thrusters) |
| `firmware/src/watchdog.c` | Watchdog ve fail-safe mantığı |
| `firmware/src/payload_gate.c` | Tek fail-closed payload gate |
| `firmware/include/flight_controller.h` | Flight controller header |
| `firmware/include/safety.h` | Safety MCU header |
| `firmware/include/esckf.h` | ESKF header |
| `firmware/include/thruster_alloc.h` | Thruster allocation header |
| `firmware/include/watchdog.h` | Watchdog header |
| `firmware/include/payload_gate.h` | Payload gate header |
| `mission/src/main.py` | Mission computer ana döngü (Python) |
| `mission/src/conops.py` | CONOPS misyon mantığı (surveillance, sensor, SAR, bathymetry, perimeter) |
| `mission/src/operator_station.py` | Operasyon istasyonu (HMI) |
| `swarm/usv_link.py` | Swarm-core adapter (UNCREWED_AIRCRAFT rolü) |
| `navigation/src/esckf_py.py` | ESKF (Python referans implementasyonu) |
| `guidance/src/autopilot.py` | Speed/heading/altitude autopilot (Python) |
| `guidance/src/thruster_alloc_py.py` | Thruster allocation (Python referans) |
| `guidance/src/colregs_equivalent.py` | Uçuş kuralı eşdeğeri (right-of-way, separation) |
| `guidance/src/lost_link.py` | Lost-link (HOLD/RETURN_HOME) mantığı |
| `build/host_build.sh` | Host derleme ve test scripti |
| `build/run_simulation.sh` | Simülasyon çalıştırma scripti |

---

## 2. Dil ve Ortam

| Bileşen | Dil | Ortam | Derleme |
|---|---|---|---|
| Flight controller | C (C11) | STM32H743, FreeRTOS/Zephyr | ARM GCC |
| Safety MCU | C (C11) | STM32L476/TMS570, bare-metal/SAFERTOS | ARM GCC |
| ESKF (C) | C (C11) | STM32H743 | ARM GCC |
| Thruster allocation (C) | C (C11) | STM32H743 | ARM GCC |
| Watchdog / fail-safe | C (C11) | STM32L476/TMS570 | ARM GCC |
| Payload gate | C (C11) | STM32L476/TMS570 | ARM GCC |
| Mission computer | Python 3.10+ | Embedded Linux (Yocto/Buildroot) | Yorumlayıcı |
| Swarm adapter | Python 3.10+ | Embedded Linux | Yorumlayıcı |
| ESKF (Python) | Python 3.10+ | Host reference | Yorumlayıcı |
| Autopilot | Python 3.10+ | Host reference | Yorumlayıcı |
| Thruster allocation (Python) | Python 3.10+ | Host reference | Yorumlayıcı |
| COLREGs equivalent | Python 3.10+ | Host reference | Yorumlayıcı |
| Lost-link | Python 3.10+ | Host reference | Yorumlayıcı |

---

## 3. Derleme ve Test

```bash
# Host derleme (C kodları)
cd stage-2/01-autonomous-aircraft
bash build/host_build.sh

# Simülasyon çalıştırma (Python kodları)
bash build/run_simulation.sh

# Python testleri
python3 -m pytest 08-mission-autonomy-and-failsafe/tests -q
python3 -m pytest 06-estimation-and-sensor-fusion/tests -q
python3 -m pytest 07-guidance-navigation-control/tests -q
```

---

## 4. Kullanım

Bu kodlar şu amaçlar için kullanılabilir:

1. **Host referans simülasyonu:** Python kodları ile tüm sistem davranışını simüle etmek için.
2. **C kod portu:** STM32H743 ve STM32L476'ye cross-compile etmek için ARM GCC ile.
3. **Test ve kalibrasyon:** Birim testleri ve entegrasyon testleri için.
4. **Mühendislik onası:** Kod incelemesi ve test için temel.

---

## 5. Sınırlılıklar

- Bu kodlar host-reference / simulation onlydır.
- Fiziksel donanıma yüklenebilir hale getirmek için cross-compile ve donanım testi gereklidir.
- SW update için OTA mekanizması gereklidir (P11).
- Gerçek uçuş koşullarında test gereklidir.

---

**Sonraki adım:** `firmware/include/flight_controller.h` — Flight controller header.