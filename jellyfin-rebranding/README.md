# CiverPlay — Rebranding total de Jellyfin (maestro)

> Servidor: Jellyfin 12.4.0 en Lenovo — local `http://192.168.1.86:8096`,
> público `https://civerplay.inea.mx`. Nombre: **CiverPlay** (con V,
> nunca "Cyber"). Logo aprobado v3 (9 dic 2026, 14:00 MST): leoncito de
> peluche con claqueta neón morada/azul, texto solo "CiverPlay.com".
> Kit de skin: `~/workspace/your_files/civerplay-jellyfin-kit/`
> (`custom.css` + `rebrand-persistent.css` + `REBRAND-INVESTIGACION.md`
> + assets + scripts PowerShell para la Lenovo).

## Archivos de esta carpeta

| Archivo | Contenido |
|---|---|
| `README.md` | Este maestro: resumen, decisión y orden de capas |
| `ui-oficial.md` | (a) Lo que la UI oficial permite: splash 16:9 + aviso legal + CSS, paso a paso |
| `tabla-vias.md` | (b) Lo que NO permite y CÓMO hacerlo igual: tabla UI vs API vs CSS vs parcheo vs proxy, con rutas exactas |
| `kit-civerplay.md` | (c) Kit CiverPlay aplicado: qué archivo va en cada sitio (login, splash, favicon, header, app, TV, móvil) |
| `reversible.md` | (d) Pasos REVERSIBLES con respaldo y verificación (curl/captura antes-después) |
| `VIAS-ACCESO.md` | Todas las vías de acceso probadas en este pase (qué funcionó, qué dio timeout, con tiempos exactos) |
| `scripts/` | Scripts listos (`aplicar-branding.sh`, `revertir-branding.sh`, `verificar-branding.sh`): **NO se ejecutan contra producción** en este pase; se prueban con `bash -n` y `--help` |

## Estado en vivo (verificado 2026-12-09 ~15:04–15:07 MST, vía fleet-1)

| Dato | Valor verificado |
|---|---|
| Servidor | `ServerName: CiverPlay`, `Version: 12.4.0`, `ProductName: Jellyfin Server`, `Id: 7752a01b...` (`GET /System/Info/Public`, 200, 0,39 s) |
| Branding | `{"LoginDisclaimer":"","CustomCss":"","SplashscreenEnabled":true}` (`GET /Branding/Configuration`, 200 público) |
| Custom CSS | **Vacío** (`GET /Branding/Css.css`, 200, 0 B) — el kit NO está aplicado todavía |
| Splashscreen | Servido, JPEG 850.765 B (`GET /Branding/Splashscreen`, 200, 0,52 s) — sin distinguir si es subido o generado |
| `GET /System/Info` sin auth | 401 (correcto) |

Conclusión: **el rebrand no está aplicado en vivo**. El logo oficial
de Jellyfin sigue en header/login/favicon. Lo que sigue es el plan
para aplicarlo, no un parte de algo ya hecho.

## La decisión en una tabla

| Capa | Qué cubre | Sobrevive a update | Orden |
|---|---|---|---|
| 0. Ya hecho | `ServerName=CiverPlay`, dominio `civerplay.inea.mx`, avatares admin/Ruben | Sí (config) | — |
| 1. Branding nativo | Aviso legal, splash 16:9, Custom CSS | **Sí** (`branding.xml` en config) | 1º |
| 2. Plugin Custom Logo | Logo header/splash/drawer/favicon + texto del header | **Sí** (config del plugin en datos; verificar build tras cada update mayor) | 2º |
| 2b. Jellyfin Enhanced (solo si ya está) | Mismos assets por middleware propio | **Sí** (carpeta `custom_branding/` en datos) | Alternativa a 2, **no a la vez** |
| 3. Custom CSS persistente | Refuerzo: header con logo slim, ocultar "Jellyfin", login, botones | Sí el texto; **los selectores pueden caducar** si Jellyfin renombra clases | 3º (después del tema JellyFlix de ASUS) |
| 4. Reverse proxy | Tapar título/metas residuales (`sub_filter`) | **Sí** (vive fuera de Jellyfin) | Opcional, último |
| Plan B. Parcheo del webdir | Copiar logos encima de `assets/img/*`, `favicon.ico`, `index.html` | **NO** — el update lo borra sin aviso | Solo último recurso, con script de reaplicación |

