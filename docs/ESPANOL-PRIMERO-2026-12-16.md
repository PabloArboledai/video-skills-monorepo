# Español primero — audio español obligatorio (2026-12-16)

Reclamo Rubén: la película del pipeline (Night of the Living Dead) está
en inglés y eso es inaceptable. Regla nueva, en pipeline, inventario y UI:

> **Audio en español obligatorio y prioritario. Sin audio en español un
> título NO se marca listo. Los subtítulos en español son apoyo, no
> sustituyen el audio.**

## Estado honesto del título reclamado

| Pieza | Estado medido |
|---|---|
| Night of the Living Dead (1968) en disco | audio inglés, **NO LISTO** |
| Versión doblada en Archive.org | existe (`language=spa`) pero **sin licencia verificable del doblaje** (`licenseurl` vacío): no se baja como dominio público |
| Subtítulos español OpenSubtitles | 29 candidatos es (API oficial, llave por ruta); se descarga el mejor a `.es.srt` junto al video |
| Bazarr | estaba caído 12 días (exit 137) y sin configurar; se levanta como `civerplay-bazarr` con mounts `/movies` `/series` |
| Ozzie & Harriet S04E13 | audio inglés, **NO LISTO** |

## Dónde vive la regla

- `tools/pipeline-legitimo.py`: cada ítem lleva `audio_idioma`,
  `audio_espanol`, `subtitulos_espanol`, `listo`; estado
  `NO LISTO: sin audio en español` aunque el play funcione.
- `tools/espanol-primero.py`: `estado|subtitulos-es|bazarr|marcar|todo`
  en HP One; marca NFO + `sources/idioma-inventario.json`.
- Caja Fuentes (`tools/fuentes-legitimas-caja.py`): inventario con
  `audio_idioma/audio_espanol/subtitulos_espanol/listo/estado_idioma`,
  banner en UI, conteos en `/api/estado`, prueba en `/api/tests`.

## API admin para agentes externos (Manus, sin acceso a servidores)

Token: cabecera `X-Admin-Token` (valor en HP One
`~/civerplay-fuentes/admin-token.txt`, 600, solo ruta). Swagger:
https://fuentes-hp.inea.mx/api/docs

- `GET /api/admin/diagnostico` — diagnóstico + tests + regla idioma
- `POST /api/admin/fuentes` `{urls:[...]}` — agregar fuentes en masa
- `GET /api/admin/inventario` — inventario con idioma/listo
- `POST /api/admin/inventario/idioma` `{titulo,audio_idioma,audio_espanol,subtitulos_espanol}`
- `POST /api/admin/solicitar` `{titulo,tipo,ano}` — registra solicitud
  con audio español obligatorio y devuelve enlace Seerr
- `GET /api/admin/solicitudes`
- Ya existían: `accion`, `auto-sanar`, `diseno`, `config`, `codigo`
  (GET|PUT, valida sintaxis + respaldo)
