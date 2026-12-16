# Evidencia reproducción CiverPlay — 2026-12-15 23:36 MST

Pedido Rubén: verificar que *El club de la lucha* y *El mentalista* se reproduzcan en https://civerplay.com/

## Medición en vivo (Lenovo, Jellyfin 12.4.0, API local)
Tool: `tools/verificar-titulos-civerplay.py` (API key leída de DB local, nunca impresa).

| Título buscado | HTTP | Resultados | Play |
|---|---|---|---|
| El club de la lucha | 200 | **0** | — no está |
| Fight Club | 200 | **0** | — no está |
| El mentalista | 200 | **0** | — no está |
| The Mentalist | 200 | 1 falso positivo (El Reticente Fundamentalista .strm) | 206, 142 B (no es la serie) |

## Disco local
- `F:\Peliculas` existe; sin carpeta club/lucha/fight.
- **Disco I: no presente** al medir (C/D/E/F sí): `I:\Series` inaccesible ahora.

## Veredicto honesto
🔴 Ninguno de los dos títulos está en biblioteca ni reproduce en civerplay.com todavía.
Tramo faltante: pedidos Seerr en Pendiente → aprobación/descarga Radarr/Sonarr → importación → puente → escaneo. Coordinado con frente pipeline. Sin maquillar: no hay play que afirmar.
