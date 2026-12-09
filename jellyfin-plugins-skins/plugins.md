# Plugins de Jellyfin para CiverPlay

Servidor: CiverPlay, Jellyfin **12.4.0** (Lenovo `192.168.1.86:8096`).
Fecha: **2026-12-09**. Licencias y SHAs **verificados leyendo el
`LICENSE` real** en clones `--depth 1` hechos en fleet-1
(`~/jellyfin-audit-20261209/`, vía con egress a GitHub — ver
`INDICE.md` vías probadas). Lo no verificado va marcado
**NO VERIFICADO**; nada inventado.

Instalación general (todos): Panel de administración → Plugins →
Catálogo (oficiales) o Repositorios → añadir manifest (comunidad) →
Instalar → **reiniciar Jellyfin si lo pide** → configurar en
Panel → Plugins → (el plugin). Verificación tras instalar:

```bash
curl -s -H "Authorization: MediaBrowser Token=\"$JELLYFIN_API_KEY\"" \
  "$JELLYFIN_URL/Plugins" | python3 -c \
  "import json,sys; print([(p['Name'],p['Version']) for p in json.load(sys.stdin)])"
```

> ⚠️ **Jellyfin 12 cambia la autenticación:** el header legacy
> `X-Emby-Token` da **401 en 12.0** (verificado en vivo 2026-09-13 contra
> 12.0.0). Usar `Authorization: MediaBrowser Token="<key>"`. Fuente:
> `https://forgejo.vaderrp.com/operinko-labs/autoposter/.../2026-09-jellyfin-openapi-12.md`.
> El MCP `jellyfin` existente del repo aún usa `X-Emby-Token` — revisar
> antes de usarlo contra 12.4.0 (no se tocó en este pase).

Reversión general (todos): Panel → Plugins → Mis plugins →
Desinstalar → reiniciar si lo pide. La configuración del plugin vive en
`plugins/configurations/` — si no se borran sus `.xml`, los ajustes se
conservan al reinstalar (docs oficiales).

---

## Oficiales (catálogo `https://repo.jellyfin.org/files/plugin/manifest.json`)

### 1. Trakt
- **Qué hace:** sincroniza lo visto y la colección con trakt.tv.
- **Repo:** `jellyfin/jellyfin-plugin-trakt`, HEAD `fee74847` (clon fleet-1).
- **Licencia:** **MIT** (`LICENSE.md`, verificado en clon).
- **Instalación en CiverPlay:** Catálogo → Trakt → Instalar → autorizar
  cuenta en trakt.tv desde su página de configuración.
- **Riesgo:** bajo. Solo escribe tu historial en Trakt; no toca archivos.
- **Reversión:** desinstalar; en trakt.tv revocar el acceso si se quiere.

### 2. Open Subtitles
- **Qué hace:** descarga subtítulos de opensubtitles.com por biblioteca.
- **Repo:** `jellyfin/jellyfin-plugin-opensubtitles`, HEAD `60d2c74d`.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Instalación en CiverPlay:** Catálogo → Open Subtitles → Instalar →
  usuario/contraseña de opensubtitles.com en su configuración.
- **Riesgo:** bajo. Requiere cuenta en opensubtitles.com; sin credenciales
  no descarga nada.
- **Reversión:** desinstalar; los `.srt` ya descargados quedan junto a los
  vídeos (borrarlos a mano si molestan).

### 3. Fanart
- **Qué hace:** carátulas, fondos y arte de artistas desde fanart.tv.
- **Repo:** `jellyfin/jellyfin-plugin-fanart`, HEAD `933264e1`.
- **Licencia:** **MIT** (verificado en clon).
- **Instalación en CiverPlay:** Catálogo → Fanart → Instalar → API key de
  fanart.tv en su configuración → re-escaneo de metadatos.
- **Riesgo:** bajo. Solo añade imágenes; puede re-escanear bibliotecas
  grandes (tarda, no rompe).
- **Reversión:** desinstalar; las imágenes ya descargadas quedan en caché.

### 4. Playback Reporting
- **Qué hace:** estadísticas de reproducción por usuario (qué, cuándo,
  cuánto) con informes en el panel.
- **Repo:** `jellyfin/jellyfin-plugin-playbackreporting` (sin guion antes
  de "reporting"; el nombre supuesto con guion NO existe — verificado
  por `ls-remote` vía fleet-1), HEAD `814e507d`.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Instalación en CiverPlay:** Catálogo → Playback Reporting → Instalar.
  Sin configuración obligatoria.
- **Riesgo:** bajo. Solo lee el historial; guarda datos en su propia BD.
- **Reversión:** desinstalar; su BD de estadísticas se puede borrar con el
  plugin (carpeta del plugin en `plugins/`).

### 5. TMDb Box Sets
- **Qué hace:** crea colecciones de películas automáticamente desde TMDb
  (sagas), con tarea programada que añade las nuevas.
