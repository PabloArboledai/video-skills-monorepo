# Implementación probada en vivo — 2026-12-15 14:48 MST

Orden Rubén: implementar todo, no solo catalogar. Evidencia de esta tanda:

| Qué | Prueba real | Resultado |
|---|---|---|
| Docs absorbidos | `absorber-docs.py` ×30 | 70→**100/100** |
| Skills nuevas | media-naming, metadata-nfo, server-ops + sync custom-skills | 32→**35** repo |
| Tutoriales | 56-58 desde absorbidos 70-99 | 55→**58** |
| Tool naming-check | fixture bueno exit 0, malo exit 1 | 🟢 |
| MCP catálogo | tools/call resumen+buscar | total 301, búsqueda netflix OK |
| MCP ×4 | tools/list video-analysis, jellyfin, jellyfin-docs, jellyfin-catalogo | 🟢 |
| presets.py estado | en Lenovo contra 127.0.0.1:8096 (fix stdout utf8 cp1252) | 🟢 tema Disney tiles + splash |
| presets dry-run | aplicar ultrachromic sin escribir | 🟢 payload correcto |
| consultar.py resumen | catálogo 301, JF12 38, manifests 15 | 🟢 |
| Tools shell | bash -n ×6 + py_compile ×3 | 🟢 |

Pushes con recibo: `34e95e2` (docs/skills), `7f61bd8` (README conteos),
`5a886a7` (presets utf8). GitHub contiene HEAD local en cada uno.

Pendiente de esta tanda: verificación clones 290/290 y tanda3 transcripts
(hijo en curso, rotación nodos con enfriamiento).
