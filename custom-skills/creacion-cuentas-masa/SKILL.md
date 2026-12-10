---
name: creacion-cuentas-masa
description: "Create accounts in bulk per platform (Grok, Novita and similar): testing accounts, registration, verification, measuring blocks (captcha/egress/RAM), credential registration by path only — never values in clear text in files or reports. Use when a front needs many accounts on one platform."
---

# Creación de cuentas en masa

## Objetivo

Montar una factoría de cuentas por plataforma: crear, registrar,
verificar y medir bloqueos (captcha, egress, RAM, límites) a escala,
con las credenciales registradas solo por ruta — nunca valores en
claro en archivos, informes ni reportes.

Origen: inventario de agentes y acciones 2026-12-10 01:07 MST
(`~/workspace/.reports/inventario-agentes-acciones-2026-12-10.md`,
patrón 7). La skill `accounts-automation` cubre la plataforma
genérica de cuentas (censo, campaña de logins, pipeline Playwright +
CDP, auto-refresh, bóveda por MCP) pero NO el pipeline de creación
en masa por plataforma; esta skill cubre esa parte.

## Cuándo usarla

- Un frente pide N cuentas en una plataforma (Grok, Novita, etc.).
- Medir si una plataforma deja crear cuentas o bloquea (captcha /
  egress / límites).
- Registrar las cuentas creadas y su estado de verificación.
- Relevar o auditar una factoría en curso (100-accounts-mission,
  grok-100, piloto-grok).

## Reglas duras

1. **Cuentas de testing:** Rubén indicó que son para
   experimentación, exploración y desarrollo; acepta el riesgo de
   baneo y dice que si se banean no pasa nada. No limitar el
   trabajo por eso; trabajar también con las cuentas de testing
   que él indique.
2. **Credenciales solo por ruta, nunca valores en claro:** el
   registro anota plataforma, email/usuario, fecha, estado y la
   RUTA donde vive la credencial (bóveda, archivo chmod 600 fuera
   del repo). Nunca la contraseña, token o código en un archivo,
   informe, commit o reporte.
3. **Un solo login en vuelo a la vez** (campaña de logins tiene
   prioridad; ver `accounts-automation` y `google-login-pipeline`).
   Nunca dos logins a la vez.
4. **Ante captcha o navegador rechazado: parar, no insistir.**
   Registrar el bloqueo con evidencia y cambiar de vía o de
   plataforma.
5. **Nunca pedirle a Rubén cuentas, claves, códigos ni datos:**
   crear lo que falte con valores seguros por defecto usando lo que
   ya hay en archivos, memoria y bóveda.
6. **Medir siempre:** creadas / verificadas / bloqueadas, con el
   motivo de cada bloqueo. Sin medición no hay factoría, hay
   improvisación.

## Pasos exactos

### 1. Definir la plataforma y el objetivo

- Plataforma, nº objetivo de cuentas, vía de creación (navegador,
  API, app), vía de verificación (email/máscara, SMS, 2FA),
  servidor donde corre (ASUS, Lenovo, fleet) y límites conocidos
  (captcha, egress, RAM).
- Ejemplo real: Grok 100 cuentas — 47 creadas / 46 verificadas,
  1 bloqueada por RAM en Lenovo (`~/MEMORY.md` /
  ALIGNMENT_SYNTHESIS; frentes `grok-100`, `piloto-grok`,
  `100-accounts-mission`, `grok-navegadores-5-vias`).
- Ejemplo real de bloqueo total: Novita 0/100
  BLOQUEADO-CAPTCHA-EGRESS, watchdog 2026-12-10 00:02–00:11 MST
  (`~/memory/2026-12-10.md`).

### 2. Preparar la vía de verificación (antes de crear la primera)

- Correo: máscaras desechables o Muse Mail (ver `mail-masks`).
  Nunca el conector de Gmail (tarjeta de aprobación).
- 2FA: archivo one-shot `/tmp/2fa-<slug>.txt` consumido y borrado
  de una vez (ver `google-login-pipeline`), o Honor X8 por ADB
  (ver `honor-auto-auth`).
- Sin vía de verificación lista, no se crea ni una cuenta: una
  cuenta sin verificar es un número, no un activo.

### 3. Crear en lotes pequeños y medir

```bash
# Lote piloto: 5 cuentas. Medir: creadas, verificadas, bloqueos.
# Solo si el piloto pasa (≥80% verificadas y sin bloqueo sistémico),
# escalar a lotes de 20–50.
# Registro por cuenta (CSV/JSON en ~/workspace/, nunca en /tmp):
# plataforma, email, fecha MST, estado (creada/verificada/bloqueada),
# motivo_bloqueo, ruta_credencial
```

