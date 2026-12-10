---
name: optimizacion-sistema
description: "Optimizar un servidor o el sistema de contenedores midiendo antes y después: memoria disponible, swap, load y /tmp, retirar lo que no se necesita, mover /tmp, probar Bun o Rust solo donde las pruebas pasen en verde, y revertir si algo se vuelve inestable. Use cuando un nodo va lento, se queda sin memoria o acumula procesos duplicados."
---

# Optimización del sistema

## Objetivo

Dejar un servidor (o el sistema de contenedores) más rápido y con más
memoria libre, con números medidos antes y después de cada cambio, sin
romper nada y con cada cambio reversible. La optimización se demuestra
con cifras, no con "va mejor".

Evidencia base: coordinador de optimización total `910c4731`,
completado 2026-12-08 13:40 MST — informe
`~/workspace/.reports/optimizacion-total-2026-12-08.md`. Antes→después
13:36–13:37 MST: fleet-4 available 1.318–1.373 MB → 2.172 MB, swap
84% → 62%, load 15 min 14,2–15,1 → 4,95, /tmp 2,0 GB → 171 MB;
fleet-5 available 2.898 → 3.616 MB, swap 77% → 33%, /tmp 3,6 GB →
887 MB; watchers v2: 11 procesos (~551–661 MB) → 0 retirados; panel
B1/B2/B3 en staging `:18787` verde, `/api/twin` 731/598/549 ms →
449/0,83/0,78 ms en caché, `/api/search` 272 ms → 0,93 ms.

## Cuándo usarla

- Un nodo (fleet-4, fleet-5, HP One, Lenovo, esta VM) va lento, con
  swap alto, load alto o /tmp lleno.
- Hay procesos duplicados o watchers viejos que ya no aportan nada.
- Se quiere probar Bun o Rust para acelerar algo.
- Rubén ordena "analizar TODO y optimizar TODO" (orden 2026-12-08
  11:57–11:58 MST): primero por GitHub, después al servidor; nada a
  producción sin pasar por GitHub (commit + push con recibo, staging
  verde, luego CI/CD en vivo).

## Pasos exactos

### 1. Baseline antes de tocar nada

Medir y guardar en un archivo de informe en `~/workspace/.reports/`:

```bash
free -m            # MemTotal / MemFree / MemAvailable / Swap
uptime             # load 1 / 5 / 15 min
df -h / /tmp       # espacio en disco
du -sh /tmp        # tamaño de /tmp
ps aux --sort=-%mem | head -20   # procesos que más memoria comen
ps aux --sort=-%cpu | head -20   # procesos que más CPU comen
swapon --show      # swap activo
```

Anotar fecha y hora (Ciudad Juárez, MST, UTC-7) junto a cada cifra.
Sin baseline no hay optimización: no se puede demostrar mejora.

### 2. Identificar qué sobra

- Procesos duplicados o watchers viejos: comparar la lista de
  procesos con lo que debería correr. Ejemplo verificado: los
  watchers twin v2 eran 11 procesos (~551–661 MB) y se retiraron
  todos porque el twin-state fresco ya lo cubría (9/11 frescos).
- `/tmp` con archivos viejos: listar por tamaño y fecha
  (`du -sh /tmp/* | sort -rh | head -20`, `ls -lt /tmp | head`).
  Solo mover/borrar lo que se haya verificado que no es de un proceso
  vivo ni un socket/lock del sistema.
- Servicios que no se necesitan: `systemctl list-units --type=service
  --state=running` y revisar uno por uno.

### 3. Mover /tmp si está en disco lleno (no borrar a ciegas)

Ejemplo verificado (2026-12-08): `/tmp` se movió a
`/home/ec2-user/tmp-archivo-20261208/` en ambos nodos, con sha256
antes = después, y nada se borró. Pasos:

```bash
# 1. Verificar qué hay y su tamaño
du -sh /tmp
# 2. Copiar con verificación
mkdir -p /home/ec2-user/tmp-archivo-<FECHA>/
cp -a /tmp/. /home/ec2-user/tmp-archivo-<FECHA>/
# 3. Verificar sha256 antes = después (por archivo o por árbol)
# 4. Solo entonces vaciar /tmp, nunca antes
```

