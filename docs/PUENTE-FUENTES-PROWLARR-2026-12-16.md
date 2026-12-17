# Puente Fuentes / Indexers → Prowlarr → Radarr/Sonarr (2026-12-16)

Conexión automática de la plataforma Fuentes / Indexers con el stack *arr,
verificada en vivo en HP One.

## Cómo quedó conectado

| Pieza | Estado |
|---|---|
| Puente Torznab `tools/puente-fuentes.py` :18797 | vivo, watchdog cron 10 min + @reboot |
| URL indexer | `http://192.168.1.134:18797/` (LAN alcanzable; antes 172.25.0.1 abría negro al clic) |
| Landing `/` | página Fuentes / Indexers con enlaces caps/estado/panel |
| Prowlarr indexer id 4 | **Fuentes / Indexers**, Movies+TV, renombrado HTTP 202 |
| Sync Prowlarr → apps | comando ApplicationIndexerSync HTTP 201 |
| Radarr indexers | Fuentes / Indexers, YTS (Prowlarr) |
| Sonarr indexers | Fuentes / Indexers, LimeTorrents (Prowlarr) |
| Búsqueda prueba Prowlarr `Night` | HTTP 200, **26 resultados** (Night of the Living Dead 1968, He Walked By Night 1948…) |
| Audio español | feed marca `language=Spanish` + sufijo SPANISH y ordena español primero; marcas de `idioma-inventario.json` y `language` de archive.org |
| Seerr | pedidos llegan a Radarr/Sonarr, que buscan en este indexer |

## Feed

- `GET /torznab/api?t=caps|search|movie|tvsearch&q=...&cat=2000,5000`
- Backends: inventario local (149 películas dominio público), archive.org en
  vivo (feature_films/prelinger/classic_tv), catálogo Fuentes de referencia.
- Enclosure = torrent oficial de archive.org del ítem.
- Sin indexers de copias no autorizadas agregados por agentes; los que Rubén
  puso manualmente quedan intactos.

## Verificación repetible

En HP One: `python3 ~/civerplay-fuentes/tools/puente-verificar.py Night`
(renombra, corrige baseUrl a LAN, sincroniza, busca; claves por ruta, nunca impresas).

## Evidencia

- `docs/evidencia-fuentes-2026-12-16/prowlarr-indexers.png` — Prowlarr con
  «Fuentes / Indexers» habilitado, Movies+TV.
- `docs/evidencia-fuentes-2026-12-16/puente-landing.png` — clic a la URL LAN
  abre la landing, no negro.
