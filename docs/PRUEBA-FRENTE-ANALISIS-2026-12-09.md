# Prueba del pipeline video→skill en el frente de análisis (2026-12-09)

Frente: análisis cross-chat + Kaggle/API. Agente: subagente del chat de análisis.
Fecha: 2026-12-09, 15:17–15:40 MST. Repo: `video-skills-monorepo`, HEAD `a95ef88`
al inicio (commit local de difusión, sin push).

## Video elegido (con fundamento)

- **Video:** "Free Cloud GPU & 330 GB RAM for AI (Step-by-Step Kaggle Tutorial)"
- **URL:** https://www.youtube.com/watch?v=W7VwQeaPoN8
- **Por qué este:** Kaggle GPU/TPU gratis + LLMs Qwen 2.5/Llama 3 — directamente
  relevante para el frente Kaggle/API (kernels `kmap-gateway-qwen2-5-0-5b`,
  GPU en cola, Qwen 2.5 0.5B). Encontrado por búsqueda web; capítulos 0:00–4:45.
- **Canal:** NO verificado (no consta en la descripción; no se atribuye a ningún canal).

## 1. Pipeline video→skill en fleet-1

| Paso | Resultado | Evidencia |
|---|---|---|
| Instalar yt-dlp + youtube-transcript-api en fleet-1 | OK | `pip3 install --user` 15:21 MST; yt-dlp 2025.10.14; YTA 1.2.6 (sin atributo `__version__`, el import sí funciona) |
| `pipeline.sh <URL> ./out-kaggle-gpu-test` en fleet-1 | Corre entero, exit 0, **0 videos** | Step 1: yt-dlp "Sign in to confirm you're not a bot"; "videos listados: 0"; INDICE.md con 0 videos |
| Control: yt-dlp sobre `_byYjHgJo8U` (video ya en el corpus) | Mismo error | "Sign in to confirm you're not a bot" → bloqueo por IP, no por video |
| `transcript_fetch.py W7VwQeaPoN8` en fleet-1 | Falla, exit 1 | `RequestBlocked`: "YouTube is blocking requests from your IP... IPs from cloud providers are blocked" |

**Hallazgo:** YouTube bloquea TODA extracción desde la IP AWS de fleet-1
(yt-dlp y youtube-transcript-api). El pipeline funciona (corre, exit 0) pero
no puede extraer desde AWS. Vías: IP residencial, proxy, cookies (no
recomendado, riesgo de baneo) o descripción por `browser.open`.

## 2. Skills yt-dlp-download-youtube y youtube-transcript-extract

- Ambas herramientas instaladas y verificadas en fleet-1 (versiones arriba).
- Ambas chocan con el mismo bloqueo de IP de YouTube (errores arriba).
- La descripción del video SÍ se obtuvo por `browser.open` (15:35 MST):
  descripción completa + 7 capítulos + 5 proyectos. Esa es la vía que
  funcionó y con la que se hizo el tutorial #44.

## 3. Buscador local de docs (sin red)

| Prueba | Resultado |
|---|---|
| `search-docs.py "branding"` (corpus Jellyfin) | 50 resultados en 15.3 ms; 125 archivos indexados |
| `jellyfin-docs-search.sh "intro skipper"` | 5 resultados (skills/docs) |
| grep `kmap-gateway` en `~/workspace/kaggle-api-audit/` | 5 archivos (AUDIT, kernel-watch log, kmap-watch*.sh) |
| grep `qwen2.5-0.5b` en `HANDOVER-KAGGLE-ECOSISTEMA.md` | 1 resultado (línea 45) |
| grep `WATCH-COMPLETE` en `~/workspace/cross-chat/digest.md` | 0 (válido: el digest es de indicaciones, no del log de vigilancia) |

El buscador local funciona; `search-docs.py` solo indexa su propio
directorio (BASE = su carpeta), así que para los docs del frente de análisis
se usó el mismo mecanismo (grep) directamente sobre esos directorios.

