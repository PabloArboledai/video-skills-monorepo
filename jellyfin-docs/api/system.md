# System + Configuration + Backup — API

Fuente: OpenAPI 12.0.0 (tabla generada, `hewel/jellyfin`) + probes en vivo
contra CiverPlay 12.4.0. Controladores: `Jellyfin.Api/Controllers/`
`SystemController.cs`, `ConfigurationController.cs`, `BackupController.cs`,
`ActivityLogController.cs`, `ClientLogController.cs`.

## GET /System/Info/Public — info pública del servidor

- **Auth: ninguna (público).** Verificado en vivo.
- **Controlador:** `SystemController.cs` (`SystemApi.get_public_system_info`).

```bash
curl -s https://civerplay.inea.mx/System/Info/Public
```

Respuesta real en vivo (2026-12-09 ~22:04 UTC, fleet-1, HTTP 200, 0,39 s):

```json
{"LocalAddress":"http://127.0.0.1:8096","ServerName":"CiverPlay","Version":"12.4.0","ProductName":"Jellyfin Server","OperatingSystem":"","Id":"7752a01bf622422ca345a4e9c6fc4ceb","StartupWizardCompleted":true}
```

Es el "ping" canónico para saber si el servidor es Jellyfin, qué versión
corre y cómo se llama. `ProductName` es siempre `"Jellyfin Server"`:
viene del ensamblado y **no se puede cambiar por API ni por UI**.

## GET /System/Info — info completa del servidor

- **Auth: token de usuario o API key.** Sin auth → **401** (verificado en
  vivo: `GET /System/Info` sin token = HTTP 401, 0,33 s).
- Devuelve versión, SO, rutas, uso de memoria, etc. Cuerpo exacto
  NO VERIFICADO en vivo (sin token en este pase).

```bash
curl -s https://civerplay.inea.mx/System/Info -H "X-Emby-Token: $JF_API_KEY"
```

## GET /System/Info/Storage — almacenamiento del servidor

- **Auth: admin.** Lista discos/carpetas y espacio. Cuerpo
  NO VERIFICADO en vivo.

```bash
curl -s https://civerplay.inea.mx/System/Info/Storage -H "X-Emby-Token: $JF_API_KEY"
```

## GET /System/Ping y POST /System/Ping — ping

- **Auth:** `GET /System/Ping` no exige auth (según spec; NO VERIFICADO
  en vivo contra 12.4.0). Respuesta: `"Jellyfin Server"` (texto plano).
- Es el health-check más barato para monitoreo.

```bash
curl -s https://civerplay.inea.mx/System/Ping
```

## GET /System/Endpoint — info del endpoint de la petición

- **Auth: token.** Devuelve si la petición es local / está en la red
  local (`IsLocal`, `IsInNetwork`). Útil para diagnosticar si se llega
  por LAN o por el proxy público. NO VERIFICADO en vivo.

## GET /GetUtcTime — hora UTC del servidor

- **Auth: ninguna** (según spec; NO VERIFICADO en vivo). Devuelve la hora
  UTC del servidor — útil para detectar desfase de reloj entre cliente y
  servidor (los tokens fallan si el reloj está muy desviado).

## GET /System/Configuration — leer la configuración del servidor

- **Auth: admin.** Devuelve la configuración completa (`ServerName`,
  puertos, red, etc.). NO VERIFICADO en vivo.

```bash
curl -s https://civerplay.inea.mx/System/Configuration -H "X-Emby-Token: $JF_API_KEY"
```

## POST /System/Configuration — escribir la configuración del servidor

- **Auth: admin.** Escribe la configuración completa (se suele leer
  primero con GET, modificar un campo y reenviar el objeto entero).
  **Peligroso:** un objeto incompleto puede pisar valores. Preferir el
  endpoint con nombre (`/System/Configuration/{key}` o
  `/System/Configuration/Branding`) antes que este. NO VERIFICADO en vivo.

## GET /System/Configuration/{key} y POST /System/Configuration/{key}

- **Auth: admin.** Leer/escribir una sección de configuración por su
  clave (`branding`, `network`, `dlna`, `system`, ...). Es la vía
  quirúrgica para tocar un solo ajuste sin reenviar todo.
  NO VERIFICADO en vivo.

## POST /System/Configuration/Branding — ver `branding.md`

Es el endpoint de escritura de branding. Se documenta en detalle en
`branding.md` (incluye la advertencia del PR #13756 sobre preservar
`SplashscreenLocation`).

## GET /System/Configuration/MetadataOptions/Default

- **Auth: admin.** Devuelve un objeto `MetadataOptions` por defecto
  (idiomas, proveedores). NO VERIFICADO en vivo.

## GET /System/Logs y GET /System/Logs/Log — logs del servidor

- **Auth: admin.**
- `GET /System/Logs`: lista los archivos de log disponibles.
- `GET /System/Logs/Log?filename=...`: descarga un log concreto.
  NO VERIFICADO en vivo (no se pidió ningún log; los logs pueden
  contener rutas y datos sensibles: no se pegan en reportes).

```bash
curl -s https://civerplay.inea.mx/System/Logs -H "X-Emby-Token: $JF_API_KEY"
```

## GET /System/ActivityLog/Entries — registro de actividad

- **Auth: admin.** Entradas de actividad (logins, reproducciones,
  escaneos) con paginación (`?limit=`). NO VERIFICADO en vivo.

## POST /ClientLog/Document — subir un log de cliente

- **Auth: token.** El cliente web sube aquí sus logs. No es un endpoint
  de lectura. NO VERIFICADO en vivo.

## POST /System/Restart y POST /System/Shutdown — reiniciar / apagar

- **Auth: admin.** Reinician o apagan el servidor Jellyfin **sin
  confirmación**. NO VERIFICADO en vivo y **no ejecutar sin snapshot
  previo y sin estar en la Lenovo** (el reinicio tira el servicio unos
  segundos; el apagado deja CiverPlay caído hasta que alguien lo
  arranque a mano en la Lenovo).

```bash
# EJEMPLOS — NO ejecutar. Solo referencia.
curl -s -X POST https://civerplay.inea.mx/System/Restart  -H "X-Emby-Token: $JF_API_KEY"
curl -s -X POST https://civerplay.inea.mx/System/Shutdown -H "X-Emby-Token: $JF_API_KEY"
```

## Backup — API de respaldos del servidor

Controlador: `BackupController.cs`. Estos endpoints existen en la API
12.0.0; **NO VERIFICADO en vivo** contra 12.4.0 (no se creó ni se
restauró ningún backup en este pase).

| Método | Ruta | Qué hace |
|---|---|---|
| `GET` | `/Backup` | Lista los backups presentes en el directorio de backups |
| `GET` | `/Backup/Manifest` | Descriptor (manifiesto) de un backup existente |
| `POST` | `/Backup/Create` | Crea un backup nuevo |
| `POST` | `/Backup/Restore` | Restaura un backup **reiniciando el servidor** y aplicándolo |

Auth: admin (según spec; NO VERIFICADO). El restore reinicia el
servidor: es una operación con parada, no se hace en caliente ni sin
snapshot previo por otro medio. Para CiverPlay el respaldo recomendado
sigue siendo el script `snapshot-civerplay.ps1` del kit
(`~/workspace/your_files/civerplay-jellyfin-kit/scripts/`), que copia
config + BD + plugins + webdir con manifiesto SHA-256.
