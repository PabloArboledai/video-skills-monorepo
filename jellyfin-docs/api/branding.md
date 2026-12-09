# Branding — API

Fuente: OpenAPI 12.0.0 (tabla generada) + `jellyfin/jellyfin` master
verificado vía fleet-1 + probes en vivo contra CiverPlay 12.4.0.
Controlador: `Jellyfin.Api/Controllers/BrandingController.cs`
(solo lectura de config y CSS). El splashscreen vive en
`Jellyfin.Api/Controllers/ImageController.cs`.
Modelo: `MediaBrowser.Model/Branding/BrandingOptions.cs` (verificado
verbatim vía fleet-1):

```csharp
public class BrandingOptions
{
    public string? LoginDisclaimer { get; set; }
    public string? CustomCss { get; set; }
    public bool SplashscreenEnabled { get; set; } = false;
    public string? SplashscreenLocation { get; set; }
}
```

El DTO que devuelve la API (`BrandingOptionsDto`) **excluye
`SplashscreenLocation`** a propósito: por API se lee/escribe todo menos
la ruta del splash en disco. Persistencia: `<config>/branding.xml`
(clave de config `"branding"`, `BrandingConfigurationFactory`).

> En Jellyfin 10.11 el branding se movió a
> `POST /System/Configuration/Branding`. El viejo
> `POST /Branding/Configuration` devuelve **405**. (Fuente: README de
> mysweetpea-homelab, verificado en búsqueda; NO VERIFICADO en vivo
> contra 12.4.0.)

## GET /Branding/Configuration — leer la config de branding

- **Auth: ninguna (público).** Verificado en vivo.
- **Controlador:** `BrandingController.cs:30-32`
  `[HttpGet("Configuration")] GetBrandingOptions()`.

```bash
curl -s https://civerplay.inea.mx/Branding/Configuration
```

Respuesta real en vivo (2026-12-09 ~22:05 UTC, fleet-1 → civerplay.inea.mx,
HTTP 200, 0,33 s):

```json
{"LoginDisclaimer":"","CustomCss":"","SplashscreenEnabled":true}
```

Lectura: **CiverPlay hoy no tiene aviso legal ni Custom CSS** (ambos
vacíos) y el splashscreen está activado. El kit de skin todavía no está
aplicado por esta vía.

## GET /Branding/Css — leer el Custom CSS (texto plano)

- **Auth: ninguna (público).** Verificado en vivo.
- **Controlador:** `BrandingController.cs:55` `[HttpGet("Css")]`.

```bash
curl -s https://civerplay.inea.mx/Branding/Css
```

Respuesta en vivo: HTTP 200, cuerpo vacío (0 B) — coherente con
`CustomCss: ""`. Si no hay CSS, responde 200 con cuerpo vacío, no 404.

## GET /Branding/Css.css — lo mismo, con extensión .css

- **Auth: ninguna (público).** Verificado en vivo.
- **Controlador:** `BrandingController.cs:56`
  `[HttpGet("Css.css", Name = "GetBrandingCss_2")]`.
- Es la ruta que carga el web client como hoja de estilos (por eso existe
  la variante con extensión: para que el navegador la trate como CSS).

```bash
curl -s -w " HTTP %{http_code} %{size_download}B\n" \
  https://civerplay.inea.mx/Branding/Css.css
# En vivo: HTTP 200, 0 B (sin CSS configurado)
```

## POST /System/Configuration/Branding — escribir la config de branding

- **Método/ruta:** `POST /System/Configuration/Branding`
- **Auth: admin** (la UI solo lo expone a admin; el atributo exacto en
  `ConfigurationController.cs` es NO VERIFICADO en fuente en este pase).
- **Cuerpo (JSON):** `BrandingOptionsDto` — `CustomCss`, `LoginDisclaimer`,
  `SplashscreenEnabled`. `SplashscreenLocation` **no** se acepta por aquí.
- **NO VERIFICADO en vivo** (sin API key en este pase; no se escribió nada
  contra producción).

```bash
# EJEMPLO — NO ejecutado contra producción. Requiere $JF_API_KEY o $JF_TOKEN.
# Pone el aviso legal + activa el splash. El CSS va en "CustomCss".
curl -s -X POST https://civerplay.inea.mx/System/Configuration/Branding \
  -H "X-Emby-Token: $JF_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"LoginDisclaimer":"CiverPlay.com — Tu cine en casa","SplashscreenEnabled":true,"CustomCss":""}'
# Esperado: 204 No Content (según spec; NO VERIFICADO en 12.4.0)
```

