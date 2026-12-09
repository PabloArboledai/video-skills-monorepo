# (a) Lo que la UI oficial permite

Capturas de Rubén 14:44 MST Dec 9: en **Dashboard → Branding** solo se
puede cambiar la **imagen de bienvenida (splash) 16:9, mínimo
1920×1080**, y el **aviso legal**. **NO deja reemplazar el logo oficial
de Jellyfin.** Confirmado por la documentación oficial y por la API:
no existe campo de logo en Branding (ver `../jellyfin-docs/api/branding.md`).

Lo que SÍ tiene la página Branding en Jellyfin 12.x (docs oficiales +
guía Electronic Enzo, nov 2026):

1. **Login Disclaimer** (aviso legal)
2. **Splash Screen Image** (imagen de bienvenida)
3. **Custom CSS** (CSS personalizado, server-wide)
4. **SplashscreenEnabled** (mostrar o no el splash)

Y en **Dashboard → General**: **Server Name** (`CiverPlay`, ya puesto).

## 1. Aviso legal (Login Disclaimer)

Dashboard → Branding → **Login Disclaimer**.

- Texto (acepta HTML simple, p. ej. un enlace) que se muestra en la
  parte inferior de la página de login.
- Estado en vivo: **vacío** (`"LoginDisclaimer":""`, verificado
  2026-12-09). Hay que ponerlo.

Texto propuesto:

```html
CiverPlay.com — Tu cine en casa
```

O con enlace:

```html
<a href="https://civerplay.inea.mx">CiverPlay.com</a> — Tu cine en casa
```

Por API (mismo efecto, scripteable):

```bash
curl -s -X POST https://civerplay.inea.mx/System/Configuration/Branding \
  -H "X-Emby-Token: $JF_API_KEY" -H "Content-Type: application/json" \
  -d '{"LoginDisclaimer":"CiverPlay.com — Tu cine en casa","SplashscreenEnabled":true}'
```

## 2. Imagen de bienvenida / splash (16:9, mín. 1920×1080)

Dashboard → Branding → **Splash Screen Image** → subir imagen.

