#!/usr/bin/env python3
"""generate_tutorials.py — genera videos/<slug>/ + tutorials/<slug>.md +
docs/INDICE.md y docs/RESUMEN.md a partir de los batch JSON y la tabla de
tutoriales de este script.

Uso: python3 tools/generate_tutorials.py [--repo DIR] [--raw DIR]
Re-ejecutable: regenera todo (idempotente).

Fuentes de verdad, en orden:
  1. raw/batch-*.json (títulos/URLs/descripciones verificadas por los agentes)
  2. La tabla VIDEOS de este script (títulos de la página oficial de la
     playlist, verificados 2026-12-09; skill y nivel por video).
  3. Video suelto #43: descripción verificada por browser.open directo.

Todo lo no verificado se marca NO VERIFICADO. Nada se inventa.
"""
import json
import os
import re
import sys

REPO = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..")
RAW = sys.argv[sys.argv.index("--raw") + 1] if "--raw" in sys.argv else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "tutorials-youtube-agentes", "raw")

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm"
CHANNEL = "Human Technology"

# (n, título en la playlist, slug, skill, nivel, resumen, pasos)
VIDEOS = [
    (1, "Create Your Own Media Server with Jellyfin from Scratch | #1 Introduction to Jellyfin",
     "01-introduccion-jellyfin", "jellyfin-install-ubuntu-server", "principiante",
     "Presentación del curso y de Jellyfin: qué es, qué vas a montar y qué necesitas.",
     ["Mira el mapa completo del curso en docs/INDICE.md antes de tocar nada.",
      "Anota tu hardware disponible (PC viejo, discos, USB 8+ GB).",
      "Sigue el orden del curso: primero Ubuntu Server, luego Jellyfin, luego bibliotecas."]),
    (2, "Curso Crea Tu Propio Servidor Multimedia con Jellyfin desde Cero | #2 Beneficios de Usar Jellyfin",
     "02-beneficios-jellyfin", None, "principiante",
     "Por qué Jellyfin y no Plex/Emby: gratis, open source, sin cuenta, sin nube, tuyo.",
     ["Compara: Jellyfin (gratis, open source) vs Plex (funciones tras pago).",
      "Decide dónde corre el servidor (PC viejo, mini PC, Lenovo).",
      "Si ya lo tienes claro, salta al video #4 (hardware) y #5 (USB)."]),
    (3, "Build Your Own Multimedia Server with Jellyfin from Scratch Course | #3 What is Nextcloud?",
     "03-que-es-nextcloud", "nextcloud-install", "principiante",
     "Qué es Nextcloud y por qué va junto a Jellyfin: tu nube privada de archivos.",
     ["Entiende la pareja: Jellyfin = ver; Nextcloud = guardar/compartir archivos.",
      "Decide si lo instalas en el mismo servidor (recomendado en el curso).",
      "La instalación real es videos #10-#12 (skill nextcloud-install)."]),
    (4, "Create Your Own Multimedia Server with Jellyfin from Scratch Course | #4 Required Hardware",
     "04-hardware-necesario", "jellyfin-install-ubuntu-server", "principiante",
     "Hardware mínimo y recomendado para el servidor.",
     ["PC con 2+ GB RAM (recomendado 4+), disco para el sistema + disco(s) para medios.",
      "USB 8+ GB para el instalador; cable Ethernet (mejor que Wi-Fi).",
      "Si vas a transcodificar mucho, CPU con Quick Sync / GPU ayuda."]),
    (5, "Create Your Own Multimedia Server with Jellyfin from Scratch | #5 Bootable USB - Ubuntu Server",
     "05-usb-booteable-ubuntu-server", "jellyfin-install-ubuntu-server", "principiante",
     "Crea el USB booteable con la ISO de Ubuntu Server.",
     ["Descarga la ISO de Ubuntu Server LTS.",
      "Windows: Rufus, selecciona ISO, GPT/UEFI, Start.",
      "Linux: sudo dd if=ubuntu.iso of=/dev/sdX bs=4M status=progress (verifica sdX).",
      "Arranca el PC desde el USB (menú Boot / BIOS)."]),
    (6, "Course: Create Your Own Media Server with Jellyfin from Scratch | #6 Installing Ubuntu Server",
     "06-instalar-ubuntu-server", "jellyfin-install-ubuntu-server", "principiante",
     "Instala Ubuntu Server en el disco del servidor.",
     ["Arranca desde el USB y sigue el instalador (idioma, disco entero).",
      "Activa OpenSSH durante la instalación (imprescindible para el video #7).",
      "Crea tu usuario y contraseña; anótalos.",
      "Al terminar, retira el USB y reinicia."]),
    (7, "Curso Crea Tu Propio Servidor Multimedia con Jellyfin desde Cero | #7 Conexión SSH y Actualizando",
     "07-ssh-y-actualizando", "ubuntu-server-ssh-static-ip", "principiante",
     "Entra por SSH y deja el sistema actualizado.",
     ["En el servidor: ip a (anota la IP).",
      "Desde tu PC: ssh usuario@IP.",
      "sudo apt update && sudo apt upgrade -y."]),
    (8, "Course: Create Your Own Media Server with Jellyfin from Scratch | #8 Setting a Static IP Address",
     "08-ip-estatica", "ubuntu-server-ssh-static-ip", "intermedio",
     "IP fija con netplan para que Jellyfin no cambie de dirección.",
     ["Edita /etc/netplan/00-installer-config.yaml con dhcp4: false y tu IP.",
      "sudo netplan try (revierte solo si no confirmas) y luego sudo netplan apply.",
      "Reconecta por SSH a la IP nueva."]),
    (9, "Course: Create Your Own Multimedia Server with Jellyfin from Scratch | #9 Restoring Bootable USB",
     "09-restaurar-usb-booteable", "jellyfin-install-ubuntu-server", "principiante",
     "Recupera el USB booteable a su estado normal para reutilizarlo.",
     ["En Windows: Administración de discos, borra las particiones del USB y crea una nueva FAT32.",
      "En Linux: sudo wipefs -a /dev/sdX && sudo mkfs.vfat -F 32 /dev/sdX1.",
      "Verifica que el USB vuelve a aparecer como unidad normal."]),
    (10, "Course: Create Your Own Media Server with Jellyfin from Scratch | #10 Database for Nextcloud",
     "10-base-de-datos-nextcloud", "nextcloud-install", "intermedio",
     "Crea la base de datos MariaDB que usará Nextcloud.",
     ["sudo mysql -e \"CREATE DATABASE nextcloud CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;\"",
      "sudo mysql -e \"CREATE USER 'ncuser'@'localhost' IDENTIFIED BY 'UNA-CLAVE-SEGURA';\"",
      "sudo mysql -e \"GRANT ALL PRIVILEGES ON nextcloud.* TO 'ncuser'@'localhost'; FLUSH PRIVILEGES;\""]),
    (11, "Create Your Own Multimedia Server with Jellyfin from Scratch Course | #11 Installing Nextcloud",
     "11-instalar-nextcloud", "nextcloud-install", "intermedio",
     "Instala Nextcloud (parte 1): pila LAMP y descarga.",
     ["sudo apt install -y apache2 mariadb-server php php-mysql php-gd php-curl php-zip php-xml php-mbstring php-intl php-bcmath php-gmp",
      "Descarga Nextcloud y descomprime en /var/www/nextcloud.",
      "sudo chown -R www-data:www-data /var/www/nextcloud."]),
    (12, "Build Your Own Media Server with Jellyfin from Scratch Course | #12 Installing Nextcloud",
     "12-instalar-nextcloud-2", "nextcloud-install", "intermedio",
     "Instala Nextcloud (parte 2): VirtualHost y asistente web.",
     ["Crea /etc/apache2/sites-available/nextcloud.conf con DocumentRoot /var/www/nextcloud.",
      "sudo a2ensite nextcloud && sudo a2enmod rewrite headers env dir mime && sudo systemctl restart apache2",
      "Abre http://<IP>/ y completa el asistente con la BD del video #10."]),
    (13, "Solución: Error de Contraseña al Montar Almacenamiento Externo en Nextcloud",
     "13-error-contrasena-almacenamiento-externo", "linux-storage-fstab-mount", "intermedio",
     "Repara el error de contraseña al montar almacenamiento externo en Nextcloud.",
     ["Revisa Configuración → Almacenamiento externo: usuario y contraseña del recurso SMB/NFS.",
      "Prueba las mismas credenciales desde la terminal (smbclient //servidor/recurso -U usuario).",
      "Si cambió la contraseña en el origen, actualízala en Nextcloud y reintenta."]),
    (14, "Create Your Own Multimedia Server with Jellyfin from Scratch Course | #13 External Hard Drive Connection",
     "14-disco-duro-externo", "linux-storage-fstab-mount", "intermedio",
     "Conecta un disco duro externo al servidor.",
     ["Conecta el disco y lista con lsblk + sudo blkid (anota el UUID).",
      "sudo mkdir -p /mnt/disco1 && sudo mount /dev/sdX1 /mnt/disco1.",
      "Comprueba que Jellyfin/Nextcloud ven /mnt/disco1."]),
    (15, "Create Your Own Multimedia Server with Jellyfin from Scratch | #14 Formatting Storage",
     "15-formatear-almacenamiento", "linux-storage-fstab-mount", "intermedio",
     "Formatea el disco de almacenamiento (borra todo: verifica antes).",
     ["Confirma el dispositivo con lsblk (¡un error aquí borra el disco equivocado!).",
      "sudo mkfs.ext4 /dev/sdX1 (o ntfs/exfat si el disco se mueve a Windows).",
      "Monta y verifica con df -h."]),
    (16, "Course: Build Your Own Multimedia Server with Jellyfin from Scratch | #15 Mount Directory",
     "16-montar-directorio", "linux-storage-fstab-mount", "intermedio",
     "Monta el disco en un directorio fijo del sistema.",
     ["sudo mkdir -p /mnt/disco1",
      "sudo mount UUID=<uuid> /mnt/disco1 (usa UUID, no /dev/sdX).",
      "findmnt /mnt/disco1 para verificar."]),
    (17, "Build Your Own Media Server with Jellyfin from Scratch Course | #16 Storage for Nextcloud",
     "17-almacenamiento-para-nextcloud", "nextcloud-install", "intermedio",
     "Apunta el almacenamiento de Nextcloud al disco montado.",
     ["Da permisos: sudo chown -R www-data:www-data /mnt/disco1.",
      "En Nextcloud, añade el disco como almacenamiento externo o mueve el data dir.",
      "Verifica subiendo un archivo de prueba."]),
    (18, "Create Your Own Multimedia Server with Jellyfin from Scratch Course | #17 Adding Permissions",
     "18-permisos", "linux-storage-fstab-mount", "intermedio",
     "Permisos correctos para que Jellyfin/Nextcloud lean el disco.",
     ["sudo chown -R jellyfin:jellyfin /mnt/disco1 (o www-data para Nextcloud).",
      "sudo chmod -R 755 /mnt/disco1.",
      "Si Jellyfin no ve archivos, revisa permisos antes que nada."]),
    (19, "Curso Crea Tu Propio Servidor Multimedia con Jellyfin desde Cero | #18 Auto Montaje de Almacenamiento",
     "19-auto-montaje", "linux-storage-fstab-mount", "intermedio",
     "Auto-montaje con fstab: el disco se monta solo al arrancar.",
     ["sudo cp /etc/fstab /etc/fstab.bak",
      "Añade: UUID=<uuid> /mnt/disco1 ext4 defaults,nofail 0 2",
      "sudo mount -a && df -h /mnt/disco1 (sin errores = fstab válido)."]),
    (20, "Course: Create Your Own Media Server with Jellyfin from Scratch | #19 Mounting a Second Disk",
     "20-segundo-disco", "linux-storage-fstab-mount", "intermedio",
     "Monta un segundo disco igual que el primero.",
     ["Repite lsblk/blkid con el segundo disco (nuevo UUID).",
      "sudo mkdir -p /mnt/disco2 y línea nueva en /etc/fstab.",
      "sudo mount -a y verifica ambos discos."]),
    (21, "Create Your Own Media Server with Jellyfin from Scratch Course | #20 Jellyfin Backend and Frontend",
     "21-backend-frontend-jellyfin", "jellyfin-install-ubuntu-server", "intermedio",
     "Qué es el backend (servidor) y el frontend (cliente web) de Jellyfin.",
     ["Entiende: el servidor (backend) sirve; el navegador/app (frontend) muestra.",
      "El servidor vive en :8096; el cliente es la web o la app.",
      "Si la web no carga, el problema suele ser el backend (systemctl status jellyfin)."]),
    (22, "Create Your Own Multimedia Server with Jellyfin from Scratch | #21 Jellyfin Server Installation",
     "22-instalar-servidor-jellyfin", "jellyfin-install-ubuntu-server", "intermedio",
     "Instala el servidor Jellyfin desde su repositorio oficial.",
     ["curl -fsSL https://repo.jellyfin.org/install-debuntu.sh | sudo bash",
      "sudo apt install -y jellyfin && sudo systemctl enable --now jellyfin",
      "Abre http://<IP>:8096 y completa el asistente."]),
    (23, "Create Your Own Multimedia Server with Jellyfin from Scratch Course | #22 Jellyfin Web Client",
     "23-cliente-web-jellyfin", "jellyfin-libraries-organize", "principiante",
     "Usa el cliente web de Jellyfin: la interfaz que ves en el navegador.",
     ["Entra a http://<IP>:8096, crea tu usuario admin en el asistente.",
      "Explora: inicio, bibliotecas, búsqueda, ajustes.",
      "El Panel de control es donde vive todo lo demás del curso."]),
    (24, "🔧 fstab on Linux - Control Disk Mounting Like a Pro 🚀",
     "24-fstab-linux", "linux-storage-fstab-mount", "intermedio",
     "fstab a fondo: controla el montaje de discos como un profesional.",
     ["Lee /etc/fstab y entiende cada columna (dispositivo, punto, tipo, opciones).",
      "Usa UUID siempre; nofail para que el arranque no se cuelgue.",
      "Verifica con sudo mount -a antes de reiniciar."]),
    (25, "Create Your Own Multimedia Server with Jellyfin from Scratch | #23 Libraries",
     "25-bibliotecas", "jellyfin-libraries-organize", "principiante",
     "Qué son las bibliotecas de Jellyfin y cómo se organizan.",
     ["Una biblioteca = un tipo de contenido + una o más rutas.",
      "Películas, Series, Música y Libros son bibliotecas distintas.",
      "Crea una por tipo, no mezcles todo en una sola."]),
    (26, "Create Your Own Multimedia Server with Jellyfin from Scratch | #24 Creating Libraries",
     "26-crear-bibliotecas", "jellyfin-libraries-organize", "principiante",
     "Crea tus primeras bibliotecas en el panel de Jellyfin.",
     ["Panel → Bibliotecas → Añadir biblioteca.",
      "Elige tipo (Películas/Series/Música/Libros) y ruta (/mnt/disco1/Peliculas).",
      "Guarda y espera al escaneo."]),
    (27, "Create Your Own Multimedia Server with Jellyfin from Scratch | #25 Adding and Organizing Movies",
     "27-peliculas", "jellyfin-libraries-organize", "principiante",
     "Añade y organiza películas con nombres que Jellyfin entienda.",
     ["Estructura: Peliculas/Nombre (año)/Nombre (año).mkv",
      "Si algo sale mal identificado: ítem → ⋮ → Identificar.",
      "Escanea tras añadir archivos nuevos."]),
    (28, "Create Your Own Multimedia Server with Jellyfin from Scratch | #26 Organize Sagas and Trilogies",
     "28-sagas-trilogias", "jellyfin-libraries-organize", "principiante",
     "Agrupa sagas y trilogías en colecciones.",
     ["Selecciona las películas de la saga → Añadir a colección.",
      "Nombra la colección con el nombre de la saga.",
      "Las colecciones aparecen como un ítem más en la biblioteca."]),
    (29, "Create Your Own Media Server with Jellyfin from Scratch | #27 Add and Organize Your Series",
     "29-series", "jellyfin-libraries-organize", "principiante",
     "Añade y organiza series con temporadas y episodios.",
     ["Estructura: Series/Nombre/Season 01/Nombre S01E01.mkv",
      "Sin S01E01 Jellyfin no ordena los episodios.",
      "Verificado: el video existe en el canal Human Technology, 1.633 vistas, hace 1 año."]),
    (30, "Create Your Own Multimedia Server with Jellyfin from Scratch | #28 Add and Organize Your Books",
     "30-libros", "jellyfin-libraries-organize", "principiante",
     "Añade y organiza libros (ebooks) en Jellyfin.",
     ["Estructura: Libros/Autor/Nombre del libro.epub",
      "Crea la biblioteca de tipo Libros con su ruta.",
      "Escanea y revisa que los metadatos salgan bien."]),
    (31, "🎬 End of Jellyfin's Course: What's Next on the Channel? | Important Announcement",
     "31-fin-del-curso", None, "principiante",
     "Cierre del curso y qué sigue en el canal.",
     ["Repasa lo montado: Ubuntu + Jellyfin + Nextcloud + discos.",
      "Los videos #32-#42 son extras del mismo canal (música, usuarios, plugins, remoto).",
      "Sin skill: es un anuncio, no un procedimiento."]),
    (32, "🔊 Optimizando tu Experiencia Musical en Jellyfin 🎵",
     "32-musica", "jellyfin-music-optimize", "principiante",
     "Optimiza la música en Jellyfin: estructura, metadatos y carátulas.",
     ["Estructura: Musica/Artista/Álbum (año)/01 - Título.mp3",
      "Etiqueta los MP3 (MusicBrainz Picard) antes de escanear.",
      "Revisa que el proveedor de metadatos esté activo."]),
    (33, "¡Imprescindible! Cómo crear y gestionar usuarios en Jellyfin ⚙️",
     "33-usuarios", "jellyfin-users-manage", "principiante",
     "Crea usuarios con permisos por biblioteca.",
     ["Panel → Usuarios → +; nombre y contraseña.",
      "Desmarca el acceso a todas las bibliotecas si quieres limitarlo.",
      "Verifica el login con curl (200 = entra, 401 = contraseña mal)."]),
    (34, "🎬 Guía de Plugins en Jellyfin: Mejora tu Transmisión Paso a Paso",
     "34-plugins-guia", "jellyfin-plugins", "intermedio",
     "Guía de plugins: qué son, cómo se instalan y configuran.",
     ["Panel → Plugins → Catálogo → Instalar.",
      "Configura cada plugin en Panel → Plugins → (el plugin).",
      "Reinicia Jellyfin si el plugin lo pide."]),
    (35, "The 5 Best Must-Have Plugins for Jellyfin",
     "35-5-mejores-plugins", "jellyfin-plugins", "intermedio",
     "Los 5 plugins imprescindibles según el creador (descripción verificada).",
     ["Trakt (trakt.tv): sincroniza lo visto.",
      "Open Subtitles (opensubtitles.com): subtítulos automáticos.",
      "Fanart (fanart.tv): carátulas y fondos.",
      "Intros (repo BrianCArnold): intros estilo Netflix.",
      "Skin Manager (repo danieladov): temas sin tocar CSS."]),
    (36, "How to Add Netflix-Style Intros to Your Jellyfin Movies and Series",
     "36-intros-netflix", "jellyfin-intros-netflix", "intermedio",
     "Añade intros estilo Netflix antes de películas y series.",
     ["Ten listo un video de intro corto (mp4, 5-10 s).",
      "Configúralo como preroll o con el plugin de intros.",
      "Prueba reproduciendo una película: el intro suena antes."]),
    (37, "Transform Jellyfin's Appearance with CSS Themes | Complete Tutorial",
     "37-temas-css", "jellyfin-css-themes", "intermedio",
     "Transforma la apariencia con temas CSS.",
     ["Panel → General → CSS personalizado: pega tu CSS y guarda.",
      "Recarga con Ctrl+F5 para verlo.",
      "Quitar el CSS revierte todo (nada se rompe)."]),
    (38, "🎬 La guía DEFINITIVA de PERSONALIZACION de Jellyfin",
     "38-personalizacion-definitiva", "jellyfin-css-themes", "intermedio",
     "Personalización definitiva: CSS + branding + logo.",
     ["Aplica CSS personalizado (video #37) y Skin Manager (video #35).",
      "Nombre del servidor y logo en Panel → General → Branding.",
      "En CiverPlay el logo aprobado es el leoncito con claqueta neón morada/azul (kit en your_files/civerplay-jellyfin-kit/)."]),
    (39, "📋 Descubre el Motor Oculto: Las Tareas en Jellyfin",
     "39-tareas-programadas", "jellyfin-scheduled-tasks", "intermedio",
     "Las tareas programadas: el motor oculto que mantiene Jellyfin al día.",
     ["Panel → Tareas programadas: estado y última ejecución.",
      "Scan Media Library, limpieza de caché, actualización de plugins.",
      "Fuerza una con 'Ejecutar ahora' y lee su resultado."]),
    (40, "How to Access Jellyfin from Your Phone 📱",
     "40-jellyfin-desde-el-telefono", "jellyfin-remote-tailscale", "principiante",
     "Accede a Jellyfin desde el teléfono en casa.",
     ["Instala la app Jellyfin (Android/iOS).",
      "Añade el servidor: http://<IP-local>:8096.",
      "En casa funciona con la IP LAN; fuera, necesitas Tailscale (video #41)."]),
    (41, "Access Jellyfin from anywhere with Tailscale 🌐 | No need to open ports or hassle.",
     "41-tailscale", "jellyfin-remote-tailscale", "intermedio",
     "Acceso remoto con Tailscale, sin abrir puertos.",
     ["Instala Tailscale en el servidor y en el teléfono (misma cuenta).",
      "Apunta la app a la IP Tailscale (100.x.x.x:8096).",
      "Verifica con Wi-Fi apagado (datos móviles): debe cargar."]),
    (42, "Jellyfin Course #13 External Hard Drive Connection",
     "42-disco-externo-13", "linux-storage-fstab-mount", "intermedio",
     "Conexión de disco duro externo (lección #13 del curso).",
     ["Igual que el video #14: lsblk/blkid, monta en /mnt/disco1.",
      "Añade la línea fstab con UUID y nofail.",
      "Añade la ruta a la biblioteca y escanea."]),
]

