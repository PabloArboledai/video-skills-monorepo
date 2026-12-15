---
name: plataformas-automatizacion
description: Automatización Radarr/Sonarr/qBittorrent en HP One hacia biblioteca local CiverPlay en Lenovo, notificación MediaBrowser, chequeo y E2E con archivo propio. Solo fuentes legítimas/propias/dominio público.
---

# Plataformas automatización

Circuito: Radarr/Sonarr (HP One :7878/:8989) → qBittorrent → importación
`/movies`/`/series` → notificación MediaBrowser updateLibrary →
CiverPlay Lenovo :8096, biblioteca Películas Locales `F:\Peliculas`.

- Chequeo solo lectura en HP One: `python3 tools/plataformas-chequeo.py`
  (API keys de config.xml en runtime, nunca imprimirlas).
- E2E en Lenovo: `python tools/plataformas-e2e.py` genera video propio,
  importa a `F:\Peliculas`, escaneo inmediato `/Library/Media/Updated`,
  verifica aparición y stream 206; `--limpiar` revierte.
- Hueco conocido 2026-12-15: importación vive en HP One, biblioteca local
  en Lenovo; puente SMB/sync pendiente con snapshot. Detalle y tabla
  medida: `docs/AUTOMATIZACION-PLATAFORMAS.md`.
- Nunca configurar indexers de copias no autorizadas; cero compras.
