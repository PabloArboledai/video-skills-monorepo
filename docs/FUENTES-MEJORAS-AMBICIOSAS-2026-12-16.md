# Caja de fuentes — mejoras ambiciosas (fase real implementada 2026-12-16)

Enlace: https://fuentes-hp.inea.mx · Inventario: https://fuentes-hp.inea.mx/inventario

## Implementado y verificado en vivo

| Mejora | Evidencia |
|---|---|
| Auto-healing continuo | `auto-sanar`: re-verifica con 3 reintentos y reactiva toda fuente que responda; cron HP One cada 15 min |
| Manual manda | Desactivar/archivar con clic marca `manual=true`; auto-sanar nunca las toca |
| 403/429 = alcanzable | Europeana (403) reactivada: servidor vivo que limita bots, no caída |
| Todas contempladas | Open Beelden archivada en prueba reactivada (200); caídas quedan en reintento con contador de fallos |
| Sección Diagnóstico | En la página: en reintento, manuales, ítems inventario, botón «Auto-sanar ahora» |
| Exportar | `/exportar.csv`, `/exportar.json`, `/api/inventario` |
| Crawler Archive.org | `tools/crawler-archive.py`, API pública advancedsearch, colecciones prelinger/feature_films/opensource_movies, pausa 2 s, solo PD/CC0 |
| Base de datos inventario | `sources/catalogo-inventario.json`: **149 ítems** cosechados en HP One |
| Inventario visual + búsqueda | `/inventario?q=`, tabla título/año/colección/licencia |
| Solicitar en Seerr | Botón por ítem → búsqueda en Seerr con el título |
| HEAD para rastreadores | `do_HEAD`: público HEAD 200 ×3 y Google-Extended 200 (antes 501) |
| Crawler programado | Cron diario 04:17 HP One, 100 filas/colección |

## Ideas ambiciosas priorizadas (siguientes fases)

1. **Crawler multi-fuente**: NASA API, Wikimedia Commons API, Library of Congress API, Gutenberg/LibriVox feeds — mismo inventario, deduplicado por título+año.
2. **Catálogo gigante incremental**: paginación Archive.org por cursor, decenas de miles de ítems PD, índice de búsqueda local (SQLite FTS) servido en el módulo.
3. **Exportar a disco local**: botón «Descargar a CiverPlay» que usa el pipeline legítimo ya probado (descarga → importación → puente → escaneo → play).
4. **Integración stack**: pedidos Seerr que coincidan con inventario PD se resuelven solos; Radarr/Sonarr monitoreados se cruzan contra inventario antes de buscar fuera.
5. **Salud predictiva**: historial de latencia/fallos por fuente, gráfica, alerta solo si una fuente manual o crítica cae >24 h.
6. **Filtros por licencia/calidad/año/género** y colecciones curadas para la familia (clásicos, infantil PD, documentales).
7. **API para agentes**: MCP del inventario (buscar, solicitar, diagnosticar) para que cualquier agente consulte sin navegador.
8. **Espejo edge**: inventario JSON cacheado en Cloudflare para lectura mundial instantánea; escritura solo en HP One.

Reglas: solo fuentes legítimas/dominio público, respetar robots y rate-limits, nada se desactiva sin clic manual, todo reversible.
