# Tutorial #36 — Intros estilo Netflix en Jellyfin (Local Intros)

- **Video:** https://youtu.be/LH8Fja50jDw
- **Canal:** Human Technology (José Sánchez)
- **Duración:** 16:13 · **Vistas:** 5.149 (verificado 2026-12-11 vía Lenovo)
- **Publicado:** 2024-03-10
- **Nivel:** intermedio
- **Skill:** `skills/jellyfin-intros-netflix/SKILL.md`
- **Estado de la fuente:** ✅ Transcripción completa obtenida 2026-12-11
  (383 segmentos, `videos/36-intros-netflix/transcript.txt`),
  descripción y enlaces completos. Análisis profundo, no copia del video.

## Qué enseña (resumen con timestamps)

1. **El plugin oficial de intros NO le funcionó (00:40–02:14):**
   instalado, activado y configurado con la ruta de la intro, nunca la
   mostró. Ni compilándolo desde el código en su servidor. Por eso el
   video se retrasó meses.
2. **El que sí funciona: Local Intros (02:14–02:56):** plugin de
   comunidad de **BrianCArnold** (`jellyfin-plugin-intros`), no está en
   la lista oficial de Jellyfin, código fuente público para revisar.
3. **Preparar la intro (02:56–04:30):** conseguir/crear un video corto
   de intro y subirlo al servidor (él usa Nextcloud) a una carpeta
   dedicada, p. ej. `/mnt/disco2/jellyfin/introducciones/intro.mp4`.
4. **Permisos (04:55–07:50):** por SSH, `ls -l` y
   `sudo chmod 755 intro.mp4`. Las carpetas del camino también necesitan
   lectura+ejecución para que Jellyfin pueda llegar al archivo.
5. **Instalar el plugin (08:06–09:45):** desinstalar el oficial roto y
   quitar su repositorio. Añadir repositorio nuevo: Panel → Plugins →
   Repositorios → **+**, nombre "intros", pegar el **manifest del
   autor** (enlace en la página de GitHub del plugin, hacia abajo).
   Catálogo → **Otros → Local Intros → Instalar**.
6. **Reiniciar (09:45–10:20):** `sudo systemctl restart jellyfin` por
   consola (el reinicio desde el panel no le funciona). F5 y entrar.
7. **Configurar (10:20–12:50):** Panel → Plugins → Local Intros: pegar
   la **ruta absoluta** del video (`pwd` en la consola + `/intro.mp4`),
   **Cargar video**; si no aparece nada abajo, F5 y reintentar;
   **Guardar**.
8. **Prueba (12:50–13:37):** Play en una película → suena la intro y
   luego arranca la película. Funciona.
9. **Troubleshooting (13:37–15:31):** si la intro no aparece: revisar
   permisos rx del archivo **y de las carpetas**, reiniciar el servidor
   otra vez y verificar que la configuración quedó guardada.

## Enlaces de la descripción (todos)

- Repo del plugin: https://github.com/BrianCArnold/jellyfin-plugin-intros
- Manifest oficial del autor:
  `https://raw.githubusercontent.com/BrianCArnold/jellyfin-plugin-intros/master/manifest.json`
  (leído en su README el 2026-12-11)
- Intros descargables: https://prerolls.video (citado en el README)
- Discord del canal: https://discord.gg/3acPDFyCC6
- Relacionados con ID: universo de plugins `SLzBe9jhix4`, temas CSS
  `L3av2VT_VhY`, organizar series `5_dAtR2QNek`, servidor casero
  `-cP6bQo-80k`, dominio no confiable `B9D_AQlhoIg` + 6 de Nextcloud.

## Cómo se hace hoy en CiverPlay (12.4.0)

El plugin está en la base de personalización con manifest, comandos y
reversión:

```bash
cd jellyfin-personalizacion
python3 consultar.py ver local-intros-jellyfin-plugin-intros
python3 consultar.py manifest local-intros-jellyfin-plugin-intros
```

⚠️ Antes de instalar en 12.4.0: verificar que el manifest trae build
con **targetAbi 12.x** (el video es de 2024 con Jellyfin 10.x). Se
prueba uno a uno, con snapshot previo y reversión documentada, nunca
en lote. Estado en la base: 🟠 sin probar.

Nota: no confundir con **Intro Skipper** (salta intros de series por
huella de audio) ni con el plugin oficial de intros que el video
descarta por no funcionar.

## Verificación

- Play en 2 películas seguidas: la intro aparece en ambas.
- Si no aparece: permisos rx (archivo + carpetas) y reinicio.

## Reversión

Panel → Plugins → Desinstalar Local Intros → reiniciar. Las películas
quedan igual.
