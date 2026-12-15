#!/usr/bin/env python3
"""importar-fuentes.py — construye catalogo.json desde las fuentes crudas.

Fuentes:
  fuentes/awesome-jellyfin-readme-2026-12-11.md  (220 entradas)
  fuentes/awesome-jellyfin-themes-2026-12-11.md  (25 temas)
  + overlay manual verificado (catálogo previo 2026-12-09, videos 36/37)

Nunca inventa datos: lo no verificado queda null / "sin-probar".
Uso: python3 importar-fuentes.py
"""
import json
import os
import re
import unicodedata

BASE = os.path.dirname(os.path.abspath(__file__))
FECHA = "2026-12-11"


def slug(nombre):
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s


def entrada(nombre, tipo, categoria, descripcion, url, fuente):
    repo = url if "github.com" in (url or "") else None
    autor = None
    if repo:
        m = re.match(r"https://github\.com/([^/]+)/", repo)
        if m:
            autor = m.group(1)
    return {
        "id": slug(nombre),
        "nombre": nombre,
        "tipo": tipo,
        "categoria": categoria,
        "descripcion": descripcion.strip() if descripcion else None,
        "url_fuente": url,
        "repo_github": repo,
        "autor": autor,
        "licencia": None,
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "NO VERIFICADO"},
        "instalacion": None,
        "css_import": None,
        "manifest_url": None,
        "comandos": [],
        "reversion": None,
        "riesgo": None,
        "estado_prueba": "sin-probar",
        "captura": None,
        "fuente_dato": fuente,
    }


TIPO_POR_SECCION = [
    ("UI & Customization", "plugin-apariencia"),
    ("Snippets", "snippet"),
    ("Plugins", "plugin-general"),
    ("Companion Apps", "herramienta"),
    ("Guides", "guia"),
    ("Communities", "foro"),
    ("Related", "repo"),
]

INSTALACION_DEFECTO = {
    "plugin-apariencia": "Panel → Plugins → Repositorios: añadir manifest del autor oficial → Catálogo → Instalar → reiniciar si lo pide. Verificar targetAbi 12.x antes.",
    "plugin-general": "Panel → Plugins → Repositorios: añadir manifest del autor oficial → Catálogo → Instalar → reiniciar si lo pide. Verificar targetAbi 12.x antes.",
    "tema-completo": "Panel → General → CSS personalizado: pegar la línea @import del autor → Guardar → F5.",
    "skin-css": "Panel → General → CSS personalizado: pegar la línea @import del autor → Guardar → F5.",
    "snippet": "Panel → General → CSS personalizado: pegar el CSS del snippet → Guardar → F5.",
    "herramienta": "Herramienta externa: seguir el README del repo. No se instala dentro de Jellyfin.",
    "foro": "Comunidad: leer/participar. Nunca instalar manifests enlazados en comentarios sin verificar autor oficial.",
    "guia": "Guía de lectura: seguir sus pasos verificando cada enlace contra el autor oficial.",
    "repo": "Repositorio de referencia: clonar/leer; no instalar sin verificar.",
    "pagina": "Página web de referencia.",
}

REVERSION_DEFECTO = {
    "plugin-apariencia": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
    "plugin-general": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
    "tema-completo": "Borrar la línea @import del CSS personalizado y guardar → vuelve el tema base.",
    "skin-css": "Borrar la línea @import del CSS personalizado y guardar → vuelve el tema base.",
    "snippet": "Borrar el CSS del snippet y guardar.",
}


def parse_readme(path):
    entradas = []
    seccion = categoria = ""
    for linea in open(path, encoding="utf-8"):
        linea = linea.rstrip("\n")
        m2 = re.match(r"^## (.+)", linea)
        m3 = re.match(r"^### (.+)", linea)
        if m3:
            categoria = re.sub(r"[^\w &áéíóúñ-]", "", m3.group(1)).strip()
            continue
        if m2:
            seccion = re.sub(r"[^\w &áéíóúñ-]", "", m2.group(1)).strip()
            categoria = seccion
            continue
        m = re.match(r"^- \[([^\]]+)\]\((https?://[^)]+)\)\s*[-—]?\s*(.*)$", linea)
        if not m:
            continue
        nombre, url, desc = m.group(1), m.group(2), m.group(3)
        tipo = "repo"
        for clave, t in TIPO_POR_SECCION:
            if clave.lower() in (seccion + " " + categoria).lower():
                tipo = t
                break
        jf12 = "JF12" in desc
        desc = desc.replace("`✅ JF12`", "").replace("✅ JF12", "").strip(" .")
        e = entrada(nombre, tipo, categoria or seccion, desc, url,
                    f"awesome-jellyfin README {FECHA}")
        if jf12:
            e["compat_jellyfin"] = {"jf12": True,
                                    "nota": "marcado ✅ JF12 en awesome-jellyfin"}
        entradas.append(e)
    return entradas


