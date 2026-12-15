---
name: jellyfin-live-tv
description: Live TV en Jellyfin: sintonizadores HDHomeRun/M3U, guía EPG, mapeo de canales, TVHeadend sin plugin, radio por internet y post-proceso de grabaciones.
---

# Jellyfin Live TV

Fuente absorbida 2026-12-15: `jellyfin-docs/general/server/live-tv/{setup-guide,internet-radio,post-process}.md`.

## Pasos
1. Añadir sintonizador: descubrimiento automático o manual (HDHomeRun / M3U tuner con opciones específicas).
2. Añadir datos de guía (EPG XMLTV/Schedules Direct según región).
3. Mapear canales guía↔sintonizador; sin mapeo no hay guía aunque haya señal.
4. TVHeadend sin plugin: vía M3U/HTSP según doc; en CiverPlay staging HP One ya corre Tvheadend :9981 + Threadfin/ErsatzTV.
5. Radio por internet como canales de audio; post-proceso de grabaciones (comerciales/transcode) con script externo.

## Prueba real 2026-12-15
`search-docs.py "live tv tuner"` → 1 resultado en 152.6 ms, setup-guide línea 24. CiverPlay: TV 16 canales EPG verificado 12-13 dic (frente TV).

## Reversión
Quitar sintonizador/guía en Dashboard → Live TV; las grabaciones quedan en disco.
