# Monitor tiempo real pipeline Seerr → CiverPlay (HP One)

Servicio solo-lectura `tools/pipeline-monitor.py` (stdlib) en HP One,
sin depender de la VM. Dashboard `/`, API `/api/pipeline`,
`/api/pipeline/historico`, `/salud` en puerto 18794
(127.0.0.1 + LAN 192.168.1.134). Sondeo cada 20 s a Seerr, Radarr,
Sonarr, qBittorrent, manifiesto del puente HP→Lenovo y CiverPlay
(Lenovo). No busca, no descarga, no configura indexers.

- Tiempos por paso/película desde marcas reales: Seerr `createdAt`,
  Radarr/Sonarr `added` e `history` (grabbed/importado), primera vez
  observado en cola/manifiesto, Seerr `media.status=5` = en CiverPlay.
  Cada marca lleva su fuente en `fuente_marca`.
- ETA medido: descarga = bytes restantes / velocidad medida por
  muestras propias; total = descarga + medianas históricas reales de
  importar+puente+CiverPlay. Sin histórico de un tramo, ETA total
  `null` y `eta_total_faltan` dice qué falta. Nunca inventado.
- Estado persistente en HP One `~/civerplay-pipeline-monitor/`
  (`estado.json`, `eventos.jsonl`, `ultimo.json`), nada en /tmp.
  Credenciales solo por ruta (config.xml/settings.json), nunca valores.
- Watchdog cron en HP One: `*/2` salud o relanzar + `@reboot`
  (líneas marcadas `pipeline-monitor-watchdog`).
- Reversión: quitar esas líneas de crontab (respaldo previo anotado
  en el informe del frente) y matar el proceso del puerto 18794;
  el estado queda en su carpeta, nada más se toca.
- Pruebas: `python3 tools/pipeline-monitor.py --selftest`.
