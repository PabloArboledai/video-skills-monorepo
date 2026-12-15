---
name: jellyfin-server-configuration
description: "Cuando hay que saber dónde vive cada cosa en un Jellyfin o cambiar una ruta, una variable o un ajuste estático antes de arrancar. No confundir con los ajustes del Dashboard (runtime): esto es configur"
---

# jellyfin-server-configuration

## Cuándo usarla
Cuando hay que saber dónde vive cada cosa en un Jellyfin o cambiar una ruta, una variable o un ajuste estático antes de arrancar. No confundir con los ajustes del Dashboard (runtime): esto es configuración estática, previa al arranque.

## Fuente
`jellyfin-docs/general/administration/configuration.md` (upstream 9a73aca, 2026-12-07).

## Rutas (precedencia, de mayor a menor)
- **Data:** `--datadir` > `JELLYFIN_DATA_DIR` > Windows Tray `%ProgramData%\Jellyfin\Server` > Windows directo `%LocalAppData%\jellyfin` > `$XDG_DATA_HOME/jellyfin` > `$HOME/.local/share/jellyfin`. Windows también admite clave de registro `DataFolder` en `HKLM\SOFTWARE\WOW6432Node\Jellyfin\Server`.
- **Config:** `--configdir` > `JELLYFIN_CONFIG_DIR` > `<Data>/config` > `$XDG_CONFIG_HOME/jellyfin` > `$HOME/.config/jellyfin`.
- **Cache:** `--cachedir` > `JELLYFIN_CACHE_DIR` > `<Data>/cache` (Windows) > `$XDG_CACHE_HOME/jellyfin` > `$HOME/.cache/jellyfin`.
- **Web:** `--webdir` > `JELLYFIN_WEB_DIR` > `<binario>/jellyfin-web`. Solo si el servidor aloja el web client (`hostwebclient`).
- **Logs:** `--logdir` > `JELLYFIN_LOG_DIR` > `<Data>/log`.
- Ver CLI completa con `jellyfin --help`.

## Jerarquía de configuración (gana la última)
1. Defaults del código. 2. `logging.default.json` (no tocar, se sobrescribe en cada release). 3. `logging.json` (aquí van los cambios de logging; se recarga en caliente). 4. Variables de entorno con prefijo `JELLYFIN_` y `__` por `:` (ej. `JELLYFIN_HttpListenerHost__DefaultRedirectPath`). 5. Opciones CLI (máxima prioridad; `--nowebclient` pone `hostwebclient` en false).

## Opciones principales
`hostwebclient` (default True), `FFmpeg:probesize` (default `1G`), `FFmpeg:analyzeduration` (default `200M`), `PublishedServerUrl` (default según IP primaria, para Auto Discovery UDP).

## Base de datos (solo avanzados, con backup antes)
Default SQLite en `<Data>/jellyfin.db`. Desde 10.11 se afina con `database.xml` opcional en el directorio de config. Claves: `path`, `cacheSize` (negativo = KiB, `-262144` ≈ 256 MiB, por conexión), `lockingmode` (NORMAL), `journalsizelimit` (134217728), `tempstoremode` (2 = memoria), `syncmode` (1 = NORMAL), `pooling` (True), `command-timeout` (60). PRAGMA extra con prefijo `#PRAGMA:`. Un `cacheSize` mayor NO es recomendación general: subir en pasos y medir; si no se toca, SQLite usa su default.

## Fuentes
Las del servidor se usan para quemar subtítulos y portadas; las fallback (máx. 20 MB totales, woff2 recomendado) las precarga el web client para subtítulos ASS, sobre todo glifos CJK.
