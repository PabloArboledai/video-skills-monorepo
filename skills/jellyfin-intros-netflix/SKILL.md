---
name: jellyfin-intros-netflix
description: "Intros estilo Netflix antes de películas y series en Jellyfin (prerolls). Úsala para que CiverPlay se sienta como Netflix al darle play."
---

# Jellyfin: intros estilo Netflix (Local Intros)

Fuente: video #36 Human Technology (LH8Fja50jDw, transcripción completa
2026-12-11) + README del autor leído 2026-12-11.

## Cuándo usarla
- Quieres un video de intro (logo, cortinilla) antes de cada película/serie.

## Qué plugin (y cuál no)
- ❌ **Plugin oficial de intros:** en el video no funcionó ni
  compilándolo desde el código (00:40–02:14). No perder tiempo ahí.
- ✅ **Local Intros** de BrianCArnold (`jellyfin-plugin-intros`), de
  comunidad, código público. Manifest oficial del autor:
  `https://raw.githubusercontent.com/BrianCArnold/jellyfin-plugin-intros/master/manifest.json`
- Intros descargables: https://prerolls.video
- No confundir con **Intro Skipper** (salta intros de series, no pone
  prerolls).

## Pasos (video 36)
1. Intro corta en mp4 en carpeta dedicada del servidor, p. ej.
   `.../jellyfin/introducciones/intro.mp4`.
2. Permisos: `sudo chmod 755 intro.mp4` y rx en **todas las carpetas**
   del camino (04:55–07:50).
3. Panel → Plugins → Repositorios → **+** nombre "intros" + manifest del
   autor → Catálogo → Otros → **Local Intros → Instalar** (08:06–09:45).
4. `sudo systemctl restart jellyfin` (el reinicio del panel puede no
   aplicar), F5, entrar.
5. Panel → Plugins → Local Intros: ruta **absoluta** del video
   (`pwd` + `/intro.mp4`) → **Cargar video** (si no aparece, F5 y
   reintentar) → **Guardar** (10:20–12:50).
6. Play en una película: intro y luego la película.

## Antes de instalar en CiverPlay 12.4.0
- Verificar build **targetAbi 12.x** en el manifest (video de 2024,
  Jellyfin 10.x). Estado en la base: 🟠 sin probar.
- Uno a uno, snapshot previo, reversión documentada. Nunca en lote.
- Ficha completa: `jellyfin-personalizacion/` →
  `python3 consultar.py ver local-intros-jellyfin-plugin-intros`

## Errores comunes (video 36 13:37)
- La intro no aparece: permisos rx de archivo **y carpetas**; reiniciar
  el servidor y verificar que la config quedó guardada.
- Clientes que no soportan prerolls (algunas apps de TV): limitación
  del cliente, no del servidor.

## Verificación
Play en 2 películas seguidas: la intro aparece en ambas.

## Reversión
Desinstalar Local Intros → reiniciar. Las películas quedan igual.