> ⚠️ Cuidado documentado (PR jellyfin/jellyfin #13756, mar 2025):
> al actualizar la config de branding por API hay que **preservar
> `SplashscreenLocation`**: un POST que no lo incluya (el DTO ni lo
> tiene) no debe borrar la ruta del splash subido. El servidor lo
> maneja en `BaseConfigurationManager`, pero si tras un POST el splash
> deja de servirse, esa es la primera sospecha. Verificar con
> `GET /Branding/Splashscreen` después de cada escritura.

Para escribir el CSS completo del kit, el flujo scripteado es el del
script `../../jellyfin-rebranding/scripts/aplicar-branding.sh`
(lee el CSS de un archivo y hace el POST; por defecto `--dry-run`).

## GET /Branding/Splashscreen — obtener el splashscreen

- **Auth: ninguna si `SplashscreenEnabled=true`; si es `false`, solo admin
  (si no, 404).** Verificado el código en `ImageController.cs:1652-1679`.
- **Query params:** `?tag=` (cache tag), `?format=jpg|png|gif|original`.
- **Controlador:** `ImageController.cs:1652` `[HttpGet("Branding/Splashscreen")]`.
- **Lógica:** si `SplashscreenLocation` apunta a un archivo que existe,
  sirve ese; si no, sirve `<DataPath>/splashscreen.png` (el collage
  generado); si tampoco existe, 404.

```bash
curl -s -o splash-actual.jpg -w "HTTP %{http_code} %{size_download}B %{content_type}\n" \
  "https://civerplay.inea.mx/Branding/Splashscreen?format=jpg"
```

Respuesta en vivo (2026-12-09 ~22:05 UTC): **HTTP 200, 850.765 B,
`image/jpeg`, 0,52 s**. Hay un splash servido. NO VERIFICADO si es el
splash subido a mano o el collage generado (para distinguirlo hay que
comparar el hash con el asset del kit o verlo; el collage generado se
hace de pósters PG-13 o inferior de la biblioteca).

Nota: `HEAD /Branding/Splashscreen` devuelve **405** (`Allow: DELETE,
GET, POST`) — verificado en vivo. Usar GET.

## POST /Branding/Splashscreen — subir un splashscreen

- **Método/ruta:** `POST /Branding/Splashscreen`
- **Auth: admin** — verificado en fuente:
  `ImageController.cs:1726-1727` `[Authorize(Policy =
  Policies.RequiresElevation)]`.
- **Cuerpo: la imagen en base64** (¡no binario crudo! El servidor hace
  `GetFromBase64Stream(Request.Body)`; binario crudo → HTTP 500).
  `Content-Type: image/jpeg` (o `image/png` según el archivo).
- **Efecto:** guarda en `<DataPath>/splashscreen-upload.<ext>` y pone
  `BrandingOptions.SplashscreenLocation` a esa ruta
  (`ImageController.cs:1742-1745`).
- **Respuesta:** 204 No Content (según spec; NO VERIFICADO en vivo).
- **NO VERIFICADO en vivo** (escritura; no se ejecutó contra producción).

```bash
# EJEMPLO — NO ejecutado contra producción.
# El splash recomendado: 16:9, mínimo 1920x1080 (ver jellyfin-rebranding/).
base64 -w0 assets/logo-horizontal-slim-1920x1080.png > /tmp/splash.b64
curl -s -X POST https://civerplay.inea.mx/Branding/Splashscreen \
  -H "X-Emby-Token: $JF_API_KEY" \
  -H "Content-Type: image/jpeg" \
  --data-binary @/tmp/splash.b64
# Verificar después: GET /Branding/Splashscreen debe devolver la imagen nueva.
```

> La UI de Branding sube el splash con este mismo endpoint. La ventaja
> de la API: se puede scriptear (reaplicar tras un update, cambiar el
> splash por temporada, etc.).

## DELETE /Branding/Splashscreen — borrar el splash personalizado

- **Método/ruta:** `DELETE /Branding/Splashscreen`
- **Auth: admin** — verificado en fuente:
  `ImageController.cs:1763-1764` `[Authorize(Policy =
  Policies.RequiresElevation)]`.
- **Respuesta:** 204 No Content (según spec; NO VERIFICADO en vivo).
- **Efecto:** vuelve al splash generado (o a 404 si no hay ninguno).
  Es la reversión en un paso del splash subido.

```bash
# EJEMPLO — NO ejecutado contra producción.
curl -s -X DELETE https://civerplay.inea.mx/Branding/Splashscreen \
  -H "X-Emby-Token: $JF_API_KEY"
```

## Qué NO existe en la API de branding

- **No hay endpoint de logo.** No existe `POST /Branding/Logo` ni nada
  equivalente: el logo oficial no se cambia ni por UI ni por API.
  Vías: Custom CSS (cambia la imagen visible con `background-image`),
  plugin Custom Logo / Jellyfin Enhanced (inyectan el logo por
  middleware), o parcheo del webdir / reverse proxy. Detalle y rutas
  exactas en `../../jellyfin-rebranding/tabla-vias.md` y
  `../api/codigo-fuente.md`.
- **No hay endpoint de título de pestaña ni de meta tags.** El
  `<title>Jellyfin</title>` y `application-name` viven en
  `jellyfin-web/src/index.html` (verificado, líneas 12 y 23 en master).
  El título visible cambia solo porque el cliente lo sobreescribe con
  el `ServerName` tras cargar.
