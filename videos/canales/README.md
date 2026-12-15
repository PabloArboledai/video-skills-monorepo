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
- Pendiente enumerado sin transcript: Compucenter33 173, Human Technology ~259 fuera de playlist, Hector Pulido 102.
