---
name: jellyfin-server-ops
description: Operación servidor Jellyfin - ajustes, tareas programadas, usuarios, Quick Connect, notificaciones, plugins OpenSubtitles/Tvheadend - desde docs absorbidos 89-99/100.
---

# Jellyfin Server Ops

Fuente absorbida 2026-12-15: `jellyfin-docs/general/server/{notifications,quick-connect,settings,tasks,users/adding-managing-users,plugins/open-subtitles,plugins/tvheadend}.md`.

## Reglas
1. Quick Connect: código corto para iniciar sesión en clientes sin teclear contraseña (en CiverPlay dio 400 el 11 dic = desactivado; activar en Dashboard → General si se quiere).
2. Tareas: escaneo, extracción subtítulos, imágenes capítulos con disparadores programados; no solapar escaneos pesados.
3. Usuarios: política por usuario (bibliotecas, descargas, transcode); usuario oculto de capturas ya existe en CiverPlay.
4. Notificaciones vía plugin Webhook (activo en CiverPlay); Open Subtitles activo; Tvheadend sin plugin vía M3U.
5. Ajustes: rutas cache/metadata fuera de C: en Lenovo (D:\civer_media).

## Prueba real 2026-12-15
`search-docs.py "quick connect"` → 22 resultados en 21.2 ms.

## Reversión
Cada ajuste/tarea/usuario se revierte en Dashboard; snapshot previo en cambios grandes.
