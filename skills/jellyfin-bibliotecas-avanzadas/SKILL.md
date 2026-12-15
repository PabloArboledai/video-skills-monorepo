---
name: jellyfin-bibliotecas-avanzadas
description: Bibliotecas y dispositivos Jellyfin: tipos de contenido, rutas múltiples, metadata/imágenes, video 3D, dispositivos y sesiones. Complementa jellyfin-libraries-organize.
---

# Jellyfin Bibliotecas avanzadas + dispositivos

Fuente absorbida 2026-12-15: `server/{libraries,devices}.md`, `server/media/{_metadata-images,_video-3d}.md`, `post-install/setup-wizard.md`, `quick-start.md`.

## Reglas
- Una biblioteca por tipo de contenido; rutas múltiples solo si el tipo coincide, si no la identificación se rompe.
- Metadata/imágenes: proveedores por biblioteca, guardar NFO/imágenes junto al medio para migración.
- Video 3D: nombrado específico para que el cliente lo detecte.
- Dispositivos: revisar sesiones/dispositivos en Dashboard, revocar los desconocidos; QuickConnect solo si está activado (en CiverPlay dio 400, desactivado).
- Setup wizard solo primera vez; no re-ejecutar sobre servidor vivo.

## Prueba real 2026-12-15
Absorbidos 053, 062-064, 068-069. CiverPlay 14 bibliotecas tras dedup verificado 13 dic (frente bibliotecas).

## Reversión
Quitar ruta/biblioteca no borra archivos; snapshot de config antes de cambios masivos.
