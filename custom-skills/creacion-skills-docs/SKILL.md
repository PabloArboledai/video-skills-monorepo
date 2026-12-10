---
name: creacion-skills-docs
description: "Crear skills y tutoriales desde documentación oficial: leer la documentación oficial por trozos, convertirla en una skill reutilizable con pasos verificables y un tutorial, probar la herramienta en vivo y publicarla en custom-skills con push con recibo. Use cuando hay que documentar un producto o servicio nuevo como skill reutilizable."
---

# Crear skills y tutoriales desde docs oficiales

## Objetivo

Convertir la documentación oficial de un producto o servicio en una
skill reutilizable (`~/workspace/custom-skills/<slug>/` con SKILL.md
+ skill.yaml), acompañada de un tutorial y, cuando aplique, de una
herramienta (tool) probada en vivo. La skill resultante debe permitir
que otro agente use el producto sin volver a leer la documentación
completa.

Evidencia base: agente video-skills (ciclo de 30 min), activo
2026-12-09 15:12–23:45 MST y 2026-12-10 00:23/00:50 MST, repo
`video-skills-monorepo`, commits `abe2a6e`, `ccd5a9d`, `4b4ecf5`,
`af93030`, `effcb04`: skills jellyfin-server-configuration,
hardware-selection y migrate-server + tools, creadas 2026-12-09
16:18–20:01 MST; tutorial #44 Kaggle GPU/TPU + skill, commit
`8e9668a`. Pruebas Jellyfin 113/113 = 100% con 44 probes en vivo
(2026-12-09, commit `20b4051`). Push por fleet-1 fallido con SIGTERM
a 7/43 trozos, reintentado por fleet-5 con recibo (commit `81246b3`).
Skill relacionada: `jellyfin-docs-search` solo busca en docs locales
— esta skill cubre crear la skill y el tutorial, que no tenía skill.

## Cuándo usarla

- Hay que documentar un producto o servicio nuevo (Jellyfin, Kaggle,
  un proveedor de IA…) como skill reutilizable.
- La documentación oficial existe pero ningún agente la ha convertido
  en pasos verificables.
- Un tutorial en video o texto necesita su skill compañera.
- El ciclo de video-skills (cada 30 min) pide una skill nueva.

## Pasos exactos

### 1. Leer la documentación oficial por trozos

- Absorber la documentación oficial por trozos (no de una sola
  lectura: los docs grandes se parten en trozos manejables; el
  push fallido 2026-12-09 fue a 7/43 trozos, lo que muestra el
  orden de magnitud).
- Fuentes: el sitio oficial de docs del producto. Si el sitio no
  responde o el contenido no está, se anota la fuente exacta y se
  usa una copia local verificada si existe (ver skill
  `jellyfin-docs-search` para docs locales de Jellyfin).
- Anotar por trozo: qué cubre, qué comandos/endpoints describe,
  qué versiones menciona. No copiar texto entero: extraer pasos
  accionables.

### 2. Definir el slug y el alcance de la skill

- Slug en minúsculas con guiones, descriptivo del producto y la
  tarea: `jellyfin-server-configuration`, `hardware-selection`,
  `migrate-server`, `kaggle-gpu-tpu-gratis`.
- Alcance en una frase: qué hace la skill y cuándo usarla. Esa frase
  va en la descripción del `skill.yaml` y en el frontmatter del
  SKILL.md.
- Verificar que no existe ya una skill que cubra lo mismo:
  `ls ~/workspace/custom-skills/` y leer la descripción de la
  candidata. Si hay solape parcial, ampliar la existente solo si es
  claramente el mismo tema; si no, crear una nueva.

### 3. Escribir la SKILL.md

Estructura obligatoria (misma que esta skill):

- **Objetivo**: qué logra la skill, con evidencia base (agente,
  fecha, archivo o commit donde se verificó).
- **Cuándo usarla**: situaciones concretas.
- **Pasos exactos**: comandos reales, copiables, con sus parámetros.
  Cada paso debe ser verificable: decir cómo se comprueba que
  funcionó (salida esperada, código HTTP, archivo resultante).
- **Qué NO hacer**: prohibiciones concretas del producto y del
  ecosistema (nunca valores secretos, nunca tocar CiverCode, etc.).
- **Evidencia esperada**: qué debe entregar el agente que usa la
  skill (informe, captura, commit, verificación en vivo).