- **Formato exigido: 16:9, mínimo 1920×1080.** (Capturas de Rubén +
  docs de Nixflix: "Custom images should be in a 16x9 aspect ratio at
  a minimum size of 1920x1080".)
- Se sirve en `GET /Branding/Splashscreen` (verificado: hoy responde
  200 con un JPEG de 850.765 B — hay un splash, sin distinguir si es
  subido o el collage generado).
- ⚠️ **Privacidad:** el splash es visible **sin autenticarse** (está en
  la ruta de login; cualquiera que alcance el servidor lo ve). El
  collage generado por defecto se hace de pósters PG-13 o inferior de
  la biblioteca y **puede exponer qué contenido hay** (docs oficiales
  de Settings). Otra razón para subir un splash propio con solo el logo.
- Estado en vivo: `SplashscreenEnabled: true`.

### Qué imagen subir

**El kit NO trae todavía un 16:9 de 1920×1080.** Inventario real:

| Asset del kit | Tamaño | ¿Sirve como splash 16:9? |
|---|---|---|
| `assets/logo-horizontal-slim.png` | 2736×912 (3:1) | No directo (no es 16:9; se puede centrar sobre fondo) |
| `assets/logo-banner.png` | 1920×640 (3:1) | No directo |
| `assets/splash.png` | 1080×1920 (vertical 9:16) | No (es vertical, para móvil) |
| `assets/logo.png` / `logo-neon-v3.png` | 1600×1600 (1:1) | No directo |

**Hay que derivar el 16:9** antes de subir: logo v3 centrado sobre el
fondo oscuro `#0B0714` a 1920×1080. Comando listo (en la máquina donde
esté el kit, con Python + Pillow):

```bash
python3 - <<'EOF'
from PIL import Image
logo = Image.open("assets/logo.png").convert("RGB")  # 1600x1600, leoncito v3
bg = Image.new("RGB", (1920, 1080), (11, 7, 20))     # #0B0714
# El logo ocupa el 90% de la altura (972 px), centrado
logo = logo.resize((972, 972))
bg.paste(logo, ((1920 - 972) // 2, (1080 - 972) // 2))
bg.save("assets/splash-1920x1080.png")
print("OK: assets/splash-1920x1080.png 1920x1080")
EOF
```

Si el logo a 972 px de alto deja demasiado aire lateral, alternativa:
usar el slim 2736×912 escalado a 1920×640 centrado verticalmente sobre
el mismo fondo (el texto "CiverPlay.com" queda en una línea, legible).
Elegir UNA y anotar cuál se subió.

Por API (mismo efecto; el cuerpo va **en base64**, no binario crudo):

```bash
base64 -w0 assets/splash-1920x1080.png > splash.b64
curl -s -X POST https://civerplay.inea.mx/Branding/Splashscreen \
  -H "X-Emby-Token: $JF_API_KEY" \
  -H "Content-Type: image/png" \
  --data-binary @splash.b64
# Verificar: curl -s -o /tmp/check.jpg -w "%{http_code} %{size_download}B\n" \
#   "https://civerplay.inea.mx/Branding/Splashscreen?format=jpg"
```

## 3. Custom CSS (server-wide)

Dashboard → Branding → **Custom CSS**.

- Se aplica a **todos los usuarios** del web client, después de los
  estilos por defecto de Jellyfin (por eso gana con `!important`).
- Solo afecta a clientes que usan Jellyfin Web (navegador y apps
  basadas en web, p. ej. la app de escritorio). **No** afecta a las
  apps nativas (Android TV, Swiftfin, Roku, Kodi).
- Advertencia oficial (docs de CSS de Jellyfin, textual): *"Custom CSS
  is not officially supported, and support is not provided for issues
  caused by it."* Traducción: si el CSS rompe algo, Jellyfin no da
  soporte. Es reversible en un paso (borrar el campo y guardar).
- También existe un campo por usuario (Settings → Display → Custom CSS)
  para experimentar sin afectar a nadie.
- Estado en vivo: **vacío** (`GET /Branding/Css.css` → 200, 0 B).

### Qué pegar (orden)

1. **Primero el tema JellyFlix de ASUS** (ef183d2f, cuando llegue).
2. **Después `rebrand-persistent.css`** del kit, entre sus marcadores
   `/* === CIVERPLAY-REBRAND-START === */` /
   `/* === CIVERPLAY-REBRAND-END === */`.
3. Si ASUS aún no trajo su tema, pegar solo la capa CiverPlay y
   reordenar cuando llegue. Nunca borrar el tema de ASUS.

El CSS de la capa CiverPlay usa `--civerplay-logo-url:
url("/Branding/Splashscreen?format=jpg")` por defecto: el logo del
header sale del splash subido (opción que sobrevive a updates). Si se
instala el plugin Custom Logo (capa 2), el plugin ya inyecta el logo y
el CSS solo ajusta tamaño/posición.

Por API: el CSS va en el campo `CustomCss` de
`POST /System/Configuration/Branding` (ver
`../jellyfin-docs/api/branding.md` y
`scripts/aplicar-branding.sh --css <archivo>`).

## 4. Nombre del servidor (ya hecho, verificar)

Dashboard → General → **Server Name**: `CiverPlay`.

- Verificado en vivo: `GET /System/Info/Public` devuelve
  `"ServerName":"CiverPlay"`.
- El título de la pestaña lo sobreescribe el cliente con el ServerName
  tras cargar (el `<title>Jellyfin</title>` de `index.html` solo se ve
  un instante al cargar).
- DLNA muestra este nombre (Xbox 360: debe verse "CiverPlay").

## Checklist de la UI oficial (para marcar en vivo)

| # | Paso | Esperado |
|---|---|---|
| U1 | Branding → Login Disclaimer = `CiverPlay.com — Tu cine en casa` | Texto visible al pie del login |
| U2 | Branding → Splash = `splash-1920x1080.png` (derivado) | `GET /Branding/Splashscreen` devuelve la imagen nueva (comparar tamaño/hash) |
| U3 | Branding → Custom CSS = JellyFlix + `rebrand-persistent.css` | `GET /Branding/Css.css` devuelve el CSS (ya no 0 B) |
| U4 | General → Server Name = `CiverPlay` | `GET /System/Info/Public` → `"ServerName":"CiverPlay"` |
| U5 | Recargar con Ctrl+F5, ventana privada | El skin sigue (no era caché vieja) |
