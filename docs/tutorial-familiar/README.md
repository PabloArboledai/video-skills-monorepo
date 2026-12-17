# Tutorial familiar: pedir películas y series y verlas en CiverPlay

Guía paso a paso para la familia, desde cero. Solo necesitas el teléfono o la
computadora y tu contraseña de las plataformas (pídela a Rubén en persona;
aquí no se escribe ninguna contraseña).

Versión para compartir en el navegador: abre `index.html` de esta carpeta.

## Mapa rápido

| Quiero… | Enlace |
|---|---|
| Pedir una película o serie | https://jellyseerr-hp.inea.mx |
| Agregar fuentes en masa | https://fuentes-hp.inea.mx |
| Ver la película ya lista | https://civerplay.com |

## Paso 1. Entrar a Seerr (la ventanilla de pedidos)

1. Abre https://jellyseerr-hp.inea.mx/login
2. En usuario/correo escribe: `capturas`
3. Escribe la misma contraseña de las demás plataformas.
4. Toca **Iniciar Sesión**.

> No uses el usuario `admin` de Jellyfin: esa vía se quedaba en
> «Iniciando sesión...». La vía buena es el login local `capturas`.

![Login computadora](capturas/01-login-desktop.png)
![Login móvil](capturas/01-login-movil.png)

## Paso 2. Ver el inicio (Descubrir)

Al entrar llegas al inicio: arriba el buscador y abajo las secciones
**Descubrir**, **Películas**, **Series** y **Solicitudes**. Si ves un círculo
girando, espera unos segundos: está cargando el catálogo.

![Inicio computadora](capturas/02-home-desktop.png)
![Inicio móvil](capturas/02-home-movil.png)

## Paso 3. Buscar la película o serie

1. Toca el buscador de arriba.
2. Escribe el nombre, por ejemplo `Night of the Living Dead` o `Bonanza`.
3. Toca el resultado correcto (revisa el año para no confundirte).

![Búsqueda computadora](capturas/03-busqueda-desktop.png)
![Búsqueda móvil](capturas/03-busqueda-movil.png)

## Paso 4. Solicitar una película

1. En la ficha de la película toca **Solicitar**.
2. Confirma. Queda registrada y aprobada automáticamente.
3. El sistema busca en la fuente legítima conectada, descarga, guarda en el
   disco de películas y la deja lista en CiverPlay.

![Detalle película computadora](capturas/04-pelicula-desktop.png)
![Detalle película móvil](capturas/04-pelicula-movil.png)

## Paso 5. Solicitar una serie

1. En la ficha de la serie toca **Solicitar**.
2. Elige las temporadas que quieres (o todas).
3. Confirma. Cada episodio que se consiga se guarda en el disco de series y
   aparece en CiverPlay.

![Detalle serie computadora](capturas/05-serie-desktop.png)
![Detalle serie móvil](capturas/05-serie-movil.png)

## Paso 6. Revisar tus solicitudes

En **Solicitudes** ves todo lo pedido y su estado:

- **Pendiente**: registrado, esperando proceso.
- **Aprobada / Procesando**: el sistema ya trabaja en ello.
- **Disponible**: ya está en CiverPlay, a reproducir.

![Solicitudes computadora](capturas/06-solicitudes-desktop.png)
![Solicitudes móvil](capturas/06-solicitudes-movil.png)

## Paso 7. Caja de fuentes en masa

Sirve para agregar muchas fuentes legítimas de una vez (por ejemplo
Archive.org y alternativas de dominio público).

1. Abre https://fuentes-hp.inea.mx
2. Pega la lista en la caja grande, **una dirección por línea**, por ejemplo:

   ```text
   https://archive.org/
   https://archive.org/details/prelinger
   https://www.loc.gov/
   https://images.nasa.gov/
   ```

3. Toca **Agregar todas**.
4. El sistema verifica cada una: las **activas** quedan registradas; las
   **inactivas** se marcan «no contemplar» y no estorban.
5. En la tabla puedes ver todas, y por fila **activar, desactivar, archivar
   o quitar**.

![Fuentes computadora](capturas/07-fuentes-desktop.png)
![Fuentes móvil](capturas/07-fuentes-movil.png)

## Paso 8. Reproducir en CiverPlay

1. Abre https://civerplay.com y entra con tu perfil.
2. Busca la película o serie que pediste.
3. Toca **Reproducir** (▶). Si aún no aparece, revisa el Paso 6: quizá sigue
   en proceso.

Evidencia real: película de dominio público pedida por Seerr, descargada,
guardada en el disco físico y reproducida en CiverPlay (play verificado).

![Detalle en CiverPlay](capturas/08-civerplay-detalle.jpg)

## ¿Y los discos y los «watchdogs»? (explicación simple)

- Las películas viven en un disco físico (`F:\Peliculas`) y las series en
  otro (`I:\Series`) conectados a la Lenovo de la casa.
- Un **watchdog** es un vigilante automático: cada 5 minutos revisa que los
  discos sigan detectados —incluso después de reiniciar la computadora— y,
  si una letra de disco cambió, la reasigna. Otro vigilante revisa cada
  15 minutos que los pedidos no se queden atorados, y otro cada 2 minutos
  que Seerr y la caja de fuentes sigan despiertos.
- Tú no tienes que hacer nada de eso: si algo se cae, el vigilante lo
  levanta solo. Si aun así no abre, avisa a Rubén con una captura.

## Problemas frecuentes

| Problema | Qué hacer |
|---|---|
| Se queda en «Iniciando sesión...» | Sal y entra con usuario `capturas` (Paso 1), no con `admin`. |
| La página tarda o gira | Espera unos segundos y recarga una vez. |
| Error 1033 | El túnel de la casa está despertando; espera 1–2 minutos y recarga. |
| Mi pedido no aparece en CiverPlay | Revisa **Solicitudes** (Paso 6); si dice Disponible y no se ve, avisa a Rubén. |
| Una fuente sale inactiva | Queda «no contemplar»; no hay que hacer nada. |

## Evidencia de que todo el camino funciona

Pedido en Seerr → aprobación → descarga de fuente legítima (Archive.org,
dominio público) → importación → disco físico de la Lenovo → escaneo →
reproducción verificada en CiverPlay, con película y episodio de serie.
Detalle técnico: `docs/PIPELINE-LEGITIMO-E2E-2026-12-16.md` y capturas de
las 28 pantallas de Seerr en `docs/evidencia-seerr-pantallas-2026-12-15/`.