Reglas de contenido:

- Español, directo, sin relleno.
- Comandos reales, no pseudo-código ni huecos con "tu código aquí".
- Sin valores secretos, sin credenciales en claro, sin rutas con
  secretos. Solo nombres de variables y rutas de archivos.
- Citar la fuente oficial (URL o documento) de cada afirmación
  técnica no trivial.

### 4. Escribir el skill.yaml

Formato igual a `kaggle-controls/skill.yaml`:

```yaml
name: "<slug>"
title: "<Título legible>"
description: "<Qué hace y cuándo usarla, en una o dos frases>"
category: "Work and knowledge"
include_in_prompt: true
```

El `name` del yaml y el del frontmatter del SKILL.md deben coincidir
con el nombre del directorio.

### 5. Crear el tutorial (cuando aplique)

- Tutorial en el repo que corresponda (ejemplo verificado:
  `video-skills-monorepo`, tutorial #44 Kaggle GPU/TPU, commit
  `8e9668a`).
- El tutorial sigue los mismos pasos que la skill, con capturas o
  salidas reales de cada paso.
- Si el tutorial es en video, el guion se basa en la skill y se
  verifica cada paso antes de grabar.

### 6. Probar la herramienta / los pasos en vivo

- Nada se da por verificado sin evidencia real: cada comando y
  endpoint de la skill se prueba en vivo (curl con HTTP real,
  puerto, proceso, log o captura).
- Ejemplo verificado: pruebas Jellyfin 113/113 = 100% con 44 probes
  en vivo (2026-12-09); probe Jellyfin `/swagger/index.html` 404 en
  0,26 s (2026-12-09 23:45 MST, commit `effcb04`) — un 404 real es
  una respuesta real, no un error de prueba: se registra como tal.
- Si un paso no se puede probar en vivo (servicio caído, licencia
  que solo Rubén puede aceptar), se marca NO VERIFICADO con el
  motivo, no se inventa el resultado.
- Si la skill incluye un tool (script o CLI), el tool se prueba con
  sus tests (ejemplo: suite de tests del MCP, sin red y sin
  secretos) y se anota el resultado.

### 7. Publicar: commit + push con recibo

- La skill vive en `~/workspace/custom-skills/<slug>/` (SKILL.md +
  skill.yaml) y, cuando aplique, el tutorial y el tool en su repo.
- Commit + push con recibo verificado en origin (`git ls-remote` /
  merge-base). Un "Push OK" en un log no es prueba.
- Si el push por la ruta habitual falla (ejemplo verificado: push
  por fleet-1 fallido con SIGTERM a 7/43 trozos, 2026-12-09),
  reintentar por fleet alterno (fleet-5, commit `81246b3` con
  recibo). No dar el push por perdido al primer fallo.
- Nunca commitear valores secretos: escaneo de secretos antes de
  commitear; nunca URL con userinfo (usuario:contraseña antes del
  host).

## Qué NO hacer

- **Nunca** escribir una skill sin probar sus pasos en vivo: una
  skill no probada es un borrador, no una skill.
- **Nunca** copiar texto entero de la documentación oficial: extraer
  pasos accionables y citar la fuente.
- **Nunca** inventar el resultado de un paso no verificado: se marca
  NO VERIFICADO con el motivo.
- **Nunca** duplicar una skill existente: verificar antes con
  `ls ~/workspace/custom-skills/` y leer la candidata.
- **Nunca** poner valores secretos, credenciales en claro ni rutas
  con secretos en la skill, el tutorial ni el tool.
- **Nunca** dar un push por hecho por el log: solo con recibo
  verificado en origin; si falla, reintentar por fleet alterno.
- **Nunca** tocar configuraciones de CiverCode en ningún servidor.
- **Nunca** guardar trabajo en `/tmp`: todo en `~/workspace/`.

## Evidencia esperada

- `~/workspace/custom-skills/<slug>/SKILL.md` + `skill.yaml` con
  name coincidente y descripción en el yaml.
- Tutorial (cuando aplique) en su repo, con salidas reales.
- Pruebas en vivo de cada paso: salidas, códigos HTTP, nº de
  probes y resultado (ejemplo: 113/113).
- Commit + push con recibo verificado (`git ls-remote` == HEAD).
- Pasos no verificados: listados como NO VERIFICADO con motivo.
