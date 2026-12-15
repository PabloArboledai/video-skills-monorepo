---
name: plataformas-aws-cero
description: "Verify the AWS rows of the platforms inventory (fleet-1/3/5) and 39/39 coverage: zero media platforms in AWS, mesh-control :20199/health, one mesh SSH credential check per node, never revive fleet-2/4, never deploy or spend. Use when auditing plataformas.json AWS rows or coverage of verification reports 01-05."
---

# Plataformas AWS cero + cobertura 39/39

## Objetivo

Probar con evidencia y hora que en AWS **no vive ninguna plataforma de
medios** (*arr/qBittorrent/Jellyfin/TV), que fleet-1/3/5 solo son contexto
de malla, y que las 39 filas del inventario tienen reporte de verificación
(agentes 01–05). Nada se despliega, nada se revive, nada se gasta.

Origen: orden Rubén 2026-12-15 15:05 MST (probar todas las plataformas y
credenciales, skills/tools, integración a repos), agente 5/6.
Fuentes: `~/workspace/your_files/TABLA-PLATAFORMAS-HP-LENOVO.md` e
inventario `ops/inventory/plataformas.json` (39 filas; AWS = filas 36–39).

## Leyes que mandan

1. **CERO AWS** (2026-12-10 20:23 MST): nada depende de AWS. Única
   excepción expresa: `agentes.inea.mx` y sus réplicas. Esta skill no
   autoriza ningún otro sistema AWS ni gasto nuevo.
2. **No revivir fleet-2/fleet-4**, no desplegar plataformas `-aws`, no
   crear DNS `*-aws.inea.mx`, no parar/reiniciar nada. Solo lectura.
3. **Credenciales solo por ruta**: SSH de malla vía
   `~/workspace/kaggle-models-monorepo/ops/mesh/mesh.py` (credencial de
   bóveda leída en runtime, nunca impresa ni escrita). Máx. **1
   comprobación SSH por nodo** por corrida de verificación.
4. Cero tarjetas: sin conectores Gmail/Cloudflare, sin navegador a
   dominios nuevos. Solo curl/SSH de malla/archivos locales.
5. Nada en `/tmp`: salidas a `~/workspace/.reports/...` persistente.
6. Un `000`/timeout desde la VM **no prueba caída** (egress/sandbox
   intermitente): se marca 🟠 con medida, nunca 🔴 sin corroboración.

## Alcance (filas 36–39 del inventario)

| Fila | Qué es | Usuario | Credencial |
|---|---|---|---|
| Plataformas *arr/medios en AWS | ausentes en fleet-1/3/5 | — (ausente) | — |
| Nodo fleet-1 (contexto) | Swarm comms/registry/infisical/nats | SSH de la malla (`ec2-user`, TS 100.83.15.66) | llave SSH, solo ruta |
| Nodo fleet-3 (contexto) | Swarm tablero/comms/syncthing | SSH de la malla (`ec2-user`, TS 100.96.110.125) | llave SSH, solo ruta |
| Nodo fleet-5 (contexto) | gemelo agentes panel 18775–18799 (excepción agentes.inea.mx) | SSH de la malla (`ec2-user`, TS 100.74.166.115) | llave SSH, solo ruta |

Puertos de medios que deben seguir **sin escuchar** en los 3 nodos:
9696/8989/7878/8080/8686/6767/8096/34400/8409/9981/9191/5055/9117/8191/8181.

## Tool (solo lectura, ya ejecutada)

```bash
# Verificación completa AWS (1 SSH/nodo) + cobertura 39/39
python3 ~/workspace/custom-skills/plataformas-aws-cero/check_aws_cobertura.py

# Solo cobertura (relee reportes 01-04, NO vuelve a tocar AWS)
python3 ~/workspace/custom-skills/plataformas-aws-cero/check_aws_cobertura.py --solo-cobertura
```

Qué hace, en una sola comprobación SSH por nodo (`mesh.py ssh <nodo>`,
salida a archivo, `timeout -k`):

- `hostname` + `whoami` → prueba la credencial SSH de la malla sin
  imprimir ninguna llave.
- `docker ps -a` filtrado por nombres de plataformas de medios →
  esperado `SIN_CONTENEDORES_MEDIOS`.
- `ss -tln` filtrado por puertos de medios → esperado `SIN_PUERTOS_MEDIOS`.
- `curl` local a `127.0.0.1:20199/health` → mesh-control del nodo.
- Cobertura: lee `ops/inventory/plataformas.json` (39 filas) y busca cada
  plataforma en los reportes `01-*`…`04-*` de
  `~/workspace/.reports/verificacion-plataformas-2026-12-15/`
  (sin tocar archivos ajenos); las filas 36–39 las cubre el reporte 05.

Salidas: `05-aws-cobertura.json` en la carpeta de reportes (sin secretos,
sin instance-id/EIP) + resumen por stdout con hora MST y semáforo.

## Semáforo

- 🟢 nodo responde SSH, cero contenedores/puertos de medios, health OK.
- 🟡 responde pero health no-200 o evidencia parcial.
- 🟠 sin respuesta en la única comprobación (medida: reintentar en otra
  corrida por la misma vía; **no revivir**, no desplegar).
- 🔴 solo si aparece una plataforma de medios viva en AWS (viola CERO
  AWS): reportar con evidencia y medida, sin pararla por cuenta propia
  salvo orden expresa (nunca parar lo que corre).

## Cobertura esperada 39/39

01 HP *arr (filas 1–4, 9, 10, 13) · 02 HP TV (5–8, 11, 12) ·
03 Lenovo CiverPlay (14–18, 21–25) · 04 Lenovo servicios (19, 20, 26–35) ·
05 AWS (36–39). Si un reporte 01–04 aún no existe, la cobertura lo marca
🟠 pendiente de ese agente, no como falla de la plataforma.

## Integración a repos (para el agente 6)

- Skill + tool: `~/workspace/custom-skills/plataformas-aws-cero/`
  (`SKILL.md`, `check_aws_cobertura.py`) — versionar junto al resto de
  custom-skills, escaneo de secretos antes de commitear.
- Reporte + JSON: `~/workspace/.reports/verificacion-plataformas-2026-12-15/05-aws-cobertura.md`
  y `05-aws-cobertura.json`.
- Inventario canónico a actualizar con la fecha de verificación:
  `ops/inventory/plataformas.json` filas 36–39 (`ultima_verificacion`) y
  regenerar la tabla con `ops/inventory/sync-plataformas.py` — lo hace el
  integrador, un solo escritor, con push y recibo verificado.
