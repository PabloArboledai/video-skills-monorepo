---
name: jellyfin-css-themes
description: "Personaliza la apariencia de Jellyfin con CSS y skins: tema oscuro, estilo Netflix, logo propio. Úsala para que CiverPlay se vea como quieres sin romper nada."
---

# Jellyfin: temas CSS y personalización

Fuente: video #37 Human Technology (L3av2VT_VhY, transcripción completa
2026-12-11), catálogo verificado 2026-12-09, base de personalización
`jellyfin-personalizacion/` de este monorepo (251 entradas).

## Cuándo usarla
- Cambiar colores, fondos, tarjetas y logo de Jellyfin.
- Poner el estilo Netflix (ver también jellyfin-intros-netflix).

## La base primero (no buscar a ciegas)
```bash
cd jellyfin-personalizacion
python3 consultar.py listar --tipo tema-completo
python3 consultar.py buscar netflix
python3 consultar.py css ultrachromic   # línea @import lista
```
26 temas completos + 2 skins CSS catalogados con autor, licencia,
compatibilidad JF12, instalación, reversión, riesgo y estado de prueba.
Vista previa de temas sobre la UI real:
https://awesome-jellyfin.github.io/themes/

## Pasos (CSS personalizado, reversible)
1. Panel de control → General → **Código CSS personalizado** (abajo del
   todo; la ubicación varía según versión, video 37 03:26): pega la
   línea `@import` del tema y guarda. No toca archivos del servidor.
2. **F5** para ver el cambio (login, home, detalle, reproductor).
3. Los add-ons del tema (logotipos, pósters compactos, sin efecto
   vidrio, sección horizontal) se **apilan como líneas extra** en el
   mismo campo (video 37 08:40–11:33).
4. Logo/nombre: la capa de marca CiverPlay (león) va **encima** del
   tema, nunca se borra para probar un tema. Kit en
   `~/workspace/your_files/civerplay-jellyfin-kit/`.
5. Skin Manager (plugin): sus `skin.json` de guías 2026 dan **404
   verificado**; usar CSS `@import` hasta verificar el formato actual.

## Homónimos que muerden
- **Jellyflix (Reddit, video 37)** ≠ **prayag17/JellyFlix** (roto desde
  10.11, fuera de awesome-jellyfin). Ninguno probado en 12.4.0: 🟠.
- Fijar versión: `@import` a `main` trae siempre lo último; para
  producción fijar tag/release concreto.

## Errores comunes (video 37 11:33)
- Fondo/logotipos no visibles: Configuración → Pantalla → **Imágenes
  de fondo** activadas y Guardar.
- El tema no aplica en la app móvil: el CSS afecta sobre todo a la web.
- CSS con error de sintaxis: Jellyfin lo ignora en parte; revisa llaves.

## Verificación
- Ctrl+F5 y mirar login, home, detalle y reproductor.
- Probar temas uno a uno, con snapshot del CSS actual antes.

## Reversión
Borrar el CSS personalizado y guardar → tema base al instante.
