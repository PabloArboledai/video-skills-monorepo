---
name: jellyfin-rebranding-total
description: "Rebranding completo y reversible de Jellyfin a CiverPlay (logo, splash, favicon, CSS, nombre): capas, orden, snapshot antes y reversión. Úsala para cualquier cambio de marca en CiverPlay."
---

# Jellyfin: rebranding total a CiverPlay (reversible)

Fuente: kit `~/workspace/your_files/civerplay-jellyfin-kit/` (README,
CHECKLIST, REBRAND-INVESTIGACION, `custom.css`,
`rebrand-persistent.css`, scripts PowerShell), 2026-12-09.
Servidor: CiverPlay, Jellyfin **12.4.0** en Lenovo
(`D:\Jellyfin\jellyfin`, datos `D:\civer_media\` — verificar en vivo).
Herramienta: `tools/jellyfin-branding.sh` (plan/bundle local; **no**
aplica nada al servidor vivo).

## Cuándo usarla
- Cambiar logo, nombre, splash, favicon o CSS de CiverPlay.
- Añadir o quitar una capa de marca (tema base, plugin, CSS).
- Después de un update de Jellyfin que se haya comido el branding:
  re-aplicar en orden.
- Antes de tocar nada: snapshot + plan de reversión, siempre.

## La marca (fija, no se discute)
- Nombre SIEMPRE **CiverPlay** (con V, nunca "Cyber"/"CyberPlay").
- Logo aprobado por Rubén 2026-12-09 14:00 MST: **versión #3, claqueta
  neón morada/azul** (leoncito de peluche con claqueta, texto
  "CiverPlay" arriba y ".com" abajo). Logo horizontal slim para
  header: `assets/logo-horizontal-slim.png` (texto dorado) y
  `assets/logo-horizontal-slim-blanco.png`.
- Paleta: morado neón `#8b5cf6`, azul `#38bdf8`, azul profundo `#2563eb`,
  dorado `#f5c542`, fondo `#0b0714`. Dominio futuro: `civerplay.com`.

## Las 4 capas (en este orden, de abajo arriba)
1. **Tema base (opcional):** un tema de `jellyfin-plugins-skins/skins.md`
   (p. ej. ElegantFin o Ultrachromic). JellyFlix está roto en 10.11+;
   su integración la lleva otro agente (ASUS) — no duplicar.
2. **Plugin Custom Logo** (`plugins.md` #12): sube logo/splash/favicon
   desde el panel; sobrevive a updates. Alternativa/complemento:
   Custom Branding de **Jellyfin Enhanced** (`plugins.md` #10), que
   guarda en `plugins/configurations/Jellyfin.Plugin.JellyfinEnhanced/custom_branding/`.
3. **Branding del panel:** nombre del servidor (CiverPlay), logo de
   login/splash en Dashboard → General → Branding.
4. **CSS CiverPlay (último, encima de todo):** primero `custom.css`
   del kit, después `rebrand-persistent.css` entre los marcadores
   `/* === CIVERPLAY-REBRAND-START === */` y
   `/* === CIVERPLAY-REBRAND-END === */`. Nunca borrar el tema base
   para pegar la capa CiverPlay; se reordena, no se sustituye.

## Pasos (regla dura: snapshot primero)
1. **Snapshot verificado antes de tocar nada.** En la Lenovo:
   `scripts/snapshot-civerplay.ps1` del kit (copia config + CSS +
   branding). Sin snapshot verificado, no se aplica nada en vivo.
   ⚠️ El 2026-12-09 el snapshot no se pudo hacer desde esta VM por
   falta de ruta verificada a la Lenovo — eso bloquea aplicar, no
   planificar.
2. **Plan local (sin tocar el servidor):**
   ```bash
   tools/jellyfin-branding.sh check    # verifica que el kit existe
   tools/jellyfin-branding.sh plan     # imprime el orden de capas y pasos
   tools/jellyfin-branding.sh bundle --out ./civerplay-branding-bundle.css
   ```
   El bundle es un archivo local para revisar/pegar a mano; la tool
   **no** lo aplica al servidor.
3. **Aplicar en la Lenovo** (sesión con acceso verificado): copiar el
   kit a `D:\civerplay-kit\`, subir logos por Branding/Custom Logo,
   pegar el CSS en Dashboard → General → Custom CSS en el orden del
   plan. Detalle paso a paso en el README del kit (§2–§5).
4. **Verificar:** CHECKLIST.md del kit (logo en header, splash en
   login, favicon, CSS aplicado, Ctrl+F5). Captura de antes/después.

## Verificación
```bash
tools/jellyfin-branding.sh --help
tools/jellyfin-branding.sh check
curl -s http://192.168.1.86:8096/System/Info/Public | python3 -m json.tool
# "ServerName" debe ser CiverPlay
```

## Errores comunes
- El logo no aparece en el header: el CSS usa `--civerplay-logo-url`
  y necesita una URL servida por el propio servidor
  (`/Branding/Splashscreen?format=jpg`); un archivo local no carga
  desde CSS. Mejor vía: el plugin Custom Logo.
- Selectores de Jellyfin 12.4.0 distintos a 10.9/10.10: un bloque del
  CSS puede no aplicar; el resto sigue funcionando, no rompe nada.
- Archivo en `webdir` (`/web/assets/img/...`) tras un update: se pierde
  si no hay `reapply-branding.ps1`. Por eso el logo va por plugin o
  por Branding, no por archivo suelto.
- Confundir el tema de ASUS con el rebrand: son capas distintas; el
  tema va debajo, CiverPlay encima. Nunca se borra el trabajo del
  otro agente.

## Reversión (todo es reversible)
```bash
tools/jellyfin-branding.sh revert-plan   # imprime los pasos de vuelta
```
1. Borrar el CSS personalizado y guardar → vuelve el tema base.
2. Quitar imágenes en Custom Logo / Jellyfin Enhanced (o desinstalar
   el plugin) → vuelve el logo Jellyfin.
3. Restaurar el snapshot: `scripts/restore-civerplay.ps1` del kit.
4. Si solo se quiere volver al branding anterior, basta el paso 1:
   el CSS es el 100% de la capa visual propia; nada de esto toca
   bibliotecas, usuarios ni CiverCode.
