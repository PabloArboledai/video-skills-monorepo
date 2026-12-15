# Canales proporcionados por Rubén — inventario total

Orden 2026-12-15 00:57-00:59 MST: TODOS los videos de TODOS los canales, integrarlos al ecosistema, push de todo.
Enumeración flat-playlist yt-dlp vía fleet-1 (AWS, autorizado por Rubén para evitar bloqueos); transcripciones rotando nodos (HP CPU verificado OK 2026-12-15).

| Canal | Videos | Inventario |
|---|---|---|
| Compucenter33 | 174 | [compucenter33.md](compucenter33.md) |
| Human Technology | 301 | [human-technology.md](human-technology.md) |
| Hector Pulido | 103 | [hector-pulido.md](hector-pulido.md) |

**Total enumerado: 578 videos.**
Transcripciones previas en repo: 24/44 carpetas del curso Human Technology + Docker/Kaggle.
Siguiente: tandas de transcripciones por canal con pausa >=5 s, rotando HP CPU/ThinkPad/Lenovo/HP One/AWS según disponibilidad.

## Estado 2026-12-15 MST
- Curso Human Technology: transcripciones completas en GitHub (44 transcript.txt en videos/, incluye Docker/Kaggle y Compucenter33 Radarr/Sonarr).
- Tanda canales 1: 20/20 vía HP CPU (pausa 6 s). Después HP CPU quedó IpBlocked; fleet-1/fleet-3 RequestBlocked; Lenovo/HP One/ThinkPad sin responder por malla.
- Tanda 2 lista en `tanda2-ids.txt` (20 Compucenter33 recientes): correr `bajar-tanda-canales.py` en el primer nodo que responda/desbloquee, pausa >=6 s, rotando nodos.
- Reintento 2026-12-15 ~02:00 MST: Lenovo/HP One/ThinkPad/fleet-2/4/5 sin responder; fleet-1 tanda completa 0/20 RequestBlocked; fleet-3 prueba 0/3 RequestBlocked; HP CPU responde pero IpBlocked. Reintentador con enfriamiento instalado en HP CPU: tarea `CiverPlayTanda2Reintentador` cada 30 min (`~/tanda2/reintentador-tanda2.py`, log `~/tanda2/reintentador.log`); al desbloquear corre la tanda a `~/tanda2/salida2`.
- Pendiente enumerado sin transcript: Compucenter33 173, Human Technology ~259 fuera de playlist, Hector Pulido 102.
- Tanda 2 cerrada parcial 2026-12-15 tarde MST: Lenovo desbloqueó, 17/20 Compucenter33 (7.433 segmentos) en `tanda2-salida/`, últimos 3 IpBlocked. HP CPU reintentador seguía IpBlocked 14:14 MST. Tanda 3 lista en `tanda3-ids.txt`.
- Tanda 3 bloqueada 2026-12-15 ~14:50 MST: prueba 1 video (xYmSTL6YYao) IpBlocked en Lenovo, HP CPU, HP One (venv ~/tanda3-venv) y ThinkPad — misma IP pública. Reintentador con enfriamiento en Lenovo: tarea `CiverPlayTanda3Reintentador` cada 30 min, `C:\Users\Usuario\tanda3\reintentador-tanda3.py` (repo: `reintentador-tanda3.py`), log `tanda3\reintentador.log`; al desbloquear corre los 20 de `tanda3-ids.txt` con pausa 6 s a `tanda3\salida`. Integración pendiente al desbloquear: base64 a VM, `tanda3-salida/`, commit+push con recibo.
- Clones catálogo 2026-12-15 ~15:00 MST: relanzado en Lenovo vía WMI (Start-Process moría con la sesión ssh, log 0 bytes); 253→262 dirs en `F:\civerplay-catalogo\clones`, inventario 262 OK/290, log `F:\civerplay-catalogo\clonar-20261215.log`, proceso vivo. `fileflows`: clone-fallo, repo upstream no encontrado (revenz/FileFlows 404) — corregir `repo_github` en catálogo.
- Clones catálogo 2026-12-15 ~15:48 MST: **289/290 dirs** en `F:\civerplay-catalogo\clones` (265→289 en la corrida WMI; fileflows upstream 404 marcado sin reintento, uptime-kuma parcial `.git` sin completar: clonador murió en el último y su contenido quedó bloqueado por chequeo de riesgo de ejecución, no se procesó). Inventario en Lenovo `inventario-clones.json`.
- MCP E2E 2026-12-15: `tools/mcp-probar.py` prueba initialize+tools/list+tools/call de los 4 MCP (16 tools), integrado a `ci-local.sh` paso 6 y CI GitHub; CI verde, recibo GitHub `1e75267` contiene HEAD local `f6640f0`.
