# Tutorial familiar: pedir películas y series y verlas en CiverPlay

Guía paso a paso para la familia, desde cero, en español latino. Solo
necesitas el celular o la computadora y tu contraseña de las plataformas
(pídela a Rubén en persona; aquí no se escribe ninguna contraseña).

Actualizado: 2026-12-16 (noche, hora de Ciudad Juárez). Versión para
compartir en el navegador: abre `index.html` de esta carpeta.

> **Regla de la casa: audio en español obligatorio.** Una película o serie
> solo se marca **lista** si trae audio en español (latino de preferencia).
> Los subtítulos en español ayudan, pero **no sustituyen** el audio. Si un
> título solo se consigue en inglés, queda como **NO LISTO** aunque se
> pueda reproducir.

## Mapa rápido

| Quiero… | Enlace |
|---|---|
| Ver solo lo que sí está en nuestras fuentes, en español | https://fuentes-hp.inea.mx/descubrir |
| Pedir una película o serie | https://jellyseerr-hp.inea.mx |
| Agregar fuentes en masa (Fuentes / Indexers) | https://fuentes-hp.inea.mx |
| Ver la película ya lista | https://civerplay.com |

## Paso 1. Entrar a Seerr (la ventanilla de pedidos)

1. Abre https://jellyseerr-hp.inea.mx/login
2. En usuario/correo escribe: `capturas`
3. Escribe la misma contraseña de las demás plataformas.
4. Toca **Iniciar Sesión**.

> No uses el usuario `admin` de Jellyfin: esa vía se quedaba en
> «Iniciando sesión...». La vía buena es el login local `capturas`.

![Login computadora](capturas/01-login-desktop.png)
![Login celular](capturas/01-login-movil.png)

## Paso 2. Descubrir filtrado: primero lo que sí hay en español

El **Descubrir** de adentro de Seerr muestra el catálogo mundial completo,
incluido mucho que no está en nuestras fuentes ni en español. Para no
perder tiempo, empieza en la página filtrada:

1. Abre https://fuentes-hp.inea.mx/descubrir
2. Ahí solo salen títulos que están en **nuestras fuentes** y marcados con
   español. Busca por nombre si ya sabes qué quieres.
3. Toca **Solicitar en Seerr** en el título: te lleva a Seerr con ese
   título listo para pedir (Paso 5 o 6).

Ojo, con honestidad: «en español» en esa lista viene de los datos de la
fuente; la pista de audio se verifica antes de marcar algo como listo
(regla de arriba). Si al final no trae audio en español, no se marca listo.

## Paso 3. Ver el inicio de Seerr

Al entrar a Seerr llegas al inicio: arriba el buscador («Buscar películas
y series») y a un lado **Descubrir**, **Películas**, **Series** y
**Solicitudes**. Si ves tarjetas grises o un círculo girando, espera unos
segundos: está cargando el catálogo.

![Inicio computadora](capturas/02-home-desktop.png)
![Inicio celular](capturas/02-home-movil.png)

## Paso 4. Buscar la película o serie

1. Toca el buscador de arriba.
2. Escribe el nombre tal como se conoce (muchos títulos están en inglés en
   el catálogo, por ejemplo `Bonanza`).
3. Toca el resultado correcto (revisa el año para no confundirte).

![Búsqueda computadora](capturas/03-busqueda-desktop.png)
![Búsqueda celular](capturas/03-busqueda-movil.png)

## Paso 5. Solicitar una película

1. En la ficha de la película toca **Solicitar**.
2. Confirma. Queda registrada y aprobada automáticamente.
3. El sistema busca en las fuentes conectadas, descarga, guarda en el
   disco de películas y la deja en CiverPlay **solo como lista si trae
   audio en español**.

![Detalle película computadora](capturas/04-pelicula-desktop.png)
![Detalle película celular](capturas/04-pelicula-movil.png)

## Paso 6. Solicitar una serie

1. En la ficha de la serie toca **Solicitar**.
2. Elige las temporadas que quieres (o todas).
3. Confirma. Cada episodio que se consiga con audio en español se guarda
   en el disco de series y aparece en CiverPlay.

![Detalle serie computadora](capturas/05-serie-desktop.png)
![Detalle serie celular](capturas/05-serie-movil.png)

## Paso 7. Revisar tus solicitudes

En **Solicitudes** ves todo lo pedido y su estado:

- **Pendiente**: registrado, esperando proceso.
- **Aprobada / Procesando**: el sistema ya trabaja en ello.
- **Disponible**: ya está en CiverPlay, a reproducir.
- Si un título se consiguió solo en inglés, **no** se marca listo: avisa a
  Rubén en vez de darlo por bueno con subtítulos.

![Solicitudes computadora](capturas/06-solicitudes-desktop.png)
![Solicitudes celular](capturas/06-solicitudes-movil.png)

## Paso 8. Fuentes / Indexers: agregar fuentes en masa

Sirve para agregar muchas fuentes de una vez (por ejemplo Archive.org y
alternativas de dominio público o licencia libre).

