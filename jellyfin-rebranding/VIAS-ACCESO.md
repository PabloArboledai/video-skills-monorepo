# Vías de acceso probadas — 2026-12-09

Orden de Rubén 14:57 MST ("NUNCA RENDIRSE, POR TODOS LOS MEDIOS"):
si el clon de GitHub o el curl directo falla, probar en este orden:
(1) por fleet-1 (y fleet-2..5 cuando haya playbook), (2) por GitHub
como puente, (3) por navegador, (4) por API. Este archivo registra
TODAS las vías probadas en este pase, cuál funcionó y cuál dio timeout
con el tiempo exacto y el comando usado.

Redacción obligatoria (orden Rubén 14:50 MST): **"egress directo desde
terminal con timeout, no falta de internet general"**. La máquina SÍ
tiene internet (búsqueda web, navegador y chat funcionan). Lo bloqueado
es el egress directo desde terminal.

## 1. Egress directo desde terminal de esta VM — TIMEOUT

| Destino | Comando | Resultado |
|---|---|---|
| `api.github.com` | `curl -sS -m 15 -o /dev/null -w '%{http_code}\n' https://api.github.com/repos/jellyfin/jellyfin` | `curl: (28) Connection timed out after 15004 ms`, HTTP `000` |
| `raw.githubusercontent.com` | `curl -sS -m 15 -o /dev/null -w '%{http_code}\n' https://raw.githubusercontent.com/jellyfin/jellyfin-web/master/src/index.html` | `curl: (28) Connection timed out after 15001 ms`, HTTP `000` |
| `api.github.com` (reintento 15:0x MST) | `curl -sS -m 8 -o /dev/null -w '%{http_code} %{time_total}s\n' https://api.github.com/repos/jellyfin/jellyfin` | `000 8.002051s` |
| `jellyfin.org` (reintento) | `curl -sS -m 8 -o /dev/null -w ... https://jellyfin.org/docs/general/server/settings/` | `000 8.000465s` |
| `api.github.com` vía fwdproxy `:18080` | `curl -sS -m 10 -x http://127.0.0.1:18080 -o /dev/null -w ... https://api.github.com/repos/jellyfin/jellyfin` | `000 10.005284s` |
| `civerplay.inea.mx` por proxy de salida | `curl https://civerplay.inea.mx/System/Info/Public` (kit, 14:14 MST) | Túnel CONNECT timeout a los 10 s (curl 28) |
| `192.168.1.86:8096` y `100.74.186.103:8096` sin proxy | `curl --noproxy http://192.168.1.86:8096` (kit, 14:14 MST) | HTTP 000 instantáneo (sin ruta desde esta VM) |

Verificado también por Rubén (14:50 MST): `curl` a `api.github.com`,
`github.com`, `jellyfin.org` y `youtube.com` por
`hatch-egress-proxy:3128` da timeout a los 8 s en los 4, y por fwdproxy
`:18080` también timeout a los 10 s. No es falta de credenciales: es
timeout del túnel. El bloqueo es **intermitente**: reintentar en
diferentes momentos (en este pase, dos reintentos separados ~10 min
dieron el mismo timeout).

## 2. SSH directo desde esta VM a fleet-1 — RESETEADO POR EL PROXY

| Comando | Resultado |
|---|---|
| `ssh -i ~/workspace/aws-daniela/daniela-fleet.pem -o BatchMode=yes -o ConnectTimeout=8 ec2-user@18.119.47.244 '...'` | `kex_exchange_identification: read: Connection reset by peer` / `Connection reset by 198.19.0.1 port 3128` (<1 s). El tráfico SSH sale por el proxy de egress y lo resetea. |

La llave `daniela-fleet.pem` **sí existe en local**
(`~/workspace/aws-daniela/daniela-fleet.pem`, chmod 600). El problema
no es la llave: es que el SSH directo no sale de esta VM.

## 3. Malla Tailscale → fleet-1 — ✅ FUNCIONÓ

Herramienta: `python3 ops/mesh/mesh.py` (repo
`~/workspace/kaggle-models-monorepo`, skill `mesh-access`).
Nodos fleet en la malla (verificado con `mesh.py list`):

| Nodo | Tailscale | Usuario / llave |
|---|---|---|
| fleet-1 | 100.83.15.66 | `ec2-user`, llave `daniela-fleet` |
| fleet-2 | 100.88.199.106 | `ec2-user`, llave `daniela-fleet` |
| fleet-3 | 100.96.110.125 | `ec2-user`, llave `daniela-fleet` |
| fleet-4 | 100.127.178.37 | `ec2-user`, llave `daniela-fleet` |
| fleet-5 | 100.74.166.115 | `ec2-user`, llave `daniela-fleet` |

