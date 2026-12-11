# Temas mejorados CiverPlay (forks propios)

Orden Rubén 2026-12-11 11:55 MST: skins tipo Jellyflix y los temas
`@import` listos, con mejoras propias: más rápidos (medido), mejor UX,
original vs mejorado lado a lado para elegir.

- `construir.py`: descarga el CSS del tema, resuelve la cadena de
  `@import` en un solo archivo local (cero CDN), añade capa UX
  CiverPlay (foco visible TV/teclado, táctil 44px móvil, contraste,
  blur caro fuera en móvil, OSD grande). Licencia y atribución del
  autor original en la cabecera de cada `tema.css` y en `ORIGEN.md`.
- `comparar.py`: captura home desktop+mobile original vs mejorado y
  mide ms hasta tarjetas visibles (`tiempos.json`).
- `medicion.json`: peticiones y bytes de la cadena original vs el
  archivo mejorado.
- Sincronizar upstream: re-correr `construir.py`; la capa UX se
  reaplica sola al final.
- Aplicar el elegido: servir `tema.css` local desde Lenovo y poner
  su `@import` local (o el contenido) antes del bloque de marca con
  `jellyfin-personalizacion/presets.py`, snapshot y reversión.
- JellyFlix prayag17: roto desde 10.11 según catálogo; su fork aquí
  es el CSS empaquetado + capa UX, con captura como evidencia de cómo
  se ve en 12.4.0. No se instala a ciegas.
