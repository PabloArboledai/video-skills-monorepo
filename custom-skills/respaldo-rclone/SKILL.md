---
name: respaldo-rclone
description: "Back up with rclone/tar/S3/Drive: double hash/size verification before deleting anything, never delete without verifying, snapshots to Drive and S3, restore checks. Use for any backup, evacuation, sync or snapshot of servers, repos or media."
---

# Respaldo (rclone / tar / S3 / Drive)

## Objetivo

Respaldar sin perder nada jamás: copia verificada por hash y tamaño
antes de borrar el origen, doble verificación antes de cualquier
borrado, snapshots a Drive y S3, y restauración probada.

Origen: inventario de agentes y acciones 2026-12-10 01:07 MST
(`~/workspace/.reports/inventario-agentes-acciones-2026-12-10.md`,
patrón 5). La skill `drive-dedup` es solo lectura de duplicados, no
respalda; ninguna skill cubría el respaldo.

## Cuándo usarla

- Evacuar/respaldar un servidor (ThinkPad, ASUS, Lenovo, HP One,
  HP CPU, fleet-4/fleet-5).
- Sincronizar a S3 o a Drive (rclone).
- Hacer snapshots periódicos de sistemas/contenedores (PUSH ALWAYS:
  snapshots completos cada cierto tiempo, al servidor local rápido
  y a Drive).
- Restaurar desde un respaldo.
- Borrar un origen tras migrarlo (solo tras doble verificación).

## Reglas duras

