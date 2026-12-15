# Radarr y Sonarr sí bajan en español (Compucenter33)

Tutorial desde transcript completo (426 segmentos, `videos/45-compucenter33-radarr-sonarr-espanol/`), video `_oAH7aspsTw`.

## Idea central
Las películas bajan solo en inglés por el perfil de idioma/calidad de Radarr (y Sonarr para series). Configurando idioma preferido español en perfiles y formatos personalizados, las descargas salen en español y Jellyfin queda autoconfigurado al importar.

## Pasos (del video)
1. En Radarr: Settings → Profiles, idioma español en el perfil usado por las películas.
2. Repetir en Sonarr para series.
3. Custom Formats: preferir releases con audio español/latino, penalizar solo-inglés.
4. Re-buscar películas ya importadas en inglés para reemplazarlas.
5. Verificar en Jellyfin que la pista por defecto es español.

## Conexión ecosistema
Stack *arr en HP One (prowlarr/sonarr/radarr/qbittorrent), español latino por defecto en CiverPlay, cola de calidad. Sin indexers para copias no autorizadas: solo biblioteca propia/fuentes legítimas.
