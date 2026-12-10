# Tutorial 48 — Configuración del servidor Jellyfin (desde docs oficiales, no video)

Fuente: `jellyfin-docs/general/administration/configuration.md` (upstream 9a73aca). Estado: resumen fiel de la doc oficial. Cambiar rutas o DB en CiverPlay exige backup previo y ventana de mantenimiento; se marca NO VERIFICADO hasta hacerlo en staging.

## Objetivo
Saber dónde vive cada cosa y qué manda sobre qué, antes de tocar nada.

## Las 5 rutas
Data, config, cache, web y logs: cada una se fija por CLI (`--datadir`, `--configdir`, `--cachedir`, `--webdir`, `--logdir`), variable `JELLYFIN_*_DIR`, o default XDG/`$HOME`. La CLI gana siempre. Ver la real en vivo con `jellyfin --help` y Dashboard → Paths.

## Quién gana
Defaults del código < `logging.default.json` (no tocar) < `logging.json` (aquí sí, recarga en caliente) < variables `JELLYFIN_` < CLI. `--nowebclient` apaga el web client.

## Opciones que importan
`hostwebclient`, `FFmpeg:probesize` 1G, `FFmpeg:analyzeduration` 200M, `PublishedServerUrl` para Auto Discovery.

## Base de datos
SQLite en `<Data>/jellyfin.db`. Afinar solo con `database.xml` y backup antes; `cacheSize` se prueba en pasos y se mide, no se sube a ciegas. Un valor mal puesto puede corromper la DB.

## Verificación
Ningún cambio de ruta o DB sin: backup (tutorial 45), anotar valores actuales, y comprobar tras reinicio que el servidor arranca y las bibliotecas cuentan igual.