## 4. fleet-1 (reintento de la sonda 15:12 MST)

| Sonda | Resultado |
|---|---|
| 15:20 MST `mesh.py ssh fleet-1 'curl github'` | `github=200 0.119588s`, exit 0 — **fleet-1 RESPONDE** |
| 15:20:39 MST chequeo repo/herramientas | Repo existe en fleet-1; yt-dlp/YTA ausentes (luego instalados) |
| 15:23 MST reintento YTA | Directo banner timeout → fallback mux OK (salida completa) |
| 15:25 MST pipeline directo | Directo banner timeout → fallback mux se cortó a mitad (rc=2) |
| 15:26 MST lanzamiento con nohup | LANZADO, exit 0 (el pipeline corrió detached y terminó) |
| 15:29 MST lanzamiento test transcripción | LANZADO, exit 0 |

La no-respuesta de las 15:12 MST fue transitoria. La ruta directa flappea
(banner timeout intermitente); los comandos cortos y los lanzamientos con
nohup pasan. Anotado en el playbook (`docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`).

## Entregables de esta prueba

- Tutorial #44: `tutorials/44-kaggle-gpu-tpu-gratis.md` + `videos/44-kaggle-gpu-tpu-gratis/{metadata.json, descripcion.txt}` — solo descripción verificada, marcado como tal.
- Skill #22: `skills/kaggle-gpu-tpu-gratis/SKILL.md` — instalada también en `~/workspace/custom-skills/kaggle-gpu-tpu-gratis/` (copia idéntica verificada por diff).
- `docs/INDICE.md`: fila #44 + totales (44 videos, 42 playlist + 2 sueltos) + nota sobre el generador.
- `docs/RESUMEN.md`: sección "Video suelto 2: Kaggle GPU/TPU gratis".
- Playbook: sección "Reintento fleet-1 + YouTube bloquea IPs AWS" en `docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`.

## Limitaciones honestas (no se ocultan)

- Sin transcripción del video #44 (bloqueo de IP de YouTube); los pasos
  detallados dentro de cada capítulo NO están verificados.
- Canal del video no verificado; duración y vistas no verificadas.
- El tutorial #44 se creó a mano siguiendo el patrón STANDALONE del #43,
  NO por `tools/generate_tutorials.py` (su plantilla es específica de
  Jellyfin: playlist, requisitos SSH/Jellyfin). Para incluir el #44 en
  re-ejecuciones del generador hay que añadir un STANDALONE2 y parametrizar
  plantilla/canal.
- El commit de difusión `a95ef88` seguía LOCAL sin push al inicio de esta
  prueba; este commit va encima. Push por fleet-1: ver recibo abajo.

## Push

- Commit local: `8e9668a` (8 archivos, +324/−1), sobre `20b4051`. **SIN PUSH.**
- `./push-via-fleet1.sh` 15:40–15:48 MST: **FALLO**. Bundle local OK (10.948.532 B,
  sha256 `0c209f33…`). Envío por trozos de 1 MB: `bundle-part-00` llegó VACÍO
  (sha256 remoto `e3b0c442…` = archivo vacío vs local `93258efd…`), luego
  `client_loop: send disconnect: Broken pipe` en los 3 intentos; directo
  rc=255, fallback mux "no lan_ip / no-password-node". Mensaje final:
  "FALLO tras 3 intentos enviando bundle-part-01", push-exit=1.
- Directo verificado bloqueado: `git ls-remote` 15 s timeout (exit 124) 15:49 MST.
- El commit queda LOCAL; el push queda PENDIENTE de que la malla se recupere
  para transferencias grandes (los comandos pequeños sí pasaban a las 15:20–
  15:29; el canal se rompió para bulk a las ~15:40). Reintentar
  `./push-via-fleet1.sh` cuando la malla se recupere. Bundle local en
  `~/workspace/.push-bridge/video-skills-monorepo.bundle`.