def parse_themes(path):
    texto = open(path, encoding="utf-8").read()
    entradas = []
    bloques = re.split(r"\n## ", texto)
    for b in bloques[1:]:
        m = re.match(r"\[([^\]]+)\]\((https?://[^)]+)\)\s*by\s*(?:\[([^\]]+)\]\((https?://[^)]+)\)|(\S+))", b)
        if not m:
            continue
        nombre, url = m.group(1), m.group(2)
        autor = m.group(3) or m.group(5)
        resto = b[m.end():]
        desc_m = re.search(r"\n\n([^\n<]+)", resto)
        desc = desc_m.group(1).strip() if desc_m else None
        if desc:
            desc = re.sub(r"\[`[^`]*`\]\([^)]+\)", "", desc).strip()
        repo_m = re.search(r"Get this Theme[^\]]*\]\((https://github\.com/[^)]+)\)", b)
        repo = repo_m.group(1) if repo_m else (url if "github.com" in url else None)
        img_m = re.search(r'<img src="(https?://[^"]+)"', b)
        e = entrada(nombre, "tema-completo", "Temas CSS (awesome-jellyfin)",
                    desc, url, f"awesome-jellyfin THEMES.md {FECHA}")
        e["repo_github"] = repo
        e["autor"] = autor
        e["captura"] = img_m.group(1) if img_m else None
        entradas.append(e)
    return entradas


