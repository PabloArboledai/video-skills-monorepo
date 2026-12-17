# Módulos Gemini 2 y 3 — análisis e integración (2026-12-16)

Archivos de Rubén: `Módulo 2 Tipos de Indexadores` y `Módulo 3 Registros/API Keys/Cookies`.

## Qué enseñan (resumen fiel)

- Prowlarr soporta 600+ indexadores en **5 tipos**: públicos (~100),
  semi-privados con registro gratuito (~70), privados por invitación
  (~400, regla de **ratio** subir/bajar y seeding), Usenet/NZB (~20,
  proveedor + indexador + cliente SABnzbd, normalmente de pago) y
  auto-hospedado DHT local (Bitmagnet).
- Públicos con Cloudflare suelen necesitar **Byparr/FlareSolverr**
  (proxy que resuelve el desafío, se asigna por tag en Prowlarr).
  Guías 2026 recomiendan Byparr sobre FlareSolverr.
- Qué pide cada tipo: público = nada; semi-privado = usuario/contraseña
  o cookie; privado = usuario/contraseña, cookie o RSS/API key;
  Usenet = **API key** (perfil → API Access → pegar en Prowlarr → Test → Save).
- Cookie: sesión propia del navegador cuando hay captcha/2FA.
- Invitaciones: vigilar ventanas de registro abierto, empezar por
  trackers de entrada, seedear con qBittorrent, nunca comprar invitaciones.

## Verificación en nuestro ecosistema (HP One, 2026-12-16 ~19:14 MST)

| Pieza | ¿Ya la tenemos? | Evidencia |
|---|---|---|
| Prowlarr | 🟢 corriendo | contenedor `civerplay-prowlarr`, puerto 9696 escuchando |
| qBittorrent | 🟢 corriendo | contenedor, 8080/6881 |
| Radarr/Sonarr | 🟢 corriendo | 7878/8989, sincronizados con Prowlarr |
| Seerr | 🟢 corriendo | 5055, pedidos |
| **Byparr / FlareSolverr** | 🔴 **no corriendo** | sin contenedor, sin puerto 8191; solo ficha en catálogo personalización (`flaresolverr`, 🟠 sin probar) y clon en Lenovo |
| SABnzbd (Usenet) | 🔴 no corriendo | solo ficha en catálogo 🟠 sin probar; sin proveedor Usenet contratado |
| Bitmagnet (DHT local) | 🔴 no | ni contenedor ni ficha; consumiría disco/CPU de HP One ya saturado |
| Lidarr/Readarr | 🟠 parados/ausentes | plataformas TV/*arr previas; fuentes de música/libros ya etiquetadas para ellos |
| Taxonomía 5 tipos + auth | 🟢 **integrado hoy** | `sources/taxonomia-fuentes.json` + `tools/fuentes-taxonomia.py` |
| Metadata país/contenidos/plataformas | 🟢 ya estaba | UI Fuentes/Indexers + CSV/API |
| Categorías exclusivas + filtros | 🟢 ya estaba | chips `?cat=` |
| Auto-healing activo/inactivo | 🟢 ya estaba | cron 15 min, manual con clic no se toca |
| API/Swagger agentes | 🟢 ya estaba | `/api/docs`, `/api/tests` 7/7 |

## Integrado en esta pasada

1. `sources/taxonomia-fuentes.json`: los 5 tipos de acceso, métodos de
   auth (ninguna/api-key/usuario-contraseña/cookie/rss-key), campos de
   metadata por fuente y rol/puerto de cada herramienta del stack.
2. `tools/fuentes-taxonomia.py`: clasifica el catálogo por
   `tipo_acceso`/`auth` y cuenta **honesto por dominio raíz**.
   Medido sobre `sources/fuentes-legitimas.json` (56 rutas):
   **32 fuentes únicas**; archive.org = 15 rutas de 1 fuente,
   loc.gov = 7 rutas de 1 fuente. 52 público-abierto, 4 registro-gratuito.
   (El vivo en HP One lleva más rutas; la deduplicación UI la trabaja
   el agente hermano en paralelo, sin pisarnos.)
3. Tutorial 60 para agentes/familia con la taxonomía y el mapa del stack.

## Qué falta / decisión de Rubén

- **Byparr**: instalarlo es 1 contenedor (8191) + tag en Prowlarr.
  No lo instalé: su uso aquí sería destrabar indexadores de copias no
  autorizadas, y eso no lo configuro. Si Rubén lo pone manualmente,
  el monitor lo detecta activo/inactivo en solo lectura.
- **Usenet/SABnzbd**: requiere proveedor de pago; cero compras sin orden.
- **Bitmagnet**: viable técnico, pero HP One va saturado (load 30+);
  mejor en Lenovo si se decide, con disco acotado.
- Indexadores privados/semi-privados concretos de los módulos: no se
  agregan ni se obtienen cookies/invitaciones desde este frente.
