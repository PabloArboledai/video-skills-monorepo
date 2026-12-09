# Automatización CONTINUA — video-skills-monorepo

Orden Rubén 15:14 MST Dec 9: crear y probar cada minuto, absorbiendo
documentación y probándolo todo. Frente: LA AUTOMATIZACIÓN que mantiene
trabajando a los demás frentes (docs Jellyfin, rebranding, difusión,
pruebas). No es un frente de contenido: no duplica a a84df58a
(docs+rebranding), ca0c3b91 (difusión) ni 7f221d20 (pruebas completas).

## Reporte (corrección Rubén 15:21 MST — manda sobre la regla anterior)

~~Silencio en chat~~ — CANCELADO por orden de Rubén 15:21 MST: NO en
silencio, REPORTA TODO EL TIEMPO. A Rubén no le importa que lo inundemos:
lo que más quiere es que nos mantengamos trabajando todo el tiempo Y que
le estemos reportando todo el tiempo. Cada corrida de cada cron reporta
en el chat qué absorbió/probó/construyó, con evidencia. El reporte es
parte del trabajo, no un extra. Los resultados siguen guardándose en
`automation/` (PROGRESO.md + logs) además de reportarse.

## El loop: crear → probar → absorber → probar

```
docs oficiales (jellyfin.org, upstream 9a73aca, ya en jellyfin-docs/)
  → absorber-docs.py: una sección por ciclo → checklist + skill/tool si aplica
  → probar-jellyfin.sh: probes de SOLO LECTURA por fleet-1 contra CiverPlay
  → cycle.sh: un ciclo = 1 absorción + 1 probe + PROGRESO.md + commit local
  → push-via-fleet1.sh: push con recibo (lo hace el cron pesado, no cada minuto)
```

Vía viva: `mesh.py ssh fleet-1` (egress directo desde esta VM da timeout
8 s; fleet-1 da github 200 en 0,05 s, CiverPlay 200 en 0,17 s).
Ver `docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`.

## Archivos

| Archivo | Qué hace |
|---|---|
| `loop-cada-minuto.sh` | Chequeo ligero (<60 s, solo local): lock, estado, humo de `search-docs.py`, cola pendiente. Sin red pesada, sin push. |
| `cycle.sh` | Un ciclo completo: 1 absorción + 1 probe + PROGRESO.md + commit local. Lo corre el cron de 30 min y el de 6 h. |
| `absorber-docs.py` | Toma la siguiente sección sin absorber de `jellyfin-docs/general/`, genera su checklist en `automation/absorbidos/<slug>.md` y avanza el puntero en `state.json`. |
| `probar-jellyfin.sh` | Probes de solo lectura por fleet-1: `System/Info/Public`, `Branding/Configuration`, `Branding/Css.css`, splash. Log con fecha/hora en `automation/logs/`. |
| `state.json` | Checkpoint: siguiente doc, siguiente probe, último HEAD upstream visto, contadores. |
| `PROGRESO.md` | Tablero vivo: qué se absorbió, qué se probó, qué pasó, qué falló y su vía alternativa. Solo "probado" con evidencia. |
| `logs/` | Un log por corrida de probe (fecha-hora en el nombre). |

## Crons (ver `cron.list`, ids estables)

| Cron | Cada | Qué hace | Reporta |
|---|---|---|---|
| `video-skills-loop-1min` | 1 min | `loop-cada-minuto.sh` (ligero, local, sin red pesada) | Silencio en chat; solo PROGRESO.md |
| `video-skills-ciclo-30min` | 30 min | `cycle.sh` (1 absorción + 1 probe + commit local) | Silencio en chat; solo PROGRESO.md |
| `video-skills-resumen-6h` | 6 h | Resumen desde PROGRESO.md + push por fleet-1 con recibo | SÍ, resumen al chat que creó el trabajo |

Si un cron se coalescea por cola llena, se documenta en PROGRESO.md
(fecha, cron, causa) y NO se reintenta a ciegas: la siguiente corrida
retoma desde `state.json`. Ninguna corrida debe durar más que su cadencia.

## Seguridad

- Nunca tocar CiverCode, nunca parar nada que corre.
- Probes de solo lectura. Escritura en Jellyfin vivo: NUNCA desde aquí
  (solo staging, o con respaldo + reversión documentada y orden expresa).
- Nunca secretos en el repo ni en logs. Nunca `/tmp` para trabajo:
  todo a `~/workspace/video-skills-monorepo/automation/`.
- Push solo por `./push-via-fleet1.sh`, nunca `--force`.

## Parada

El loop no tiene fecha de fin: lo para Rubén, o se desactiva con
`cron.update ... enabled:false` en los 3 crons. Al parar, PROGRESO.md
anota fecha, motivo y qué quedó pendiente (puntero en `state.json`).
