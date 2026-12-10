# Prueba en vivo — `/swagger/index.html` (Swagger UI) — 2026-12-09 23:45 MST

- **Job:** jellyfin-docs-tester-b (cada minuto, un endpoint sin probar)
- **Vía:** fleet-1 (`mesh.py ssh fleet-1`, solo lectura, GET). 1.er intento de
  ruta falló (directo rc=255 banner timeout, fallback mux rc=2 sin lan_ip);
  2.º intento OK a los ~33 s.
- **Endpoint:** `GET https://civerplay.inea.mx/swagger/index.html`
- **Resultado:** HTTP **404**, **0,26 s**, **0 B**, sin content-type.
- **Evidencia en fleet-1:** `~/jfprobe-swagger-20261209/swagger-index.html`
  (0 B, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
  = hash del archivo vacío), `ls -l` 2026-12-10 06:45 UTC (= 23:45 MST).
- **Conclusión:** la UI de Swagger NO está servida en `/swagger/index.html`
  en CiverPlay (Jellyfin Server 12.4.0). `/api-docs/swagger.json` ya había
  dado 404 en la fase 1 (15:22 MST). Queda por probar en otra pasada el
  spec OpenAPI en su ruta real de Jellyfin 10.9+ (candidata:
  `/swagger/v1/swagger.json`) o confirmar que el servidor no expone Swagger
  en producción.
- **No se escribió nada en el Jellyfin vivo.** Solo GET público, sin auth.
