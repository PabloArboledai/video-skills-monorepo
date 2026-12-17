# Fuentes = backend solo plataformas (2026-12-17)
Orden Rubén 06:11 MST: familia/amigos nunca acceden a Fuentes ni reproducen en externos; solo Seerr (pedir) y CiverPlay (ver).
- Quitado botón «Reproducir en fuente oficial» y enlace «ver en fuente»; Descubrir sin enlace en UI, renombrado «Admin oculto · Catálogo backend en español».
- Tutorial familiar: solo Seerr/CiverPlay.
- Despliegue HP One con respaldo `fuentes-legitimas-caja.py.bak-20261217-backend`, patch del commit, py_compile OK, reinicio solo Fuentes :18798.
- Verificación en vivo HP One: /descubrir 200, 0 botones externos (local y público), filtro Seerr disponibles=789, Seerr público login 200, CiverPlay /web/ 200.
- Descarga a disco solo derechos claros + audio español verificado; streaming oficial sin derechos = NO LISTO, no se ofrece externo.
- CI local VERDE. Commit 8f89c38; push pendiente por egress/ruta Lenovo al cierre de esta nota.
