---
name: jellyfin-troubleshooting
description: "Cuando algo falla en Jellyfin y hay que diagnosticar sin adivinar: reproducción, red, logs, biblioteca que no identifica, DB bloqueada, cuenta bloqueada, permisos rotos, dispositivos sin progreso, tex"
---

# jellyfin-troubleshooting

## Cuándo usarla
Cuando algo falla en Jellyfin y hay que diagnosticar sin adivinar: reproducción, red, logs, biblioteca que no identifica, DB bloqueada, cuenta bloqueada, permisos rotos, dispositivos sin progreso, texto en cajas.

## Fuente
`jellyfin-docs/general/administration/troubleshooting.md` (upstream 9a73aca, 2026-12-07).

## Primero: los logs
- Revisar logs en consola web o en el directorio de logs del servidor. Si un medio no transcodifica, mirar primero los logs de ffmpeg.
- Sin logs de tráfico web ni por LAN: el servidor ni siquiera fue alcanzado — dirección incorrecta o problema de red, no de Jellyfin.

## Red
- HTTP sí, HTTPS no: error de certificado. Jellyfin usa PFX; si se creó con contraseña, hay que ponerla en Settings → Networking.
- Local sí, fuera de LAN no: port forwarding del router.
- Dispositivos activos sin progreso: reloj del servidor desincronizado. En systemd: `timedatectl set-ntp true` y reiniciar Jellyfin.

## Debug logging (solo durante el diagnóstico)
- Crear/editar `logging.json` en el directorio de config con `Serilog.MinimumLevel.Default: Debug`. Si el archivo ya existía antes del arranque, se recarga solo; si se creó después, hay que reiniciar.
- Ojo: cargar la home genera más de 4.000 líneas. NO dejar debug encendido en producción. Al terminar, quitar el `logging.json` o volver a `Information` con overrides `Microsoft: Warning`, `System: Warning`. Los mensajes debug llevan tag `DBG`. Comprimir los logs antes de compartirlos.

## Monitoreo en tiempo real (inotify)
- Solo ciertos filesystems. NFS y rclone NO soportan inotify; alternativa: union fs como mergerfs.
- Error `The configured user limit (8192) on the number of inotify watches has been reached`: subir a 524288 — Debian/RedHat: `echo fs.inotify.max_user_watches=524288 | sudo tee -a /etc/sysctl.d/40-max-user-watches.conf && sudo sysctl -p`; Arch: mismo archivo con `sudo sysctl --system`. En Docker se hace en el host, no en el contenedor.

## Cuenta bloqueada / permisos de admin rotos (SQL, con backup antes)
- **Siempre copiar primero:** `cp jellyfin.db jellyfin.db.bck`. Un cambio manual mal hecho puede destruir la instancia.
- Desbloquear: `UPDATE Users SET InvalidLoginAttemptCount = 0 WHERE Username = 'LockedUserName';` + `UPDATE Permissions SET Value = 0 WHERE Kind = 2 AND UserId IN (SELECT Id FROM Users WHERE Username = 'LockedUserName');`
- Ver permisos: `SELECT Permissions.Value,Permissions.Kind,Users.Username FROM Permissions INNER JOIN Users ON Permissions.UserID = Users.Id;`
- Reparar admin: `UPDATE Permissions SET Value = 1 WHERE (Kind = 0 OR Kind = 3 OR Kind = 4 OR Kind = 5 OR Kind = 6 OR Kind = 7 OR Kind = 8 OR Kind = 9 OR Kind = 10 OR Kind = 11 OR Kind = 12 OR Kind = 13 OR Kind = 14 OR Kind = 15 OR Kind = 16 OR Kind = 17 OR Kind = 18 OR Kind = 19 OR Kind = 20 OR Kind = 21) AND UserId IN (SELECT Id FROM Users WHERE Username = 'AdminUsername');` Los permisos sobrantes se quitan luego en la web UI.
- DB default en Linux: `/var/lib/jellyfin/data/jellyfin.db`; otras rutas en la skill `jellyfin-server-configuration`.

## DB bloqueada ("Database Locked")
1. Bajar el límite de tareas de escaneo en paralelo en el Dashboard (si está en 0, poner la mitad de los cores).
2. Si no basta: parar Jellyfin, editar `database.xml` en config, `LockingBehavior`: `NoLock` (default) → `Optimistic` (reintenta escrituras) → `Pessimistic` (bloquea lecturas en cada escritura, impacto grande de rendimiento, solo si Optimistic no ayuda). Arrancar de nuevo.
3. En LXC no hay solución prevista: migrar a VM completa o Docker.

## Biblioteca que no identifica
Sacar el ítem de la carpeta, escanear manual (Dashboard → Libraries → Scan library → Refresh), renombrar archivos/carpetas según la doc oficial de shows/movies, volver a meterlo sin subcarpetas extra entre la raíz y el medio, escanear de nuevo.

## Texto en cajas / desinstalar en macOS
- Texto ☐☐☐☐: faltan fuentes del idioma. Portadas: fuentes del sistema en el servidor. Subtítulos: depende del cliente (ver Fonts en `jellyfin-server-configuration`).
- Desinstalar en macOS: borrar `~/.config/jellyfin`, `~/.cache/jellyfin`, `~/.local/share/jellyfin`.