# Overlay verificado: datos comprobados en el catálogo previo (clones
# fleet-1, 2026-12-09) y en los videos 36/37 (análisis 2026-12-11).
# Clave: id de la entrada. Solo se pisan los campos listados.
OVERLAY = {
    "ultrachromic": {
        "licencia": "MIT (verificado en clon 2026-12-09)",
        "css_import": "@import url('https://cdn.jsdelivr.net/gh/CTalvio/Ultrachromic/presets/monochromic_preset.css');",
        "compat_jellyfin": {"jf12": None, "nota": "autor mantiene para última estable; confirmar en README. Preset verificado 200, 1.267 B (2026-12-09)"},
        "riesgo": "bajo: solo CSS",
        "fuente_dato": "catálogo previo verificado 2026-12-09 + awesome-jellyfin THEMES.md",
    },
    "elegantfin": {
        "licencia": "GPL-2.0 (verificado en clon 2026-12-09)",
        "css_import": '@import url("https://cdn.jsdelivr.net/gh/lscambo13/ElegantFin@main/Theme/ElegantFin-jellyfin-theme-build-latest-minified.css");',
        "compat_jellyfin": {"jf12": None, "nota": "apunta al layout anterior: en JF12 usar Display Mode Legacy o companion ElegantFin 12. CSS verificado 200, 78.810 B"},
        "riesgo": "medio-bajo: en layout Modern sin companion se ve incompleto",
        "fuente_dato": "catálogo previo verificado 2026-12-09 + awesome-jellyfin THEMES.md",
    },
    "scyfin": {
        "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "riesgo": "bajo-medio: solo CSS, compatibilidad 12.x sin confirmar",
        "fuente_dato": "catálogo previo verificado 2026-12-09 + awesome-jellyfin THEMES.md",
    },
    "catppuccin": {
        "licencia": "MIT (verificado en clon 2026-12-09)",
        "riesgo": "bajo: solo CSS, una vez localizada la URL oficial",
        "fuente_dato": "catálogo previo verificado 2026-12-09 + awesome-jellyfin THEMES.md",
    },
    "intro-skipper": {
        "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "manifest_url": "https://intro-skipper.org/manifest.json",
        "compat_jellyfin": {"jf12": True, "nota": "release pide Jellyfin 12.4+; manifest verificado 200 15.403 B vía fleet-1 2026-12-09; prerelease https://intro-skipper.org/manifest-prerelease.json; instalado Active 12.0.8.0 en CiverPlay (verificado 2026-12-11)"},
        "riesgo": "medio: primer análisis Chromaprint es CPU real sobre toda la biblioteca",
        "estado_prueba": "instalado-activo-civerplay",
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    "jellyfin-enhanced": {
        "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "manifest_url": "https://raw.githubusercontent.com/n00bcodr/jellyfin-plugins/main/manifest.json",
        "compat_jellyfin": {"jf12": True, "nota": "builds 12.x; manifest verificado 200 272.200 B vía fleet-1 2026-12-09; instalado Active 12.19.0.0 en CiverPlay (2026-12-11)"},
        "riesgo": "medio: JS/CSS inyectado en la web; update puede dejar UI rara hasta Ctrl+F5",
        "estado_prueba": "instalado-activo-civerplay",
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    "jellyfin-plugin-skin-manager": {
        "licencia": "MIT (verificado en clon 2026-12-09)",
        "manifest_url": "https://raw.githubusercontent.com/danieladov/JellyfinPluginManifest/master/manifest.json",
        "compat_jellyfin": {"jf12": True, "nota": "instalado Active 3.0.0.0 en CiverPlay (verificado 2026-12-11); skin.json de guías 2026 dan 404"},
        "riesgo": "medio: código tercero que escribe CSS en la web",
        "estado_prueba": "instalado-activo-civerplay",
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    "theintrodb": {
        "riesgo": "medio-alto: guía ago 2026 desaconseja usarlo como sustituto de Intro Skipper; no instalar a ciegas",
        "fuente_dato": "catálogo previo verificado 2026-12-09 (no recomendado)",
    },
}

# Entradas manuales que no salen de las fuentes awesome (videos + catálogo previo)
MANUALES = [
    {
        "nombre": "Jellyflix (CSS Netflix, post Reddit)",
        "tipo": "skin-css", "categoria": "Temas CSS (video 37)",
        "descripcion": "Tema estilo Netflix del video 37 (Human Technology): acento rojo, fondos borrosos, login tipo Netflix. CSS de la comunidad publicado en Reddit; el video lo copia y pega en CSS personalizado.",
        "url_fuente": "https://www.reddit.com/r/jellyfin/comments/jp6b1f/jellyflix_best_netflix_themed_css_overrides_for/",
        "repo_github": None, "autor": "comunidad r/jellyfin (post jp6b1f)",
        "licencia": None, "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "video de 2024-01 con JF 10.x; en 12.4.0 sin probar. OJO: distinto de prayag17/JellyFlix (roto en 10.11+)"},
        "instalacion": "Copiar el fragmento CSS del post → Panel → General → CSS personalizado → Guardar → F5 (video 37, 03:00-04:32).",
        "css_import": None, "manifest_url": None, "comandos": [],
        "reversion": "Borrar el CSS pegado y guardar (video 37, 12:30-13:30).",
        "riesgo": "medio: CSS viejo de foro, puede verse roto en 12.x; solo CSS, reversible al instante",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "video 37 L3av2VT_VhY descripción + transcripción 2026-12-11",
    },
    {
        "nombre": "Local Intros (jellyfin-plugin-intros)",
        "tipo": "plugin-general", "categoria": "Playback / intros (video 36)",
        "descripcion": "Plugin de BrianCArnold que reproduce una intro local (preroll) antes de películas/series, estilo Netflix. El del video 36: funciona donde el plugin oficial de intros no funcionó.",
        "url_fuente": "https://github.com/BrianCArnold/jellyfin-plugin-intros",
        "repo_github": "https://github.com/BrianCArnold/jellyfin-plugin-intros",
        "autor": "BrianCArnold", "licencia": None, "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "video 2024-03 con JF 10.x; verificar targetAbi 12.x en el manifest antes de instalar"},
        "instalacion": "Panel → Plugins → Repositorios → + nombre 'intros' + manifest del autor → Catálogo → Otros → Local Intros → Instalar → sudo systemctl restart jellyfin → configurar ruta absoluta del video intro (video 36, 08:06-12:50).",
        "css_import": None,
        "manifest_url": "https://raw.githubusercontent.com/BrianCArnold/jellyfin-plugin-intros/master/manifest.json",
        "comandos": ["sudo chmod 755 intro.mp4", "sudo systemctl restart jellyfin"],
        "reversion": "Panel → Plugins → Desinstalar → reiniciar.",
        "riesgo": "medio: plugin de comunidad no oficial; permisos rx en archivo y carpetas obligatorios (video 36, 04:55-07:50)",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "video 36 LH8Fja50jDw + README del autor leído 2026-12-11",
    },
    {
        "nombre": "Prerolls.video",
        "tipo": "pagina", "categoria": "Intros / prerolls",
        "descripcion": "Discord/servidor de intros descargables citado en el README de jellyfin-plugin-intros.",
        "url_fuente": "https://prerolls.video",
        "repo_github": None, "autor": "comunidad prerolls",
        "licencia": None, "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "no aplica: son archivos de video"},
        "instalacion": "Descargar la intro y colocarla en la carpeta que lea el plugin de intros, con permisos rx.",
        "css_import": None, "manifest_url": None, "comandos": [],
        "reversion": "Borrar el archivo de intro.",
        "riesgo": "bajo: solo archivos de video; revisar copyright de cada intro",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "README BrianCArnold/jellyfin-plugin-intros 2026-12-11",
    },
    {
        "nombre": "Skin Manager",
        "tipo": "plugin-apariencia", "categoria": "UI & Customization",
        "descripcion": "Explora, descarga y aplica skins/temas desde el panel sin pegar CSS a mano.",
        "url_fuente": "https://github.com/danieladov/jellyfin-plugin-skin-manager",
        "repo_github": "https://github.com/danieladov/jellyfin-plugin-skin-manager",
        "autor": "danieladov", "licencia": "MIT (verificado en clon 2026-12-09)",
        "ultima_actualizacion": "2026-11-17 (último commit visto)",
        "compat_jellyfin": {"jf12": None, "nota": "NO VERIFICADA: confirmar build targetAbi 12.x; los skin.json de guías 2026 dan 404 verificado"},
        "instalacion": "Repositorios → manifest del autor → Catálogo → Skin Manager → Instalar → reiniciar.",
        "css_import": None,
        "manifest_url": "https://raw.githubusercontent.com/danieladov/JellyfinPluginManifest/master/manifest.json",
        "comandos": [],
        "reversion": "Quitar el tema desde el plugin o borrar el CSS personalizado; desinstalar.",
        "riesgo": "medio: código de tercero que escribe CSS; si no es 12.x no carga",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + video 35 descripción",
    },
    {
        "nombre": "JellyFlix (prayag17)",
        "tipo": "tema-completo", "categoria": "Temas CSS",
        "descripcion": "Tema Netflix histórico, el más popular. ROTO desde Jellyfin 10.11; eliminado de awesome-jellyfin (PR #41).",
        "url_fuente": "https://github.com/prayag17/JellyFlix",
        "repo_github": "https://github.com/prayag17/JellyFlix",
        "autor": "prayag17", "licencia": "sin LICENSE en raíz (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": False, "nota": "ROTO en 10.11+ (How-To Geek 2026-03-01); no instalar en 12.4.0 esperando que funcione"},
        "instalacion": "No instalar en 12.4.0. Solo como referencia histórica.",
        "css_import": None, "manifest_url": None, "comandos": [],
        "reversion": "Borrar el @import y guardar.",
        "riesgo": "alto como tema (se ve roto), nulo como prueba (solo CSS)",
        "estado_prueba": "roto", "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09",
    },
    {
        "nombre": "Monochromic",
        "tipo": "tema-completo", "categoria": "Temas CSS",
        "descripcion": "Hermano minimalista de Ultrachromic: negro puro, colores apagados, pensado para OLED.",
        "url_fuente": "https://github.com/CTalvio/Monochromic",
        "repo_github": "https://github.com/CTalvio/Monochromic",
        "autor": "CTalvio", "licencia": "sin LICENSE en raíz (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "misma base que Ultrachromic; confirmar en README"},
        "instalacion": "Preset monochromic de Ultrachromic o CSS de su README → CSS personalizado → Guardar → F5.",
        "css_import": "@import url('https://cdn.jsdelivr.net/gh/CTalvio/Ultrachromic/presets/monochromic_preset.css');",
        "manifest_url": None, "comandos": [],
        "reversion": "Borrar el @import y guardar.",
        "riesgo": "bajo: solo CSS",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09",
    },
    {
        "nombre": "DarkFlix",
        "tipo": "tema-completo", "categoria": "Temas CSS",
        "descripcion": "Tema oscuro estilo Netflix basado en JellyFlix según su autor.",
        "url_fuente": "https://github.com/DevilsDesigns/Jellyfin-DarkFlix-Theme",
        "repo_github": "https://github.com/DevilsDesigns/Jellyfin-DarkFlix-Theme",
        "autor": "DevilsDesigns", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "basado en JellyFlix: sospechar mismo problema 10.11+; verificar README/commits"},
        "instalacion": "@import de su README → CSS personalizado → Guardar → F5.",
        "css_import": None, "manifest_url": None, "comandos": [],
        "reversion": "Borrar el @import y guardar.",
        "riesgo": "medio: probable roto como JellyFlix",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09",
    },
    {
        "nombre": "JellySkin",
        "tipo": "tema-completo", "categoria": "Temas CSS (extras)",
        "descripcion": "Tema con efecto cristal, colorido. Más viejo; verificar commits y compatibilidad 12.x.",
        "url_fuente": "https://github.com/prayag17/JellySkin",
        "repo_github": "https://github.com/prayag17/JellySkin",
        "autor": "prayag17", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "NO VERIFICADA"},
        "instalacion": "@import de su README → CSS personalizado → Guardar → F5.",
        "css_import": None, "manifest_url": None, "comandos": [],
        "reversion": "Borrar el @import y guardar.",
        "riesgo": "bajo-medio: solo CSS, antigüedad desconocida",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09",
    },
    {
        "nombre": "language-overlay (snippet)",
        "tipo": "snippet", "categoria": "Snippets (awesome-jellyfin)",
        "descripcion": "Script que añade banderas de idioma a los pósters de películas.",
        "url_fuente": "https://github.com/awesome-jellyfin/awesome-jellyfin/tree/main/snippets/language-overlay",
        "repo_github": "https://github.com/awesome-jellyfin/awesome-jellyfin",
        "autor": "awesome-jellyfin", "licencia": None, "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "NO VERIFICADO"},
        "instalacion": "Seguir el README del snippet en el repo awesome-jellyfin.",
        "css_import": None, "manifest_url": None, "comandos": [],
        "reversion": "Retirar el script/CSS aplicado según su README.",
        "riesgo": "bajo-medio: script de comunidad sin verificar",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "awesome-jellyfin README Snippets 2026-12-11 (URL relativa, añadido a mano)",
    },
    {
        "nombre": "Jellyfin-Icons",
        "tipo": "skin-css", "categoria": "Temas CSS (extras)",
        "descripcion": "Cambia los iconos por defecto de Jellyfin por otro estilo. Se combina con cualquier tema.",
        "url_fuente": "https://github.com/prayag17/Jellyfin-Icons",
        "repo_github": "https://github.com/prayag17/Jellyfin-Icons",
        "autor": "prayag17", "licencia": "sin LICENSE en raíz (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": None, "nota": "NO VERIFICADA"},
        "instalacion": "@import de su README junto al tema elegido → Guardar → F5.",
        "css_import": None, "manifest_url": None, "comandos": [],
        "reversion": "Borrar su @import y guardar.",
        "riesgo": "bajo: solo CSS",
        "estado_prueba": "sin-probar", "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09",
    },
    {
        "nombre": "Trakt (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "Sincroniza lo visto y la colección con trakt.tv.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-trakt",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-trakt",
        "autor": "jellyfin", "licencia": "MIT (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo: solo escribe historial en trakt.tv", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "Open Subtitles (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "Descarga subtítulos de opensubtitles.com por biblioteca.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-opensubtitles",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-opensubtitles",
        "autor": "jellyfin", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo: requiere cuenta opensubtitles.com", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "Fanart (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "Carátulas, fondos y arte desde fanart.tv.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-fanart",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-fanart",
        "autor": "jellyfin", "licencia": "MIT (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo: re-escaneo de metadatos puede tardar", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "Playback Reporting (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "Estadísticas de reproducción por usuario en el panel.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-playbackreporting",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-playbackreporting",
        "autor": "jellyfin", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo: solo lee historial, BD propia", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "TMDb Box Sets (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "Crea colecciones/sagas automáticamente desde TMDb.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-tmdbboxsets",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-tmdbboxsets",
        "autor": "jellyfin", "licencia": "MIT (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo-medio: crea colecciones visibles en home", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "TheTVDB (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "TheTVDB como fuente de metadatos para series.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-tvdb",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-tvdb",
        "autor": "jellyfin", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo: solo metadatos", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "Subtitle Extract (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "Extrae subtítulos embebidos por adelantado.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-subtitleextract",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-subtitleextract",
        "autor": "jellyfin", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo-medio: CPU en primer escaneo", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "Webhook (oficial)", "tipo": "plugin-general",
        "categoria": "Plugins oficiales Jellyfin",
        "descripcion": "Notificaciones webhook de media/reproducción.",
        "url_fuente": "https://github.com/jellyfin/jellyfin-plugin-webhook",
        "repo_github": "https://github.com/jellyfin/jellyfin-plugin-webhook",
        "autor": "jellyfin", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "catálogo oficial repo.jellyfin.org; instalado Active en CiverPlay (verificado 2026-12-11)"},
        "instalacion": "Panel → Plugins → Catálogo → Instalar → reiniciar si lo pide → configurar.",
        "css_import": None,
        "manifest_url": "https://repo.jellyfin.org/files/plugin/manifest.json",
        "comandos": [], "reversion": "Panel → Plugins → Mis plugins → Desinstalar → reiniciar si lo pide.",
        "riesgo": "bajo: solo HTTP saliente a URL configurada; no apuntar a endpoint no controlado", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "Custom Logo (CustomLogoPlugin)", "tipo": "plugin-apariencia",
        "categoria": "Branding / logo",
        "descripcion": "Reemplaza splash, logo header/admin y favicon por logo propio; capa 2 del rebrand CiverPlay.",
        "url_fuente": "https://github.com/WimWamWom/jellyfin-plugin-custom-logo",
        "repo_github": "https://github.com/WimWamWom/jellyfin-plugin-custom-logo",
        "autor": "WimWamWom", "licencia": "GPL-3.0 (verificado en clon 2026-12-09)",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "marcado JF12 en awesome-jellyfin; manifest verificado 200 13.532 B; instalado Active 2.0.0.4 en CiverPlay (2026-12-11)"},
        "instalacion": "Repositorios → manifest del autor → Catálogo → Custom Logo → Instalar → reiniciar → subir logo/splash/favicon.",
        "css_import": None,
        "manifest_url": "https://raw.githubusercontent.com/WimWamWom/jellyfin-plugin-custom-logo/main/manifest.json",
        "comandos": [], "reversion": "Quitar imágenes en su configuración o desinstalar.",
        "riesgo": "bajo: solo imágenes de marca", "estado_prueba": "instalado-activo-civerplay",
        "captura": None,
        "fuente_dato": "catálogo previo verificado 2026-12-09 + verificación en vivo 2026-12-11",
    },
    {
        "nombre": "Media Preview (spkesDE)", "tipo": "plugin-apariencia",
        "categoria": "Hover preview Netflix",
        "descripcion": "Hover preview en tarjetas: fragmento de la película (Direct Play inicio %/duración), Trickplay o trailer; teclado/TV, touch, por usuario.",
        "url_fuente": "https://github.com/spkesDE/jellyfin-media-preview-plugin",
        "repo_github": "https://github.com/spkesDE/jellyfin-media-preview-plugin",
        "autor": "spkesDE", "licencia": "MIT",
        "ultima_actualizacion": None,
        "compat_jellyfin": {"jf12": True, "nota": "12.7.1.0 targetAbi 12.4.0.0; instalado Active y fragmento verificado reproduciendo 2026-12-11; ítems resolver no transcodifican preview"},
        "instalacion": "Repositorios → manifest del autor → Catálogo → Media Preview → Instalar → reiniciar → configurar fragmento.",
        "css_import": None,
        "manifest_url": "https://jellyfin.spkes.dev/manifest.json",
        "comandos": [], "reversion": "Borrar carpeta del plugin en plugins/ y reiniciar.",
        "riesgo": "medio: transcode por navegador; limitar 480p/1500kbps",
        "estado_prueba": "instalado-activo-civerplay", "captura": None,
        "fuente_dato": "instalación y evidencia en vivo 2026-12-11 (jellyfin-temas-mejorados/)",
    },
]