- **Repo:** `jellyfin/jellyfin-plugin-tmdbboxsets` (nombre sin guiones;
  el supuesto `jellyfin-plugin-tmdb-box-sets` NO existe), HEAD `947b4993`.
- **Licencia:** **MIT** (verificado en clon).
- **Compatibilidad JF 12.4.0:** hay build **v12** (release v12,
  `tmdb-box-sets_12.0.0.0.zip`, visto en fuentes web 2026-12-09).
- **Instalación en CiverPlay:** Catálogo → TMDb Box Sets → Instalar →
  esperar su tarea programada (o lanzarla a mano).
- **Riesgo:** bajo-medio. Crea colecciones visibles en la home; si no
  gustan, se borran las colecciones sin tocar las películas.
- **Reversión:** desinstalar + borrar las colecciones creadas si se quiere.

### 6. TheTVDB
- **Qué hace:** añade TheTVDB como fuente de metadatos para series.
- **Repo:** `jellyfin/jellyfin-plugin-tvdb`, HEAD `f1bcc9ed`.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Instalación en CiverPlay:** Catálogo → TheTVDB → Instalar → activar
  como proveedor en la biblioteca de Series.
- **Riesgo:** bajo. Solo metadatos; recomendable junto a Intro Skipper
  (su wiki lo recomienda para identificar episodios).
- **Reversión:** desinstalar y quitar el proveedor de la biblioteca.

### 7. Subtitle Extract
- **Qué hace:** extrae los subtítulos embebidos por adelantado, para que
  la reproducción no espere a la extracción.
- **Repo:** `jellyfin/jellyfin-plugin-subtitleextract`, HEAD `8e7fd5a9`.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Instalación en CiverPlay:** Catálogo → Subtitle Extract → Instalar.
- **Riesgo:** bajo-medio. Trabajo de CPU en el primer escaneo; después
  la reproducción arranca antes.
- **Reversión:** desinstalar; los subtítulos extraídos quedan en caché.

### 8. Webhook
- **Qué hace:** envía notificaciones por webhook (nueva media,
  reproducción, etc.) a la URL que configures.
- **Repo:** `jellyfin/jellyfin-plugin-webhook`, HEAD `ede062d6`.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Instalación en CiverPlay:** Catálogo → Webhook → Instalar → URL
  destino en su configuración.
- **Riesgo:** bajo. Solo emite HTTP saliente a la URL configurada;
  **no** apuntarlo a un endpoint que no controles.
- **Reversión:** desinstalar; no deja datos.

---

## Comunidad (repositorio del autor; añadir manifest a mano)

### 9. Intro Skipper
- **Qué hace:** detecta intros y créditos por huella de audio
  (Chromaprint) y escribe los rangos en Media Segments; el cliente
  muestra el botón "Saltar intro".
- **Repo:** <https://github.com/intro-skipper/intro-skipper>, HEAD `87404e4e`.
- **Manifest:** `https://intro-skipper.org/manifest.json`
  (prerelease 12.x: `https://intro-skipper.org/manifest-prerelease.json`)
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Manifest verificado vía fleet-1 (2026-12-09):** con UA
  `Jellyfin-Server/12.4.0` devuelve **302** a
  `https://cdn.jsdelivr.net/gh/intro-skipper/manifest@ce09198…/12/manifest.json`
  y ahí **200, 15.403 B**, con `guid c83d86bb…` (Intro Skipper). El
  problema de ago 2026 (308 al GitHub org, repo no añadible) parece
  resuelto; si Jellyfin no lo añade, instalar el `.zip` de la release.
- **Compatibilidad JF 12.4.0:** sí. La release actual pide Jellyfin 12.4+
  y jellyfin-ffmpeg (según jellymeme); otra fuente pide 12.0+. CiverPlay
  es 12.4.0, cumple en ambos casos. Plugins 10.11 NO cargan en 12.
- **Instalación en CiverPlay:** Repositorios → añadir manifest →
  Catálogo → Intro Skipper → Instalar → reiniciar → verificar en
  Tareas programadas que aparece "Intro Skipper" → lanzar el análisis.
- **Riesgo:** medio. El primer análisis es trabajo real de CPU sobre
  toda la biblioteca (hacerlo fuera de horas de uso).
- **Reversión:** desinstalar → los segmentos detectados quedan en la BD
  (no se borran solos; no molestan) → si se quiere limpiar, borrar el
  plugin y su configuración.

### 10. Jellyfin Enhanced
- **Qué hace:** capa de mejoras para la web: insignias de calidad en
  pósters (4K, HDR, Dolby Vision, Atmos), ratings TMDb/Rotten Tomatoes,
  pantalla de pausa, atajos de teclado, Spoiler Guard, calendario de
  estrenos, peticiones vía Seerr, **Custom Branding** (logo, banners,
  favicon propios, sobrevive a updates) y splash personalizado.
