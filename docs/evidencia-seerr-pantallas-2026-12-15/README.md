# Evidencia pantallas Seerr 2026-12-15

Recorrido Playwright público https://jellyseerr-hp.inea.mx con login Admin local
(usuario `capturas`, contraseña plataformas solo por ruta/bóveda, nunca en captura).
28 pantallas navegables × desktop 1440×900 + mobile 390×844 = 56 capturas,
más login local y home tras login UI = **58 PNG**.

## Auth arreglada 23:04-23:25 MST
- Problema: "Iniciar sesión con Jellyfin" usuario admin se quedaba en Iniciando
  sesión; auth Jellyfin API timeout >30 s medido.
- Corrección reversible: `localLogin=true`, `mediaServerLogin=false`
  (respaldo settings en HP One `~/seerr-settings-main-antes-auth.json`),
  reinicio contenedor. Reversión: mediaServerLogin=true.
- Prueba UI pública: login `capturas` + contraseña plataformas → home `/`
  en 41,6 s bajo carga HP One, captura `00-home-tras-login-ui.png`.
- Instrucción exacta: entrar a https://jellyseerr-hp.inea.mx/login,
  correo/usuario `capturas`, misma contraseña de las demás plataformas,
  botón Iniciar Sesión. No usar usuario admin de Jellyfin.

