# Jellyfin — integración con NUESTRO servidor (CiverPlay)

Servidor real de Rubén (verificado en memoria, 2026-12-08):

| Dato | Valor |
|---|---|
| Servidor | Lenovo, `D:\Jellyfin\jellyfin` |
| URL | `http://192.168.1.86:8096` |
| Nombre | **CiverPlay** (con V, nunca "CyberPlay"; verificado en pantalla 2026-12-09, antes "CiverPlay de Sherlyn") |
| Dominio futuro | civerplay.com |
| Logo | Leoncito de peluche con claqueta neón morada/azul (versión #3 aprobada 2026-12-09 14:00 MST); kit en `~/workspace/your_files/civerplay-jellyfin-kit/` |
| Versión | Jellyfin Server 12.4.0 |
| Bibliotecas | Películas → `H:\Peliculas`, Series → `H:\Series`, Música → `H:\Musica` |
| DLNA | ON (plugin oficial DLNA v14.0.0.0), firewall 8096 + 1900/7359 |
| Xbox 360 | 192.168.1.139 (Ethernet al módem, IP automática) — sesión DLNA creada 2026-12-08 18:58 |
| Usuarios | `admin` y `Ruben` (misma contraseña unificada, login 200 verificado) |

## Qué hay en esta carpeta

| Ruta | Qué es |
|---|---|
| `skills/` | Skills que aplican los videos del curso a ESTE servidor |
| `tools/` | CLIs contra la API real de CiverPlay |
| `docs/` | Notas de integración (qué video → qué cambio en nuestro Jellyfin) |

## Reglas

- **Nunca** se escribe la API key ni contraseñas en el repo. Van en
  variables de entorno (`JELLYFIN_URL`, `JELLYFIN_API_KEY`) o en la bóveda.
- Todo cambio es reversible: antes de tocar bibliotecas/usuarios, respaldo
  de `jellyfin.db` (hay respaldo `jellyfin.db.bak-20261208-185713`).
- Nada de esto toca CiverCode. Solo Jellyfin.
- La Lenovo tiene C: ajustado (pagefile movido a D:); no crear nada nuevo en C:.

## Uso rápido

```bash
export JELLYFIN_URL=http://192.168.1.86:8096
export JELLYFIN_API_KEY='<tu-key>'   # desde la bóveda, nunca en el repo
./tools/jellyfin-status.sh           # estado + bibliotecas + último escaneo
./tools/jellyfin-scan.sh             # fuerza re-escaneo de bibliotecas
./tools/jellyfin-dlna-check.sh      # description.xml DLNA + Xbox visible
```

## Del curso a nuestro servidor (mapa)

| Videos del curso | Aplicación en CiverPlay |
|---|---|
| #21–22 instalación/servidor web | Ya instalado (12.4.0); verificar versión, no reinstalar |
| #23–30 bibliotecas y organización | Revisar nombres de carpetas en H: y colecciones de sagas |
| #32 música | Revisar biblioteca Música (hoy vacía en H:) |
| #33 usuarios | Ya existen admin + Ruben; revisar permisos por carpeta |
| #34–35 plugins | Revisar qué plugins tenemos vs los 5 recomendados |
| #36 intros estilo Netflix | Plugin Intro Skipper / prerolls si aplica |
| #37–38 temas CSS | Tema personalizado opcional, reversible |
| #39 tareas programadas | Revisar tareas y su horario |
| #40–41 teléfono y Tailscale | Acceso remoto ya por Tailscale; verificar |
| Video suelto Docker #3 | Alternativa Docker: documentada, NO migrar sin orden (Lenovo corre Jellyfin nativo) |
