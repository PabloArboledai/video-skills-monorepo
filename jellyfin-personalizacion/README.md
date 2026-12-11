# Base de datos exclusiva de personalización Jellyfin — CiverPlay

Todos los foros, páginas y repos con estilos, diseños, skins y plugins
de Jellyfin, en **una sola base consultable** dentro del monorepo
`video-skills-monorepo`. No es una lista de enlaces muerta: cada entrada
es accionable.

**Tamaño real (2026-12-11): 251 entradas**
- 26 temas completos CSS · 2 skins CSS · 28 plugins de apariencia ·
  86 plugins generales · 1 snippet · 89 herramientas/apps ·
  6 foros/comunidades · 1 guía · 11 repos · 1 página
- 27 marcados compatibles JF12 · 2 con manifest oficial verificado ·
  3 con línea `@import` lista · 1 roto confirmado (prayag17/JellyFlix)

## Archivos

| Archivo | Qué es |
|---|---|
| `catalogo.json` | La base de datos (versionada). Campos por entrada: nombre, tipo, categoría, descripción, URL fuente, repo GitHub, autor, licencia, última actualización, compatibilidad Jellyfin, instalación, línea `@import` exacta, manifest oficial, comandos, reversión, riesgo, estado de prueba, captura, fuente del dato. |
| `TABLA.md` | Tabla Markdown generada desde la base, con semáforo. |
| `consultar.py` | CLI para cualquier agente: `resumen`, `listar`, `buscar`, `ver`, `css`, `manifest`. |
| `presets.py` | Aplicar/revertir un tema en CiverPlay con snapshot previo (dry-run por defecto). |
| `importar-fuentes.py` | Reconstruye la base desde las fuentes crudas + overlay verificado. |
| `fuentes/` | Fuentes crudas con fecha (awesome-jellyfin README y THEMES.md, descargados vía Lenovo). |
| `plan-pruebas.md` | Plan de pruebas ordenado por valor/riesgo. |
| `integracion-plugin.md` | Diseño de conexión con el plugin de apariencia de CiverPlay. |

## Consultar (ejemplos verificados)

```bash
python3 consultar.py resumen
python3 consultar.py listar --tipo tema-completo
python3 consultar.py listar --jf12
python3 consultar.py buscar netflix
python3 consultar.py ver local-intros-jellyfin-plugin-intros
python3 consultar.py css ultrachromic
python3 consultar.py manifest local-intros-jellyfin-plugin-intros
```

## Cambiar un diseño en la práctica

1. Elegir en la base: `buscar`/`listar` y mirar el semáforo
   (🟢 probado · 🔵 JF12 sin probar · 🟠 pendiente · 🔴 roto).
2. Ver la ficha completa: `consultar.py ver <id>` (instalación,
   reversión, riesgo).
3. Tema CSS: `presets.py aplicar <id>` (dry-run muestra el payload;
   `--ejecutar` con token admin de la bóveda aplica con snapshot
   previo). El tema va **debajo** del bloque de marca CiverPlay
   (`CIVERPLAY-REBRAND-START/END`), que el plugin repone en cada
   arranque: nunca se borra la capa de marca para probar un tema.
4. F5 en la web y mirar login, home, detalle y reproductor.
5. Revertir: `presets.py revertir --ejecutar` restaura el snapshot.
6. Marcar el resultado en la base (`estado_prueba`) y regenerar la
   tabla: `python3 generar-tabla.py`.

Plugins: uno a uno, nunca en lote, solo builds `targetAbi` 12.x, solo
manifests del autor oficial, snapshot antes, verificación y reversión
documentadas. Ver `plan-pruebas.md`.

## Fuentes y honestidad

- awesome-jellyfin (README 220 entradas + THEMES.md 25 temas),
  descargado 2026-12-11 vía Lenovo (egress de esta VM muerto).
- Catálogo previo verificado 2026-12-09 (`../jellyfin-plugins-skins/`):
  licencias leídas del `LICENSE` real en clones, manifests con HTTP real.
- Videos 36/37 de Human Technology con transcripción completa
  (2026-12-11): Jellyflix de Reddit, Local Intros, prerolls.video.
- Lo no verificado va `null` / 🟠. Nada inventado: si una entrada no
  tiene `@import` o manifest en la base, es que aún no se verificó la
  línea oficial del autor.
