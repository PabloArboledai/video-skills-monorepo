# (d) Pasos REVERSIBLES — respaldo y verificación

Todo cambio reversible, siempre. Si algo no funciona, se deja como
estaba. **No se toca CiverCode. No se para nada que esté corriendo**
(salvo el propio servicio Jellyfin, segundos-minutos, solo dentro del
snapshot en frío y con orden explícita en ese momento).

## 0. Antes de nada: estado actual (verificado 2026-12-09)

```bash
# Desde cualquier máquina con internet (vía fleet-1 si el egress directo da timeout):
curl -s https://civerplay.inea.mx/System/Info/Public
# {"ServerName":"CiverPlay","Version":"12.4.0","ProductName":"Jellyfin Server",...}
curl -s https://civerplay.inea.mx/Branding/Configuration
# {"LoginDisclaimer":"","CustomCss":"","SplashscreenEnabled":true}
curl -s -o /dev/null -w "Css.css: HTTP %{http_code} %{size_download}B\n" \
  https://civerplay.inea.mx/Branding/Css.css
# Css.css: HTTP 200 0B  (sin CSS)
curl -s -o splash-antes.jpg -w "Splash: HTTP %{http_code} %{size_download}B\n" \
  "https://civerplay.inea.mx/Branding/Splashscreen?format=jpg"
# Splash: HTTP 200 850765B  (guardar splash-antes.jpg como "antes")
```

Y captura de pantalla (antes): login en `https://civerplay.inea.mx/web`,
header, pestaña. Guardar en el kit o en el repo con fecha.

## 1. Snapshot (obligatorio, en la Lenovo)

Script listo (NO ejecutado en este pase):
`~/workspace/your_files/civerplay-jellyfin-kit/scripts/snapshot-civerplay.ps1`
— correr **en la Lenovo** como administrador **antes** de cualquier cambio.

1. Detecta rutas reales (`sc qc JellyfinServer`, log de arranque:
   `Program data path:` / `Web resources path:`). Si `D:\Jellyfin\jellyfin`
   o `D:\civer_media\` no son las reales, el script lo dice y se detiene.
2. Copia en frío (recomendado): para el servicio, copia `config/`
   (`branding.xml`, `system.xml`, `network.xml`, `dlna.xml`),
   `jellyfin.db` (+ `-wal`/`-shm`), `root/`, `plugins/` completo,
   `metadata/` solo si cabe, y el webdir original completo, a
   `D:\civerplay-backup\<fecha-hora>\`. Arranca el servicio de nuevo.
3. Escribe `MANIFEST.json` con SHA-256 de cada archivo, versión de
   Jellyfin (`/System/Info/Public`), fecha/hora y rutas reales.
4. Reversión en un paso:
   `scripts/restore-civerplay.ps1 -Backup <carpeta>` (incluido en el kit).

**Sin este snapshot verificado (hashes + `MANIFEST.json` + prueba de
que la BD abre), no se aplica nada en vivo.** Es la condición de la
orden de las 14:14 MST Dec 9 y no se cumplió en la sesión del kit por
falta de acceso verificado a la Lenovo (ver `VIAS-ACCESO.md`).

## 2. Aplicar (orden)

### Paso A — Branding nativo (capa 1)

Ver `ui-oficial.md` (pasos U1–U5) o el script
`scripts/aplicar-branding.sh` (lee el CSS de un archivo, sube el splash
16:9, pone el aviso legal; por defecto `--dry-run`).

1. Login Disclaimer: `CiverPlay.com — Tu cine en casa`.
2. Splash: subir `splash-1920x1080.png` (derivado; receta en
   `ui-oficial.md` §2).
3. Custom CSS: JellyFlix primero (ASUS), `rebrand-persistent.css`
   después, con sus marcadores de capa.
4. Verificar (ver §3).

### Paso B — Plugin Custom Logo (capa 2)

1. Dashboard → Plugins → Repositories → añadir
   `https://raw.githubusercontent.com/WimWamWom/jellyfin-plugin-custom-logo/main/manifest.json`
