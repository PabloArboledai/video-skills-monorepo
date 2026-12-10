---
name: jellyfin-css-themes
description: "Personaliza la apariencia de Jellyfin con CSS y skins: tema oscuro, estilo Netflix, logo propio. Úsala para que CiverPlay se vea como quieres sin romper nada."
---

# Jellyfin: temas CSS y personalización

Fuente: curso Jellyfin (Human Technology), videos #37, #38.

## Cuándo usarla
- Cambiar colores, fondos, tarjetas y logo de Jellyfin.
- Poner el estilo Netflix (ver también jellyfin-intros-netflix).

## Pasos (CSS personalizado, reversible)
1. Panel de control → General → **CSS personalizado**: pega tu CSS y guarda.
   No toca archivos del servidor: quitar el texto revierte todo.
2. Ejemplo mínimo (fondo oscuro + acento propio):
   ```css
   .backgroundContainer { background-color: #0b0b12 !important; }
   .headerTabs, .headerTop { background: rgba(20,20,35,.9) !important; }
   .cardScalable { border-radius: 12px !important; }
   ```
3. Logo/nombre del servidor: Panel → General → Nombre del servidor y
   Branding (logo en pantalla de login). En CiverPlay el logo aprobado es
   el leoncito con claqueta neón morada/azul (versión #3, 2026-12-09);
   el kit vive en `~/workspace/your_files/civerplay-jellyfin-kit/`
   (custom.css + README con pasos Branding/favicon/login/app).
4. Skin Manager (plugin): instala skins completos sin escribir CSS
   (ver skill jellyfin-plugins).

## Verificación
- Recarga la web con Ctrl+F5: el tema aplica al instante.
- Si algo se ve roto, borra el CSS personalizado y guarda: vuelve el tema base.

## Errores comunes
- CSS con error de sintaxis: Jellyfin lo ignora en parte; revisa llaves.
- El tema no aplica en la app móvil: algunas apps usan su propio tema;
  el CSS afecta sobre todo al cliente web.

## Reversión
Borra el CSS personalizado y guarda; desinstala Skin Manager si lo usaste.
Nada de esto toca bibliotecas ni usuarios.