## Pantallas
| Pantalla-vista | Archivo |
|---|---|
| 00-home-tras-login-ui | [00-home-tras-login-ui.png](00-home-tras-login-ui.png) |
| 00-login-local-solo | [00-login-local-solo.png](00-login-local-solo.png) |
| 01-login-desktop | [01-login-desktop.png](01-login-desktop.png) |
| 01-login-mobile | [01-login-mobile.png](01-login-mobile.png) |
| 02-descubrir-home-desktop | [02-descubrir-home-desktop.png](02-descubrir-home-desktop.png) |
| 02-descubrir-home-mobile | [02-descubrir-home-mobile.png](02-descubrir-home-mobile.png) |
| 03-descubrir-peliculas-desktop | [03-descubrir-peliculas-desktop.png](03-descubrir-peliculas-desktop.png) |
| 03-descubrir-peliculas-mobile | [03-descubrir-peliculas-mobile.png](03-descubrir-peliculas-mobile.png) |
| 04-descubrir-series-desktop | [04-descubrir-series-desktop.png](04-descubrir-series-desktop.png) |
| 04-descubrir-series-mobile | [04-descubrir-series-mobile.png](04-descubrir-series-mobile.png) |
| 05-busqueda-desktop | [05-busqueda-desktop.png](05-busqueda-desktop.png) |
| 05-busqueda-mobile | [05-busqueda-mobile.png](05-busqueda-mobile.png) |
| 06-detalle-pelicula-desktop | [06-detalle-pelicula-desktop.png](06-detalle-pelicula-desktop.png) |
| 06-detalle-pelicula-mobile | [06-detalle-pelicula-mobile.png](06-detalle-pelicula-mobile.png) |
| 07-detalle-serie-desktop | [07-detalle-serie-desktop.png](07-detalle-serie-desktop.png) |
| 07-detalle-serie-mobile | [07-detalle-serie-mobile.png](07-detalle-serie-mobile.png) |
| 08-solicitudes-desktop | [08-solicitudes-desktop.png](08-solicitudes-desktop.png) |
| 08-solicitudes-mobile | [08-solicitudes-mobile.png](08-solicitudes-mobile.png) |
| 09-perfil-desktop | [09-perfil-desktop.png](09-perfil-desktop.png) |
| 09-perfil-mobile | [09-perfil-mobile.png](09-perfil-mobile.png) |
| 10-ajustes-usuario-desktop | [10-ajustes-usuario-desktop.png](10-ajustes-usuario-desktop.png) |
| 10-ajustes-usuario-mobile | [10-ajustes-usuario-mobile.png](10-ajustes-usuario-mobile.png) |
| 11-ajustes-admin-general-desktop | [11-ajustes-admin-general-desktop.png](11-ajustes-admin-general-desktop.png) |
| 11-ajustes-admin-general-mobile | [11-ajustes-admin-general-mobile.png](11-ajustes-admin-general-mobile.png) |
| 12-ajustes-usuarios-desktop | [12-ajustes-usuarios-desktop.png](12-ajustes-usuarios-desktop.png) |
| 12-ajustes-usuarios-mobile | [12-ajustes-usuarios-mobile.png](12-ajustes-usuarios-mobile.png) |
| 13-ajustes-servicios-desktop | [13-ajustes-servicios-desktop.png](13-ajustes-servicios-desktop.png) |
| 13-ajustes-servicios-mobile | [13-ajustes-servicios-mobile.png](13-ajustes-servicios-mobile.png) |
| 14-ajustes-notificaciones-desktop | [14-ajustes-notificaciones-desktop.png](14-ajustes-notificaciones-desktop.png) |
| 14-ajustes-notificaciones-mobile | [14-ajustes-notificaciones-mobile.png](14-ajustes-notificaciones-mobile.png) |
| 15-ajustes-acerca-desktop | [15-ajustes-acerca-desktop.png](15-ajustes-acerca-desktop.png) |
| 15-ajustes-acerca-mobile | [15-ajustes-acerca-mobile.png](15-ajustes-acerca-mobile.png) |
| 16-ajustes-jellyfin-desktop | [16-ajustes-jellyfin-desktop.png](16-ajustes-jellyfin-desktop.png) |
| 16-ajustes-jellyfin-mobile | [16-ajustes-jellyfin-mobile.png](16-ajustes-jellyfin-mobile.png) |
| 17-ajustes-principal-desktop | [17-ajustes-principal-desktop.png](17-ajustes-principal-desktop.png) |
| 17-ajustes-principal-mobile | [17-ajustes-principal-mobile.png](17-ajustes-principal-mobile.png) |
| 18-ajustes-metadata-desktop | [18-ajustes-metadata-desktop.png](18-ajustes-metadata-desktop.png) |
| 18-ajustes-metadata-mobile | [18-ajustes-metadata-mobile.png](18-ajustes-metadata-mobile.png) |
| 19-ajustes-red-desktop | [19-ajustes-red-desktop.png](19-ajustes-red-desktop.png) |
| 19-ajustes-red-mobile | [19-ajustes-red-mobile.png](19-ajustes-red-mobile.png) |
| 20-ajustes-tareas-desktop | [20-ajustes-tareas-desktop.png](20-ajustes-tareas-desktop.png) |
| 20-ajustes-tareas-mobile | [20-ajustes-tareas-mobile.png](20-ajustes-tareas-mobile.png) |
| 21-ajustes-registros-desktop | [21-ajustes-registros-desktop.png](21-ajustes-registros-desktop.png) |
| 21-ajustes-registros-mobile | [21-ajustes-registros-mobile.png](21-ajustes-registros-mobile.png) |
| 22-bloqueo-desktop | [22-bloqueo-desktop.png](22-bloqueo-desktop.png) |
| 22-bloqueo-mobile | [22-bloqueo-mobile.png](22-bloqueo-mobile.png) |
| 23-incidencias-desktop | [23-incidencias-desktop.png](23-incidencias-desktop.png) |
| 23-incidencias-mobile | [23-incidencias-mobile.png](23-incidencias-mobile.png) |
| 24-usuarios-desktop | [24-usuarios-desktop.png](24-usuarios-desktop.png) |
| 24-usuarios-mobile | [24-usuarios-mobile.png](24-usuarios-mobile.png) |
| 25-tendencias-desktop | [25-tendencias-desktop.png](25-tendencias-desktop.png) |
| 25-tendencias-mobile | [25-tendencias-mobile.png](25-tendencias-mobile.png) |
| 26-lista-seguimiento-desktop | [26-lista-seguimiento-desktop.png](26-lista-seguimiento-desktop.png) |
| 26-lista-seguimiento-mobile | [26-lista-seguimiento-mobile.png](26-lista-seguimiento-mobile.png) |
| 27-generos-peliculas-desktop | [27-generos-peliculas-desktop.png](27-generos-peliculas-desktop.png) |
| 27-generos-peliculas-mobile | [27-generos-peliculas-mobile.png](27-generos-peliculas-mobile.png) |
| 28-generos-series-desktop | [28-generos-series-desktop.png](28-generos-series-desktop.png) |
| 28-generos-series-mobile | [28-generos-series-mobile.png](28-generos-series-mobile.png) |

Códigos: última tanda 18/18 en 200; rutas verificadas por enlaces reales del
menú (settings/jellyfin, main, metadata, network, jobs, logs,
notifications/email, blocklist, issues, users, trending, watchlist, géneros).
Sensibles enmascarados en inputs password/api-key antes de capturar.