Regla permanente: nada en temporales de trabajo — todo el trabajo va
a carpetas persistentes en `~/workspace/` (ver
`~/workspace/REGLA-NO-TEMPORALES.md`).

### 4. Retirar lo que no se necesita

- Retirar en rama propia (ejemplo verificado: rama
  `opt/retirar-twin-watch-v2`, commit `a5fc19249`, recibo
  `ls-remote == HEAD`).
- Un cambio por commit, pequeño, con mensaje que diga qué se retira
  y por qué.
- Verificar en vivo después del retiro que el servicio sigue
  respondiendo (curl real, no "debería estar vivo").

### 5. Bun / Rust solo donde las pruebas pasen

- Bun desbloqueado con better-sqlite3 13.2.0: OmniRoute en Bun en
  staging `:20141` con persistencia verificada (commit `a77c24f`).
  Antes falló con Bun 1.4.4 — re-probar con el Bun actual antes de
  adoptar.
- Test de paridad de cosechadores: 5.353 casos byte-idénticos
  (commit `84dbd8916`).
- Rust no adoptado en la optimización 2026-12-08: no se adopta un
  stack nuevo sin pruebas en verde y benchmark que lo justifique.
- Regla: cada cambio de versión o de stack entra solo con pruebas
  en verde + benchmark; si falla o se vuelve inestable, se revierte
  al estado anterior que funcionaba y se documenta por qué.

### 6. Medir después y comparar

Repetir exactamente los mismos comandos del paso 1 y poner las dos
columnas lado a lado en el informe:

| Métrica | Antes | Después |
|---|---|---|
| MemAvailable | … | … |
| Swap % | … | … |
| Load 15 min | … | … |
| /tmp | … | … |
| Latencia endpoint | … | … |

Si una métrica empeora, el cambio se revierte (paso 7), no se
justifica.

### 7. Revertir si se vuelve inestable

- Cada cambio es reversible, siempre. Si algo falla o se vuelve
  inestable, se vuelve al estado anterior que funcionaba y se
  documenta por qué.
- No se deja un sistema a medias: o queda optimizado y verificado,
  o queda como estaba.

### 8. Versionar y pushear

- Todo cambio va al repo: commit + push con recibo verificado en
  origin (`git ls-remote` / merge-base). Un "Push OK" en un log no
  es prueba.
- Nada pasa a producción sin antes pasar por GitHub (staging verde,
  luego CI/CD en vivo).

## Comandos de verificación en vivo

```bash
curl -s -o /dev/null -w "%{http_code} %{time_total}s\n" http://127.0.0.1:<PUERTO>/api/twin
curl -s http://127.0.0.1:<PUERTO>/api/search | head -c 200
free -m && uptime && df -h /tmp
```

## Qué NO hacer

- **Nunca** optimizar sin baseline: sin números de antes, no hay
  prueba de mejora.
- **Nunca** parar, reiniciar ni pivotar lo que ya corre para
  optimizarlo. El método nuevo se aplica solo a lo pendiente.
- **Nunca** borrar `/tmp` ni archivos sin verificar antes (hash /
  tamaño) que no los necesita un proceso vivo.
- **Nunca** adoptar Bun, Rust o un cambio de versión sin pruebas en
  verde + benchmark. Si falla, se revierte.
- **Nunca** tocar configuraciones de CiverCode en ningún servidor.
- **Nunca** afirmar que algo "va más rápido" sin la tabla
  antes/después con fecha y hora.
- **Nunca** dar un push por hecho por el log: solo con recibo
  verificado en origin.
- **Nunca** optimizar directo en producción: primero GitHub, staging
  verde, luego vivo.

## Evidencia esperada

- Informe en `~/workspace/.reports/optimizacion-<sistema>-<FECHA>.md`
  con la tabla antes/después (memoria, swap, load, /tmp, latencias),
  fecha y hora MST de cada medición.
- Commits con recibo verificado (`git ls-remote` == HEAD local).
- Verificación en vivo del servicio tras cada cambio (curl con HTTP
  real y latencia).
- Si algo se revirtió, el informe dice qué, por qué y a qué estado
  se volvió.
