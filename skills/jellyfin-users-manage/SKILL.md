---
name: jellyfin-users-manage
description: "Crea y gestiona usuarios en Jellyfin: permisos por biblioteca, admin o no, contraseñas. Úsala para dar acceso a la familia sin darles la administración."
---

# Jellyfin: usuarios

Fuente: curso Jellyfin (Human Technology), video #33.

## Cuándo usarla
- Crear un usuario para otra persona con acceso solo a ciertas bibliotecas.
- Cambiar una contraseña o quitar permisos de admin.

## Pasos (web)
1. Panel de control → Usuarios → + (nuevo usuario).
2. Nombre y contraseña. **Desmarca "Permitir acceso a todas las bibliotecas"**
   si quieres limitarlo; marca solo las que le tocan.
3. En "Acceso a bibliotecas" y "Restricciones de contenido" ajusta edad
   máxima si hay menores.
4. Guarda. El usuario entra en `http://<IP>:8096` con su nombre y contraseña.

## Pasos (API)
```bash
# Crear usuario (necesita key de admin)
curl -s -X POST -H "X-Emby-Token: $JELLYFIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"Name":"Nombre","Password":"clave-segura"}' \
  "$JELLYFIN_URL/Users/New"
```

## Verificación
```bash
curl -s -H "X-Emby-Token: $JELLYFIN_API_KEY" "$JELLYFIN_URL/Users" \
  | python3 -c "import json,sys; print([u['Name'] for u in json.load(sys.stdin)])"
# Login de prueba:
curl -s -o /dev/null -w "%{http_code}\n" -X POST -H "Content-Type: application/json" \
  -d '{"Username":"Nombre","Pw":"clave-segura"}' "$JELLYFIN_URL/Users/AuthenticateByName"
# 200 = entra; 401 = contraseña mal
```

## Errores comunes
- Usuario nuevo ve bibliotecas que no debe: revisa "Acceso a bibliotecas"
  (por defecto Jellyfin puede dar acceso a todas).
- Contraseña olvidada: el admin la cambia en Panel → Usuarios → usuario →
  "Cambiar contraseña" (no hace falta saber la anterior).

## Reversión
Panel → Usuarios → usuario → Eliminar. No borra medios, solo el acceso.