# Ecosistema media/homelab fuera de awesome-jellyfin (2026-12-15, orden Rubén escalar)
MANUALES.append({
    "nombre": "Immich", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Fotos self-hosted alternativa Google Photos (video Compucenter33 tanda3).",
    "url_fuente": "https://github.com/immich-app/immich", "repo_github": "https://github.com/immich-app/immich",
    "autor": "immich-app", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "CasaOS", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Dashboard NAS/homelab (videos Compucenter33).",
    "url_fuente": "https://github.com/IceWhaleTech/CasaOS", "repo_github": "https://github.com/IceWhaleTech/CasaOS",
    "autor": "IceWhaleTech", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "OpenMediaVault", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "NAS Debian (videos Compucenter33).",
    "url_fuente": "https://github.com/openmediavault/openmediavault", "repo_github": "https://github.com/openmediavault/openmediavault",
    "autor": "openmediavault", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Sonarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Gestor series *arr, stack HP One.",
    "url_fuente": "https://github.com/Sonarr/Sonarr", "repo_github": "https://github.com/Sonarr/Sonarr",
    "autor": "Sonarr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Radarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Gestor películas *arr, stack HP One.",
    "url_fuente": "https://github.com/Radarr/Radarr", "repo_github": "https://github.com/Radarr/Radarr",
    "autor": "Radarr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Prowlarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Indexers *arr, stack HP One.",
    "url_fuente": "https://github.com/Prowlarr/Prowlarr", "repo_github": "https://github.com/Prowlarr/Prowlarr",
    "autor": "Prowlarr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Bazarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Subtítulos *arr.",
    "url_fuente": "https://github.com/morpheus65535/bazarr", "repo_github": "https://github.com/morpheus65535/bazarr",
    "autor": "morpheus65535", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Lidarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Música *arr.",
    "url_fuente": "https://github.com/Lidarr/Lidarr", "repo_github": "https://github.com/Lidarr/Lidarr",
    "autor": "Lidarr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Recyclarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Perfiles calidad TRaSH *arr.",
    "url_fuente": "https://github.com/recyclarr/recyclarr", "repo_github": "https://github.com/recyclarr/recyclarr",
    "autor": "recyclarr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Tdarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Transcode distribuido biblioteca.",
    "url_fuente": "https://github.com/HaveAGitGat/Tdarr", "repo_github": "https://github.com/HaveAGitGat/Tdarr",
    "autor": "HaveAGitGat", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "FileFlows", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Automatización archivos/media.",
    "url_fuente": "https://github.com/revenz/FileFlows", "repo_github": "https://github.com/revenz/FileFlows",
    "autor": "revenz", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Jellyseerr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Peticiones usuarios Jellyfin.",
    "url_fuente": "https://github.com/Fallenbagel/jellyseerr", "repo_github": "https://github.com/Fallenbagel/jellyseerr",
    "autor": "Fallenbagel", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Maintainerr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Limpieza biblioteca por reglas.",
    "url_fuente": "https://github.com/Maintainerr/Maintainerr", "repo_github": "https://github.com/Maintainerr/Maintainerr",
    "autor": "Maintainerr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Kometa", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Colecciones/metadata Plex/Jellyfin.",
    "url_fuente": "https://github.com/Kometa-Team/Kometa", "repo_github": "https://github.com/Kometa-Team/Kometa",
    "autor": "Kometa-Team", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Tautulli", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Estadísticas reproducción.",
    "url_fuente": "https://github.com/Tautulli/Tautulli", "repo_github": "https://github.com/Tautulli/Tautulli",
    "autor": "Tautulli", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Pinchflat", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Descarga canales YouTube self-hosted.",
    "url_fuente": "https://github.com/kieraneglin/pinchflat", "repo_github": "https://github.com/kieraneglin/pinchflat",
    "autor": "kieraneglin", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "TubeArchivist", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Archivo YouTube self-hosted.",
    "url_fuente": "https://github.com/tubearchivist/tubearchivist", "repo_github": "https://github.com/tubearchivist/tubearchivist",
    "autor": "tubearchivist", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "MeTube", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Descargador yt-dlp web.",
    "url_fuente": "https://github.com/alexta69/metube", "repo_github": "https://github.com/alexta69/metube",
    "autor": "alexta69", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Navidrome", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Servidor música Subsonic.",
    "url_fuente": "https://github.com/navidrome/navidrome", "repo_github": "https://github.com/navidrome/navidrome",
    "autor": "navidrome", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Audiobookshelf", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Audiolibros/podcasts.",
    "url_fuente": "https://github.com/advplyr/audiobookshelf", "repo_github": "https://github.com/advplyr/audiobookshelf",
    "autor": "advplyr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Kavita", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Manga/libros.",
    "url_fuente": "https://github.com/Kareadita/Kavita", "repo_github": "https://github.com/Kareadita/Kavita",
    "autor": "Kareadita", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Komga", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Cómics/manga.",
    "url_fuente": "https://github.com/gotson/komga", "repo_github": "https://github.com/gotson/komga",
    "autor": "gotson", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Calibre-Web", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Biblioteca ebooks.",
    "url_fuente": "https://github.com/janeczku/calibre-web", "repo_github": "https://github.com/janeczku/calibre-web",
    "autor": "janeczku", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "PhotoPrism", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Fotos con IA.",
    "url_fuente": "https://github.com/photoprism/photoprism", "repo_github": "https://github.com/photoprism/photoprism",
    "autor": "photoprism", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Syncthing", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Sincronización P2P.",
    "url_fuente": "https://github.com/syncthing/syncthing", "repo_github": "https://github.com/syncthing/syncthing",
    "autor": "syncthing", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Authelia", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "SSO/2FA proxy.",
    "url_fuente": "https://github.com/authelia/authelia", "repo_github": "https://github.com/authelia/authelia",
    "autor": "authelia", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Authentik", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "IdP SSO.",
    "url_fuente": "https://github.com/goauthentik/authentik", "repo_github": "https://github.com/goauthentik/authentik",
    "autor": "goauthentik", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Homepage", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Dashboard homelab.",
    "url_fuente": "https://github.com/gethomepage/homepage", "repo_github": "https://github.com/gethomepage/homepage",
    "autor": "gethomepage", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Homarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Dashboard homelab.",
    "url_fuente": "https://github.com/homarr-labs/homarr", "repo_github": "https://github.com/homarr-labs/homarr",
    "autor": "homarr-labs", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Glance", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Dashboard feeds.",
    "url_fuente": "https://github.com/glanceapp/glance", "repo_github": "https://github.com/glanceapp/glance",
    "autor": "glanceapp", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Uptime Kuma", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Monitoreo uptime.",
    "url_fuente": "https://github.com/louislam/uptime-kuma", "repo_github": "https://github.com/louislam/uptime-kuma",
    "autor": "louislam", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Scrutiny", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Salud discos SMART.",
    "url_fuente": "https://github.com/AnalogJ/scrutiny", "repo_github": "https://github.com/AnalogJ/scrutiny",
    "autor": "AnalogJ", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "qBittorrent", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Cliente torrent stack HP One.",
    "url_fuente": "https://github.com/qbittorrent/qBittorrent", "repo_github": "https://github.com/qbittorrent/qBittorrent",
    "autor": "qbittorrent", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "SABnzbd", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Descargador Usenet.",
    "url_fuente": "https://github.com/sabnzbd/sabnzbd", "repo_github": "https://github.com/sabnzbd/sabnzbd",
    "autor": "sabnzbd", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Unpackerr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Extracción descargas *arr.",
    "url_fuente": "https://github.com/Unpackerr/unpackerr", "repo_github": "https://github.com/Unpackerr/unpackerr",
    "autor": "Unpackerr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Cross-Seed", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Cross-seeding torrents.",
    "url_fuente": "https://github.com/cross-seed/cross-seed", "repo_github": "https://github.com/cross-seed/cross-seed",
    "autor": "cross-seed", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "qbit_manage", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Gestión qBittorrent.",
    "url_fuente": "https://github.com/StuffAnThings/qbit_manage", "repo_github": "https://github.com/StuffAnThings/qbit_manage",
    "autor": "StuffAnThings", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Notifiarr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Notificaciones *arr.",
    "url_fuente": "https://github.com/Notifiarr/notifiarr", "repo_github": "https://github.com/Notifiarr/notifiarr",
    "autor": "Notifiarr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "FlareSolverr", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Proxy anti-bot indexers.",
    "url_fuente": "https://github.com/FlareSolverr/FlareSolverr", "repo_github": "https://github.com/FlareSolverr/FlareSolverr",
    "autor": "FlareSolverr", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})
