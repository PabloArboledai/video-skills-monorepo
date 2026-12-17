# Fuentes: agrupación honesta por dominio raíz (2026-12-16)

Rubén detectó conteos inflados: el filtro de películas mostraba muchas
rutas y casi todas eran archive.org. Tenía razón: rutas de un mismo
dominio no son fuentes diferentes.

## Corrección
- `fuente_raiz(url)`: dominio registrable (archive.org/details/x y
  /details/y = 1 fuente, 2 rutas; loc.gov, wikimedia.org, bfi.org.uk…).
- `agrupar(fuentes)`: grupos por raíz con rutas/subcolecciones.
- Conteo honesto en UI/API: `fuentes_unicas`, `rutas_total`,
  `activas_unicas`; categorías cuentan fuentes únicas por tipo
  (`categorias_rutas` conserva el conteo de rutas).
- UI: una fila por fuente raíz, rutas dentro de "Ver rutas /
  subcolecciones" con acciones por ruta.
- `/api/fuentes` devuelve `grupos` + `fuentes`; `/api/tests` incluye
  prueba `agrupacion_raiz`.

## Fuentes nuevas reales (dominios distintos, verificadas desde HP One)
Lista en `sources/fuentes-nuevas-2026-12-16.txt`: 34 candidatas,
27 HTTP 200 nuevas + 4 alcanzables 403 (feedbooks, rawpixel, dp.la,
britishmuseum), 3 ya existían (nfb.ca, getty.edu, clevelandart.org).
Categorías: películas (Tubi, Pluto, Film Preservation), series-tv
(ARTE, RTVE Play, PBS), libros (ManyBooks, NDL India, PGDP,
Gutenberg Australia, EbooksGratuits, DOAB, OAPEN), imágenes
(Burst, StockSnap, Gratisography, Picjumbo, Kaboompics),
audio-música (Incompetech, Bensound, Audionautix, Chosic),
revistas (arXiv, Redalyc, SciELO, Dialnet), catálogo (Trove, DPLA).
