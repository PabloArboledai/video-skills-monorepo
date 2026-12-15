---
name: plataformas-lenovo-servicios
description: "Verify Lenovo service platforms (mail send/control, Honor helper, gRPC sidecar, volume panel, OmniRouter/OpenClaw stopped, vault liveness, mesh-control/exec/NATS, downloads/Syncthing/UMS/Docker, cloudflared tunnels): public HTTPS, LAN/Tailscale, local ports/health via mesh SSH, and gates/credentials by route only. Use when checking any of these 12 inventory rows or their logins."
---

# Plataformas Lenovo — servicios, correo, bóveda y malla (12 filas)

Fuente: `~/workspace/your_files/TABLA-PLATAFORMAS-HP-LENOVO.md` (39 filas,
14 dic 2026) + inventario `ops/inventory/plataformas.json` (worktree
`kaggle-models-monorepo-hotfix`). Lenovo: LAN 192.168.1.86, Tailscale
100.74.186.103, usuario Usuario. Skills hermanas: `mail-masks`,
`vault-graphify`, `mesh-access`, `mesh-connectors`, `verificacion-en-vivo`,
`honor-control`, `civerplay-contenedores-docker` (HP One, no esta).

## Tool

```bash
python3 ~/workspace/custom-skills/plataformas-lenovo-servicios/check_lenovo_servicios.py \
  --json salida.json --md salida.md --timeout 6
```

Solo lectura, sin cuerpos de respuesta ni valores de credenciales: códigos
HTTP/TCP y tiempos por vía (HTTPS público directo + SOCKS 127.0.0.1:1080,
LAN, Tailscale, health). Bóveda solo viveza (HEAD :9876, GET
:9877/api/health). Mesh-control: un GET /health con Bearer leído en memoria
de `~/.config/mesh-control/tokens/lenovo` (600), nunca impreso.

## Cómo verificar de verdad (aprendido 15 dic 2026)

1. **Desde esta VM, LAN/Tailscale directos dan 000 exit 7 instantáneo**
   (sandbox): eso NO prueba caída. La vía interna real es mesh SSH:
   `timeout -k 5 30 python3 ~/workspace/kaggle-models-monorepo/ops/mesh/mesh.py whoami lenovo`
   (salida a archivo, nunca `$(mesh.py...)`), y `mesh.py ssh lenovo "<cmd>"`
   para `netstat -ano | findstr LISTENING`, `tasklist`, `schtasks /query` y
   `curl -s -o NUL -w "%{http_code}" http://127.0.0.1:<puerto>/` locales.
   Ojo: en cmd.exe no encadenar `for ... do curl ... & curl ...` (el `&`
   queda dentro del bucle); comandos sueltos unidos con `&`.
2. **Público HTTPS**: contrastar directo vs SOCKS :1080. Directo suele dar
   000 exit 35 (egress VM) y tras un reinicio del daemon el SOCKS puede
   quedar refused y el proxy del entorno en timeout — un 000/530 por una
   vía no prueba origen caído; controlar con example.com y quedarse con la
   última lectura válida con hora.
3. **Escuchar ≠ responder**: varios servicios Lenovo escuchan pero el HTTP
   cuelga (timeout 5 s). Reportar 🟡 con puerto+pid y tiempo, no 🟢.
4. Semáforo: 🟢 funciona medido · 🔵 implementándose · 🟠 pendiente con
   medida · 🟡 parcial/colgado · 🔴 falla real/parada confirmada.

## Filas, gates y credenciales (solo rutas, jamás valores)

| Plataforma | Puerto | Público | Gate / credencial |
|---|---|---|---|
| Mail-service (envío) | :20133 | https://send.inea.mx/ | sin login en inventario; `D:\mail-service\server.py`, tarea `\Civer_Mail_Service_20133` |
| Mail-control / máscaras | :20130 | https://mail.inea.mx/ | sin login en inventario; skill `mail-masks`; correo solo máscaras/Muse Mail, nunca conector Gmail |
| Helper Honor / phone_ui | :20198 (bind TS) | — | gate 401 esperado; `C:\HonorAuth\phone_ui.py`, tarea `\HonorPhoneUI` |
| gRPC CiverPlayRemote | :50051 (TS+local) | — | gRPC interno; GET HTTP puede dar 400 o colgar |
| Panel volumen | :18796 (127.0.0.1) | control-remoto.inea.mx | sin gate registrado; `C:\volume-control-repo\platform\server.js`, tarea `\VolumePlatform` |
| OmniRouter Lenovo | :20128 | omniroute.inea.mx / omnirouter.civer.cloud | 🔴 parada, NO levantar (orden previa: solo AWS; tensión CERO AWS sin resolver, documentar, no mover) |
| OpenClaw Lenovo | :18789 | openclaw.inea.mx | 🔴 parada, NO levantar sin orden |
| Vault credenciales | :9876/:9877 | https://vault.inea.mx/ | SOLO HEAD :9876 o GET :9877/api/health; jamás `curl /vault/credentials` ni leer secretos |
| Mesh-control | :20199 (bind TS) | — | Bearer; token `~/.config/mesh-control/tokens/lenovo` (600); /health 200 sin auth, / 401 sin Bearer |
| Mesh-exec/NATS/comms | :18991/:18992/:4222/:8222/:18081/:18139 | — | interno; NATS :4222 no es HTTP, :8222 es monitor |
| Descargas/Syncthing/UMS/Docker | :8384/:9001 | — | nada corriendo; levantar solo con orden |
| Cloudflared túneles | — | civerplay.com, send/mail/vault.inea.mx | gate en cada app; configs `C:\ProgramData\cloudflared\config_sovereign.yml`, `F:\mail-masks-tunnel\config.yml` (tokens solo ruta) |

Credencial SSH Lenovo: `hosts.lenovo_windows` en bóveda viva, leída en
runtime por mesh.py, nunca impresa. Máx. 1 uso de credencial por servicio
y verificación; si falla, 🟠 con medida, sin reintentos a ciegas.

## Reglas duras

- Cero tarjetas de aprobación: nada de conectores Gmail/Cloudflare ni
  navegador a dominios nuevos; curl/local/mesh.
- No parar, reiniciar ni levantar nada (OmniRouter/OpenClaw/Docker parados
  se quedan parados); no tocar configuraciones de CiverCode; reversible.
- Secretos solo por ruta; nada en `/tmp` (reportes a `~/workspace/.reports/`).
- CERO AWS: si aparece dependencia AWS (OmniRouter), documentarla; no parar
  nada vivo por eso ni expandir la excepción de `agentes.inea.mx`.

## Estado verificado 2026-12-15 15:11–15:21 MST

Reporte completo:
`~/workspace/.reports/verificacion-plataformas-2026-12-15/04-lenovo-servicios.md`.
Resumen: Lenovo viva (mesh whoami admin 🟢, tras el incidente 14 dic);
públicos send/mail 200, civerplay 302, vault 401 gate (ya no 530) a las
15:11 vía SOCKS; egress VM caído tras reinicio 15:15 impidió relectura
pública. Mesh-control 🟢 (escucha TS, /health 200, / 401), volumen 🟢 200
local, cloudflared 🟢 5 procesos. 🟡 escuchan pero HTTP cuelga:
mail-control, Honor, gRPC, vault local, mesh-exec/NATS monitor.
Mail-service 🟡 tarea en ejecución sin escuchar :20133. OmniRouter y
OpenClaw 🔴 paradas confirmadas (502 público). Descargas 🟠 nada corre.
