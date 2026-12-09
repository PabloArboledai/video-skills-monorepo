# Users + Auth + API keys — API

Fuente: OpenAPI 12.0.0 (tabla generada). Controladores:
`Jellyfin.Api/Controllers/` `UserController.cs`, `ApiKeyController.cs`,
`QuickConnectController.cs`, `SessionController.cs` (en parte),
`UserLibraryController.cs`. **Ningún endpoint de este archivo se probó
en vivo contra CiverPlay** (todos exigen token o admin y no hubo API key
en este pase): método, ruta y descripción vienen del spec; los cuerpos
son esquemas según spec, NO VERIFICADO.

Usuarios actuales de CiverPlay (según kit): `admin`, `Ruben`.

## Auth — login

### POST /Users/AuthenticateByName — login por usuario y contraseña

- **Auth: ninguna** (es el login). Devuelve `AccessToken` + `User.Id`.
- **Cuerpo:**

```bash
curl -s -X POST https://civerplay.inea.mx/Users/AuthenticateByName \
  -H "Content-Type: application/json" \
  -d '{"Username":"admin","Pw":"<contraseña>"}'
```

Respuesta (esquema según spec, NO VERIFICADO en vivo):

```json
{"User": {"Id": "<uuid>", "Name": "admin", "ServerId": "7752a01bf622422ca345a4e9c6fc4ceb"},
 "AccessToken": "<token>",
 "ServerId": "7752a01bf622422ca345a4e9c6fc4ceb",
 "SessionInfo": {"Id": "<uuid>", "UserId": "<uuid>", "UserName": "admin"}}
```

El `AccessToken` se usa después como `Token="..."` dentro del header
`Authorization: MediaBrowser ...` (ver `README.md`). La contraseña
**nunca** se escribe en un archivo del repo ni en un reporte: se pasa
por variable de entorno o se lee de la bóveda en el momento.

### POST /Users/AuthenticateWithQuickConnect y QuickConnect

- `POST /QuickConnect/Initiate` (sin auth): inicia un Quick Connect y
  devuelve un código de 6 dígitos.
- `POST /QuickConnect/Authorize` (admin/usuario autorizado): autoriza el
  código pendiente.
- `GET /QuickConnect/Connect`: consulta el estado (devuelve el token
  cuando se autoriza).
- `GET /QuickConnect/Enabled`: si Quick Connect está activado.
- Es el flujo "escribo un código en el móvil/TV" — útil para la Xbox/TV
  sin teclado. NO VERIFICADO en vivo.

### POST /Users/ForgotPassword y POST /Users/ForgotPassword/Pin

- Inicia el reseteo de contraseña y canjea el PIN. Requiere proveedor
  de reseteo configurado. NO VERIFICADO en vivo.

## Usuarios

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/Users` | admin | Lista todos los usuarios |
| `GET` | `/Users/Public` | **ninguna** | Usuarios visibles en la pantalla de login (nombre + avatar, sin datos sensibles) |
| `GET` | `/Users/Me` | usuario | El usuario del token actual |
| `GET` | `/Users/{userId}` | admin o propio | Un usuario por Id |
| `POST` | `/Users/New` | admin | **Crea un usuario** (`{"Name": "..."}`) |
| `POST` | `/Users` | admin | Actualiza un usuario |
| `DELETE` | `/Users/{userId}` | admin | **Borra un usuario** |
| `POST` | `/Users/Password` | admin o propio | Cambia la contraseña |
| `POST` | `/Users/{userId}/Policy` | admin | Cambia la política (permisos, acceso a bibliotecas, admin...) |
| `POST` | `/Users/Configuration` | usuario | Actualiza la configuración del usuario |
| `GET` | `/Users/{userId}/Views` | usuario | Vistas (bibliotecas) del usuario |
| `GET` | `/UserViews` | usuario | Vistas del usuario actual |

```bash
# Lista de usuarios (admin)
curl -s https://civerplay.inea.mx/Users -H "X-Emby-Token: $JF_API_KEY"

# Usuarios públicos (sin auth — lo que ve la pantalla de login)
curl -s https://civerplay.inea.mx/Users/Public

# Crear usuario (admin)
curl -s -X POST https://civerplay.inea.mx/Users/New \
  -H "X-Emby-Token: $JF_API_KEY" -H "Content-Type: application/json" \
  -d '{"Name":"Invitado"}'
```

### Avatares

- `GET /UserImage` (usuario): foto de perfil del usuario actual.
- `POST /UserImage` (usuario): **pone la foto de perfil**
  (cuerpo: imagen; ver `ImageApi.post_user_image`).
- `DELETE /UserImage` (usuario): borra la foto de perfil.
- Los avatares del kit (`assets/avatar.png`, leoncito) se suben por aquí
  o por Dashboard → Usuarios → imagen. NO VERIFICADO en vivo el
  `Content-Type` exacto aceptado en 12.4.0 (en 10.x era la imagen
  binaria con `Content-Type: image/png`).

## API keys

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/Auth/Keys` | admin | Lista las API keys |
| `POST` | `/Auth/Keys` | admin | **Crea una API key** (`{"App": "nombre"}`) |
| `DELETE` | `/Auth/Keys/{key}` | admin | **Revoca una API key** |
| `GET` | `/Auth/Providers` | admin | Proveedores de autenticación |
| `GET` | `/Auth/PasswordResetProviders` | admin | Proveedores de reseteo de contraseña |

```bash
# Crear una key llamada "civerplay-scripts" (admin)
curl -s -X POST https://civerplay.inea.mx/Auth/Keys \
  -H "X-Emby-Token: $JF_API_KEY" -H "Content-Type: application/json" \
  -d '{"App":"civerplay-scripts"}'
# Respuesta (esquema): {"AccessToken": "<nueva key>", ...} — NO VERIFICADO en vivo.
# Guardar la key en la bóveda, nunca en el repo.
```

## UserData — favoritos, visto, puntuación

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/UserItems/{itemId}/UserData` | usuario | Datos del usuario para un ítem |
| `POST` | `/UserFavoriteItems/{itemId}` | usuario | Marcar favorito |
| `POST` | `/UserPlayedItems/{itemId}` | usuario | Marcar como visto |
| `DELETE` | `/UserPlayedItems/{itemId}` | usuario | Marcar como no visto |
| `DELETE` | `/UserItems/{itemId}/Rating` | usuario | Borrar la puntuación personal |

## Sesiones (lectura y control remoto — ver también `tasks.md`)

- `GET /Sessions` (admin): sesiones activas (quién ve qué, desde qué
  cliente, IP, transcodificando o directo).
- `POST /Sessions/{sessionId}/Message`: muestra un mensaje en el
  cliente de esa sesión.
- `POST /Sessions/{sessionId}/Playing/{command}`: play/pausa/stop remoto.
- `POST /Sessions/Logout`: cierra la sesión del token actual.
