# Tutorial #14 — Create Your Own Multimedia Server with Jellyfin from Scratch Course | #13 External Hard Drive Connection

- **Video:** (URL watch?v no obtenida — ver estado)
- **Canal:** Human Technology
- **Playlist:** https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm
- **Duración:** NO VERIFICADA (no aparece en las fuentes consultadas)
- **Vistas:** NO VERIFICADAS
- **Nivel:** intermedio
- **Skill:** Skill completa: `skills/linux-storage-fstab-mount/SKILL.md`
- **Estado de la fuente:** ⚠️ Transcripción NO DISPONIBLE — el video existe en la playlist oficial (posición y título verificados 2026-12-09), pero no se obtuvo su video ID ni su descripción: el buscador web no indexa estos videos y el egress de la VM bloquea yt-dlp. Pasos reconstruidos del título + documentación oficial.

## Objetivo

Conecta un disco duro externo al servidor.

## Requisitos

- Un servidor o PC donde aplicar los pasos (ver skill).
- Acceso SSH o al panel de Jellyfin según el tema.
- Si algo pide una API key o contraseña: se lee de la bóveda, nunca se escribe aquí.

## Pasos

1. Conecta el disco y lista con lsblk + sudo blkid (anota el UUID).
2. sudo mkdir -p /mnt/disco1 && sudo mount /dev/sdX1 /mnt/disco1.
3. Comprueba que Jellyfin/Nextcloud ven /mnt/disco1.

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