1. **Borrar solo con doble verificación** (hash/tamaño en S3 y/o
   Drive). Scripts de borrado por lista: normalizar `/` vs `\` +
   guarda `keptUnverified > 0` (si algo no se verificó, se queda).
2. **Nunca borrar sin verificar.** Mover solo una parte no
   desbloquea nada si el problema es de cuota total; vaciar la
   cuenta entera sí (ver migración).
3. **Todo se versiona** (commit + push con recibo; ver skill
   `despliegue-push-recibo`); nada queda solo en local salvo los
   valores de credenciales.
4. **Nada en temporales:** ningún respaldo vive en `/tmp` (ni
   `D:\Temp` en Lenovo). Todo en carpetas persistentes de
   `~/workspace/` que nunca se borran.
5. **Reversibilidad siempre:** cada cambio reversible; si no
   funciona, se deja como estaba.
6. **Nunca parar lo que corre:** un respaldo en curso no se para
   ni se pivota a mitad de camino; el método nuevo solo a lo
   pendiente.

## Pasos exactos

### 1. Inventariar antes de copiar

```bash
# Qué hay, cuánto pesa, dónde vive:
du -sh <origen>/*
rclone about <remoto>:            # cuota: total / usado / libre
rclone size <remoto>:<ruta>       # tamaño del destino actual
```

- Anotar antes/después: tamaño origen, libre en destino, cuota.
- Evidencia real: respaldo ThinkPad / evacuación ASUS verificada
  en Drive (ag2.tar + tar verificados) — `~/MEMORY.md` /
  ALIGNMENT_SYNTHESIS. Tars fleet-4 y fleet-5, 2026-12-09 —
  `~/workspace/.reports/tar-fleet-4-2026-12-09.md`,
  `tar-fleet-5-2026-12-09.md`.

### 2. Copiar con verificación (rclone)

```bash
# Copia con checksum y progreso; --dry-run primero para ver qué haría:
rclone copy <origen> <remoto>:<ruta> --checksum --progress --dry-run
rclone copy <origen> <remoto>:<ruta> --checksum --progress
# Verificación por archivo (tamaño + hash):
rclone check <origen> <remoto>:<ruta> --one-way
```

- `--checksum` compara por hash, no solo por tamaño/fecha.
- `rclone check` es la verificación: 0 diferencias = copia buena.
- Para cuentas Drive con cuota llena, la copia server-side no
  consume subida local; verificar igual por archivo.

### 3. Tar local (servidores / repos)

```bash
tar -czf ~/workspace/respaldos/<nombre>-<fecha>.tar.gz -C <padre> <carpeta>
sha256sum ~/workspace/respaldos/<nombre>-<fecha>.tar.gz | tee ~/workspace/respaldos/<nombre>-<fecha>.sha256
# Verificar el tar antes de darlo por bueno:
tar -tzf ~/workspace/respaldos/<nombre>-<fecha>.tar.gz > /dev/null && echo "TAR OK"
sha256sum -c ~/workspace/respaldos/<nombre>-<fecha>.sha256
```

- Guardar el `.sha256` junto al tar. Verificar el hash antes de
  borrar el original y después de copiarlo a otro destino.

### 4. S3

```bash
# Sync con verificación (ejemplo con AWS CLI; credenciales por
# perfil/rol, nunca en claro en el comando):
aws s3 sync <origen> s3://<bucket>/<ruta> --delete --dryrun
aws s3 sync <origen> s3://<bucket>/<ruta> --delete
# Verificación: conteo y tamaño en ambos lados:
aws s3 ls s3://<bucket>/<ruta> --recursive --summarize
```

- Evidencia real: sync S3 149/149, 2026-12-07 23:26 MST; luego
  IAM denegado desde 03:44 MST (10ª vez) — si S3 deniega, se
  reporta el error exacto con hora, no se asume que "luego pasa"
  (`~/MEMORY.md`).
- Si el acceso S3 está denegado, el respaldo a S3 queda BLOQUEADO:
  usar Drive/local y registrar el bloqueo con su evidencia.

### 5. Doble verificación antes de borrar el origen

1. Verificación 1: `rclone check` o `sha256sum -c` → 0 diferencias.
2. Verificación 2: segunda lectura independiente (otro comando o
   ≥90 s después): conteo de archivos + tamaño total en destino
   == origen.
3. Solo entonces borrar el origen (o mandarlo a papelera, nunca
   borrado permanente directo si hay papelera).
4. Si `keptUnverified > 0`: NO se borra nada de lo no verificado.

- Incidente que motiva la regla: 11 carpetas CON video borradas
  permanentes por error 2026-12-09 23:37 MST por purge por ruta
  ambiguo con nombres duplicados (30 nombres, 60 filas; el
  inventario atribuyó los archivos de ambos gemelos a la primera
  fila). Mitigación: en los 11 casos el gemelo con video seguía
  vivo. Detalle:
  `~/workspace/civerplay-inspeccion-drive/INCIDENTE-borrado-11-duplicados-con-video-2026-12-09.md`.

### 6. Snapshots

- Snapshots completos de todos los sistemas cada cierto tiempo
  (en especial el sistema de contenedores), al servidor local
  rápido y a Drive. Regla completa: `docs/SNAPSHOTS-ECOSISTEMA.md`
  (repo kaggle-models-monorepo).
- Cada snapshot lleva: fecha MST, origen, destino, hash, conteo de
  archivos, tamaño, y resultado de la verificación.

### 7. Restauración (probarla, no asumirla)

```bash
# Restaurar a una ruta temporal de PRUEBA (en ~/workspace/, nunca /tmp):
mkdir -p ~/workspace/respaldos/prueba-restauracion-<fecha>
tar -xzf ~/workspace/respaldos/<nombre>-<fecha>.tar.gz -C ~/workspace/respaldos/prueba-restauracion-<fecha>
# Verificar contenido restaurado (conteo + un archivo clave):
find ~/workspace/respaldos/prueba-restauracion-<fecha> -type f | wc -l
```

- Un respaldo sin restauración probada es solo un archivo. La
  prueba de restauración se hace al menos una vez por snapshot
  importante.

## Qué NO hacer

- No borrar el origen sin doble verificación (hash/tamaño) ni con
  `keptUnverified > 0`.
- No borrar permanente directo si hay papelera: primero a papelera,
  verificar, luego vaciar.
- No usar purge por ruta ambigua con nombres duplicados: borrar por
  ID con GET previo (solo si `trashed=true` y el nombre coincide).
- No guardar respaldos en `/tmp` ni en `D:\Temp`.
- No parar un respaldo en curso para cambiar de método.
- No asumir que S3/Drive recibió: verificar con `rclone check` /
  `ls --summarize` y anotar antes/después.
- No copiar valores de credenciales en informes, logs ni repo:
  solo nombres de perfiles, buckets y rutas.

## Evidencia esperada

Tabla antes/después por respaldo, con hora MST:

| Respaldo | Origen | Destino | Tamaño | Verificación | Estado |
|---|---|---|---|---|---|
| tar fleet-5 | fleet-5:/… | Drive | 1,2 GB | sha256 OK + check 0 dif. | OK |
| sync S3 | ~/workspace/… | s3://… | 149 arch. | ls 149/149 | OK / BLOQUEADO (IAM) |

- Informe en `~/workspace/.reports/` con fecha MST. Hashes
  guardados junto a cada tar.
