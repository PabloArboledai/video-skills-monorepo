---
name: jellyfin-plugins
description: "Plugins imprescindibles de Jellyfin: instalar, configurar y quitar. Úsala para subtítulos, Trakt, fanart, intros y skins."
---

# Jellyfin: plugins

Fuente: curso Jellyfin (Human Technology), videos #34, #35.
Descripción verificada del video #35 (2026-12-09): el creador recomienda
5 plugins y enlaza trakt.tv, opensubtitles.com, fanart.tv, los repos de
intros (BrianCArnold) y Skin Manager (danieladov), y la doc oficial de plugins.

## Cuándo usarla
- Subtítulos automáticos, sincronizar lo visto con Trakt, carátulas/fanart,
  intros estilo Netflix, cambiar la apariencia.

## Los 5 del video #35 (según su descripción)
1. **Trakt** — sincroniza lo visto y tu colección con trakt.tv.
2. **Open Subtitles** — descarga subtítulos de opensubtitles.com.
3. **Fanart / metadatos** — carátulas y fondos de fanart.tv.
4. **Intros** — intros estilo Netflix antes de películas/series
   (repo de BrianCArnold; ver también skill jellyfin-intros-netflix).
5. **Skin Manager** — temas/skins sin tocar CSS a mano
   (repo de danieladov; ver también skill jellyfin-css-themes).

## Pasos (web)
1. Panel de control → Plugins → Catálogo.
2. Busca el plugin → Instalar → reinicia Jellyfin si lo pide.
3. Configura en Panel → Plugins → (el plugin) → sus ajustes
   (p. ej. Trakt: autoriza tu cuenta; Open Subtitles: usuario/contraseña).
4. Para plugins de GitHub (no están en el catálogo): Panel → Plugins →
   Repositorios → añade el repo del autor, o instala el .zip en
   Configuración → Plugins → "Instalar desde archivo".

## Verificación
```bash
curl -s -H "X-Emby-Token: $JELLYFIN_API_KEY" "$JELLYFIN_URL/Plugins" \
  | python3 -c "import json,sys; print([(p['Name'],p['Version']) for p in json.load(sys.stdin)])"
```

## Errores comunes
- Plugin instalado pero no aparece: falta reiniciar Jellyfin.
- Plugin de repo externo no instala: URL del repositorio mal o versión
  incompatible con tu Jellyfin (revisa la versión que pide el autor).
- Subtítulos no descargan: credenciales de Open Subtitles mal.

## Reversión
Panel → Plugins → Mis plugins → Desinstalar → reinicia si lo pide.