Regla de oro (del kit, §2): **el único rebrand que sobrevive es el que
vive en datos/config, en un plugin con middleware, o en el proxy —
nunca el que vive editando archivos del webdir.**

## Orden de aplicación (resumen; detalle en `reversible.md`)

1. **Snapshot** en la Lenovo (`scripts/snapshot-civerplay.ps1` del kit):
   config + BD + plugins + webdir original, con `MANIFEST.json` de
   hashes. Sin snapshot verificado, no se aplica nada.
2. **Capa 1** (UI o API): aviso legal + splash 16:9 + Custom CSS
   (JellyFlix primero, `rebrand-persistent.css` después).
3. **Capa 2**: instalar Custom Logo (repositorio + catálogo), subir el
   slim, header text "No text" (el slim ya dice "CiverPlay.com"),
   targets splash+header+drawer+favicon ON.
4. **Verificar** con `scripts/verificar-branding.sh` + capturas
   antes/después (login, header, pestaña, móvil, DLNA en Xbox).
5. **Si algo cae tras un update**: `reapply-branding.ps1` del kit y
   re-verificar; si el plugin no carga, fallback a capas 1+3.

## Lo que NO se puede (honesto)

- **100% "cero Jellyfin en todos lados" no existe** sin fork de
  jellyfin-web + rebuild de cada app nativa. Quedan: `ProductName` en
  la API, la página About, los metadatos `og:` al compartir el enlace
  (salvo proxy) y las apps nativas (Android TV, Swiftfin, Roku, Kodi:
  muestran su propio logo; solo ven el `ServerName` CiverPlay).
- Lo que SÍ se consigue: **cero "Jellyfin" visible para un usuario
  normal en web/móvil-web/login/header/pestaña/DLNA**. Eso es lo pedido.
- Custom CSS es **no soportado oficialmente** por Jellyfin ("Support is
  not provided for issues caused by custom CSS", docs oficiales). Es
  reversible en un paso (borrar el campo), pero es un workaround, no
  una función.

## Coordinación

- **ASUS (agente ef183d2f, otro chat)** está migrando tema/branding
  (JellyFlix) de ASUS a Lenovo. Este rebrand **no pisa eso**: el tema
  JellyFlix va primero y la capa CiverPlay después, con marcadores
  `/* === CIVERPLAY-REBRAND-START === */` /
  `/* === CIVERPLAY-REBRAND-END === */`. Nunca se borra el tema de ASUS.
- **No se toca CiverCode** en ningún servidor. No se para nada que esté
  corriendo. Todo cambio reversible.
- **No se hizo commit** en este pase (orden de la tarea). Los archivos
  quedan en el worktree `jellyfin-rebranding/` y `jellyfin-docs/api/`
  del monorepo `~/workspace/video-skills-monorepo/` (HEAD 943f759).

## Fuentes

- Kit: `~/workspace/your_files/civerplay-jellyfin-kit/` —
  `REBRAND-INVESTIGACION.md` (investigación 9 dic 2026, 14:14–14:30 MST),
  `README.md`, `CHECKLIST.md`, `custom.css`, `rebrand-persistent.css`.
- API: `../jellyfin-docs/api/` (referencia completa + verificación en
  vivo 2026-12-09).
- Docs oficiales: https://jellyfin.org/docs/general/server/settings/,
  https://jellyfin.org/docs/general/clients/css-customization,
  https://api.jellyfin.org
- Custom Logo: https://github.com/WimWamWom/jellyfin-plugin-custom-logo
- Jellyfin Enhanced: https://n00bcodr.github.io/Jellyfin-Enhanced/12.17/other/other-features/