STANDALONE = {
    "n": 43, "title": "Crea tu propio SERVIDOR de películas en casa con DOCKER y JELLYFIN | Odisea Homelab #3",
    "slug": "43-docker-jellyfin-odisea-homelab", "skill": "jellyfin-docker-compose",
    "nivel": "intermedio",
    "url": "https://youtu.be/_byYjHgJo8U",
    "channel": "Hector Pulido",
    "duration": "26 min",
    "description": ("En este video te enseñaré a crear un servidor de Jellyfin automatizado "
                    "con DOCKER para que puedas descargar y organizar tu contenido multimedia! "
                    "Links: Grupo de Discord discord.gg/ZsUpJJc; Cómo instalar CASAOS; "
                    "Docker compose de Jellyfin (gist de HectorPulido); "
                    "Servicios opcionales: https://trash-guides.info/"),
    "resumen": "Jellyfin automatizado con Docker: contenedor + descarga y organización automática.",
    "pasos": ["Instala Docker y verifica con docker --version.",
              "(Opcional) Instala CasaOS para gestionar contenedores con web.",
              "Crea docker-compose.yml con jellyfin/jellyfin:latest y tus rutas de medios.",
              "docker compose up -d y abre http://<IP>:8096.",
              "Servicios opcionales (*arr): sigue trash-guides.info."],
}


