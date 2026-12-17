# Frente 2 — Filtro Seerr: solo disponibles (2026-12-16)

https://jellyseerr-hp.inea.mx ya no descubre todo TMDB: su Descubrir y su
buscador muestran **solo títulos que están en nuestras Fuentes / Indexers**.

## Cómo quedó (sin parchear Seerr, reversible)

```
cloudflared jellyseerr-hp.inea.mx -> 127.0.0.1:5056  tools/seerr-filtro.py
                                  -> 127.0.0.1:5055  Seerr (intacto, Up 12 h)
LAN filtrada: http://192.168.1.134:5056   (directo :5055 = sin filtro, admin/reversión)
```

- `GET /api/v1/discover/*` y `/api/v1/search*` se responden solo con
  `sources/seerr-disponibles.json` (en HP One). Sin sesión: 401, igual que
  Seerr. Todo lo demás (login, detalle, solicitudes, admin) pasa tal cual.
- La lista se construye resolviendo en Seerr el inventario de Fuentes
  (colección `feature_films` de Internet Archive, dominio público),
  coincidencia exacta título+año ±2, deduplicado por TMDB id.
- Excluidos con motivo: `opensource_movies` 50 (basura/spam),
  `prelinger` 49 (cortos sin ficha), y `descubrir-espanol.json` completo
  (subidas de terceros con licencia falsa: Ant-Man/FNAF "dominio público").
- Orden: audio en español primero, luego popularidad TMDB.
- Watchdog cron `*/2` + `@reboot` en HP One (`seerr-filtro-watchdog`).

## Sync al agregar fuente

- `fuentes-legitimas-caja.registrar_sync()` (agregar/activar/desactivar/
  quitar/auto-sanar; `accion()` antes no sincronizaba, corregido) lanza
  `seerr-filtro.py sync` en segundo plano, con candado anti-avalancha y
  coalescencia si llegan varios a la vez.
- El proxy además vigila el mtime de `sync-estado.json`/`fuentes-legitimas.json`/
  `catalogo-inventario.json` y re-sincroniza solo; la lista se recarga por
  mtime sin reiniciar. Si archive.org se desactiva, la lista queda vacía.
- Prueba en vivo: POST agregar fuente 05:23:54 UTC → lista regenerada
  05:24:02 UTC con `motivo=fuentes` (8 s), sin tocar Seerr.

## Números honestos (2026-12-16 22:42 MST, HP One)

| | Antes (TMDB) | Ahora (filtrado) |
|---|---|---|
| Descubrir películas | 20.001 | **40 disponibles** |
| Descubrir series | 20.001 | **0** (no hay series en fuentes todavía) |
| Tendencias | 10.000 | 40 |
| Buscar "Vengadores Doomsday" | 2 | **0** |
| Buscar "House on Haunted Hill" | 8 | 1 (la de 1959, en fuentes) |

- Candidatos feature_films: 50 → resueltos 40, sin resolver 8
  (compilaciones/sin ficha exacta: Chaplin Festival, Reefer Madness…).
- **Audio en español: 0/40 → todos NO LISTO** según la regla de Rubén
  (sin audio en español no se marca listo; subtítulos no sustituyen).
  Están disponibles en la fuente, no "listos". Falta fuente con audio es
  verificable para que el Descubrir tenga títulos listos.
- Público verificado desde HP One: `/filtro-salud` ok 40, login 200,
  discover con cabecera `X-Seerr-Filtro: solo-disponibles`.
  Captura real: `docs/evidencia-seerr-filtro-2026-12-16/02-descubrir-peliculas-desktop.png`
  (Caligari, Juan Nadie, Luna nueva, Fantasma de la Ópera…).
- Aviso: Fuentes público (`/api/sync`) da timeout intermitente bajo carga
  de HP One (load 19–38, caja de un solo hilo ocupada con peticiones
  lentas); se recupera solo. El filtro Seerr es multihilo y responde.

## Reversión

En HP One: restaurar `/etc/cloudflared/config.yml.bak-seerr-filtro-20261216`
(o volver jellyseerr-hp a `:5055`), reiniciar `cloudflared` +
`docker restart plataformas-hp-cloudflared`, quitar cron `seerr-filtro`.
Respaldos: config cloudflared, caja `*.bak-seerr-filtro-20261216`,
crontab `~/civerplay-fuentes/crontab.bak-seerr-filtro-20261216`.

## Verificación repetible

```bash
python3 tools/seerr-filtro-test.py          # local, Seerr simulado
# en HP One:
python3 ~/civerplay-fuentes/tools/seerr-filtro.py verificar
curl https://jellyseerr-hp.inea.mx/filtro-estado
```

Evidencia completa: `docs/evidencia-seerr-filtro-2026-12-16/`.
