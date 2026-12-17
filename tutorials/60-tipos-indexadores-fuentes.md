# Tutorial 60 — Tipos de indexadores/fuentes y cómo encajan en el stack

Origen: Módulos 2 y 3 de Gemini, analizados 2026-12-16.
Taxonomía máquina: `sources/taxonomia-fuentes.json`.
Clasificador: `python3 tools/fuentes-taxonomia.py --json`.

## Los 5 tipos de acceso

| Tipo | Auth | Idea |
|---|---|---|
| Público abierto | ninguna | Archive.org, Gutenberg, NASA: entrar y usar |
| Registro gratuito | usuario/contraseña o cookie | cuenta gratis, registro abierto |
| Privado/invitación | usuario, cookie o API key | comunidad cerrada, ratio subir/bajar, seedear |
| Usenet/NZB | API key | sin ratio, descarga directa, cliente SABnzbd, suele ser de pago |
| Auto-hospedado local | propia | Bitmagnet/DHT: tu servidor indexa, gasta disco/CPU |

## Mapa del stack CiverPlay

- **Seerr** (5055): ventanilla de pedidos de la familia.
- **Prowlarr** (9696): administra indexadores y sincroniza Radarr/Sonarr.
- **Radarr** (7878) películas · **Sonarr** (8989) series ·
  Lidarr música · Readarr libros/revistas.
- **qBittorrent** (8080): descargas torrent y seeding.
- **Byparr/FlareSolverr** (8191): proxy anti-Cloudflare por tag en
  Prowlarr. **Hoy no está corriendo** en HP One (verificado 2026-12-16);
  solo ficha en catálogo.
- **SABnzbd**: cliente Usenet. Hoy no corriendo; requiere proveedor.
- **Fuentes/Indexers** (https://fuentes-hp.inea.mx): catálogo propio con
  categorías, país, contenidos, plataformas perfectas, activo/inactivo,
  auto-healing y API/Swagger para agentes.

## Reglas prácticas

1. Rutas de una misma fuente no son fuentes distintas: contar por
   dominio raíz (archive.org 15 rutas = 1 fuente).
2. API key: perfil del servicio → API Access → pegar → Test → Save.
   Valores solo en bóveda/ruta 600, nunca en repo ni chat.
3. Cookie solo de sesión propia cuando hay captcha/2FA; caduca.
4. Ratio = subido ÷ bajado; en comunidades privadas no borrar al terminar.
5. Nunca comprar invitaciones: baneo de comprador y vendedor.
6. Lo que Rubén agregue manualmente no se borra ni desactiva; el
   monitor marca activo/inactivo en solo lectura.