1. Abre https://fuentes-hp.inea.mx
2. Pega la lista en la caja grande **Agregar en masa**, **una dirección
   por línea**, por ejemplo:

   ```text
   https://archive.org/
   https://archive.org/details/prelinger
   https://www.loc.gov/
   https://images.nasa.gov/
   ```

3. Toca **Agregar todas**. No hay lista blanca escondida: lo que pegues se
   comprueba y se registra; si algo no responde, queda marcado
   «no contemplar» y no estorba.
4. **Conteos honestos:** arriba ves **fuentes únicas** (un dominio raíz =
   una fuente, por ejemplo todo `archive.org` cuenta como 1) y aparte las
   **rutas / subcolecciones** dentro de cada fuente. En la captura del
   2026-12-16: 127 fuentes únicas, 178 rutas, 126 activas, 1 «no
   contemplar». Los números cambian conforme se agregan fuentes.
5. Cada fuente es una fila; con **Ver rutas / subcolecciones** ves lo que
   trae adentro, y por fila puedes **activar, desactivar, archivar o
   quitar**. Al agregar o activar una fuente, el Descubrir filtrado
   (Paso 2) se actualiza solo.

![Fuentes / Indexers computadora](capturas/07-fuentes-desktop.png)
![Fuentes / Indexers celular](capturas/07-fuentes-movil.png)

## Paso 9. Reproducir en CiverPlay

1. Abre https://civerplay.com y entra con tu cuenta.
2. Elige tu perfil (si te pide PIN, es el de 4 dígitos de tu perfil).
3. Busca la película o serie que pediste.
4. Antes de darle play, revisa que el audio diga **español**. Si solo dice
   inglés, no está lista: avisa a Rubén (los subtítulos no lo arreglan).
5. Toca **Reproducir** (▶). Si ya la empezaste, usa **▶ Reanudar** para
   seguir donde ibas, o **Ver desde el inicio** para empezar de cero.
6. Si aún no aparece, revisa el Paso 7: quizá sigue en proceso.

![Detalle en CiverPlay](capturas/08-civerplay-detalle.jpg)

> La captura de arriba es evidencia real de que el camino completo
> funciona (pedido → descarga → disco → reproducción). Ese título de
> ejemplo quedó marcado **NO LISTO** porque su audio es en inglés: es
> justo la regla de la casa en acción, no un título recomendado.

## ¿Y los discos y los «watchdogs»? (explicación simple)

- Las películas viven en un disco físico (`F:\Peliculas`) y las series en
  otro (`I:\Series`) conectados a la Lenovo de la casa.
- Un **watchdog** es un vigilante automático: cada pocos minutos revisa
  que los discos sigan detectados —incluso después de reiniciar la
  computadora— y, si una letra de disco cambió, la reasigna. Otros
  vigilantes revisan que los pedidos no se queden atorados y que Seerr y
  Fuentes / Indexers sigan despiertos.
- Tú no tienes que hacer nada de eso: si algo se cae, el vigilante lo
  levanta solo. Si aun así no abre, avisa a Rubén con una captura.

## Problemas frecuentes

| Problema | Qué hacer |
|---|---|
| Se queda en «Iniciando sesión...» | Sal y entra con usuario `capturas` (Paso 1), no con `admin`. |
| La página tarda o salen tarjetas grises | Espera unos segundos y recarga una sola vez. |
| Error 1033 | La computadora de la casa se está despertando o reiniciando; espera 1–2 minutos y recarga. Si sigue igual después de 5 minutos, avisa a Rubén con captura. |
| No encuentro el título en Descubrir filtrado | Puede que no esté en nuestras fuentes en español todavía. Búscalo en Seerr (Paso 4) y solicítalo; o agrega la fuente en el Paso 8. |
| La película solo trae audio en inglés | No está lista, aunque tenga subtítulos. Avisa a Rubén; no la des por buena. |
| Mi pedido no aparece en CiverPlay | Revisa **Solicitudes** (Paso 7); si dice Disponible y no se ve, avisa a Rubén. |
| Una fuente sale «no contemplar» | No respondió al comprobarla; no hay que hacer nada. |
| Los conteos de Fuentes se ven distintos a la captura | Normal: crecen conforme se agregan fuentes. Fíjate en «fuentes únicas», no en rutas. |

## Evidencia de que todo el camino funciona

Pedido en Seerr → aprobación → descarga de fuente conectada → importación
→ disco físico de la Lenovo → escaneo → reproducción verificada en
CiverPlay, con película y episodio de serie; y la regla de audio en
español marcando NO LISTO lo que solo trae inglés. Detalle técnico:
`docs/PIPELINE-LEGITIMO-E2E-2026-12-16.md`,
`docs/DESCUBRIR-ESPANOL-2026-12-16.md`,
`docs/ESPANOL-PRIMERO-2026-12-16.md`, capturas de las pantallas de Seerr
en `docs/evidencia-seerr-pantallas-2026-12-15/` y de Fuentes / Indexers
en `docs/evidencia-fuentes-2026-12-16/`.
