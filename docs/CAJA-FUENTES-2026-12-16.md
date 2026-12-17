# Caja masiva de fuentes — 2026-12-16

Pedido de Rubén: una caja/formulario donde pegar una lista tipo tabla
(`https://archive.org/`, `https://archive.org/ 2`, …) y que se agregue
automáticamente donde debe, con detección activo/inactivo.

## Implementado

- Herramienta/formulario: `tools/fuentes-caja.py`
  - `servir --puerto 18798` → formulario local con caja de texto:
    pegar lista, botón «Agregar todas».
  - `agregar lista.txt` / `agregar -` (stdin) → misma caja por CLI.
  - `listar`, `verificar` → catálogo y re-chequeo activo/inactivo.
- Cada línea: extrae la URL (acepta `url 2`, `nombre | url`), valida
  dominio contra lista blanca de fuentes/dominio público,
  verifica HTTP, deduplica y registra en
  `sources/fuentes.json`. Inactivo = `no_contemplar: true`.
- Dominio fuera de la lista blanca: rechazado con motivo. No se agregan
  indexers de copias no autorizadas a Prowlarr/Radarr/Sonarr, no se toca
  lo que Rubén puso manualmente, no se disparan descargas.

## Prueba en vivo (2026-12-16)

- Semilla de 9 líneas: 7 agregadas, 1 rechazada (dominio no),
  1 duplicada (`https://archive.org/ 2`).
- Formulario HTTP local: título OK, POST agregó
  `https://www.gutenberg.org/` con verificación activo HTTP 200.
- Salud medida desde HP One (curl, 2026-12-16):

| Fuente | HTTP | Estado |
|---|---|---|
| archive.org | 200 | activa |
| archive.org/details/prelinger | 200 | activa |
| loc.gov | 200 | activa |
| images.nasa.gov | 200 | activa |
| commons.wikimedia.org | 301 | activa |
| europeana.eu | 403 | inactiva, no contemplar |
| openbeelden.nl | 000 | inactiva, no contemplar |
| gutenberg.org | 200 | activa |

## Alternativas verificadas (tipo archive.org 2, 3…)

1. Internet Archive / Prelinger — verificar licencia por título (Usage).
2. Library of Congress (loc.gov, National Screening Room) — derechos por ítem.
3. NASA Image and Video Library (images.nasa.gov) — material NASA dominio
   público, revisar créditos/terceros.
4. Wikimedia Commons — solo licencia libre/dominio público.
5. Project Gutenberg / LibriVox — libros/audio dominio público.
6. Europeana / Open Beelden — en catálogo pero inactivas al medir, no contemplar.

## Indexers actuales (solo lectura, HP One 2026-12-16)

Evidencia: `docs/monitor-indexers-20261216.json` (monitor solo lectura,
sin búsquedas ni descargas, indexers manuales intactos).

| Dónde | Nombre | Habilitado | Activo |
|---|---|---|---|
| Prowlarr | LimeTorrents | sí | sí (health vacío) |
| Prowlarr | The Pirate Bay | sí | sí |
| Prowlarr | YTS | sí | sí |
| Radarr | YTS (Prowlarr) | no | no, no contemplar |
| Sonarr | LimeTorrents (Prowlarr) | no | no, no contemplar |

Radarr/Sonarr reportan health «indexers unavailable >6 h». No se
reparan ni se usan indexers de copias no autorizadas; quedan como
Rubén los puso.

## E2E en masa + enlace público (2026-12-16 11:53 MST)

- Módulo independiente desplegado en HP One `~/civerplay-fuentes/`
  puerto 18798, watchdog cron cada 2 min.
- Enlace público: https://fuentes-hp.inea.mx (ingress cloudflared +
  DNS CNAME al túnel HP One; respaldo config
  `config.yml.bak-fuentes-20261216`). Verificado público 200 ×5
  (0,87–2,0 s) y Seerr público sigue 200. LAN
  http://192.168.1.134:18798 también 200.
- E2E: agregar lista en masa (11 fuentes), conectar/verificar HTTP,
  visualizar todas en tabla, diagnóstico `/api/estado`,
  desactivar→activar Europeana, archivar Open Beelden, quitar probado
  por CLI/UI (botones por fila).
- Capturas desktop+móvil en `docs/evidencia-fuentes-2026-12-16/`
  (Playwright Lenovo, HTTP 200, título verificado; captura por LAN
  porque el DNS local aún propagaba, público verificado por curl).

## Acceso abierto a robots/IA + rediseño (2026-12-16 18:12 MST)

- Rubén mostró que Gemini no podía analizar el sitio: Cloudflare servía
  un `robots.txt` gestionado con `Disallow: /` para Google-Extended,
  GPTBot y ClaudeBot.
- El módulo ahora sirve su propio `/robots.txt` con `Allow: /` para
  `*`, Google-Extended, GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot,
  Claude-User, PerplexityBot y CCBot, más `/sitemap.xml` y meta robots
  `index,follow`.
- UI rediseñada: tema oscuro suave (no quema los ojos), tarjetas,
  estadísticas, badges activa/no contemplar, responsive móvil.
- Cloudflare: `is_robots_txt_managed=false`, `ai_training/ai_search/ai_user=disabled`
  (respaldo previo `~/civerplay-fuentes/bot-management-antes-20261216.json` en HP One),
  purga de caché de `/`, `/robots.txt`, `/sitemap.xml`.
- Verificación pública: robots propio con Allow para Google-Extended,
  GPTBot, ClaudeBot, PerplexityBot, ChatGPT-User; curl con esos
  User-Agent a la home = **200** todos (Claude/Perplexity daban 403 antes).
- E2E agregar público: `archive.org/details/opensource_movies` agregada,
  catálogo HP One 12 fuentes / 10 activas.
- Capturas nuevo diseño: `docs/evidencia-fuentes-2026-12-16/fuentes-nuevo-desktop.png`
  y `fuentes-nuevo-movil.png` (Playwright Lenovo, sitio público).

## Renombre 2026-12-17

Nombre simple «Fuentes / Indexers» en UI, docs, skills y archivos:
`tools/fuentes-caja.py`, catálogo `sources/fuentes.json`, lista
`sources/lista-mundial-fuentes.txt`. Al desplegar en HP One, mover el
catálogo anterior a `sources/fuentes.json` y actualizar cron/watchdog
al nuevo nombre de herramienta antes de reiniciar el servicio.
