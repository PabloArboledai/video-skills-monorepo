# Captura automática de pantallas Jellyfin — CiverPlay

Sistema completo de evidencia visual: todas las pantallas y secciones
de Jellyfin, en todas las resoluciones, **sin navegar a mano**.
Playwright headless contra el cliente web, matriz
pantalla × resolución × skin, un comando por subconjunto o corrida
completa.

## Cobertura

- **31 pantallas** en `rutas.json`: login, home, bibliotecas
  (películas/series/música/Live TV), búsqueda, favoritos, detalle
  película/serie, géneros, personas, perfil y ajustes de usuario,
  panel admin completo (general, branding, usuarios, bibliotecas,
  reproducción, plugins, catálogo, tareas, logs, red, API keys,
  dispositivos, actividad) y reproductor.
- **7 resoluciones:** desktop 1920×1080, 1440×900, laptop 1366×768,
  tablet 820×1180 (DPR 2), mobile 390×844 (DPR 3), 360×800 (DPR 2),
  TV leanback 1920×1080 (UA de TV).
- **217 capturas** por corrida completa por skin.
- Cada ruta se marca verificada solo cuando una captura prueba que
  renderiza esa pantalla; las candidatas van anotadas en `rutas.json`.

## Uso

```bash
# Públicas (sin sesión), todas las resoluciones
python3 capturar.py --pantallas publicas --resoluciones todas

# Subconjunto exacto
python3 capturar.py --pantallas login,home --resoluciones desktop-1920,mobile-390

# Vista previa de un skin de la base (CSS inyectado, no toca el servidor)
python3 capturar.py --pantallas todas --skin ultrachromic

# Corrida autenticada completa (credenciales por entorno, nunca en repo)
JELLYFIN_USER=... JELLYFIN_PASSWORD=... python3 capturar.py --pantallas todas
# o con inyección de la bóveda:
# credential-platform/client.py run JELLYFIN_USER JELLYFIN_PASSWORD -- python3 capturar.py --pantallas todas

# Enciclopedia de evidencia
python3 enciclopedia.py
```

Dónde corre: donde haya ruta a CiverPlay y Playwright. Hoy: **Lenovo**
(el propio servidor, `http://127.0.0.1:8096`, Playwright 1.62 +
Chromium verificados 2026-12-11). En destino se clona/pull desde
GitHub (ley GitHub-antes-de-lanzar).

## Cómo funciona

- **Espera determinista:** `networkidle` + selector visible por
  pantalla + sin spinner de carga. Nada de sleeps ciegos (solo el
  asentamiento de 1,2 s tras inyectar un skin).
- **Sesión:** login por API (`/Users/AuthenticateByName`) con
  credenciales de entorno; token a `localStorage`
  (`jellyfin_credentials`). Sin credenciales, las pantallas no
  públicas se omiten y quedan registradas como omitidas en el
  manifiesto, nunca como OK.
- **Skin:** `--skin <id>` inyecta el `@import` verificado de la base
  de personalización en el navegador de captura: vista previa fiel y
  reversible al cerrar, sin tocar el servidor. Aplicar en servidor de
  verdad: `../jellyfin-personalizacion/presets.py` con snapshot.
- **Reproductor:** ruta `#/video?id=...` con estados play/pausa/OSD/
  seek/subtítulos/audio/calidad. Ojo: el Chromium headless de
  Playwright no trae códecs propietarios (H.264/AAC); si el cliente no
  decodifica, la evidencia de frames va por ffmpeg desde el stream
  HLS (vía documentada en la skill) y la captura del cliente prueba
  OSD/controles. Cada vía dice qué prueba.
- **Manifiesto por corrida:** `evidencia/<fecha>[-skin]/manifiesto.json`
  con versión Jellyfin, skin y modo de aplicación, y por captura:
  archivo, sha256, bytes, ms, URL final, estado.
- **Enciclopedia:** `ENCICLOPEDIA.md` generada, enlazada a la base:
  cada skin/plugin con sus capturas o "sin captura aún" + comando
  exacto. Comparación antes/después = corrida base vs corrida skin;
  regresión visual = diff de hashes entre corridas del mismo skin.

## Seguridad

- Credenciales solo por entorno en runtime; nunca en repo, reportes ni
  capturas. `--enmascarar` difumina usuario/avatar antes de capturar.
- Panel → API Keys y usuarios/dispositivos: enmascarar siempre.
- Capturas = solo lectura. Aplicar skins/plugins en servidor: uno a
  uno, snapshot antes (`presets.py`), reversión documentada.
- Las imágenes de la matriz completa viven en la máquina de captura
  con hashes en el manifiesto versionado; al repo van manifiestos,
  enciclopedia y capturas de referencia seleccionadas (la matriz
  completa por skin explotaría el repo).
