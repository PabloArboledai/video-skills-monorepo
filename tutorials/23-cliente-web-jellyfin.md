# Tutorial #23 — Create Your Own Multimedia Server with Jellyfin from Scratch Course | #22 Jellyfin Web Client

- **Video:** (URL watch?v no obtenida — ver estado)
- **Canal:** Human Technology
- **Playlist:** https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm
- **Duración:** NO VERIFICADA (no aparece en las fuentes consultadas)
- **Vistas:** NO VERIFICADAS
- **Nivel:** principiante
- **Skill:** Skill completa: `skills/jellyfin-libraries-organize/SKILL.md`
- **Estado de la fuente:** ⚠️ Transcripción NO DISPONIBLE — el video existe en la playlist oficial (posición y título verificados 2026-12-09), pero no se obtuvo su video ID ni su descripción: el buscador web no indexa estos videos y el egress de la VM bloquea yt-dlp. Pasos reconstruidos del título + documentación oficial.

## Objetivo

Usa el cliente web de Jellyfin: la interfaz que ves en el navegador.

## Requisitos

- Un servidor o PC donde aplicar los pasos (ver skill).
- Acceso SSH o al panel de Jellyfin según el tema.
- Si algo pide una API key o contraseña: se lee de la bóveda, nunca se escribe aquí.

## Pasos

1. Entra a http://<IP>:8096, crea tu usuario admin en el asistente.
2. Explora: inicio, bibliotecas, búsqueda, ajustes.
3. El Panel de control es donde vive todo lo demás del curso.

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
