---
name: xbox360-iso-god
description: "Xbox 360 ISO a GOD: descargar el ISO con resume y verificación, convertir a formato GOD, verificar el GOD resultante e instalarlo en el disco Hitachi de 500 GB, y servirlo por DLNA/Jellyfin. Use cuando hay que llenar el disco de la Xbox 360 con juegos comerciales."
---

# Xbox 360: ISO → GOD

## Objetivo

Llenar el disco Hitachi de 500 GB de la Xbox 360 con juegos
comerciales, pasando por el pipeline completo: descarga del ISO con
resume, verificación de tamaño y MD5, conversión a formato GOD,
verificación del GOD e instalación en el disco. Cada juego queda
registrado con su estado (descargando / verificado / convertido /
instalado) y su evidencia.

Evidencia base: coordinador Xbox 360 P2 (un agente por juego/grupo),
oleada 1 en curso 2026-12-09 21:59 MST, informe
`~/workspace/.reports/xbox360-p2-comerciales-2026-12-09.md`: PES 2016
GOD en 6 partes completado; Gears of War: Judgment 94,7% con aria2c
x16 (PID 9760), Gears 1 y 2 completos y verificados. Agente KOF resto
`f84e24ae`, vivo 2026-12-09 19:34 MST (PID 25388 en Lenovo), informe
`~/workspace/.reports/xbox360-kof-resto-relanzado-2026-12-09.md`.
Repo: `xbox360-laboratorio` (commit `6f15239`: informes, Tienda-Grande
139 títulos, Hitachi). Skill relacionada: `jellyfin-dlna-xbox` cubre
solo DLNA — esta skill cubre el pipeline ISO→GOD, que no tenía skill.

## Cuándo usarla

- Hay que descargar y convertir un juego comercial de Xbox 360 para
  el disco Hitachi de 500 GB.
- Una descarga quedó a medias y hay que retomarla con resume.
- Un GOD no verifica o un ISO trae MD5 distinto y hay que decidir si
  se descarta o se reintenta.
- Se prepara una oleada nueva (P2, P3…) con varios juegos en
  paralelo, un agente por juego o grupo.

## Pasos exactos

### 1. Elegir el juego y su fuente

- El juego se identifica por título + región + formato esperado
  (ISO de Xbox 360, no de otra consola).
- Anotar en el informe de la oleada: título, fuente de descarga,
  tamaño esperado y MD5 esperado (si la fuente lo publica). Sin
  tamaño/MD5 esperado no se puede verificar después.
- Si la fuente no publica MD5, se anota "sin MD5 de origen" y la
  verificación se hace por tamaño + extracción de prueba (paso 3).

### 2. Descargar con resume (aria2c x16)

```bash
aria2c -x16 -s16 -c --file-allocation=none \
  -d <DIR_DESTINO> -o <ARCHIVO> "<URL>"
```

- `-c` es obligatorio: retoma la descarga si se corta, sin empezar
  de cero. Ejemplo verificado: Gears of War: Judgment al 94,7% con
  aria2c x16 (PID 9760), retomable.
- Descargar en partes si el juego viene en varios archivos (ejemplo
  verificado: PES 2016 GOD en 6 partes).
- Medir el progreso: porcentaje, velocidad y tiempo restante; el
  informe de la oleada se actualiza con el porcentaje real, no con
  estimaciones.
- Si la descarga se corta por caída de la malla (verificado
  2026-12-09 ~18:18 MST: mesh colapsada, backend GODSend `:18086`
  vivo 18:17): no se reintenta en bucle; se espera a que la ruta
  vuelva y se retoma con `-c`.

### 3. Verificar el ISO descargado

```bash
ls -lh <ARCHIVO>          # tamaño real vs esperado
md5sum <ARCHIVO>          # MD5 real vs esperado
```

- Tamaño y MD5 deben coincidir con lo esperado. Si el MD5 es
  distinto, el archivo NO se convierte: se anota el MD5 real y se
  decide (re-descargar o descartar).