2. Plugins → Catalog → Custom Logo → instalar → **reiniciar Jellyfin**
   (`POST /System/Restart` o desde el dashboard; es un reinicio del
   servicio, segundos).
3. Página Custom Logo en el dashboard: subir
   `assets/logo-horizontal-slim.png`, header text **"No text"**,
   targets splash + header + admin drawer + favicon **ON**.
4. Verificar (ver §3). Si el plugin no aparece tras el reinicio,
   verificar en Dashboard → Plugins que cargó y revisar el log.

### Paso C — Verificación completa (después de cada capa)

```bash
# Script listo (solo lectura; no escribe nada en producción):
bash scripts/verificar-branding.sh
# Hace: /System/Info/Public, /Branding/Configuration, /Branding/Css.css
# (tamaño), /Branding/Splashscreen (tamaño + hash), /Users/Public,
# y compara contra el estado "antes" si se guardó.
```

Checklist manual (kit `CHECKLIST.md`): login (leoncito, fondo oscuro),
header (slim, sin "Jellyfin"), pestaña (favicon leoncito), botones
(degradado morado→azul), tarjetas (borde morado), Ctrl+F5 (sigue igual),
reproducir una película/serie (sin errores nuevos), avatares admin y
Ruben (leoncito), móvil (app + PWA), Xbox por DLNA (nombre "CiverPlay").

## 3. Reversión (por capa, de la más ligera a la completa)

| Quiero revertir... | Cómo | Sin tocar nada más |
|---|---|---|
| Solo el Custom CSS | Dashboard → Branding → borrar "Custom CSS" → guardar. O `scripts/revertir-branding.sh --css` | Vuelve el tema por defecto al recargar |
| Solo el aviso legal | Branding → Login Disclaimer → borrar → guardar | — |
| Solo el splash subido | `DELETE /Branding/Splashscreen` o `scripts/revertir-branding.sh --splash` | Vuelve el splash generado (o 404 si no hay) |
| Solo el plugin Custom Logo | Plugins → Custom Logo → quitar logo/texto (targets OFF) o desinstalar → reiniciar | Vuelve el logo oficial |
| Todo el branding (capas 1–3) | Borrar CSS + aviso + splash + quitar plugin (arriba) + Ctrl+F5 | Vuelve Jellyfin de stock sin tocar BD ni bibliotecas |
| Todo, incluido un parcheo de webdir | Restaurar el webdir original desde el snapshot (`restore-civerplay.ps1`) | — |
| Todo, vuelta completa al estado previo | `scripts/restore-civerplay.ps1 -Backup D:\civerplay-backup\<fecha-hora>` (para el servicio, restaura config+BD+plugins+branding, arranca, verifica `/System/Info/Public`) | Es la reversión total |

## 4. Experimento de supervivencia a updates (plan, no ejecutado)

No se ejecuta sin snapshot verificado. Pasos (del kit §6):

1. Snapshot (§1) + anotar versión (12.4.0) y estado del branding
   (captura login + header).
2. Comprobar en https://repo.jellyfin.org la última estable y si
   Custom Logo / JE ya tienen build para ella. Si el plugin no tiene
   build, **no actualizar todavía**.
3. Actualizar Jellyfin por el instalador oficial (Windows). No tocar
   `D:\civer_media\` ni el proxy.
4. Verificar: login (sin logo Jellyfin), header (slim), pestaña
   (favicon + título CiverPlay), `/Branding/Css.css` (CSS presente),
   plugins cargados, `/System/Info/Public` (`ServerName=CiverPlay`).
5. Si algo cayó: `scripts/reapply-branding.ps1` del kit y re-verificar.
   Anotar qué capa cayó y por qué.
6. **No hacer "probar otra versión y volver" sin snapshot**: Jellyfin
   12.x no permite bajar de versión sin restaurar la BD.
