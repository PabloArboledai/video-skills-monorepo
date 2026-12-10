# Prueba en vivo — `/swagger/v1/swagger.json` (spec OpenAPI) — 2026-12-10 06:22 MST

- **Job:** jellyfin-docs-tester-b (cada minuto, un endpoint sin probar)
- **Vía:** fleet-1 (`mesh.py ssh fleet-1`, solo lectura, GET). 1.er intento OK
  (sin reintento de ruta; ~1,4 s total en esta VM).
- **Endpoint:** `GET https://civerplay.inea.mx/swagger/v1/swagger.json`
- **Resultado:** HTTP **404**, **0,26 s**, **0 B**, sin content-type.
- **Evidencia en fleet-1:** `~/jfprobe-swagger-v1/swagger-v1.json`
  (0 B, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
  = hash del archivo vacío), `ls -l` 2026-12-10 06:22:22 MST.
- **Conclusión:** el spec OpenAPI NO está expuesto en `/swagger/v1/swagger.json`
  en CiverPlay (Jellyfin Server 12.4.0). Ya descartados: `/api-docs/swagger.json`
  (404, fase 1), `/swagger/index.html` (404, 23:45 MST). Swagger no se sirve en
  producción por ninguna de las tres rutas canónicas; la documentación de la API
  debe consultarse desde el repo upstream (jellyfin/jellyfin, `Jellyfin.Api/`),
  no desde el servidor vivo.
- **No se escribió nada en el Jellyfin vivo.** Solo GET público, sin auth.