- Casos reales (2026-12-09): KOF 98 con MD5 distinto y sin cabecera
  PK (archivo corrupto o no es el ISO esperado) — descartado, no
  convertido. KOF XIII de PS3 (BLES-01409) — descartado: es de otra
  consola, no de Xbox 360.
- Verificación extra: si el ISO es un archivo comprimido (7z/zip),
  extraer y comprobar que la extracción no da error:

```bash
7z x <ARCHIVO> -o<DIR>
7z t <ARCHIVO>   # test de integridad
```

### 4. Convertir ISO → GOD

- Conversión por el backend iso2god disponible en el laboratorio
  (ver el repo `xbox360-laboratorio` y el informe de la oleada P2
  para el backend vigente; no inventar la ruta del conversor si
  cambió — leer el informe más reciente de la oleada).
- La conversión se hace sobre el ISO ya verificado (paso 3), nunca
  sobre un ISO sin verificar.
- Anotar: hora de inicio, hora de fin, tamaño del GOD resultante.

### 5. Verificar el GOD resultante

- Comprobar que la estructura GOD está completa (carpeta con el
  contenido esperado, sin archivos a cero bytes).
- Comprobar el tamaño total del GOD contra el tamaño esperado del
  juego.
- Ejemplo verificado: PES 2016 GOD en 6 partes completado y
  verificado; Gears 1 y 2 completos y verificados (2026-12-09).
- Un GOD sin verificar NO se instala en el Hitachi.

### 6. Instalar en el Hitachi de 500 GB

- Copiar el GOD verificado al disco Hitachi, en la ruta de juegos
  establecida.
- Verificar espacio libre antes de copiar (`df -h` en el Hitachi):
  no instalar si no cabe completo.
- Tras la copia, verificar tamaño (y hash si el medio lo permite)
  en destino = origen antes de dar el juego por instalado.
- Actualizar el inventario de la Tienda-Grande (139 títulos) con el
  juego instalado y su estado.

### 7. Servir por DLNA / Jellyfin (opcional)

- Para servir el juego por DLNA o verlo en Jellyfin, usar la skill
  `jellyfin-dlna-xbox` (DLNA + Xbox 360). Esta skill termina en la
  instalación verificada en el Hitachi.

### 8. Registrar en el informe de la oleada

Informe en `~/workspace/.reports/xbox360-<OLEADA>-<FECHA>.md` con,
por juego: título, estado (descargando % / verificado / convertido /
instalado / descartado), tamaño, MD5 real vs esperado, y motivo si
se descartó. Los agentes de una oleada trabajan un juego o grupo
cada uno, en paralelo, sin pisarse (un agente = un juego).

## Qué NO hacer

- **Nunca** convertir un ISO sin verificar tamaño y MD5 antes.
- **Nunca** instalar en el Hitachi un GOD sin verificar.
- **Nunca** convertir ni instalar un juego de otra consola (PS3,
  etc.): verificar la plataforma antes de descargar.
- **Nunca** reintentar una descarga en bucle si la malla cayó:
  esperar a la ruta y retomar con `-c`.
- **Nunca** descargar sin `-c`: una descarga cortada sin resume
  se pierde entera.
- **Nunca** dar un juego por instalado sin verificar tamaño en
  destino = origen.
- **Nunca** dos agentes sobre el mismo juego a la vez: un agente =
  un juego o grupo.
- **Nunca** borrar el ISO original hasta que el GOD esté verificado
  e instalado.

## Evidencia esperada

- Informe de la oleada `~/workspace/.reports/xbox360-<OLEADA>-<FECHA>.md`
  con el estado de cada juego, porcentajes reales, MD5 real vs
  esperado y descartes con motivo.
- Por juego instalado: ISO verificado (tamaño + MD5), GOD verificado,
  copia en Hitachi verificada (tamaño destino = origen).
- Inventario Tienda-Grande actualizado con el juego instalado.
