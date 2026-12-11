# Integración con el plugin de apariencia de CiverPlay

Objetivo de Rubén: la tabla de personalización conectada al plugin de
apariencia/branding dentro del propio Jellyfin, para cambiar cualquier
diseño fácil y rápido: presets de un clic o una línea, aplicar el
`@import`/CSS elegido, revertir al anterior, snapshot antes de aplicar.

## Estado real verificado (2026-12-11, GET en vivo desde Lenovo)

- `GET http://127.0.0.1:8096/Branding/Configuration` en Lenovo devuelve
  el `CustomCss` **con el bloque de marca del plugin** entre marcadores
  `CIVERPLAY-REBRAND-START/END`. El propio CSS avisa: el plugin lo
  repone en cada arranque y no hay que editarlo a mano en el Dashboard.
- El logo lo sirve el plugin en `/CiverPlayBranding/*`.
- El bloque de marca deja el resto al tema ("el tema JellyFlix manda en
  lo demás"): la arquitectura ya es **tema debajo + marca encima**.

Conclusión: el punto de conexión correcto es el `CustomCss` de
Branding, **anteponiendo** el `@import` del tema antes del bloque de
marca. Nunca reemplazar el CSS entero (borraría la marca y el plugin
la repondría en el siguiente arranque, peleando con el preset).

## Lo que ya funciona hoy (código listo y probado en seco)

`presets.py` en esta carpeta:

```bash
python3 presets.py estado                    # CustomCss actual (GET público)
python3 presets.py aplicar ultrachromic      # dry-run: payload exacto
python3 presets.py aplicar ultrachromic --ejecutar   # snapshot + POST
python3 presets.py revertir --ejecutar       # restaura el snapshot
```

- Dry-run verificado 2026-12-11 (payload correcto; sin ruta desde esta
  VM, avisa y no escribe).
- Se niega a aplicar entradas sin `@import` verificado en la base.
- Se niega a aplicar sin snapshot previo ni sin token admin
  (`JELLYFIN_API_KEY` desde la bóveda, nunca en el repo).
- Detecta si el preset ya está aplicado.
- Debe correr donde haya ruta a CiverPlay (Lenovo/LAN): el egress
  directo de esta VM está muerto (timeout verificado).

## Diseño de la conexión dentro del plugin (paso exacto que falta)

El plugin de branding vive en `~/workspace/civerplay-plugins/` (otro
frente: coordinar por claim antes de tocarlo; este documento no lo
modifica). La extensión propuesta, reversible:

1. **Fuente de presets:** el plugin lee `catalogo.json` de este repo
   (clon/pull desde GitHub en Lenovo, ley GitHub-antes-de-lanzar) y
   filtra `tipo in (tema-completo, skin-css)` con `css_import` no nulo.
2. **UI en la config del plugin:** lista de presets con semáforo de
   estado, botón **Aplicar** y botón **Revertir al anterior**.
3. **Aplicar:** snapshot del `CustomCss` actual a
   `plugins/configurations/<plugin>/presets-snapshots/<fecha>.json`;
   nuevo CSS = línea `@import` del preset + CSS actual (bloque de marca
   intacto debajo de su marcador). POST interno a Branding.
4. **Revertir:** restaurar el snapshot más reciente.
5. **Registro:** cada aplicación anota preset, fecha y resultado en un
   log del plugin; el estado (`probado-ok`/`roto`) se devuelve a la
   base en el siguiente commit del monorepo.
6. **Reversión de la extensión:** quitar la sección de presets de la
   config; el bloque de marca sigue funcionando igual que hoy.

Mientras el plugin no tenga la UI, `presets.py` da el mismo resultado
en una línea desde Lenovo. Ningún paso toca bibliotecas ni usuarios.
