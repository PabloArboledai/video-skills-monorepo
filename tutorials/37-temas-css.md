# Tutorial #37 — Transforma la Apariencia de Jellyfin con Temas CSS

- **Video:** https://youtu.be/L3av2VT_VhY
- **Canal:** Human Technology (José Sánchez)
- **Duración:** 14:48 · **Vistas:** 10.794 (verificado 2026-12-11 vía Lenovo)
- **Publicado:** 2024-01-24
- **Nivel:** intermedio
- **Skill:** `skills/jellyfin-css-themes/SKILL.md`
- **Estado de la fuente:** ✅ Transcripción completa obtenida 2026-12-11
  (343 segmentos, `videos/37-temas-css/transcript.txt`), descripción y
  enlaces completos. Análisis profundo, no copia del video.

## Qué enseña (resumen con timestamps)

1. **Arranque (00:17–01:35):** si el servicio no inició solo, SSH al
   servidor y `sudo systemctl start jellyfin`; abrir `IP:8096` y entrar
   como administrador.
2. **Idea central (01:56–02:36):** no escribir CSS propio: importar
   temas ya hechos por la comunidad pegando una línea/fragmento.
3. **Tema Netflix — Jellyflix (02:36–06:09):** el primer tema sale del
   post de Reddit enlazado en la descripción. Se copia el fragmento CSS
   y se pega en **Panel de control → General → Código CSS
   personalizado** (abajo del todo; la ubicación varía según versión,
   03:26–03:43), Guardar y **F5**. Resultado: tipografía, botones,
   acento rojo, fondos borrosos, login y home tipo Netflix.
4. **Catálogo de temas — awesome-jellyfin (06:09–07:20):** el repo
   `awesome-jellyfin/awesome-jellyfin` reúne plugins y temas. En el
   video los temas ya se habían movido a otra página ("se movieron");
   hoy viven en https://awesome-jellyfin.github.io/themes/ con vista
   previa sobre la UI real. De paso menciona un plugin de canciones
   temáticas para películas.
5. **Segundo tema + add-ons apilables (07:20–11:33):** se prueba el
   primer tema de la lista (4 temas en total en ese momento): se copia
   su línea de importación, se reemplaza el CSS anterior, Guardar, F5.
   Los temas traen extras opcionales que se **apilan como líneas
   adicionales** en el mismo campo: habilitar logotipos, quitar el
   efecto vidrio (rendimiento), pósters más compactos, recuperar la
   sección horizontal de "mis medios".
6. **Troubleshooting del propio repo (11:33–12:30):** logotipos no
   visibles y fondo no visible → **Configuración → Pantalla →
   Imágenes de fondo** activadas y Guardar.
7. **Cambiar/revertir (12:30–13:30):** borrar todas las líneas del CSS
   personalizado y pegar el tema nuevo (o ninguno) → Guardar → F5.
   Reversión total sin tocar archivos.

## Enlaces de la descripción (todos)

- Tema Netflix: https://www.reddit.com/r/jellyfin/comments/jp6b1f/jellyflix_best_netflix_themed_css_overrides_for/
- Catálogo: https://github.com/awesome-jellyfin/awesome-jellyfin
- Ko-Fi del autor: https://ko-fi.com/josesanchezhuman
- Relacionados con ID: organizar series `5_dAtR2QNek`, servidor casero
  `-cP6bQo-80k`, dominio no confiable `B9D_AQlhoIg` + 6 de Nextcloud.

## Cómo se hace hoy en CiverPlay (12.4.0)

La base de datos de personalización ya cataloga estos temas y 249
entradas más: `jellyfin-personalizacion/` en este monorepo.

```bash
cd jellyfin-personalizacion
python3 consultar.py buscar netflix        # Jellyflix, DarkFlix, NetFin, Netflin...
python3 consultar.py ver jellyflix-css-netflix-post-reddit
python3 consultar.py css ultrachromic      # línea @import lista para pegar
```

⚠️ Ojo con los homónimos: el **Jellyflix de Reddit** (video) no es
**prayag17/JellyFlix**, que está **roto desde Jellyfin 10.11** y fue
eliminado de awesome-jellyfin. En 12.4.0 ninguno de los dos está
probado todavía: estado 🟠 en la base, se prueba uno a uno con
snapshot del CSS actual y reversión documentada.

## Verificación

- Tras pegar el CSS: F5 y mirar login, home, detalle y reproductor.
- Si se ve roto: borrar el CSS personalizado y guardar → tema base.
- Nada de esto toca bibliotecas ni usuarios.

## Reversión

Borrar el contenido de CSS personalizado y guardar. En CiverPlay, la
capa de marca (logo león) va **encima** del tema elegido, nunca se
borra para probar un tema.
