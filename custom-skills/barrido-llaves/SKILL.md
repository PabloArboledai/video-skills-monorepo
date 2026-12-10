---
name: barrido-llaves
description: "Barrido y censo de llaves y credenciales: inventariar llaves por nombre y ruta (nunca valores), comparar contra la bóveda viva, rellenar huecos y actualizar el inventario. Use cuando se ordena un censo de llaves, tras un reemplazo de VM o cuando una credencial deja de funcionar y no se sabe dónde vive."
---

# Barrido de llaves y credenciales

## Objetivo

Saber qué llaves y credenciales existen, dónde vive cada una y qué
abre — solo por nombre y ruta, nunca por valor. El resultado es un
censo completo que se compara con la bóveda viva, se rellenan los
huecos y se actualiza el inventario.

Evidencia base: barrido total de `~/workspace/llaves/` completado
2026-12-09 18:05–19:31 MST, informe
`~/workspace/.reports/barrido-total-llaves-2026-12-09.md`: 2.860
archivos / 12.373.190 B censados, copia verificada en Lenovo con 0
faltantes. Bundle cifrado
`llaves/cifrado/llaves-privado.tar.gz.age` de 3.577.784 B.
Orden paraguas de Rubén 2026-12-10 00:48 MST: censo de llaves
(llaves/ ↔ bóveda viva Lenovo ↔ Escritorio Lenovo ↔ `~/.ssh/` /
`~/.config`, solo nombres, rellenar huecos, actualizar INVENTARIO.md).
Skill relacionada: `vault-graphify` cubre el grafo de qué abre cada
credencial y la bóveda viva — esta skill cubre el barrido/censo en
disco, que `vault-graphify` no cubre.

## Cuándo usarla

- Rubén ordena un censo o barrido de llaves (orden paraguas
  2026-12-10 00:48 MST: "dejar todas las llaves donde deben ir").
- Tras un reemplazo de VM: verificar que cada llave sigue en su
  lugar y re-provisionar las que falten.
- Una credencial deja de funcionar y no está claro dónde vive ni
  cuál es la copia vigente.
- Se va a regenerar una credencial: primero el censo, luego el cambio.

## Pasos exactos

### 1. Definir el alcance del barrido

Fuentes a censar (según la orden 2026-12-10 00:48 MST):

- `~/workspace/llaves/` (directorio principal del barrido)
- Bóveda viva (Lenovo, puerto de la bóveda — ver skill
  `vault-graphify` para el acceso)
- Escritorio Lenovo
- `~/.ssh/` y `~/.config/` (llaves SSH, tokens de CLI)
- Bóveda cifrada: `secrets/secrets.enc.yaml` (solo nombres de
  secretos, nunca valores)

Anotar el alcance en el informe antes de empezar. Si una fuente no
es accesible (por ejemplo Lenovo sin malla), se anota como NO
VERIFICADA, no se inventa su contenido.

### 2. Censar por nombre y ruta — nunca valores

```bash
# Contar y listar solo nombres, rutas, tamaños y fechas
find ~/workspace/llaves/ -type f | wc -l
find ~/workspace/llaves/ -type f -printf "%p %s bytes %TY-%Tm-%Td\n" | sort > ~/workspace/.reports/censo-llaves-<FECHA>.txt
du -sh ~/workspace/llaves/
ls -la ~/.ssh/
```

Reglas duras:

- **Nunca** escribir el valor de una llave, token, contraseña o
  secreto en un archivo, informe, reporte ni memoria. Solo nombre,
  ruta, tamaño, fecha y a qué servicio pertenece.
- **Nunca** hacer `cat`, `head` ni `grep` del contenido de un
  archivo de llave para "ver qué es": la identidad se deduce por
  nombre, ruta y contexto, no leyendo el valor.
- Los archivos de llaves viven con permisos restrictivos
  (`chmod 600`); si un archivo tiene permisos abiertos, se anota
  y se corrige el permiso, sin tocar el contenido.

### 3. Comparar contra la bóveda viva

- Para cada llave censada en disco, verificar si existe su
  contraparte en la bóveda viva (por nombre). Usar el cliente de
  la bóveda por nombre de secreto (ver skill `vault-graphify`):
  el cliente devuelve si existe, nunca imprime el valor.
- Clasificar cada llave:

