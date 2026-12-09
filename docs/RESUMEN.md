# RESUMEN ejecutivo

## Qué enseña la playlist en conjunto

**"Curso - Crea Tu Propio Servidor Multimedia con Jellyfin desde Cero |
Paso a Paso"** — canal **Human Technology** (creador: José Sánchez),
42 videos. Es un curso completo, en orden, para montar un servidor
multimedia casero desde cero:

1. **Base (#1–#9):** qué es Jellyfin, por qué usarlo, hardware, USB
   booteable de Ubuntu Server, instalación, SSH, IP fija, restaurar el USB.
2. **Nube privada (#3, #10–#13, #17):** qué es Nextcloud, su base de datos,
   instalación y el error de contraseña al montar almacenamiento externo.
3. **Discos (#14–#20, #24, #42):** disco externo, formato, montaje,
   permisos, auto-montaje con fstab, segundo disco.
4. **Jellyfin (#21–#23):** backend/frontend, instalación del servidor,
   cliente web.
5. **Bibliotecas (#25–#30):** crear bibliotecas y organizar películas,
   sagas/trilogías, series y libros.
6. **Extras (#32–#41):** música, usuarios, plugins (guía + top 5),
   intros estilo Netflix, temas CSS, personalización, tareas programadas,
   teléfono y acceso remoto con Tailscale.
7. **Cierre (#31):** fin del curso y qué sigue en el canal.

## Qué enseña el video suelto

**"Crea tu propio SERVIDOR de películas en casa con DOCKER y JELLYFIN |
Odisea Homelab #3"** — canal **Hector Pulido**, 26 min. Jellyfin automatizado con Docker: contenedor,
CasaOS para gestionarlo con interfaz web, Docker Compose (gist de
HectorPulido) y servicios opcionales de descarga/organización automática
(trash-guides.info). Es la vía Docker del mismo objetivo que el curso
hace en instalación nativa.

## Video suelto 2: Kaggle GPU/TPU gratis (2026-12-09)

**"Free Cloud GPU & 330 GB RAM for AI (Step-by-Step Kaggle Tutorial)"** —
canal no consta en la descripción verificada. Kaggle gratis (Google): GPU
T4 x2 (32 GB) y TPU con 330 GB RAM desde el navegador; verificación por
teléfono; GPU vs TPU; 5 proyectos gratis (LLMs Qwen 2.5 Coder/Llama 3,
vídeo/imágenes, Whisper, voces, fine-tuning); 4 reglas para no malgastar
la cuota. Solo descripción verificada (sin transcripción: YouTube bloquea
la IP de fleet-1/AWS). Prueba del frente de análisis en
`docs/PRUEBA-FRENTE-ANALISIS-2026-12-09.md`.

## Cómo se conectan

| Vía | Instalación | Para quién |
|---|---|---|
| Curso (42 videos) | Nativa: Ubuntu Server + Jellyfin + Nextcloud | Servidor dedicado, control total |
| Video suelto | Docker + CasaOS | Cualquier PC, sin tocar el sistema |

Ambas terminan en lo mismo: Jellyfin sirviendo películas/series/música,
con bibliotecas organizadas, usuarios y acceso remoto. En **CiverPlay**
(Lenovo) Jellyfin ya corre nativo (12.4.0): la vía del curso es la que
aplica a nuestro servidor; la vía Docker queda documentada como
alternativa, sin migrar sin orden.

## Qué puede hacer ya un agente con esto

- **Montar** un servidor Jellyfin desde cero siguiendo `tutorials/` en orden.
- **Operar CiverPlay**: estado, re-escaneo y DLNA con `jellyfin/tools/`;
  MCP `jellyfin` (status, bibliotecas, búsqueda, refresh, usuarios, tareas).
- **Organizar** bibliotecas con las reglas de nombres de la skill
  `jellyfin-libraries-organize` y purgar lo no reproducible con
  `jellyfin-cleanup-unplayable`.
- **Personalizar** con CSS (skill `jellyfin-css-themes`) usando el kit
  aprobado (leoncito claqueta neón morada/azul).
- **Analizar** cualquier otro video/playlist con
  `video-analysis-pipeline/pipeline.sh` y convertirlo en tutorial + skill
  con `tools/generate_tutorials.py`.
- **Descargar** videos/audio y sacar transcripciones con yt-dlp y
  youtube-transcript-api (`yt-dlp-youtube/`).

## Estado de las fuentes (honesto)

- Títulos y posiciones de los 42 videos: **verificados** en la página
  oficial de la playlist (2026-12-09). Canal confirmado: Human Technology.
- Descripción completa: **1 de 43** (video #35, vía búsqueda web) + video
  suelto #43 (vía apertura directa).
- Transcripción completa: **0 de 43**. Causa: el egress directo desde
  terminal tiene timeout y el buscador web no indexa estos videos; sin
  video ID no hay transcripción ni descripción. Los tutoriales
  reconstruyen los pasos del título + documentación oficial y lo marcan
  como NO VERIFICADO contra transcripción. Pendiente: correr `pipeline.sh`
  en una máquina con internet (ahora hay puente vivo: fleet-1 por
  `mesh.py ssh`, ver `docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`) y regenerar
  (el generador ya está hecho).
- Duraciones: **1 de 43** verificada (#43: 26 min).

## Nuevo: documentación oficial Jellyfin + rebranding total (2026-12-09)

- **Docs oficiales completas en el repo:** `jellyfin-docs/` — 176 archivos
  organizados, 21/21 secciones, buscador local `search-docs.py` que
  responde en milisegundos sin navegador. El repo `jellyfin/jellyfin-docs`
  está archivado desde 2023-09; la fuente viva es `jellyfin/jellyfin.org`.
- **API documentada:** Branding, System, Library, Users, Plugins, Tasks,
  con curl y respuestas, más las rutas del código fuente donde vive el logo.
- **Rebranding:** la UI solo permite splash 16:9 + aviso legal y NO deja
  cambiar el logo oficial — pero el repo documenta cómo hacerlo igual por
  API/CSS/parcheo/proxy, con el kit CiverPlay v3 y reversión por capa.
  Verificado en vivo: CiverPlay 12.4.0 con Custom CSS vacío (0 B), el
  rebrand NO está aplicado todavía; los scripts están listos sin haberse
  ejecutado contra producción.
- **Plugins y skins:** 12 plugins y 7 temas verificados (licencias y
  manifests), con instalación y reversión para CiverPlay.
- **Auth Jellyfin 12:** `X-Emby-Token` da 401; ahora todo el repo usa
  `Authorization: MediaBrowser Token="<key>"`.
- **Repo ya en GitHub:** https://github.com/PabloArboledai/video-skills-monorepo
  (push por el puente fleet-1, con recibo verificado).
