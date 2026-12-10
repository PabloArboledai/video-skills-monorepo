---
name: verificacion-en-vivo
description: "Verify anything live before declaring it works: real HTTP curl, port, process, log and screenshot evidence; nothing is taken for granted; double reads on replicated systems; triple evidence for deliveries (Brevo delivered event + destination mailbox + counter). Use whenever a claim of 'it works' needs proof."
---

# Verificación en vivo (genérica)

## Objetivo

Que ninguna afirmación de "funciona" salga sin evidencia real y
reproducible: HTTP real, puerto, proceso, log o captura. Un flag
`verified: true` en un informe, un `202`/`sent`/`message_id` o un
"se ve bien" NO son verificación.

Origen: inventario de agentes y acciones 2026-12-10 01:07 MST
(`~/workspace/.reports/inventario-agentes-acciones-2026-12-10.md`,
patrón 1). La skill existente `civerplay-verificacion-en-vivo` solo
cubre CiverPlay/Lenovo; esta es la genérica para cualquier servicio,
frente o entrega.

## Cuándo usarla

- Antes de reportar que un servicio, endpoint, panel, túnel o
  despliegue "está vivo" o "funciona".
- Antes de dar por ENTREGADO un envío (correo, mensaje, archivo).
- Antes de cerrar un frente, un bug o una verificación de otro agente.
- Cuando dos lecturas se contradicen o un sistema tiene réplicas.

## Reglas duras

1. **Nada se da por hecho.** Cada afirmación lleva comando + salida +
   hora MST + fuente. Sin log con timestamp y línea, un fallo es
   NO CORROBORADO y no entra al ranking de bloqueos.
2. **Doble lectura en sistemas con réplicas.** Ningún conteo ni
   veredicto se toma de una sola lectura: 2 lecturas con ≥90 s entre
   ellas + unión, y verificación por conexión, no por lista.
3. **Cada cifra lleva fecha, fuente y definición en la misma fila.**
   Nunca sumar conteos con definiciones distintas sin nota al pie.
4. **Un envío solo es ENTREGADO con triple evidencia:**
   (a) evento `delivered` en Brevo por email + fecha,
   (b) mensaje/código visible en el buzón destino,
   (c) contador `used_today` incrementado.
   `202` / `sent` / `message_id` solos = solo aceptación, nunca entrega.
5. **Antes de escalar por silencio, verificar `last_activity` en
   vivo.** El umbral de escalado es silencio real verificado (>60 min),
   no heartbeat.
6. **Antes de atribuir una causa, verificar el mapeo dominio→origen
   en vivo.** Si dos observaciones contradicen la hipótesis, la
   hipótesis queda en duda, no se reporta como hecho.

## Pasos exactos

### 1. Sonda HTTP real

```bash
# -sS: silencioso pero muestra errores; -o /dev/null: solo código;
# -w: código + tiempo total; --max-time: nunca colgarse sin límite.
curl -sS -o /dev/null -w "HTTP %{http_code} en %{time_total}s\n" \
  --max-time 30 https://<dominio>/ruta-de-salud
```

- 200 con cuerpo esperado = PASS. 404/502/530/timeout = FAIL con la
  salida completa, no con "no responde".
- Evidencia real (inventario §2 patrón 1): probe Jellyfin
  `/swagger/index.html` devolvió 404 en 0,26 s, 2026-12-09 23:45 MST
  (commit video-skills `effcb04`) — un 404 medido vale más que un
  "creo que está caído".
- Si el endpoint exige autenticación, el 401 es un estado real:
  anótalo como tal, no como FAIL de disponibilidad.

### 2. Puerto y proceso

```bash
# Puerto escuchando (local o remoto por mesh/ssh):
ss -ltnp | grep -E ':(8096|18781|20131)\b'
# o: nc -z -v <host> <puerto>
# Proceso vivo y su edad:
ps -o pid,etime,cmd -p <PID>
pgrep -af '<nombre-proceso>' | head
```

- Puerto cerrado o proceso ausente = FAIL, aunque el informe anterior
  diga que estaba vivo. El estado se verifica en vivo, no se hereda.

### 3. Log con timestamp

```bash
tail -n 50 <ruta-del-log>          # últimas líneas, con hora
grep -iE 'error|fail|exception' <ruta-del-log> | tail -n 20
```

- Cita el log con timestamp y línea en el informe. Sin cita, el fallo
  es NO CORROBORADO.

### 4. Captura (evidencia extra, nunca sustituto)

- La captura de navegador o de UI acompaña al HTTP/log, no lo
  sustituye. Un panel que "se ve bien" con el API caído es FAIL.
- Evidencia real: tablero verificado por navegador 2026-12-10
  00:37–00:42 MST (login 5555/1111 OK, borrado en lote OK, 5 fallos
  anotados: montajes intermitentes, data 27 min vieja, suma
  contradictoria, botón ✕ sin respuesta, biblioteca inexistente) —
  `~/MEMORY.md`.

### 5. Doble lectura (réplicas)

```bash
# Lectura 1, esperar ≥90 s, lectura 2; unir y comparar.
# Si difieren, la tercera lectura decide y se anota la discrepancia.
date -u; <comando-de-lectura> | tee ~/workspace/.reports/lectura-1.txt
sleep 90
date -u; <comando-de-lectura> | tee ~/workspace/.reports/lectura-2.txt
diff ~/workspace/.reports/lectura-1.txt ~/workspace/.reports/lectura-2.txt
```

### 6. Triple evidencia de entrega (correo/mensaje)

1. Evento `delivered` en Brevo para ese email y esa fecha.
2. Mensaje/código visible en el buzón destino (máscara o Muse Mail;
   nunca el conector de Gmail — dispara tarjeta de aprobación).
3. Contador `used_today` incrementado tras el envío.
- Si falta una de las tres: estado = "aceptado, entrega NO
  verificada". No se reporta como entregado.

## Qué NO hacer

- No declarar "verificado" por un flag en un progress, un log de
  "Push OK" o un `202` sin la triple evidencia.
- No tomar un conteo de una sola lectura en un sistema con réplicas.
- No atribuir causas sin verificar el mapeo dominio→origen en vivo.
- No escalar por silencio sin verificar `last_activity` (>60 min).
- No usar el conector de Gmail ni el de Cloudflare para verificar
  (tarjetas de aprobación prohibidas; correo por máscaras/Muse Mail,
  Cloudflare por API directa o wrangler).
- No copiar valores de credenciales en informes, logs ni repo: solo
  nombres de variables y rutas.

## Evidencia esperada (formato del informe)

Tabla PASS/FAIL por pata, con hora MST, comando exacto y salida
recortada:

| Pata | Veredicto | Hora MST | Comando | Salida |
|---|---|---|---|---|
| HTTP dominio | PASS | 01:13 | `curl -sS -o /dev/null -w ...` | `HTTP 200 en 0,41s` |
| Puerto :8096 | FAIL | 01:13 | `ss -ltnp \| grep 8096` | sin salida |
| Log errores | FAIL | 01:13 | `tail -n 50 ...` | `...línea con timestamp...` |

- Si una sola pata es FAIL, el veredicto global es FAIL. Nunca
  "todo funciona" con una pata en FAIL.
- Guarda el informe en `~/workspace/.reports/` con fecha MST en el
  nombre. Nada en `/tmp`.