| Clase | Significado |
|---|---|
| EN BÓVEDA | Existe en disco y en la bóveda viva |
| SOLO DISCO | Existe en disco, falta en la bóveda → hueco a rellenar |
| SOLO BÓVEDA | Existe en la bóveda, falta en disco → hueco a rellenar |
| HUÉRFANA | No se sabe qué abre → investigar por contexto (servicio, fecha, agente que la creó) |

- Verificar la copia en Lenovo cuando aplique: el barrido
  2026-12-09 dio 0 faltantes en la copia verificada. Comparar por
  conteo y tamaño total, no por contenido.

### 4. Rellenar huecos

- Hueco SOLO DISCO: absorber la llave a la bóveda cifrada por la
  vía establecida (`secrets/secrets.enc.yaml` + bootstrap
  `ops/vault/bootstrap.sh`), sin escribir el valor en ningún
  archivo intermedio ni informe.
- Hueco SOLO BÓVEDA: re-provisionar la llave en disco desde la
  bóveda, con permisos `chmod 600`, en la ruta donde debe vivir.
- Si una credencial deja de funcionar, el frente dueño la regenera
  por sus propios medios y la reabsorbe al inventario cifrado.
  Regla permanente: nunca pedirle a Rubén que rote contraseñas ni
  que pase claves, códigos o tokens.

### 5. Verificar el bundle cifrado

- El bundle `llaves/cifrado/llaves-privado.tar.gz.age` es la copia
  cifrada de respaldo. Tras rellenar huecos, verificar que el
  bundle sigue siendo íntegro (tamaño y fecha) y anotar si hace
  falta regenerarlo.
- Nunca descomprimir el bundle en claro fuera de la vía cifrada
  establecida, y nunca dejar una copia en claro en disco.

### 6. Actualizar el inventario

- Actualizar `INVENTARIO.md` (en `~/workspace/llaves/` o donde viva
  el inventario vigente) con: nombre, ruta, servicio que abre,
  estado (EN BÓVEDA / SOLO DISCO / SOLO BÓVEDA / HUÉRFANA) y fecha
  del censo.
- El inventario documenta DÓNDE vive cada credencial (rutas), nunca
  los valores.
- Escribir el informe del barrido en
  `~/workspace/.reports/barrido-total-llaves-<FECHA>.md` con totales
  (archivos, bytes), huecos encontrados, huecos rellenados y
  pendientes.

## Comandos de verificación (solo metadatos)

```bash
find ~/workspace/llaves/ -type f | wc -l
du -sh ~/workspace/llaves/
ls -l ~/workspace/llaves/cifrado/
sha256sum ~/workspace/llaves/cifrado/llaves-privado.tar.gz.age
ls -la ~/.ssh/ ~/.config/
```

## Qué NO hacer

- **Nunca** escribir, imprimir, pegar ni guardar el valor de una
  llave, token, contraseña o secreto en ningún archivo, informe,
  reporte, memoria ni chat. Solo nombres, rutas y tamaños.
- **Nunca** pedirle a Rubén que rote credenciales ni que pase
  claves, códigos o tokens (regla anti-rotación permanente).
- **Nunca** leer el contenido de un archivo de llave para
  identificarlo: nombre, ruta y contexto.
- **Nunca** dejar una copia en claro de una llave fuera de su ruta
  (nada en `/tmp`, nada en archivos intermedios sin cifrar).
- **Nunca** borrar una llave huérfana sin verificar primero qué
  abre: una llave sin dueño aparente puede ser la única copia de
  un acceso vivo.
- **Nunca** inventar el contenido de una fuente inaccesible: si
  Lenovo o la bóveda no responden, se anota NO VERIFICADA.
- **Nunca** tocar configuraciones de CiverCode en ningún servidor.
- **Nunca** commitear valores secretos al repo: solo rutas y
  nombres. El escaneo de secretos antes de commitear debe dar
  limpio.

## Evidencia esperada

- Informe `~/workspace/.reports/barrido-total-llaves-<FECHA>.md`:
  totales (nº de archivos, bytes), tabla por clase (EN BÓVEDA /
  SOLO DISCO / SOLO BÓVEDA / HUÉRFANA), huecos rellenados y
  pendientes, fuentes NO VERIFICADAS si las hay.
- `INVENTARIO.md` actualizado con rutas y estados, sin valores.
- Copia verificada (conteo y tamaño) en el destino de respaldo,
  0 faltantes.
- Cero valores secretos en ningún archivo generado por el barrido.
