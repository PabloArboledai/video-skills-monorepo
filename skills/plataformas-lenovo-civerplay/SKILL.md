---
name: plataformas-lenovo-civerplay
description: "Verificar en vivo, solo lectura, las 10 filas Lenovo CiverPlay de la tabla de plataformas (Jellyfin/CiverPlay, Perfiles API, Bridge, Registro, Avatares, Inventario/tablero, Catálogo, Receptores, rclone mounts, *arr ausentes): HTTPS público, LAN 192.168.1.86, Tailscale 100.74.186.103, sonda local en Lenovo vía mesh y 1 login con cuenta de agente sin imprimir el valor. Use cuando Rubén pida probar plataformas/credenciales Lenovo o el estado real de CiverPlay."
---

# Plataformas Lenovo CiverPlay — verificación solo lectura

Creada 2026-12-15 (Agente 3/6, orden Rubén 15:05 MST: probar todas las
plataformas y sus credenciales, generar skills/tools e integrar a repos).
Fuente de filas: `~/workspace/your_files/TABLA-PLATAFORMAS-HP-LENOVO.md`
(39 filas, 14 dic 12:11 MST) + inventario
`~/workspace/kaggle-models-monorepo-hotfix/ops/inventory/plataformas.json`.

Skills hermanas (no duplicar): `civerplay-verificacion-en-vivo` (verde =
cliente real reproduciendo), `civerplay-jellyfin`, `civerplay-permisos-usuarios`,
`civerplay-bibliotecas`, `civerplay-montajes-watchdog`,
`civerplay-tablero-operacion`, `mesh-access`, `verificacion-en-vivo`.

## Tool

```bash
python3 ~/workspace/custom-skills/plataformas-lenovo-civerplay/check_lenovo_civerplay.py
python3 ~/workspace/custom-skills/plataformas-lenovo-civerplay/check_lenovo_civerplay.py --sin-login
python3 ~/workspace/custom-skills/plataformas-lenovo-civerplay/check_lenovo_civerplay.py --sin-mesh
```

Salida JSON con hora MST. Vías, en orden:

1. HTTPS público desde la VM: directo `--noproxy '*'` y SOCKS
   `127.0.0.1:1080` (civerplay.com, www, civerplay.inea.mx,
   cyberplay.inea.mx, avatares.civerplay.com).
2. LAN `192.168.1.86` y Tailscale `100.74.186.103` desde la VM
   (normalmente sin ruta desde la VM: `000`/exit 7 NO prueba caída).
3. Sonda local en Lenovo vía mesh (`ops/mesh/mesh.py ssh lenovo`, salida
   a archivo, `timeout -k 15`): HTTP localhost/LAN/TS por puerto,
   `/System/Info/Public` (ServerName/Version/Id-prefix), HTTPS público
   desde Lenovo (contraste si el egress de la VM está caído), procesos
   rclone, junctions `C:\media`, puertos *arr (deben estar ausentes).
4. Credencial: **máx. 1 login** con cuenta de agente
   `agente-tipo-minina`, leída EN Lenovo desde
   `F:\civerplay-quitar-colecciones-2026-12-15\credenciales-agentes.json`
   (solo ruta en informes; valor y token nunca salen de Lenovo).
   Header correcto Jellyfin 12.4: `Authorization: MediaBrowser
   Client="...", Device="lenovo", DeviceId="...", Version="1.0"`
   (`X-Emby-Authorization` dio 400 el 15 dic; el formato bueno es el de
   `verificar_enhanced.py:req2`). Logout tras login OK.
   Nunca cuenta real de Rubén ni de usuarios; nunca crear cuentas en
   Registro para probar; tablero :18790 sin credencial registrada =
   solo verificar gate `302 -> /login.html` y marcar 🟠.

## Interpretación (semáforo)

- 🟢 Jellyfin: 200 en localhost/LAN/TS + público 200 con mismo Id-prefix
  y ServerName `CiverPlay`.
- Perfiles API :20142 escucha 127.0.0.1+TS (LAN rechazado por diseño).
  Bridge :20144 solo localhost (`404` en `/` = vivo interno).
  Inventario :18790 solo localhost, gate 302. Receptores solo localhost:
  `404` = vivo; timeout en `GET /` = 🟡 (puede esperar POST/ruta propia,
  confirmar ruta health en su código antes de declarar caído).
- 🔴 real: puerto en escucha pero HTTP timeout en doble lectura
  (Registro :20141, Avatares :8097, Catálogo :18797 el 15 dic).
- rclone: procesos >0 y 9 junctions en `C:\media` (ojo entradas
  `*.stale-*`); no listar `cloud_todas` en esta sonda (pesado).
- *arr en Lenovo: ausentes por diseño (viven en HP One); si un puerto
  8989/7878/9696/6767/8080/9981/8409/34400 escucha, es hallazgo.
- `000`/`530` público desde la VM ≠ origen caído: contrastar con sonda
  mesh local y público-desde-Lenovo antes de veredicto.

## Reglas

- Solo lectura: no parar/reiniciar procesos, no cambiar perfiles,
  permisos ni contraseñas, no tocar CiverCode, nada en `/tmp`.
- Cero tarjetas: sin conectores Gmail/Cloudflare, sin navegador a
  dominios nuevos; curl/mesh/local.
- Secretos solo por ruta, nunca valores en skill, reporte ni repo.
- Todo lo no verde lleva medida/solución y dueño sugerido.

## Estado verificado 2026-12-15 15:19–15:25 MST (doble lectura)

Reporte completo:
`~/workspace/.reports/verificacion-plataformas-2026-12-15/03-lenovo-civerplay.md`
(salidas `03-lenovo-civerplay-salida.json` y `...-salida2.json`).
Resumen: Jellyfin/CiverPlay 🟢 12.4.0 público+LAN+TS; Perfiles 🟢;
Bridge 🟢 interno; Inventario 🟢 gate (credencial 🟠); rclone 🟢
11 procesos/9 junctions (+4 stale 🟡); *arr ausentes 🟢; Receptores 🟡;
Registro/Avatares/Catálogo 🔴 HTTP timeout con puerto en escucha;
login agente 🟡 (400 por header en mi único intento; evidencia previa
15:00 MST login 200 de las 6 cuentas de matriz, `PREP-MATRIZ.md`).
