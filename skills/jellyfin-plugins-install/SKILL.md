---
name: jellyfin-plugins-install
description: "Instalar, configurar, actualizar y revertir plugins y skins de Jellyfin en CiverPlay (12.4.0) sin romper nada: uno a uno, con snapshot y verificación. Úsala para cualquier plugin o tema nuevo."
---

# Jellyfin: instalar y revertir plugins y skins

Fuente: `jellyfin-plugins-skins/` (plugins.md, skins.md, INDICE.md),
2026-12-09. Servidor: CiverPlay, Jellyfin **12.4.0** (Lenovo).
Herramienta: `tools/jellyfin-api.sh` (verificación).

## Cuándo usarla
- Instalar un plugin (oficial o de comunidad) o un tema/skin.
- Actualizar un plugin o quitarlo porque da problemas.
- Probar un tema CSS nuevo encima o debajo del rebrand CiverPlay.

## Reglas duras
1. **Uno a uno, nunca en lote** y nunca junto a un upgrade de Jellyfin.
2. **Solo builds con `targetAbi` 12.x.** Un plugin 10.11 no carga en
   12.4.0. Verificar la release en el repo del autor antes de instalar.
3. **Solo manifests del autor oficial** (su GitHub o su web). Nunca de
   comentarios, foros o descripciones de vídeos: un manifest falso es
   el ataque realista contra un servidor Jellyfin.
4. **Snapshot antes** (config + CSS + branding) con
   `scripts/snapshot-civerplay.ps1` del kit. Sin snapshot verificado,
   no se instala nada en vivo.
5. **No se instala nada en el Jellyfin vivo desde esta VM** sin ruta
   verificada a la Lenovo: se documenta y se prepara; la instalación
   la hace una sesión con acceso verificado.

## Pasos — plugin oficial (catálogo)
1. Panel → Plugins → Catálogo → buscar el plugin → Instalar.
2. Reiniciar Jellyfin si lo pide.
3. Configurar en Panel → Plugins → (el plugin) (p. ej. Trakt:
   autorizar cuenta; Open Subtitles: usuario/contraseña; Fanart:
   API key).
4. Verificar:
   ```bash
   export JELLYFIN_URL=http://192.168.1.86:8096
   export JELLYFIN_API_KEY="<tu-key>"
   tools/jellyfin-api.sh plugins   # el plugin debe aparecer con versión
   tools/jellyfin-api.sh tasks     # su tarea programada, si tiene
   ```

## Pasos — plugin de comunidad (manifest)
1. Verificar el manifest en el repo del autor (ver
   `jellyfin-plugins-skins/plugins.md` por plugin: Intro Skipper,
   Jellyfin Enhanced, Skin Manager, Custom Logo).
2. Panel → Plugins → Repositorios → añadir (nombre + URL del manifest)
   → Catálogo → Instalar → reiniciar si lo pide → configurar.
3. Misma verificación que arriba. Para Intro Skipper: confirmar en
   Tareas programadas que aparece y lanzar el análisis fuera de horas
   de uso (CPU).

## Pasos — tema/skin CSS
1. **Vía CSS (preferida para probar):** Panel → General → CSS
   personalizado → pegar el `@import` de `skins.md` → Guardar →
   Ctrl+F5. Sin plugin, sin reinicio.
2. **Vía Skin Manager:** instalar el plugin (#11) → aplicar el tema
   desde el plugin. ⚠️ Los `skin.json` de temas de las guías 2026
   devuelven **404** (verificado vía fleet-1 2026-12-09): verificar el
   formato actual de repositorios de Skin Manager en su README antes
   de añadir nada. La vía segura es CSS `@import` (paso 1).
3. **Con rebrand CiverPlay:** el tema va **debajo**; la capa CiverPlay
   (`custom.css` + `rebrand-persistent.css`) va **después**. Ver skill
   `jellyfin-rebranding-total`. Nunca borrar la capa CiverPlay para
   probar un tema.
4. **Fijar versión:** cambiar `main`/`@main` del `@import` por un
   tag/release concreto para que un update del tema no cambie la UI
   sin aviso.

## Verificación
- El plugin aparece en `tools/jellyfin-api.sh plugins`.
- Su tarea programada aparece en `tools/jellyfin-api.sh tasks` (si tiene).
- La web carga bien con Ctrl+F5; login, home y reproductor normales.
- El tema aplica al instante; si un selector no aplica en 12.4.0, el
  resto del skin sigue funcionando (no rompe nada).

## Errores comunes
- Plugin instalado pero no aparece: falta reiniciar Jellyfin.
- Plugin de repo externo no instala: URL del manifest mal escrita o
  versión incompatible (revisar `targetAbi` 12.x).
- Manifest que no devuelve nada en el navegador (Intro Skipper):
  normal, es version-aware; Jellyfin le pasa su versión al pedirlo.
  Si Jellyfin no puede añadir el repo (reporte de 308 en ago 2026),
  instalar el `.zip` de la release.
- Subtítulos no descargan: credenciales de Open Subtitles mal.
- Tema que no aplica en la app móvil: algunas apps usan su propio
  tema; el CSS afecta sobre todo al cliente web.
- Tema que se ve roto en Jellyfin 12: casi seguro apunta al layout
  viejo (ElegantFin necesita modo Legacy o su companion 12;
  JellyFlix está roto desde 10.11).

## Reversión
- **Plugin:** Panel → Plugins → Mis plugins → Desinstalar → reiniciar
  si lo pide. Su configuración queda en `plugins/configurations/` si
  no se borran sus `.xml` (reinstalar recupera los ajustes).
- **Tema CSS:** borrar el CSS personalizado y guardar (o quitar el
  skin en Skin Manager). Vuelve el tema base al instante.
- **Todo mal:** restaurar el snapshot
  (`scripts/restore-civerplay.ps1` del kit). Nada de esto toca
  bibliotecas ni usuarios.
