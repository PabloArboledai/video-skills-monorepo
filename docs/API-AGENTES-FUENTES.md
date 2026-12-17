# Fuentes / Indexers — API para agentes

Plataforma: https://fuentes-hp.inea.mx · Swagger: https://fuentes-hp.inea.mx/api/docs · Ayuda CI/CD: https://fuentes-hp.inea.mx/ayuda-cicd

## Endpoints públicos (sin clave, CORS abierto)
- `GET /api/fuentes` · `?cat=peliculas|series-tv|imagenes|libros|revistas-periodicos|audio-musica|audiolibros|catalogo-mixto`
- `POST /api/fuentes` JSON `{"urls":["https://archive.org/"]}` — agregar en masa, sin lista blanca
- `GET /api/categorias` · `GET /api/estado` · `GET /api/inventario?q=`
- `GET /api/tests` — pruebas automatizadas del servidor
- `GET /api/openapi.json` · `GET /exportar.csv` · `GET /exportar.json`

## Admin (X-Admin-Token, token en HP One `~/civerplay-fuentes/admin-token.txt` 600)
- `POST /api/admin/accion` `{url, verbo: activar|desactivar|archivar|quitar}`
- `POST /api/admin/auto-sanar`
- `GET|PUT /api/admin/diseno` · `/api/admin/config` · `/api/admin/codigo` (valida sintaxis + respaldo)

## Ejemplos
```bash
curl https://fuentes-hp.inea.mx/api/tests
curl -X POST https://fuentes-hp.inea.mx/api/fuentes -H "Content-Type: application/json" -d '{"urls":["https://archive.org/"]}'
curl -X POST https://fuentes-hp.inea.mx/api/admin/auto-sanar -H "X-Admin-Token: $TOKEN"
```

## CLI / backend
```bash
python3 tools/fuentes-legitimas-caja.py diagnostico|verificar|auto-sanar|tests|exportar-csv
python3 tools/fuentes-legitimas-caja.py agregar lista.txt
python3 tools/fuentes-legitimas-caja.py servir --puerto 18798
```

## CI/CD y runbook
1. Editar en repo → `bash ci-local.sh` verde → commit + push con recibo.
2. Desplegar en HP One `~/civerplay-fuentes/` con respaldo previo; watchdog 2 min, auto-healing 15 min.
3. Verificar público 200 ×5, `/api/tests` ok, Swagger carga. Si falla, revertir al respaldo.
4. Revivir: `POST /api/admin/auto-sanar`; manual con clic nunca se toca.

## Admin ampliada para agentes externos (Manus, 2026-12-16)
Sin acceso a servidores, todo por API con `X-Admin-Token`:
- `GET /api/admin/diagnostico` — diagnóstico + tests + regla idioma
- `POST /api/admin/fuentes` `{"urls":[...]}` — fuentes en masa
- `GET /api/admin/inventario` — inventario con idioma y `listo`
- `POST /api/admin/inventario/idioma` `{"titulo":"...","audio_idioma":"es","audio_espanol":true,"subtitulos_espanol":true}`
- `POST /api/admin/solicitar` `{"titulo":"...","tipo":"pelicula","ano":1968}` — registra solicitud, devuelve enlace Seerr
- `GET /api/admin/solicitudes`

**Regla de idioma:** audio en español obligatorio y prioritario; sin
audio en español nada se marca listo. Subtítulos es = apoyo.
