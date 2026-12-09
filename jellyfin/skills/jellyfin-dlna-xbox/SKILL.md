---
name: jellyfin-dlna-xbox
description: "DLNA en CiverPlay para ver contenido en la Xbox 360 (y cualquier TV). Úsala cuando la consola no detecta el servidor."
---

# CiverPlay: DLNA + Xbox 360

## Estado verificado (2026-12-08, memoria)
- DLNA ON con plugin oficial DLNA v14.0.0.0; firewall 8096 + 1900/7359.
- description.xml responde 200. Sesión DLNA creada para "Xbox 360" 18:58:34.
- Xbox 360 en 192.168.1.139, Ethernet directo al módem, IP automática,
  puerta 192.168.1.254. Antes estaba en red ICS 192.168.137.10 de la Lenovo
  y por eso DLNA decía "Ningún PC detectado" — corregido.
- Ping a la Xbox nunca responde (normal); ARP sí la ve.

## Cuándo usarla
- La Xbox/TV dice "Ningún PC detectado" o no ve CiverPlay por DLNA.

## Pasos
1. Verifica DLNA en el servidor: `jellyfin/tools/jellyfin-dlna-check.sh`.
2. En la Xbox: Configuración → Red → debe estar en la misma red 192.168.1.x
   (NO en 192.168.137.x). Si está en ICS, cambia el cable al módem y pon IP automática.
3. En Jellyfin: Panel → DLNA → activado; "Nombre descriptivo" = CiverPlay.
4. En la Xbox: Mis aplicaciones → Reproductor multimedia / DLNA → debe
   aparecer CiverPlay. Si no aparece, reinicia la Xbox (no el servidor).
5. Prueba con un archivo corto conocido que reproduce (p. ej. el
   Prueba-Jellyfin.mp4 de 10 s usado en la verificación 2026-12-08).

## Verificación
```bash
./jellyfin/tools/jellyfin-dlna-check.sh
# En el log de Jellyfin debe aparecer una sesión DLNA para "Xbox 360".
```

## Errores comunes
- Xbox en red ICS (192.168.137.x): DLNA no cruza subredes. Cable al módem.
- Firewall de Windows bloqueando 1900/7359: revisa las reglas creadas 2026-12-08.
- Formatos que la Xbox 360 no reproduce (MKV con codecs modernos): Jellyfin
  transcodifica si el perfil DLNA lo permite; si no, convierte el archivo.

## Reversión
Desactivar DLNA en Panel → DLNA no afecta a la web ni a las apps.