| Comando | Resultado |
|---|---|
| `timeout -k 5 40 python3 ops/mesh/mesh.py whoami fleet-1` | **OK <1 s**: `daniela-fleet-1`, `ec2-user`, `1000`, `PRIV:SUDO-NOPASSWD` |
| `mesh.py ssh fleet-1 'curl ... https://civerplay.inea.mx/System/Info/Public'` | **HTTP 200 en 0,39 s** (ver detalle en `../jellyfin-docs/api/verificacion-en-vivo-2026-12-09.md`) |
| `mesh.py ssh fleet-1 'curl ... https://api.github.com/repos/jellyfin/jellyfin'` | **HTTP 200 en 0,20 s** |
| `mesh.py ssh fleet-1 'curl ... http://192.168.1.86:8096/System/Info/Public'` | **Timeout 10 s** (fleet-1 no está en la LAN de casa; la vía pública es la que responde) |
| `mesh.py ssh fleet-1 'curl raw.githubusercontent.com ...'` | **OK** (fuentes leídas vía fleet-1: `index.html`, `BrandingController.cs`, `ImageController.cs`, `BrandingOptions.cs`, listas de la API de GitHub) |

Nota: el primer intento de `mesh.py whoami` con un nombre de nodo
incorrecto (`hp-one-ubuntu-server-incus-host`) se quedó colgado y hubo
que matarlo; con el nombre correcto de `mesh.py list` (`fleet-1`,
`hp-one`, `lenovo`, ...) responde en <1 s. **Usar siempre el nombre de
`mesh.py list`, no el de la memoria.**

El dato de Rubén (chat "Formatear disco Xbox", 14:51 MST) — fleet-1 →
Lenovo Jellyfin 200 en 0,17 s — es coherente con lo medido aquí (0,39 s
a `/System/Info/Public` por la vía pública; la diferencia es la ruta y
la hora). La vía viva es **fleet-1 → https://civerplay.inea.mx**.

## 4. Navegador (browser.search / browser.open) — ✅ FUNCIONÓ

| Acción | Resultado |
|---|---|
| `browser.search` (docs, API, código, plugins) | OK: jellyfin.org, GitHub (búsqueda indexada), pub.dev, foros, guías |
| `browser.open` a `jellyfin.org/docs/...` | OK (CSS customization, Settings) |
| `browser.open` a `github.com/WimWamWom/jellyfin-plugin-custom-logo` | OK (README completo: targets, manifest, requisitos 12.0+) |
| `browser.open` a `n00bcodr.github.io/Jellyfin-Enhanced/...` | OK (Custom Branding: slots, rutas, límites) |
| `browser.open` a `github.com/hewel/jellypilot/.../README.md` | OK (tabla OpenAPI 12.0.0 completa, 1500 líneas) |
| `browser.open` a `raw.githubusercontent.com/.../src/index.html` | **Sin texto extraíble** (el raw no es HTML legible; no es un bloqueo de red). Se leyó vía fleet-1 en su lugar. |

## 5. Malla → Lenovo directo — SIN RUTA VERIFICADA (en este pase)

| Acción | Resultado |
|---|---|
| `python3 ops/mesh/mesh.py whoami lenovo` (kit, 14:14 MST) | Colgado 60 s, sin salida. `ops/mesh/state.json` de 2026-12-02 (no es evidencia actual). |
| `curl --noproxy http://192.168.1.86:8096` (kit, 14:14 MST) | HTTP 000 instantáneo. |

Por eso el snapshot y la aplicación en vivo **no se hicieron en este
pase**: sin acceso verificado a la Lenovo, la regla del kit ("sin
snapshot verificado, no aplicar nada en vivo") lo prohíbe. La
verificación en vivo se hizo por la vía pública (fleet-1 →
civerplay.inea.mx), que sí responde. Reintento pendiente: `mesh.py
whoami lenovo` / `mesh.py ssh lenovo` con el nombre correcto de la
lista, en otro momento (el bloqueo es intermitente).

## 6. GitHub como puente (push desde Lenovo / pull aquí) — NO PROBADO

Vía (2) de la orden: pushear desde la Lenovo (donde hay egress) y
hacer pull aquí. No se probó en este pase porque no hizo falta: la vía
fleet-1 ya daba GitHub (200 en 0,20 s). Queda como respaldo si fleet-1
cae: el push se haría con el bypass documentado en `AGENTS.md`
(`GIT_EXEC_PATH=~/workspace/.git-exec /usr/lib/git-core/git.real push ...`).

## Resumen

| Vía | Estado |
|---|---|
| Egress directo terminal VM (curl/git) | ❌ Timeout 8–15 s (intermitente; reintentar) |
| SSH directo VM → fleet-1 | ❌ Reseteado por proxy de egress (`198.19.0.1:3128`) |
| Malla → fleet-1 → internet / civerplay.inea.mx | ✅ **La vía que funciona** (0,2–0,5 s) |
| Navegador (search/open) | ✅ Para docs y GitHub web |
| Malla → Lenovo directo | ⚠️ Sin ruta verificada en este pase (reintentar) |
| GitHub como puente | ⏳ No probado (respaldo) |