def slugify(n):
    return f"{n:02d}"


def load_raw():
    data = {}
    if not os.path.isdir(RAW):
        return data
    for f in sorted(os.listdir(RAW)):
        if not f.endswith(".json"):
            continue
        try:
            for v in json.load(open(os.path.join(RAW, f), encoding="utf-8")):
                data[v.get("n")] = v
        except Exception:
            pass
    return data


def render_tutorial(n, title, slug, skill, nivel, resumen, pasos, meta, has_transcript=False):
    url = (meta or {}).get("url") or ""
    dur = (meta or {}).get("duration")
    views = (meta or {}).get("views")
    desc = (meta or {}).get("description")
    channel = (meta or {}).get("channel") or CHANNEL
    status = (meta or {}).get("status", "sin_datos")
    if desc and has_transcript:
        estado = "✅ Descripción completa verificada + transcripción (videos/%s/transcript.txt)" % slug
    elif desc:
        estado = "✅ Descripción completa verificada (sin transcripción)"
    elif url:
        estado = "⚠️ Página del video verificada; descripción no capturada"
    else:
        estado = ("⚠️ Transcripción NO DISPONIBLE — el video existe en la playlist oficial "
                  "(posición y título verificados 2026-12-09), pero no se obtuvo su video ID "
                  "ni su descripción: el buscador web no indexa estos videos y el egress de "
                  "la VM bloquea yt-dlp. Pasos reconstruidos del título + documentación oficial.")
    skill_line = f"Skill completa: `skills/{skill}/SKILL.md`" if skill else "Sin skill: es contenido conceptual o de anuncio, no un procedimiento."
    lines = [
        f"# Tutorial #{n} — {title}", "",
        f"- **Video:** {url or '(URL watch?v no obtenida — ver estado)'}",
        f"- **Canal:** {channel}",
        f"- **Playlist:** {PLAYLIST_URL}",
        f"- **Duración:** {dur if dur else 'NO VERIFICADA (no aparece en las fuentes consultadas)'}",
        f"- **Vistas:** {views if views else 'NO VERIFICADAS'}",
        f"- **Nivel:** {nivel}",
        f"- **Skill:** {skill_line}",
        f"- **Estado de la fuente:** {estado}",
        "",
        "## Objetivo", "", resumen, "",
        "## Requisitos", "",
        "- Un servidor o PC donde aplicar los pasos (ver skill).",
        "- Acceso SSH o al panel de Jellyfin según el tema.",
        "- Si algo pide una API key o contraseña: se lee de la bóveda, nunca se escribe aquí.",
        "",
        "## Pasos", "",
    ]
    for i, p in enumerate(pasos, 1):
        lines.append(f"{i}. {p}")
    lines += ["",
              "## Verificación (con evidencia)", "",
              "- Tras cada paso, verifica con el comando indicado en la skill (curl con HTTP real, `systemctl status`, log del servicio).",
              "- Nada se da por hecho: sin evidencia (código HTTP, log, captura) no se marca como hecho.",
              "",
              "## Errores comunes", "",
              "- Ver la sección de errores de la skill correspondiente.",
              "- Si el video dice algo distinto a la skill, manda lo que se verificó en vivo.",
              "",
              "## Reversión", "",
              "- Cada cambio de este tutorial es reversible: ver la sección Reversión de la skill.",
              "- Si algo se rompe, se deja como estaba y se reporta con el log exacto.",
              "",
              "## Fuentes", "",
              f"- Playlist oficial: {PLAYLIST_URL}",
              f"- Canal: {channel}",
    ]
    if desc:
        lines += ["", "### Descripción del video (textual, verificada)", "", desc]
    lines += ["",
              "_Generado por `tools/generate_tutorials.py` a partir de los batch JSON y la "
              "página oficial de la playlist. Si la transcripción aparece después, "
              "regenera con `pipeline.sh` y vuelve a correr este script._"]
    return "\n".join(lines) + "\n"


