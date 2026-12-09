# CONECTIVIDAD — NUNCA RENDIRSE (vías probadas en vivo)

Orden Rubén 14:57 MST Dec 9. La máquina SÍ tiene internet (búsqueda web,
navegador y chat funcionan). Lo bloqueado es el **egress directo desde
terminal con timeout**, no falta de internet general. Cuando una vía falla,
se prueba la siguiente. Este archivo registra TODAS las vías probadas, con
comando, resultado y tiempo exacto, para que ningún agente se rinda en el
primer bloqueo.

## Vías que FALLARON desde esta VM (2026-12-09)

| # | Vía | Comando | Resultado |
|---|---|---|---|
| 1 | curl directo por hatch-egress-proxy:3128 | `curl https://api.github.com` (y github.com, jellyfin.org, youtube.com) | Timeout a los 8 s en los 4 hosts |
| 2 | curl por fwdproxy :18080 | `curl https://api.github.com` con fwdproxy | Timeout a los 10 s; `git ls-remote` por fwdproxy: `Proxy CONNECT aborted` |
| 3 | SSH directo a fleet-1 por Tailscale | `ssh ec2-user@100.83.15.66` | `ssh: connect to host 100.83.15.66 port 22: Operation not permitted` (malla caída desde ~13:20 MST Dec 9) |
| 4 | SSH directo a fleet-1 por IP pública | `ssh ec2-user@18.119.47.244` | `kex_exchange_identification: read: Connection reset by peer` / `Connection reset by 198.19.0.1 port 3128` (el proxy de egress intercepta el SSH) |
| 5 | `mesh.py scp` a fleet-1 | `python3 ops/mesh/mesh.py scp bundle fleet-1:/home/ec2-user/...` | `Connection timed out during banner exchange` / `Connection to UNKNOWN port 65535 timed out` (el scp usa transporte directo, bloqueado como el SSH crudo) |

## Vía que FUNCIONÓ: fleet-1 por `mesh.py ssh` (2026-12-09 22:00 MST)

`ops/mesh/mesh.py` (CLI de `~/workspace/kaggle-models-monorepo`, skill
`mesh-access`) SÍ llega a fleet-1 aunque el SSH crudo no pueda: usa su
propio transporte. Desde fleet-1 el egress a internet es total.

Comprobado en vivo por `mesh.py ssh fleet-1`:

| Prueba | Resultado |
|---|---|
| `curl https://api.github.com` | 200 en 0,05 s |
| `curl https://jellyfin.org/docs/` | 200 en 0,07 s |
| `curl http://100.74.186.103:8096/System/Info/Public` (Lenovo Jellyfin por Tailscale) | 200 en 0,17 s |
| `curl https://civerplay.inea.mx/System/Info/Public` | 200 en 0,17 s |
| `gh auth status` | Logged in como PabloArboledai, `gh` + `git` instalados |
| stdin por el canal mesh | Funciona (`echo ... \| mesh.py ssh fleet-1 'cat > archivo'`) |

## El puente para pushear: bundle por stdin (probado, con recibo)

El `scp` falla, pero el `ssh` con stdin funciona. Procedimiento
(automatizado en `push-via-fleet1.sh` en la raíz del repo):

1. Local: `git bundle create ~/workspace/.push-bridge/video-skills-monorepo.bundle HEAD`
2. Local → fleet-1 por stdin: `cat bundle | python3 ops/mesh/mesh.py ssh fleet-1 'cat > /home/ec2-user/video-skills-monorepo.bundle'` — verificar sha256 en ambos lados (2026-12-09: `46df9d82...` idéntico).
3. En fleet-1: `git clone bundle ~/video-skills-monorepo`, `git switch -c main <HEAD>` (el clon de un bundle queda en detached HEAD), `git remote set-url origin https://github.com/PabloArboledai/video-skills-monorepo.git` (el clon deja `origin` apuntando al bundle, ¡ojo!), `gh repo create ...` si el repo no existe, `git push -u origin main`.
4. Recibo: `git ls-remote origin HEAD` en fleet-1 debe ser igual al HEAD local.

**Primer push por esta vía (2026-12-09 22:01 MST):** repo creado
https://github.com/PabloArboledai/video-skills-monorepo, `main -> main`,
recibo `257c185812f93a6c7f8c22ee3fb1ba850c96e02a HEAD` verificado con
`ls-remote` + `gh repo view`.

## La misma vía para descargar docs y transcripciones

Todo lo que necesita egress directo (clonar `jellyfin/jellyfin-docs`,
`wget --mirror jellyfin.org/docs`, `yt-dlp`, `youtube-transcript-api`)
corre en fleet-1 por `mesh.py ssh fleet-1 '...'` y el resultado vuelve por
stdin/stdout o por bundle. Ejemplo:

```bash
cd ~/workspace/kaggle-models-monorepo
python3 ops/mesh/mesh.py ssh fleet-1 'git clone --depth 1 https://github.com/jellyfin/jellyfin-docs.git /home/ec2-user/jellyfin-docs && du -sh /home/ec2-user/jellyfin-docs'
```

## Orden de vías (siempre, en este orden)

1. Directo desde terminal.
2. Por fleet-1 (`mesh.py ssh fleet-1`) — y fleet-2..5 cuando haya playbook.
3. Por GitHub como puente (push desde Lenovo/fleet, pull aquí).
4. Por navegador (`browser.search` / `browser.open`).
5. Por API.

Si una vía falla, se documenta aquí con comando, error y tiempo, y se pasa
a la siguiente. Nunca se reporta "pendiente por egress" sin haber probado
las 5 en ese orden.

## Datos de fleet-1 (rutas, nunca valores)

- Tailscale 100.83.15.66, pública 18.119.47.244, `ec2-user`, Amazon Linux 2023.
- Llave: `~/workspace/aws-daniela/daniela-fleet.pem` (chmod 600).
- Registro canónico: `~/workspace/kaggle-models-monorepo/docs/SERVER_MAP.md` §12 y `docs/MESH_ACCESS.md` §10.
- fleet-4 está CAÍDO/INACCESIBLE desde ~17:39 MST Dec 7 (ver MEMORY.md); no usarlo como puente hasta que vuelva.