MANUALES.append({
    "nombre": "Jackett", "tipo": "herramienta", "categoria": "Ecosistema media/homelab",
    "descripcion": "Proxy indexers.",
    "url_fuente": "https://github.com/Jackett/Jackett", "repo_github": "https://github.com/Jackett/Jackett",
    "autor": "Jackett", "licencia": None, "ultima_actualizacion": None,
    "compat_jellyfin": {"jf12": None, "nota": "herramienta externa del ecosistema, no plugin"},
    "instalacion": "Clon en Lenovo F:\\civerplay-catalogo\\clones; despliegue según README oficial, uno a uno con snapshot.",
    "css_import": None, "manifest_url": None, "comandos": [],
    "reversion": "Detener servicio/contenedor y quitar clon.",
    "riesgo": "medio: revisar README/licencia antes de desplegar; solo fuentes legítimas/biblioteca propia",
    "estado_prueba": "sin-probar", "captura": None,
    "fuente_dato": "investigación ecosistema 2026-12-15 fuera de awesome-jellyfin",
})

def main():
    readme = parse_readme(os.path.join(BASE, "fuentes",
                                       "awesome-jellyfin-readme-2026-12-11.md"))
    temas = parse_themes(os.path.join(BASE, "fuentes",
                                      "awesome-jellyfin-themes-2026-12-11.md"))
    por_id = {}
    for e in readme + temas:
        por_id.setdefault(e["id"], e)
    for m in MANUALES:
        e = entrada(m["nombre"], m["tipo"], m["categoria"],
                    m["descripcion"], m["url_fuente"], m["fuente_dato"])
        e.update({k: v for k, v in m.items() if k not in ("nombre",)})
        por_id[e["id"]] = e
    css_path = os.path.join(BASE, "css-extraido.json")
    if os.path.exists(css_path):
        for id_, datos in json.load(open(css_path, encoding="utf-8")).items():
            if id_ in por_id and datos.get("css_import"):
                por_id[id_]["css_import"] = datos["css_import"]
    for id_, cambios in OVERLAY.items():
        if id_ in por_id:
            por_id[id_].update(cambios)
    entradas = sorted(por_id.values(), key=lambda x: (x["tipo"], x["nombre"].lower()))
    for e in entradas:
        if not e["instalacion"]:
            e["instalacion"] = INSTALACION_DEFECTO.get(e["tipo"])
        if not e["reversion"]:
            e["reversion"] = REVERSION_DEFECTO.get(e["tipo"])
    db = {
        "nombre": "Base de datos exclusiva de personalización Jellyfin (CiverPlay)",
        "version": 1,
        "actualizada": FECHA,
        "servidor_objetivo": "CiverPlay, Jellyfin 12.4.0 (Lenovo)",
        "fuentes": [
            "awesome-jellyfin README (descargado 2026-12-11 vía Lenovo)",
            "awesome-jellyfin THEMES.md (descargado 2026-12-11 vía Lenovo)",
            "catálogo previo verificado 2026-12-09 (jellyfin-plugins-skins/)",
            "videos 36/37 Human Technology (transcripción completa 2026-12-11)",
        ],
        "total": len(entradas),
        "entradas": entradas,
    }
    with open(os.path.join(BASE, "catalogo.json"), "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=1)
    from collections import Counter
    print("total", len(entradas))
    print(Counter(e["tipo"] for e in entradas))
    print("jf12 true:", sum(1 for e in entradas if e["compat_jellyfin"]["jf12"] is True))
    print("con manifest:", sum(1 for e in entradas if e["manifest_url"]))
    print("con css_import:", sum(1 for e in entradas if e["css_import"]))


if __name__ == "__main__":
    main()
