# (c) Kit CiverPlay aplicado — qué archivo va en cada sitio

Kit: `~/workspace/your_files/civerplay-jellyfin-kit/`
(`README.md`, `REBRAND-INVESTIGACION.md`, `custom.css`,
`rebrand-persistent.css`, `CHECKLIST.md`, `assets/`, `alternates/`,
`scripts/`). **Este documento no duplica el kit: lo cita y dice dónde
va cada pieza.** Si un asset cambia en el kit, este archivo se actualiza
en paralelo (ley: documentar en el momento).

Logo aprobado v3: leoncito de peluche con claqueta neón morada/azul,
texto "CiverPlay" arriba y ".com" abajo. Ortografía siempre
**CiverPlay** (con V). Colores: morado `#AA5CC3`, neón morado `#8B5CF6`,
neón azul `#38BDF8`, azul profundo `#2563EB`, dorado `#F5C542`, fondo
`#0B0714`.

⚠️ **Todos los logos del kit son RGB sin transparencia** (verificado
con PIL en el kit: `logo.png` y `logo-horizontal-slim.png` son modo RGB,
sin canal alfa). En el header no se puede poner el logo como "pegatina
transparente": hay que usarlo como bloque rectangular con su fondo
oscuro (`#0B0714` aprox.) o sobre un fondo que combine. El slim
2736×912 (3:1) es el adecuado para el header.

## Mapa asset → sitio

| Sitio | Asset del kit | Cómo se aplica | Vía |
|---|---|---|---|
| **Login — splash de bienvenida** | `assets/splash-1920x1080.png` (**a derivar**, ver `ui-oficial.md` §2; el kit trae `splash.png` 1080×1920 vertical, que NO es 16:9) | Dashboard → Branding → Splash Screen Image, o `POST /Branding/Splashscreen` (base64) | 1 (nativa/API) |
| **Login — fondo y botones** | `rebrand-persistent.css` (+ `custom.css` del kit como skin completo) | Dashboard → Branding → Custom CSS (después de JellyFlix) | 1/3 |
| **Login — aviso legal** | Texto, no asset: `CiverPlay.com — Tu cine en casa` | Dashboard → Branding → Login Disclaimer | 1 |
| **Login — avatar del usuario** | `assets/avatar.png` (512×512, leoncito) | Dashboard → Usuarios → admin → subir imagen; repetir con Ruben. O `POST /UserImage` | UI/API |
| **Header (logo)** | `assets/logo-horizontal-slim.png` (2736×912, texto dorado, una línea) o `assets/logo-horizontal-slim-blanco.png` (texto blanco, para fondo claro) | Plugin Custom Logo (subida + "No text") y/o `rebrand-persistent.css` (`--civerplay-logo-url` → `/Branding/Splashscreen?format=jpg`) | 2 / 3 |
| **Header (texto)** | — (el slim ya lleva el texto) | Custom Logo: header text "No text". CSS refuerzo: `.pageTitle::after { content: "CiverPlay.com" }` | 2 / 3 |
| **Splash / logo de carga** | `assets/logo-horizontal-slim.png` (JE: `banner-light.png` / `banner-dark.png`) | Custom Logo (splash ON) o JE Custom Branding | 2 |
| **Favicon (pestaña)** | `assets/favicon.ico` (ICO multi-tamaño 16/32/48/64) | Custom Logo (favicon ON) o JE (`favicon.ico`). Plan B: copiar a `<webdir>/favicon.ico` | 2 / 4 |
| **Touch icons / PWA** | `assets/touchicon.png`, `touchicon72.png`, `touchicon114.png`, `touchicon144.png`, `touchicon512.png`, `assets/apple-touch-icon.png` | JE (`apple-touch-icon.png`). Plan B: `<webdir>/touchicon*.png` | 2 / 4 |
| **App (icono PWA / "Añadir a pantalla de inicio")** | `assets/app-icon-512.png`, `assets/app-icon-maskable-512.png` (con margen de seguridad) | El PWA usa favicon/manifest del servidor al instalarse. El ícono de la **app nativa** (launcher) NO cambia por servidor | 2 (parcial) |
| **App móvil (dentro de la app)** | `custom.css` + branding del servidor | La app Android/iOS basada en web carga logo/CSS/branding del servidor | 1/2/3 |
| **TV (Android TV / apps nativas)** | — (sin asset: las apps nativas no cargan CSS ni branding) | Solo el nombre `CiverPlay` (ServerName) | 0 |
| **Xbox 360 / DLNA** | — (DLNA no transmite logo, solo nombre) | Nombre `CiverPlay` (ServerName + plugin DLNA). Verificar en la Xbox que aparece "CiverPlay" | 0 |
| **Drawer de admin** | `assets/logo-512.png` (o el slim) | Custom Logo (admin drawer logo ON) | 2 |
| **Banner / encabezados** | `assets/logo-banner.png` (1920×640), `assets/logo-header.png` (1600×400) | Según el sitio que lo pida (p. ej. splash alternativo, cabecera de página) | 1/2 |
| **Perfiles / avatares** | `assets/avatar.png` | Dashboard → Usuarios (admin y Ruben) | UI |