- **Repo:** <https://github.com/n00bcodr/Jellyfin-Enhanced>, HEAD `d1c2e104`.
- **Manifest:** `https://raw.githubusercontent.com/n00bcodr/jellyfin-plugins/main/manifest.json`
  (sirve el build según la versión del servidor; 12.x y 10.11.x).
  **Verificado vía fleet-1: 200, 272.200 B.** `manifest.json` presente
  en la raíz del clon.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Compatibilidad JF 12.4.0:** sí (builds 12.x; versión 12.12.0 probada
  en 12.2 por bishalkshah; releases 12.6.0.0+ para 12 estable).
- **Instalación en CiverPlay:** Repositorios → añadir manifest →
  Catálogo → Jellyfin Enhanced → Instalar → reiniciar → Ctrl+F5 →
  panel en el menú del avatar ("Jellyfin Enhanced"). Su Custom Branding
  es una de las capas del rebrand CiverPlay (ver skill
  `jellyfin-rebranding-total`).
- **Riesgo:** medio. Modifica la UI en runtime (JS/CSS inyectado); un
  update del plugin o de Jellyfin puede dejar la web rara hasta hacer
  Ctrl+F5. No toca bibliotecas.
- **Reversión:** desinstalar + reiniciar + Ctrl+F5. Su branding vive en
  `plugins/configurations/Jellyfin.Plugin.JellyfinEnhanced/custom_branding/`.

### 11. Skin Manager
- **Qué hace:** explora, descarga y aplica skins/temas desde el panel,
  sin pegar CSS a mano. Es el instalador de los temas de `skins.md`.
- **Repo:** <https://github.com/danieladov/jellyfin-plugin-skin-manager>, HEAD `812377ea`.
- **Manifest del autor:** `https://raw.githubusercontent.com/danieladov/JellyfinPluginManifest/master/manifest.json`
  **Verificado vía fleet-1: 200, 16.164 B.** Alternativa: añadir el
  catálogo awesome-jellyfin
  `https://raw.githubusercontent.com/awesome-jellyfin/awesome-jellyfin/main/catalog.json`
  y buscar "Skin Manager" en el Catálogo.
- **Licencia:** **MIT** (verificado en clon).
- **Compatibilidad JF 12.4.0:** **NO VERIFICADA** — último commit visto
  2026-11-17 (opendeer). Confirmar que la release trae build con
  `targetAbi` 12.x antes de instalar; si no lo trae, NO instalar y usar
  CSS manual (`skins.md`). Además: los `skin.json` de temas de las
  guías 2026 devuelven **404** (verificado vía fleet-1) — verificar el
  formato actual de repositorios de Skin Manager en su README.
- **Instalación en CiverPlay:** Repositorios → añadir manifest →
  Catálogo → Skin Manager → Instalar → reiniciar → Plugins → Skin
  Manager → añadir repositorios de temas.
- **Riesgo:** medio. Es código de un tercero que escribe CSS en la web;
  si su build no es 12.x, no carga (no rompe, solo no aparece).
- **Reversión:** desinstalar; el tema aplicado se quita desde el propio
  plugin antes, o borrando el CSS personalizado.

### 12. Custom Logo (CustomLogoPlugin)
- **Qué hace:** reemplaza splash, logo del header, logo del panel admin
  y favicon por tu logo y texto de header, configurado desde el panel.
  Es la **capa 2 del rebrand CiverPlay** (el plugin que pone el logo
  aunque falle el CSS; ver `rebrand-persistent.css` del kit).
- **Repo:** `WimWamWom/jellyfin-plugin-custom-logo`, HEAD `dc78577c`
  (rama `main`; `manifest.json` en raíz con guid
  `f3a1c0d2-7b5e-4a68-9d31-2e6c8b4f7a10`).
- **Manifest (VERIFICADO vía fleet-1: 200, 13.532 B):**
  `https://raw.githubusercontent.com/WimWamWom/jellyfin-plugin-custom-logo/main/manifest.json`
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Compatibilidad JF 12.4.0:** sí, marcado ✅ JF12 en awesome-jellyfin.
- **Instalación en CiverPlay:** añadir su manifest → Catálogo →
  Custom Logo → Instalar → reiniciar → subir logo.png, splash y
  favicon del kit (`~/workspace/your_files/civerplay-jellyfin-kit/assets/`).
- **Riesgo:** bajo. Solo cambia imágenes de marca; sobrevive a updates
  según la doc del plugin.
- **Reversión:** quitar las imágenes en su configuración o desinstalar →
  vuelve el logo Jellyfin.

---

## No recomendados en CiverPlay (por ahora)

- **TheIntroDB:** sustituto de Intro Skipper con base de datos
  comunitaria; una guía (bcanfield, ago 2026) desaconseja instalarlo
  como sustituto. Si Intro Skipper no se puede instalar, esperar, no
  sustituir a ciegas.
- **Cualquier plugin sin build 12.x:** no carga en 12.4.0. Verificar
  `targetAbi` en la release antes de instalar.
- **LDAP / SSO:** solo si se comparte el servidor con más gente; para
  admin + Ruben sobra con los usuarios locales.
