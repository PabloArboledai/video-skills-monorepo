---
name: jellyfin-hardware-selection
description: "Cuando hay que elegir o evaluar hardware para un servidor Jellyfin, o diagnosticar por qué transcodifica lento. Fuente: `jellyfin-docs/general/administration/hardware-selection.md` (upstream 9a73aca, "
---

# jellyfin-hardware-selection

## Cuándo usarla
Cuando hay que elegir o evaluar hardware para un servidor Jellyfin, o diagnosticar por qué transcodifica lento. Fuente: `jellyfin-docs/general/administration/hardware-selection.md` (upstream 9a73aca, 2026-12-07).

## Mínimos recomendados (doc oficial)
- Almacenamiento: SSD 100 GB para SO + archivos Jellyfin + caché de transcode. Regla: archivo más grande × streams concurrentes máximos ≈ tamaño del caché. Evitar discos SMR para los archivos de Jellyfin (acceso aleatorio).
- Red: Ethernet Gigabit o más; WiFi o Powerline NO recomendados para el servidor.
- Internet: al menos 20 Mbps de subida para acceso remoto; si la subida total es < 100 Mbps, limitar Jellyfin al 70% en Dashboard.
- RAM: 8 GB (4 GB puede bastar en Linux sin GUI; más en Windows 11).
- CPU x86 desde Jellyfin 10.11: requiere SSE4.1 (Intel Penryn 2007+, AMD Bulldozer 2011+).

## Con integrada (sin GPU dedicada)
CPU: Intel Core i5-11400, Pentium Gold G7400, Intel N100, Apple serie M o más nuevo. Gráficos: Intel UHD 710 o Apple serie M. AMD con integrada NO recomendado. Intel 7ª-10ª gen: toolkit deprecado por Intel; si ya se tiene, sigue sirviendo, pero no comprar nuevo.

## Con dedicada
CPU: i5-2300 / AMD FX-8100 o mejor (Geekbench 6 multicore 1500+); el CPU NO afecta velocidad ni calidad del encode por hardware. GPU: Intel Arc serie A o más nueva, NVIDIA GTX16/RTX20 o más nueva (excepto GTX1650). AMD NO recomendado. En Linux, Intel es lo más fácil (drivers incluidos); Arc serie B exige ReBar (Intel 10ª gen o Ryzen 3000+); Arc serie A no lo exige pero rinde mejor con él. Intel 12/13ª gen o Arc en Linux: kernel 6.2 o más nuevo.

## Calidad de encoder por hardware (doc oficial, ajustes por defecto)
NVIDIA RTX 50 ≥ Intel Arc-B ≥ Apple ≥ Intel ≥ NVIDIA ≥ AMD ≥ AMD H.264 (RX 9000) >>> AMD H.264. AMD flojea en H.264 y la mayoría de clientes transcodifica a H.264, así que es el cuello de botella. GT 1030, RX 6400/6500: sin hardware de encode, no sirven para aceleración.

## Sin GPU: no recomendado
Transcode por CPU muy pesado; tone-mapping HDR→SDR por software puede dejar sin poder ni a un Ryzen 9 5950X con un solo stream 4K 60fps Dolby Vision → H.264 SDR. GPU siempre recomendada.

## Bajo consumo
Intel serie N 12ª gen+, Mac mini serie M, Rockchip RK3588/3588S (solo usuarios avanzados).

## Evitar
CPUs Intel Atom J/M/N/Y hasta 11ª gen; NAS prearmados (CPU lenta, entorno cerrado); casi todos los SBC, incluido Raspberry Pi 5 (sin aceleración decente); GPUs AMD; GPUs low-end sin encode; CPUs x86 sin SSE4.1.
