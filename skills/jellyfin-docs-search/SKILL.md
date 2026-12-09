---
name: jellyfin-docs-search
description: "Buscar en la documentación local de Jellyfin (repo, skills, docs) sin navegador: qué doc habla de qué, con archivo y línea. Úsala antes de buscar en web o de preguntar cómo se hace algo en Jellyfin."
---

# Jellyfin: buscar en docs locales

Fuente: repo `video-skills-monorepo` (HEAD 943f759), 2026-12-09.
Herramienta: `tools/jellyfin-docs-search.sh` (grep sobre los docs del
repo, sin red). MCP: `jellyfin-docs` (`buscar-doc`, `leer-seccion`).

## Cuándo usarla
- Antes de buscar en web cómo se hace algo en Jellyfin: la respuesta
  puede estar ya en el repo (skills, docs, kit CiverPlay).
- Para localizar dónde vive una decisión (p. ej. "¿dónde quedó el
  rebrand?", "¿qué plugin hace intros?").
- Cuando el egress directo desde terminal tiene timeout: la búsqueda
  local no necesita red; la web sí se hace por `browser.search`.

## Pasos
1. Buscar:
   ```bash
   tools/jellyfin-docs-search.sh "intro skipper"
   tools/jellyfin-docs-search.sh --files "custom.css"
   tools/jellyfin-docs-search.sh --list-roots
   ```
2. Leer el archivo completo que devuelva el resultado (o la sección con
   el MCP `leer-seccion` / `leer-seccion` con archivo + encabezado).
3. Si no hay nada local, pasar a búsqueda web (`browser.search`) y, si
   la respuesta es duradera, documentarla en la skill que corresponda.

## Raíces buscadas (por defecto)
- `skills/`, `docs/`, `tutorials/`, `jellyfin/`, `jellyfin-docs/`,
  `jellyfin-plugins-skins/` y, si existe, el kit CiverPlay
  (`~/workspace/your_files/civerplay-jellyfin-kit/`, donde vive
  `custom.css`).
- Se excluye siempre `.git` (nunca se indexa ni se ejecuta nada de ahí)
  y `jellyfin-docs/upstream/` (copias prístinas de los docs oficiales:
  indexarlas duplicaría cada resultado; la copia organizada es
  `jellyfin-docs/general/`, `api/`, `legacy/`).

> Nota: la doc oficial SÍ tiene copia local verificada desde
> 2026-12-09: `jellyfin-docs/upstream/` (113 actuales + 63 legacy,
> `INDICE.md` completo) y la copia organizada en `jellyfin-docs/`.
> El buscador indexa la copia organizada, no `upstream/`.

## Verificación
```bash
tools/jellyfin-docs-search.sh --help        # ayuda
tools/jellyfin-docs-search.sh "CiverPlay"   # debe devolver el kit y las skills
```

## Errores comunes
- Sin resultados: probar menos palabras o un sinónimo ("skin" en vez de
  "tema"; "subtitle" en vez de "subtítulo"). El buscador es grep
  literal, no semántico.
- Resultado en un archivo viejo: mirar la fecha del archivo y
  contrastar con la skill vigente; el repo tiene historia y no todo
  está actualizado.

## Reversión
No aplica: es solo lectura, no cambia nada.