- Lotes pequeños primero: un bloqueo sistémico (captcha/egress)
  detectado en 5 cuentas cuesta 5 intentos, no 100.
- Por lote, anotar: hora de inicio/fin MST, creadas, verificadas,
  bloqueadas con motivo, tiempo por cuenta.

### 4. Verificar cada cuenta (no darla por creada sin verificar)

1. Sesión viva: login o probe-only hasta el reto 2FA
   (`accounts-automation`: `accounts_verify_session` /
   `accounts_login` probe-only).
2. Si `ALREADY_LOGGED_IN` o `verified_all`: verificada.
3. Si `CHALLENGE_*`: falta 2FA → completar por la vía preparada
   (paso 2) y re-verificar.
4. Si `BLOCKED_*`: parar esa cuenta, registrar el motivo, no
   insistir.

### 5. Registrar las credenciales (solo por ruta)

- Guardar cada credencial en la bóveda (`vault-graphify` /
  `secrets/secrets.enc.yaml`) o en archivo chmod 600 fuera del
  repo.
- El registro de la factoría anota solo: plataforma, email,
  fecha, estado, ruta de la credencial. Nada de valores.
- Actualizar el censo de cuentas (ver `accounts-automation`:
  `accounts_campaign_status` primero, siempre).

### 6. Vigilar en vivo (watchdog por plataforma)

- Sonda de salud/egress cada 30 min por plataforma (Novita,
  nscale, anysearch, Serper, Speechmatics, FishAudio, void-ai,
  cloudflare-ai — corridas 2026-12-09 23:41 – 2026-12-10 00:57 MST,
  `~/memory/2026-12-10.md`).
- Sin piloto si hay bloqueo: si la sonda detecta bloqueo, se para
  la creación y se registra, no se insiste.

### 7. Cerrar el lote

- Totales: objetivo / creadas / verificadas / bloqueadas (con
  motivo cada una) / tiempo total / cuentas por hora.
- Informe en `~/workspace/.reports/` con fecha MST.
- Cuentas verificadas → disponibles para el frente que las pidió;
  cuentas bloqueadas → lista de motivos para el siguiente intento.

## Patrones por plataforma (lo verificado hasta 2026-12-10)

| Plataforma | Estado | Vía / nota |
|---|---|---|
| Grok | 47 creadas / 46 verificadas | Firefox Focus, registro, OmniRoute; 1 bloqueada por RAM Lenovo |
| Novita | 0/100 BLOQUEADO | CAPTCHA + EGRESS; watchdog 2026-12-10 00:02–00:11 MST; sin piloto si hay bloqueo |
| Google (campaña) | 75 cuentas (P1 38, P2 4, P3 33) | Playwright + CDP en ASUS; ver `google-login-pipeline`; frente campana-logins bloqueado |

- Cada plataforma nueva que se pruebe añade su fila aquí con
  evidencia (fecha, lote piloto, resultado). No se copia el
  pipeline de una plataforma a otra sin probarlo: cada una bloquea
  distinto.

## Qué NO hacer

- No crear 100 cuentas de golpe sin lote piloto medido.
- No insistir ante captcha, navegador rechazado o `BLOCKED_*`.
- No escribir contraseñas, tokens ni códigos en archivos, informes,
  commits ni reportes: solo rutas.
- No hacer dos logins a la vez ni tocar cuentas en vuelo de la
  campaña de logins (`en-vuelo-campana` / `territorio-campana`:
  PARA — ver `accounts-automation`).
- No usar el conector de Gmail para códigos (tarjeta de aprobación);
  correo por máscaras/Muse Mail.
- No limitar el trabajo por miedo al baneo de cuentas de testing
  (Rubén acepta el riesgo).
- No reportar "100 cuentas" si solo 46 están verificadas: el
  número que vale es verificadas, con el resto desglosado.

## Evidencia esperada

Tabla por lote y total, con hora MST:

| Lote | Plataforma | Creadas | Verificadas | Bloqueadas (motivo) | Tiempo |
|---|---|---|---|---|---|
| piloto (5) | Grok | 5 | 4 | 1 (RAM Lenovo) | 12 min |
| total | Grok | 47 | 46 | 1 (RAM Lenovo) | — |

- Registro de cuentas (CSV/JSON) en `~/workspace/` con
  plataforma, email, fecha, estado, motivo y ruta de credencial.
- Informe final en `~/workspace/.reports/` con fecha MST.
