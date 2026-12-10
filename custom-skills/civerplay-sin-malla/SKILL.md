---
name: civerplay-sin-malla
description: "Controla el servidor Lenovo y Jellyfin CiverPlay desde esta VM SIN la malla: dominio publico, API key, GitHub como puente push/pull, navegador y Cloudflare, con la malla solo como ultimo recurso y cola local si todo cae. Usar siempre que la malla este caida, lenta o no responda, o cuando Ruben pida trabajar sin malla."
---

# CiverPlay sin malla — controlar todo desde aqui, por todos los medios

Orden Ruben 14:20 MST Dec 9: todos los agentes deben poder hacer todo desde
aqui, sin necesidad de la malla, para que si vuelve a haber una conexion
muerta o un bloqueo puedan seguir por todos los medios posibles.

## Regla de oro

**La malla es el ULTIMO medio, nunca el primero.** Antes de usar
`ops/mesh/mesh.py`, el agente prueba en orden: dominio publico, GitHub,
navegador. Si un medio falla, pasa al siguiente sin quedarse esperando.
**Nunca quedarse callado ante una caida: se reporta en <1 min y se sigue
por otro medio.** Nada se reinicia, nada en C:.

## Medios, en orden de fallback

| # | Medio | Para que sirve | Como se usa |
|---|---|---|---|
| 1 | Dominio publico `https://civerplay.inea.mx` | Todo Jellyfin por API: info, conteos, refresh, playback, bibliotecas | `curl https://civerplay.inea.mx/System/Info/Public` (sin auth). Con key: header `X-Emby-Token: <key>` |
| 2 | GitHub como puente | Mover codigo/resultados sin malla: push desde Lenovo -> GitHub -> pull aqui (y viceversa) | En Lenovo: `git push`; aqui: `git pull`. Lenovo tiene internet directo a GitHub aunque la malla caiga |
| 3 | Navegador (browser task, agente principal) | Dashboard, login admin, crear API key, cambiar nombre/config, capturas | El agente principal lanza la browser task; el subagente NO puede |
| 4 | Cloudflare (API directa) | Tunel, DNS, cache; verificar que `civerplay.inea.mx` resuelve y el tunel esta vivo | API directa con token de `~/.config/cloudflare/`, nunca el conector (pide tarjeta) |
| 5 | Mesh Tailscale | Solo si 1-4 fallan: SSH/SCP a Lenovo/ASUS/HP One/ThinkPad | `python3 ops/mesh/mesh.py ssh lenovo-escritorio-cpu <cmd>` (ver skill `mesh-access`) |
| 6 | Cola local | Si TODO cae: el trabajo se encola y se ejecuta al volver un medio | `python3 ~/workspace/civerplay-control/civerplay-control.py queue add "<tarea>"` |

## La herramienta unica

`~/workspace/civerplay-control/civerplay-control.py` (stdlib only; copia en
el monorepo: `ops/civerplay-control/civerplay-control.py`).

```bash
python3 ~/workspace/civerplay-control/civerplay-control.py status
# estado de cada medio con tiempos; sale con 1 si ninguno vive

python3 ~/workspace/civerplay-control/civerplay-control.py jellyfin
python3 ~/workspace/civerplay-control/civerplay-control.py jellyfin-counts
python3 ~/workspace/civerplay-control/civerplay-control.py github
python3 ~/workspace/civerplay-control/civerplay-control.py queue add "lanzar bloque 1 playback"
python3 ~/workspace/civerplay-control/civerplay-control.py queue list
```

## Auth Jellyfin (sin malla)

- API key en `~/.config/civerplay/jellyfin-token` (chmod 600). Nunca se
  imprime ni se escribe en informes/chat. Sin key, solo endpoints publicos.
- El 400 de `AuthenticateByName` y el 401 de keys viejas NO son bloqueo
  general: la key `cinema-cache` funciono a las 13:00 MST Dec 9 y la key
  fresca `civerplay-fresca` se creo en Dashboard como admin 14:02 MST Dec 9.
  Probar siempre la key fresca antes de declarar bloqueo.
- Generar una key (admin): `https://civerplay.inea.mx` -> avatar -> Panel de
  control -> API Keys -> New API Key -> nombre -> Create -> **copiar el valor
  en ese momento, solo se muestra una vez**.

## Skills que ya existen (usarlas, no duplicarlas)

- `civerplay-jellyfin`: bibliotecas/secciones con `ops/civerplay/jellyfin_tool.py`
- `civerplay-auto`: limpieza nombres/postadas, `verify-all --resume`
- `civerplay-speed`: medicion de velocidad por pelicula y para todas
- `civerplay-verify`: verificacion playback/plataforma/Drive, BD `civerplay.db`
- `audio-lang-detect`: idioma de audio con faster-whisper
- `mesh-access`: malla, SOLO como ultimo recurso

## Auditoria 14:20 MST Dec 9 (lo que faltaba y se creo con esta skill)

- Faltaba: un medio sin malla documentado y una herramienta unica de
  estado/fallback; todas las skills existentes dependian de mesh para
  desplegar/ejecutar en Lenovo.
- Medido en la auditoria: dominio publico `000` (timeout 15 s) y GitHub API
  `000` — el egress de ESTA VM estaba caido en ese momento, no solo la malla.
  Por eso el medio 2 (GitHub) se hace **desde Lenovo** (internet directo) y
  aqui solo `git pull` cuando el egress vuelve; y el medio 6 (cola local)
  existe para no perder trabajo mientras todo esta caido.
- Manual completo: `~/workspace/civerplay-control/MANUAL-SIN-MALLA.md`.
