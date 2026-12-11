---
name: jellyfin-capturas-automaticas
description: "Captura automática de todas las pantallas de Jellyfin/CiverPlay en todas las resoluciones, sin navegar a mano: evidencia visual de skins, plugins y reproductor, antes/después y regresiones. Úsala para verificar cualquier cambio de diseño con capturas reales."
---

# Jellyfin: captura automática de pantallas (evidencia visual)

Sistema en `jellyfin-capturas/` del monorepo video-skills-monorepo.
31 pantallas × 7 resoluciones = 217 capturas por corrida por skin.

## Cuándo usarla
- Verificar un skin/plugin/CSS recién aplicado, con evidencia inmediata.
- Antes/después de un cambio de diseño o actualización de Jellyfin.
- Detectar regresiones visuales (diff de hashes entre corridas).

## Dónde corre
Donde haya ruta a CiverPlay + Playwright. Hoy: Lenovo
(`http://127.0.0.1:8096`, Playwright 1.62 + Chromium verificados
2026-12-11). En destino: clon/pull desde GitHub antes de correr.

## Comandos
```bash
cd jellyfin-capturas
python3 capturar.py --pantallas publicas --resoluciones todas
python3 capturar.py --pantallas login,home,detalle-pelicula --resoluciones desktop-1920,mobile-390
python3 capturar.py --pantallas todas --skin ultrachromic
JELLYFIN_USER=... JELLYFIN_PASSWORD=... python3 capturar.py --pantallas todas
python3 enciclopedia.py
```

## Reglas
- Credenciales solo por entorno en runtime (inyección de bóveda);
  nunca en repo/reportes/capturas. `--enmascarar` para usuario/avatar.
- `--skin` inyecta el @import en el navegador: vista previa fiel,
  reversible, no toca el servidor. Aplicar en servidor:
  `jellyfin-personalizacion/presets.py` con snapshot.
- Sin sesión, las pantallas no públicas se omiten y se registran como
  omitidas, nunca como OK.
- Reproductor: el Chromium headless no decodifica H.264/AAC; la
  captura del cliente prueba OSD/controles y los frames reales van por
  ffmpeg desde el HLS. Cada evidencia dice qué vía la produjo.
- Manifiesto por corrida con sha256, bytes, ms y URL final; la
  enciclopedia enlaza cada skin/plugin con su evidencia o marca
  "sin captura aún" con el comando exacto.
