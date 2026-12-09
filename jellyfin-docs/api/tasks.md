# ScheduledTasks + Sessions — API

Fuente: OpenAPI 12.0.0 (tabla generada). Controladores:
`Jellyfin.Api/Controllers/` `ScheduledTasksController.cs`,
`SessionController.cs`. **Ningún endpoint de este archivo se probó en
vivo contra CiverPlay** (todos exigen admin y no hubo API key en este
pase): método, ruta y descripción vienen del spec; los cuerpos son
esquemas según spec, NO VERIFICADO.

## ScheduledTasks — tareas programadas

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/ScheduledTasks` | admin | Lista todas las tareas (id, nombre, estado, último resultado, triggers) |
| `GET` | `/ScheduledTasks/{taskId}` | admin | Una tarea por id |
| `POST` | `/ScheduledTasks/Running/{taskId}` | admin | **Arranca una tarea** |
| `DELETE` | `/ScheduledTasks/Running/{taskId}` | admin | **Para una tarea en curso** |
| `POST` | `/ScheduledTasks/{taskId}/Triggers` | admin | Actualiza los triggers (programación) de una tarea |

```bash
# Lista de tareas
curl -s https://civerplay.inea.mx/ScheduledTasks -H "X-Emby-Token: $JF_API_KEY"

# Arrancar el escaneo de biblioteca por su tarea (la Key es "RefreshLibrary")
# 1) buscar el Id en GET /ScheduledTasks (o arrancar el scan directo con
#    POST /Library/Refresh, ver library.md)
TASK_ID="<id-de-RefreshLibrary>"
curl -s -X POST "https://civerplay.inea.mx/ScheduledTasks/Running/$TASK_ID" \
  -H "X-Emby-Token: $JF_API_KEY"
# Respuesta: 204 No Content (según spec; NO VERIFICADO en vivo)
```

Ejemplo de respuesta de `GET /ScheduledTasks` (esquema según spec,
NO VERIFICADO en vivo):

```json
[{"Id": "<uuid>", "Key": "RefreshLibrary", "Name": "Scan Media Library",
  "Description": "Scans the media library for new media.",
  "Category": "Library", "IsHidden": false, "State": "Idle",
  "LastExecutionResult": {"Status": "Completed",
   "StartTimeUtc": "2026-12-09T00:00:00Z", "EndTimeUtc": "2026-12-09T00:01:00Z"}}]
```

Tareas útiles para scripts de mantenimiento: `RefreshLibrary` (scan),
`RefreshChapterImages` (capítulos), `CleanTranscode` (limpiar
transcodificados), `DeleteCache` / `CleanCache` (según versión).
Los nombres exactos de `Key` salen de `GET /ScheduledTasks` en vivo —
no asumirlos.

## Sessions — sesiones y control remoto

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/Sessions` | admin | Sesiones activas (usuario, cliente, dispositivo, IP, qué reproduce, transcodificando o directo) |
| `POST` | `/Sessions/Capabilities` | usuario | Actualiza las capacidades del dispositivo |
| `POST` | `/Sessions/Capabilities/Full` | usuario | Actualiza las capacidades completas |
| `POST` | `/Sessions/{sessionId}/User/{userId}` | admin | Añade un usuario a una sesión |
| `DELETE` | `/Sessions/{sessionId}/User/{userId}` | admin | Quita un usuario de una sesión |
| `POST` | `/Sessions/{sessionId}/Viewing` | admin | Ordena a una sesión navegar a un ítem/vista |
| `POST` | `/Sessions/{sessionId}/Playing` | admin | Ordena reproducir un ítem en esa sesión |
| `POST` | `/Sessions/Playing` | usuario | Reporta inicio de reproducción |
| `POST` | `/Sessions/Playing/Progress` | usuario | Reporta progreso |
| `POST` | `/Sessions/Playing/Stopped` | usuario | Reporta fin de reproducción |
| `POST` | `/Sessions/Playing/Ping` | usuario | Ping de sesión de reproducción |
| `POST` | `/Sessions/{sessionId}/Playing/{command}` | admin | Playstate remoto (`PlayPause`, `Stop`, `NextTrack`, ...) |
| `POST` | `/Sessions/{sessionId}/Message` | admin | Muestra un mensaje en el cliente |
| `POST` | `/Sessions/{sessionId}/Command` | admin | Comando general completo |
| `POST` | `/Sessions/{sessionId}/Command/{command}` | admin | Comando general (`GoHome`, `GoToSearch`, `DisplayContent`, ...) |
| `POST` | `/Sessions/{sessionId}/System/{command}` | admin | Comando de sistema al cliente |
| `POST` | `/Sessions/Viewing` | usuario | Reporta qué se está viendo |
| `POST` | `/Sessions/Logout` | usuario | Cierra la sesión del token actual |

```bash
# Quién está viendo qué ahora mismo (admin)
curl -s https://civerplay.inea.mx/Sessions -H "X-Emby-Token: $JF_API_KEY"

# Mandar un mensaje a una sesión (p. ej. aviso de mantenimiento)
curl -s -X POST "https://civerplay.inea.mx/Sessions/<sessionId>/Message" \
  -H "X-Emby-Token: $JF_API_KEY" -H "Content-Type: application/json" \
  -d '{"Header":"CiverPlay","Text":"Mantenimiento en 5 minutos","TimeoutMs":10000}'
# Cuerpo exacto NO VERIFICADO en vivo (esquema según spec/SDK).
```

Para verificar el rebranding en un cliente concreto (TV, móvil), la
sesión dice desde qué cliente se conectó y qué está viendo — útil para
confirmar que el logo nuevo llega a ese dispositivo y no solo al
navegador de escritorio.
