---
name: jellyfin-intros-netflix
description: "Intros estilo Netflix antes de películas y series en Jellyfin (prerolls). Úsala para que CiverPlay se sienta como Netflix al darle play."
---

# Jellyfin: intros estilo Netflix

Fuente: curso Jellyfin (Human Technology), video #36; enlaces del video #35
(repo de intros de BrianCArnold).

## Cuándo usarla
- Quieres un video de intro (logo, cortinilla) antes de cada película/serie.

## Pasos
1. Ten listo un video de intro corto (mp4, pocos segundos) en el servidor.
2. Opción A (prerolls nativos): Panel → Reproducción → "Prerolls" o en la
   biblioteca: añade la ruta del video de intro como preroll.
3. Opción B (plugin Intro Skipper / intros): instala el plugin de intros
   (ver skill jellyfin-plugins) y configúralo con la carpeta de intros.
4. Prueba: reproduce una película; el intro debe sonar antes del contenido.

## Verificación
- Reproduce 2 películas seguidas: el intro aparece en ambas.
- Si el intro no suena, revisa que el archivo sea mp4/H.264 y que la ruta
  del preroll sea accesible por el usuario de Jellyfin.

## Errores comunes
- Intro demasiado largo o pesado: usa un clip de 5–10 s.
- En clientes que no soportan prerolls (algunas apps de TV), no suena:
  es limitación del cliente, no del servidor.

## Reversión
Quita la ruta de prerolls o desinstala el plugin; las películas quedan igual.
