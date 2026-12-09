# Integración del aviso video-skills en el frente CiverPlay

Fecha: 2026-12-09 15:17–15:26 MST. Agente: 14a43eac (subagente frente CiverPlay).
Aviso canónico: `docs/AVISO-A-AGENTES.md` (Rubén 15:09–15:12 MST).
Claim: área `video-skills` en `~/workspace/civerplay-coordinacion/coord.py`
(`CLAIM OK video-skills 14a43eac`). No se tocó ningún área con dueño:
SKIN-01 (edc7ac17), SKIN-02 (ef183d2f), LOGO-01 (ae6ff395), TODO-01/02/03
(8dfe2a24) siguen siendo de sus dueños; este trabajo es solo integración,
pruebas y documentación. **Nada aplicado en vivo en Lenovo.**

## 1. Pruebas pedidas por el aviso (frente CiverPlay) — todas OK

| Prueba | Resultado 15:20–15:23 MST |
|---|---|
| `./tools/jellyfin-api.sh --dry-run status` | OK, exit 0. Muestra el curl sin ejecutar ni exponer key (`GET http://192.168.1.86:8096/System/Info`) |
| `./tools/jellyfin-branding.sh check` | OK 9/9. Kit: custom.css 202 líneas, rebrand-persistent.css 114 líneas, logo, logo-horizontal-slim, splash, favicon, README, CHECKLIST |
| `./tools/jellyfin-branding.sh plan` | OK. Orden: 0 snapshot verificado → 1 tema base opcional → 2 plugin Custom Logo → 3 branding panel → 4 CSS kit + persistente en ese orden → 5 verificar con CHECKLIST + Ctrl+F5 |
| `search-docs.py "branding"` | 50 resultados en 2,8–2,9 ms (aviso: 91 ms; la variación es caché/primera corrida, no mejora) |
| `search-docs.py "Quick Connect"` | 22 resultados en 49,3–215,3 ms (aviso: 516 ms; misma variación) |
| `jellyfin-docs-search.sh "intro skipper"` | OK, hits reales en skills/docs/plugins |
| Docs 113/113 + 63/63 | Verificado en `jellyfin-docs/ESTADO.md`: 113 actuales (jellyfin.org @ 9a73aca, 2026-12-07) + 63 legacy = 176. Conteo propio: `legacy/` 63 .md; `general/`+`api/` 116 .md (113 + INDICE/MANIFIESTO/ESTADO) |
| Skills 21/21 | `~/workspace/custom-skills/` tiene 44 skills; las 6 pedidas existen con SKILL.md: jellyfin-api-reference, jellyfin-docs-search, jellyfin-rebranding-total, jellyfin-plugins-install, jellyfin-cleanup-unplayable, jellyfin-dlna-xbox. Leídas (encabezados + reglas) |

## 2. Estado real por fleet-1 — CORRIGE la sonda de las 15:12

La sonda del aviso (15:12–15:14 MST) dejó fleet-1 como NO VERIFICADA
(`mesh.py ssh fleet-1` sin respuesta en 60 s). Reintentos en esta pasada:

- 15:22 MST, intento 1: `mesh.py ssh fleet-1` con curl a Lenovo + dominio,
  timeout 90 s → exit 124, sin salida. Transitorio, no se declara muerto.
- 15:23 MST, intento 2: `mesh.py ssh fleet-1 'echo FLEET1-OK; date -u'`
  → `FLEET1-OK`, `Wed Dec 9 22:23:15 UTC`. Master mux fleet-1 = vivo
  (`mux.py status`: solo fleet-1 vivo; resto muerto/ausente).
- 15:23 MST, intento 3 (status real): Lenovo
  `http://100.74.186.103:8096/System/Info/Public` → **200 en 0,165 s**;
  `https://civerplay.inea.mx/System/Info/Public` → **200 en 0,463 s**;
  `ServerName: CiverPlay`, `Version: 12.4.0`, `Id: 7752a01b…`,
  `ProductName: Jellyfin Server`. Duración total del probe: 1,2 s.

Conclusión: **fleet-1 VIVO y verificado 15:23 MST**. La no-respuesta de
las 15:12 fue intermitencia de la malla (un intento de 90 s colgado, el
siguiente OK en ~3 s), no caída del relevo. Anotado también en
`docs/CONECTIVIDAD-NUNCA-RENDIRSE.md` (tabla fleet-1 + §G).

## 3. Qué aportan las skills a tareas CiverPlay pendientes (solo documentación)

