# Tutorial #43 — Crea tu propio SERVIDOR de películas en casa con DOCKER y JELLYFIN | Odisea Homelab #3

- **Video:** https://youtu.be/_byYjHgJo8U
- **Canal:** Odisea Homelab (por confirmar: el gist es de HectorPulido)
- **Playlist:** https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm
- **Duración:** NO VERIFICADA (no aparece en las fuentes consultadas)
- **Vistas:** NO VERIFICADAS
- **Nivel:** intermedio
- **Skill:** Skill completa: `skills/jellyfin-docker-compose/SKILL.md`
- **Estado de la fuente:** ✅ Descripción completa verificada (sin transcripción)

## Objetivo

Jellyfin automatizado con Docker: contenedor + descarga y organización automática.

## Requisitos

- Un servidor o PC donde aplicar los pasos (ver skill).
- Acceso SSH o al panel de Jellyfin según el tema.
- Si algo pide una API key o contraseña: se lee de la bóveda, nunca se escribe aquí.

## Pasos

1. Instala Docker y verifica con docker --version.
2. (Opcional) Instala CasaOS para gestionar contenedores con web.
3. Crea docker-compose.yml con jellyfin/jellyfin:latest y tus rutas de medios.
4. docker compose up -d y abre http://<IP>:8096.
5. Servicios opcionales (*arr): sigue trash-guides.info.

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
- Canal: Odisea Homelab (por confirmar: el gist es de HectorPulido)

### Descripción del video (textual, verificada)

En este video te enseñaré a crear un servidor de Jellyfin automatizado con DOCKER para que puedas descargar y organizar tu contenido multimedia! Links: Grupo de Discord discord.gg/ZsUpJJc; Cómo instalar CASAOS; Docker compose de Jellyfin (gist de HectorPulido); Servicios opcionales: https://trash-guides.info/

_Generado por `tools/generate_tutorials.py` a partir de los batch JSON y la página oficial de la playlist. Si la transcripción aparece después, regenera con `pipeline.sh` y vuelve a correr este script._
