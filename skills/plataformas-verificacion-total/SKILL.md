---
name: plataformas-verificacion-total
description: "Verificar las 39 plataformas HP One/Lenovo/AWS y sus credenciales con las 5 skills de grupo (hp-arr, hp-tv, lenovo-civerplay, lenovo-servicios, aws-cero), consolidar 39/39 sin secretos e integrar skills/tools/inventario/tabla a sus repos con push con recibo. Use cuando Rubén pida probar todas las plataformas/cuentas o actualizar la tabla de plataformas."
---

# Plataformas — verificación total 39/39

## Objetivo

Probar en vivo todas las plataformas del inventario
(`ops/inventory/plataformas.json`, 39 filas: HP One 13, Lenovo 22, AWS 4)
con sus credenciales, dejar skill+tool por grupo y todo integrado en los
repos donde corresponde, sin valores secretos en ningún archivo.

Origen: orden Rubén 2026-12-15 15:05 MST; corrida 6 agentes en paralelo
(1 hp-arr, 2 hp-tv, 3 lenovo-civerplay, 4 lenovo-servicios, 5 aws-cero,
6 integrador). Reportes en
`~/workspace/.reports/verificacion-plataformas-2026-12-15/` (01–06).
Tabla viva: `~/workspace/your_files/TABLA-PLATAFORMAS-HP-LENOVO.md`,
generada desde el inventario por `ops/inventory/sync-plataformas.py`.

## Dónde vive cada cosa (mapa)

| Pieza | Casa viva | Repo (espejo/integración) |
|---|---|---|
| Skills + tools de grupo y paraguas | `~/workspace/custom-skills/plataformas-*/` (SKILL.md + skill.yaml + check_*.py) | `video-skills-monorepo` → `skills/plataformas-*/` |
| Inventario + generador de tabla | `kaggle-models-monorepo-hotfix/ops/inventory/` (plataformas.json, sync-plataformas.py, README-plataformas.md) | `kaggle-models-monorepo` rama propia desde el HEAD que contiene el inventario; nunca commitear en el hotfix sucio |
| Tabla para Rubén | `~/workspace/your_files/TABLA-PLATAFORMAS-HP-LENOVO.md` | copia en el repo junto al inventario/docs del frente |
| Reportes de verificación | `~/workspace/.reports/verificacion-plataformas-2026-12-15/` | resumen/matriz en `docs/` del monorepo |
| Credenciales | bóveda sops `secrets/secrets.enc.yaml` + rutas 600 (`~/.config/plataformas-hp/`, `~/.config/mesh-control/tokens/<nodo>`) | NUNCA valores en repo: solo rutas/referencias |

## Cuándo usarla

- Rubén pide probar todas las plataformas/cuentas/credenciales.
- Actualizar tabla/inventario tras cambios de acceso, gate o nodo.
- Re-verificación periódica o tras apagón/reinicio de nodos.

## Pasos exactos

1. Leer `~/MEMORY.md`, `~/SOUL.md`, `~/IDENTITY.md`, `~/AGENTS.md`, la
   tabla y `ops/inventory/`; skills `verificacion-en-vivo`,
   `despliegue-push-recibo`, `creacion-skills-docs`.
2. Un agente por grupo (sin pisarse; un dueño por carpeta):
   `plataformas-hp-arr`, `plataformas-hp-tv`,
   `plataformas-lenovo-civerplay`, `plataformas-lenovo-servicios`,
   `plataformas-aws-cero`. Cada uno: sonda pública HTTPS + LAN +
   Tailscale + API/health, gate sin auth (401/302 esperado) y **1 solo
   intento de login** por plataforma con la credencial leída en memoria
   desde su ruta 600/bóveda, nunca impresa ni guardada.
3. Contraste de egress: un `000`/timeout por una vía no prueba origen
   caído (egress VM intermitente). Contrastar directo vs SOCKS :1080 y
   LAN/Tailscale; si todas las vías de un nodo fallan igual, es el nodo
   o la ruta, y se reporta con esa medida, no como 39 fallas sueltas.
4. Consolidar 39/39 con la tool paraguas:

   ```bash
   python3 ~/workspace/custom-skills/plataformas-verificacion-total/check_plataformas_total.py --run-tools
   # salida: 06-consolidado-39.md/.json en la carpeta de reportes
   ```

   Sin `--run-tools` solo ingiere reportes 01–05 existentes.
5. Actualizar inventario/tabla **solo con lo verificado en vivo** en
   esta corrida (fecha/fuente en la fila); lo no alcanzado queda 🟠 con
   medida, nunca se hereda un 🟢 viejo como si fuera de hoy.
6. Integrar a repos: worktree/rama propios por repo, escaneo de
   secretos del diff, commit pequeño, push sin `--force` ni URL con
   userinfo, recibo `git ls-remote` == HEAD (bypass
   `GIT_EXEC_PATH=~/workspace/.git-exec /usr/lib/git-core/git.real push`
   si el push normal falla). Repo sucio/ocupado: paquete listo + 🟠,
   no forzar ni pisar frentes ajenos.
7. Reporte final con matriz 39/39: semáforo, credencial probada sí/no,
   skill/tool, repo/rama/commit/recibo, pendientes con medida.
   Atribuir cada verificación a su agente dueño.

## Qué NO hacer

- No imprimir, guardar ni commitear valores de credenciales; solo rutas.
- No más de 1 intento de login por plataforma (riesgo de ban, p. ej.
  qBittorrent); no fuerza bruta ni reintentos a ciegas.
- No parar/reiniciar/levantar servicios (Dispatcharr/Lidarr/Bazarr HP
  paradas por load; OmniRouter/OpenClaw Lenovo paradas: no levantar
  sin orden). No tocar configuraciones de CiverCode.
- Cero tarjetas de aprobación: nada de conectores Gmail/Cloudflare ni
  navegador a dominios nuevos; web por curl (directo/SOCKS) o archivos.
- Bóveda: solo viveza (HEAD :9876, GET :9877/api/health); jamás leer
  ni volcar credenciales. Nada de trabajo en `/tmp`.
- CERO AWS salvo la excepción expresa `agentes.inea.mx` y réplicas:
  el grupo aws-cero verifica ausencia de plataformas de medios, no
  despliega nada ni revive fleet-2/fleet-4.

## Evidencia esperada

- Reportes 01–05 por grupo + 06 integración con matriz 39/39.
- Skills `plataformas-*/SKILL.md` + `skill.yaml` + tool probada.
- Pushes con recibo verificado por repo, o 🟠 con medida exacta.