- **TODO-03 QuickConnect OFF (dueño 8dfe2a24):** la doc oficial local
  (`jellyfin-docs/general/server/quick-connect.md`, "Disabling Quick
  Connect (Server)") dice exactamente: Admin Dashboard → Settings →
  Dashboard → General → desmarcar "Enable Quick Connect on this server".
  No hay endpoint distinto documentado ahí; el cambio por `system.xml`
  (`EnableQuickConnect=false`) requiere reinicio de Jellyfin. La
  ejecución sigue siendo del dueño.
- **SKIN-01 fusión (dueño edc7ac17):** `jellyfin-branding.sh plan` pone la
  capa CiverPlay DESPUÉS del tema base y prohíbe borrar el tema de otro
  agente (reordenar, no borrar). El kit verificado es el mismo que usa
  la fusión (`custom.css` 202 + `rebrand-persistent.css` 114).
- **PURGA-01 / jellyfin-cleanup-unplayable:** la skill ordena borrar solo
  con doble verificación (hash/tamaño) y NO borrar el ítem si el archivo
  existe en Drive pero el monte está caído: reparar monte y re-escanear.
  Coherente con el bloqueo actual (montes 3/8 HUNG 14:05).
- **DLNA/Xbox:** la skill recoge el estado verificado 2026-12-08 (DLNA
  v14.0.0.0 ON, Xbox 192.168.1.139 en LAN, no ICS) y el check
  `jellyfin/tools/jellyfin-dlna-check.sh`.

## 4. Discrepancias detectadas (no resueltas, para los dueños)

1. `jellyfin-branding.sh plan` dice "JellyFlix roto en 10.11+; su
   integración la lleva otro agente (ASUS)". La fusión ASUS (ef183d2f)
   trata JellyFlix como opción viable con versión fijada y validación de
   selectores en 12.4.0 (SKIN-02). No se resuelve aquí: que SKIN-02
   verifique en vivo cuál vale.
2. `search-docs.py` varía 49–516 ms según corrida (caché); la mejora 5
   del aviso (medir p50/p95) sigue pendiente.
3. MCP ×3 (`jellyfin-docs`, `jellyfin`, `video-analysis`): verificados
   por la difusión 15:12, **no re-verificados en esta pasada**.
4. Este repo tiene cambios sin commitear de otros agentes
   (`automation/`, `mcp-servers/jellyfin-docs/server.py`, skills
   jellyfin-api-reference / jellyfin-docs-search,
   `tools/jellyfin-docs-search.sh`, `__pycache__/`). No se tocaron ni se
   incluyeron en este commit.

## 5. Qué NO se hizo (límites explícitos)

- Nada aplicado en vivo en Lenovo (sin snapshot verificado; la
  aplicación es de SKIN-01/LOGO-01 con sus dueños).
- No se creó usuario, no se cambió contraseña, no se tocó `system.xml`,
  no se reinició nada, nada en C:, nada en `/tmp`.
- No se declara fleet-1 "siempre vivo": verificado 15:23 MST, dos
  sondas seguidas sin respuesta serían la señal de réplica (ACC-02).

## 6. Commit y push — PUSH FALLIDO, commit local

Commit en `video-skills-monorepo` (solo 2 archivos propios: este informe
+ anotación en el playbook de conectividad). Push por fleet-1 con
`./push-via-fleet1.sh`: **FALLO tras 3 intentos** (15:24–15:31 MST,
~405 s), se cortó enviando `bundle-part-02`: master mux falló (rc=255),
directo falló (Broken pipe), fallback mux/bastión falló
(`no-password-node`, `no-lan-ip`, `master no quedó vivo`).
Reintento directo 15:32 MST: `mesh.py ssh fleet-1` timeout 60 s,
exit 124, master fleet-1 = muerto/ausente. **Segunda sonda seguida sin
respuesta** → según el aviso, la réplica del puente a fleet-2..5 es
tarea ACC-02 del frente acceso, no de este frente; queda anotada.
Commit local (sin push, sin recibo): verificar con
`git log --oneline -1` en `~/workspace/video-skills-monorepo` antes de
reintentar el push cuando la malla vuelva. No se reporta como pusheado.

Nota de colisión (15:33 MST): al hacer `git commit --amend` para
actualizar este §6, el HEAD ya tenía 2 commits de otro agente encima
del mío (automation: 9eb4abf, 0e00bca); el amend plegó mi edición §6
dentro de su commit 12d2453 ("Registro 15:12-15:33..."). Contenido de
ambos intacto — mi commit ea0dcaf sigue abajo con el §6 viejo, y el §6
nuevo vive en 12d2453 — pero la atribución quedó mezclada. Este commit
separa la constancia. Lección: nunca `--amend` sin `git log` previo
cuando otros agentes commitean en el mismo repo.
