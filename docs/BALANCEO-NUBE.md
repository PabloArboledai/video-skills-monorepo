# Balanceo nube — Seerr y plataformas (2026-12-15)

Orden Rubén 23:10 MST: no mover Seerr; usar Kaggle/Modal/Workers y
balanceo para que las plataformas vayan rapidísimo aprovechando la nube.

## Medición real (antes → después)

| Qué | Antes | Después |
|---|---|---|
| Login público p50 desde Lenovo (5 lecturas) | 5,538 s | **1,052 s** |
| Asset JS `/_next/static/` | HIT, age 13.219 s, 0,69–2,19 s | HIT garantizado por regla |
| `/api/v1/status` público | — | 0,69–2,01 s |
| Load HP One al medir | ~35–43 | 29,6 |

Honesto: la mejora de p50 mezcla regla de caché, caché caliente y bajada
de carga de HP One; no se atribuye solo a la regla. El cuello real es
HTML/API dinámico en HP One saturado, no los assets.

## Implementado ya (reversible, $0)

- **Regla de caché edge Cloudflare** (`tools/balanceo-cache-seerr.py`,
  corrida en HP One, idempotente): solo
  `jellyseerr-hp.inea.mx/_next/static/*`, edge TTL 30 días. HTML, API y
  auth quedan dinámicos (`Cache-Control: private, no-store`,
  `cf-cache-status: DYNAMIC` medido): cachearlos rompería sesiones.
  Reversión: borrar la regla `seerr-assets-estaticos-edge-2026-12-15`.
- Los pósters ya vienen de CDN externo (TMDB) y los assets ya daban
  `cf-cache-status: HIT` con `immutable`; la regla lo garantiza aunque
  cambie el origen.

## Qué puede y qué no puede cada nube

| Pieza | Sirve para | No sirve para |
|---|---|---|
| Cloudflare Workers/edge | Caché estáticos, proxy con caché de respuestas públicas, healthcheck, failover de lectura | Ejecutar Seerr completo (Next.js + SQLite + sesiones) |
| Modal | Cómputo pesado batch: metadata, pósters, transcripts, naming-check, E2E programado | Servir la UI con estado/sesiones de forma permanente sin gasto |
| Kaggle | Batch saliente GPU/CPU: transcripts, análisis, benchmarks | Servir plataformas: sin inbound, sesiones 12 h, server farming prohibido |
| Réplicas Seerr | — | SQLite un solo escritor: dos réplicas escribiendo corrompen pedidos; balanceo real exige DB compartida (Postgres) antes |

## Arquitectura objetivo sin mover Seerr

1. Edge Cloudflare: estáticos HIT (hecho) + Worker opcional que cachee
   solo respuestas públicas sin cookie (descubrir sin sesión) con TTL
   corto y bypass total con cookie de sesión.
2. Origen único HP One con watchdog (ya activo) y bajar su carga:
   lo pesado batch sale a Modal/Kaggle, no compite con la UI.
3. Si un día se quiere balanceo verdadero: migrar Seerr a Postgres,
   dos orígenes detrás de Cloudflare Load Balancing (de pago, no se
   contrata sin evidencia de necesidad y orden expresa).
4. Modal/Kaggle alimentan la biblioteca (metadata/pósters/transcripts)
   por la vía saliente ya probada; nunca reciben tráfico de usuarios.

Sin gasto nuevo. Todo reversible. Credenciales solo por ruta.
