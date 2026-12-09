# Tutorial #2 — Curso Crea Tu Propio Servidor Multimedia con Jellyfin desde Cero | #2 Beneficios de Usar Jellyfin

- **Video:** (URL watch?v no obtenida — ver estado)
- **Canal:** Human Technology
- **Playlist:** https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm
- **Duración:** NO VERIFICADA (no aparece en las fuentes consultadas)
- **Vistas:** NO VERIFICADAS
- **Nivel:** principiante
- **Skill:** Sin skill: es contenido conceptual o de anuncio, no un procedimiento.
- **Estado de la fuente:** ⚠️ Transcripción NO DISPONIBLE — el video existe en la playlist oficial (posición y título verificados 2026-12-09), pero no se obtuvo su video ID ni su descripción: el buscador web no indexa estos videos y el egress de la VM bloquea yt-dlp. Pasos reconstruidos del título + documentación oficial.

## Objetivo

Por qué Jellyfin y no Plex/Emby: gratis, open source, sin cuenta, sin nube, tuyo.

## Requisitos

- Un servidor o PC donde aplicar los pasos (ver skill).
- Acceso SSH o al panel de Jellyfin según el tema.
- Si algo pide una API key o contraseña: se lee de la bóveda, nunca se escribe aquí.

## Pasos

1. Compara: Jellyfin (gratis, open source) vs Plex (funciones tras pago).
2. Decide dónde corre el servidor (PC viejo, mini PC, Lenovo).
3. Si ya lo tienes claro, salta al video #4 (hardware) y #5 (USB).

## Verificación (con evidencia)

- Tras cada paso, verifica con el comando indicado en la skill (curl con HTTP real, `systemctl status`, log del servicio).
- Nada se da por hecho: sin evidencia (código HTTP, log, captura) no se marca como hecho.

## Errores comunes

- Ver la sección de errores de la skill correspondiente.
- Si el video dice algo distinto a la skill, manda lo que se verificó en vivo.

## Reversión

- Cada cambio de este tutorial es reversible: ver la sección Reversión de la skill.
- Si algo se rompe, se deja como estaba y se reporta con el log exacto.

## Fuentes

- Playlist oficial: https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm
- Canal: Human Technology

_Generado por `tools/generate_tutorials.py` a partir de los batch JSON y la página oficial de la playlist. Si la transcripción aparece después, regenera con `pipeline.sh` y vuelve a correr este script._