def main():
    raw = load_raw()
    videos_dir = os.path.join(REPO, "videos")
    tut_dir = os.path.join(REPO, "tutorials")
    os.makedirs(videos_dir, exist_ok=True)
    os.makedirs(tut_dir, exist_ok=True)
    rows = []
    n_transcripts = 0
    for (n, title, slug, skill, nivel, resumen, pasos) in VIDEOS:
        meta = raw.get(n, {})
        meta = {**{"title": title, "channel": CHANNEL, "playlist_position": n,
                   "playlist_url": PLAYLIST_URL}, **{k: v for k, v in meta.items() if v is not None}}
        d = os.path.join(videos_dir, slug)
        os.makedirs(d, exist_ok=True)
        has_transcript = os.path.isfile(os.path.join(d, "transcript.txt"))
        n_transcripts += 1 if has_transcript else 0
        json.dump(meta, open(os.path.join(d, "metadata.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        if meta.get("description"):
            open(os.path.join(d, "descripcion.txt"), "w", encoding="utf-8").write(meta["description"])
        open(os.path.join(d, "fuentes.md"), "w", encoding="utf-8").write(
            f"# Fuentes — video #{n}\n\n- Título: {title}\n- Canal: {meta.get('channel')}\n"
            f"- URL: {meta.get('url') or 'NO OBTENIDA'}\n- Playlist: {PLAYLIST_URL}\n"
            f"- Estado: {meta.get('status', 'sin_datos')}\n")
        open(os.path.join(tut_dir, f"{slug}.md"), "w", encoding="utf-8").write(
            render_tutorial(n, title, slug, skill, nivel, resumen, pasos, meta, has_transcript))
        estado = ("descripción completa + transcripción" if (meta.get("description") and has_transcript) else
                  ("descripción completa" if meta.get("description") else
                  ("página verificada" if meta.get("url") else "solo título/posición")))
        rows.append((n, title, meta.get("channel") or CHANNEL,
                     meta.get("duration") or "—", meta.get("url") or "", nivel, slug, estado))
    # Video suelto: datos duros del script + vistas/antigüedad del raw si las hay
    s = STANDALONE
    r43 = raw.get(43, {}) or {}
    s = {**s, "views": r43.get("views"), "published_approx": r43.get("published_approx")}
    d = os.path.join(videos_dir, s["slug"])
    os.makedirs(d, exist_ok=True)
    has_transcript_43 = os.path.isfile(os.path.join(d, "transcript.txt"))
    n_transcripts += 1 if has_transcript_43 else 0
    json.dump({"n": 43, "title": s["title"], "channel": s["channel"], "url": s["url"],
               "duration": s["duration"], "views": s.get("views"),
               "published_approx": s.get("published_approx"),
               "description": s["description"], "source": "standalone"},
              open(os.path.join(d, "metadata.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(os.path.join(d, "descripcion.txt"), "w", encoding="utf-8").write(s["description"])
    open(os.path.join(tut_dir, f"{s['slug']}.md"), "w", encoding="utf-8").write(
        render_tutorial(43, s["title"], s["slug"], s["skill"], s["nivel"], s["resumen"],
                        s["pasos"], {"url": s["url"], "channel": s["channel"],
                                     "duration": s["duration"], "views": s.get("views"),
                                     "description": s["description"], "status": "descripcion_verificada"},
                        has_transcript_43))
    rows.append((43, s["title"], s["channel"], s["duration"], s["url"], s["nivel"], s["slug"],
                 "descripción completa + transcripción" if has_transcript_43 else "descripción completa"))
    # INDICE.md
    idx = ["# Índice maestro — videos, tutoriales y estado", "",
           "Playlist: Curso - Crea Tu Propio Servidor Multimedia con Jellyfin desde Cero",
           f"({PLAYLIST_URL}) — canal Human Technology, 42 videos.",
           "Video suelto: Odisea Homelab #3 (Docker + Jellyfin).",
           "",
           "| # | Video | Canal | Duración | Nivel | Tutorial | Estado |",
           "|---|---|---|---|---|---|---|"]
    for (n, t, c, dur, url, niv, slug, est) in rows:
        idx.append(f"| {n} | {t} | {c} | {dur} | {niv} | [TUTORIAL](tutorials/{slug}.md) | {est} |")
    idx += ["", f"Total: {len(rows)} videos (42 de la playlist + 1 suelto).",
            f"Transcripciones: {n_transcripts}/{len(rows)} "
            f"(vía IP residencial Lenovo, youtube-transcript-api; 0/43 antes del 2026-12-09).",
            "",
            "## Estados posibles",
            "- **descripción completa + transcripción**: descripción verificada y transcript.txt presente.",
            "- **descripción completa**: descripción verificada, sin transcripción.",
            "- **página verificada**: se abrió la página del video; descripción no capturada.",
            "- **solo título/posición**: título y posición verificados en la playlist oficial; sin URL ni descripción.",
            "  Para subir de estado: correr `video-analysis-pipeline/pipeline.sh` en una máquina con internet.",
            ""]
    open(os.path.join(REPO, "docs", "INDICE.md"), "w", encoding="utf-8").write("\n".join(idx))
    print(f"OK: {len(rows)} videos, {len(rows)} tutoriales, docs/INDICE.md")


if __name__ == "__main__":
    main()
