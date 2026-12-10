# Tutorial 47 — Elegir hardware para Jellyfin (desde docs oficiales, no video)

Fuente: `jellyfin-docs/general/administration/hardware-selection.md` (upstream 9a73aca). Estado: resumen fiel de la doc oficial. No es prueba de hardware real en CiverPlay; la verificación en vivo es comparar el hardware actual contra esta tabla.

## Objetivo
Saber si el hardware actual alcanza o qué comprar, sin gastar de más ni quedarse corto en transcode.

## La regla en una línea
SSD para Jellyfin + Ethernet Gigabit + GPU con buen encoder. Sin GPU, el tone-mapping HDR→SDR por software puede tumbar hasta un Ryzen 9 5950X con un solo stream.

## Decisión rápida
- Integrada: Intel i5-11400 / G7400 / N100 o Apple serie M; UHD 710. AMD integrada no.
- Dedicada: Intel Arc A o más nueva, o NVIDIA GTX16/RTX20+ (no GTX1650). AMD no.
- Ranking de encoder: NVIDIA RTX 50 ≥ Intel Arc-B ≥ Apple ≥ Intel ≥ NVIDIA ≥ AMD.
- Bajo consumo: Intel N 12ª gen+, Mac mini M, RK3588 (avanzados).
- Evitar: Atom J/M/N/Y, Raspberry Pi 5, NAS prearmados lentos, GT 1030 / RX 6400 sin encode, CPU sin SSE4.1 (10.11 lo exige).

## Verificación en CiverPlay (Lenovo)
Comparar CPU/GPU/RAM/disco/red reales contra esta tabla y anotar qué cuello de botella existe: ¿disco SMR? ¿WiFi en vez de cable? ¿sin GPU para HDR? La tabla manda; la opinión no.
