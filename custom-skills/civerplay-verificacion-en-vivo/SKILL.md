# CiverPlay — Verificación en vivo de verdad

Verifica que CiverPlay en Lenovo funciona DE VERDAD, no en teoría: servidor
local, dominio público, base de datos, montajes rclone y, sobre todo, que
`cloud_todas` lista contenido. Un listado vacío o un timeout es FALLO,
nunca "lento = ok". Creada 2026-12-09 23:28 MST, orden Rubén: documentar,
generar skills nuevas y probarlas en vivo.

## Regla central

- PASS solo con evidencia en vivo: HTTP 200 + Id `7752a01b…` + ServerName
  `CiverPlay`, conteo DB leído en vivo, listado de `cloud_todas` con
  >0 entradas.
- FAIL si: HTTP no 200, Id distinto (ASUS `845294da…`), DB no responde,
  junction ausente, rclone 0 procesos, `cloud_todas` 0 entradas o timeout.
- Nunca afirmar "todo funciona" si una sola pata es FAIL. El informe
  lista PASS/FAIL por pata, con hora MST, comando y salida.

## Un solo comando (desde esta VM)

```bash
bash ~/workspace/custom-skills/civerplay-verificacion-en-vivo/verificar-lenovo.sh
# Guarda el log en ~/workspace/civerplay-asus-eliminar/verificacion-en-vivo-<fecha>.log
```

## Qué verifica, en orden

1. Jellyfin localhost Lenovo: `curl http://127.0.0.1:8096/System/Info/Public`
   por fleet-5 (`~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py`).
2. Dominio: `curl https://civerplay.com/System/Info/Public` — mismo Id.
3. DB: `sqlite3 D:\civer_media\data\data\jellyfin.db "SELECT Type, COUNT(*) FROM BaseItems GROUP BY Type;"`
4. Montajes: `dir C:\media` — 9 junctions: cloud_todas, cloud_movies,
   cloud_movies_calamaro, cloud_movies_fer, cloud_movies_miguel,
   cloud_movies_nubeplay7, cloud_music, cloud_series, cloud_audiobooks.
5. rclone: `tasklist /FI "IMAGENAME eq rclone.exe"` — >0 procesos.
6. cloud_todas: `dir C:\media\cloud_todas` con timeout 120 s en primer
   plano; si no responde, se deja en background y se reporta el resultado
   cuando llegue. 0 entradas = FAIL, aunque tarde 29 min (eso pasó el
   2026-12-09: proc_32d0dd844966, 1.752.893 ms, 0 entradas).
7. D: libre: para saber si cabe más contenido.

## No hacer

- No reiniciar Jellyfin, no rescanear, no borrar, no tocar CiverCode.
- No usar el conector de Gmail ni Cloudflare (tarjeta de aprobación).
- No copiar valores de credenciales en informes, logs ni repo.
- No probar con navegador si el API ya da el veredicto; la captura es
  evidencia extra, no sustituto del HTTP/DB/listado.

## Estado conocido (2026-12-09 23:28 MST)

PASS: servidor 200, dominio 200, DB Movie 4915 / Episode 335 / Series 15,
junctions 9/9, rclone 17 procesos.
FAIL: cloud_todas 0 entradas tras ~29 min.
Pendiente (0): purga 267, 50 cloud verificadas, metadata 174, renombres,
Ruben admin / 50 usuarios / Quick Connect / sidebar / Live TV.