## Assets del kit (inventario verificado en disco)

```
assets/
  logo.png / logo-neon-v3.png   1600x1600  base aprobada v3
  logo-1024.png / logo-512.png / logo-256.png
  logo-banner.png               1920x640   encabezados / TV
  logo-header.png               1600x400   tira para header
  logo-horizontal-slim.png      2736x912   dorado, "CiverPlay.com" una línea (header)
  logo-horizontal-slim-blanco.png 2736x912  blanco (fondo claro)
  splash.png                    1080x1920  vertical (login móvil, NO 16:9)
  avatar.png                    512x512    foto de perfil
  app-icon-512.png / app-icon-maskable-512.png
  favicon-512.png / favicon-192.png / favicon-32.png
  favicon.ico                   multi 16/32/48/64
  apple-touch-icon.png
  touchicon.png / touchicon72.png / touchicon114.png / touchicon144.png / touchicon512.png
alternates/  (por si acaso, no son la v3 aprobada)
  alterna-claqueta-clasica.png, alterna-claqueta-dorada.png,
  alterna-claqueta-blanco-negro.png, alterna-tigrito.png, alterna-tigre-colores.png
```

Hashes (del kit, 9 dic 2026): slim dorado
`e1e8cd70933e9ad8cb51fe8e29b677c5bb0db68d12aba3e0e6c5fbcdb32a4746`,
slim blanco
`9dd9ee349dcd953745f335d5e72686d3a07ea52440e23824c784d0b2a46ec9ca`.
Origen del slim: `media-generation-civerplay-logo-horizontal-slim-0-*.png`
en `~/workspace/your_files/`.

## Lo que falta del kit (pendiente, no inventado)

- [ ] **Splash 16:9 1920×1080** (`splash-1920x1080.png`): derivar del
  logo v3 (receta en `ui-oficial.md` §2) antes de subirlo a Branding.
- [ ] Confirmar en vivo las rutas de la Lenovo (`D:\Jellyfin\jellyfin`,
  `D:\civer_media\`, webdir, datadir) con `sc qc JellyfinServer` + log.
- [ ] Confirmar qué proxy sirve `civerplay.inea.mx` (hay Cloudflare por
  delante, verificado; el proxy de origen NO VERIFICADO).
- [ ] Confirmar que el panel 12.4.0 tiene Branding con subida de splash
  y Custom CSS con los nombres exactos (capturas de Rubén 14:44 MST lo
  confirman para splash + aviso legal).
- [ ] Probar el selector del header (`.pageTitleWithLogo` /
  `.pageTitleWithDefaultLogo`) en 12.4.0 en vivo.
- [ ] Investigación del logo histórico de Civer Cloud (tigre de
  colores) — agente 0690d82b, por separado; no bloquea este rebrand.
