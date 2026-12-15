# Autonomía Lenovo — prueba película por película sin agentes ni VM

Relevo 27, 2026-12-15. Antes: vigilante+monitor vivían en la VM y al morir
(07:52 MST) el avance se congeló en ~7.770 distintas/45.065, 🟢341.
Ahora: `vigilante_local_lenovo.py` corre en la propia Lenovo.

## Arquitectura de registro automático
1. Tarea programada `CiverPlay-PruebaReproduccion-Vigilante` (oculta,
   pythonw, sin ventana): arranca al iniciar sesión y Windows la relanza
   si muere (999 reintentos, 1 min). `MultipleInstances IgnoreNew`.
2. Vigilante local lee RAM libre (GlobalMemoryStatusEx) cada 45 s.
   GATE_RAM: solo lanza con ≥1,85 GB en 2 lecturas seguidas.
3. Lock único 1/1: respeta `probador.lock` del probador (jamás duplica,
   compatible con lanzamientos desde VM) + `vigilante-local.lock` propio
   con PID (rancio se retira solo si el PID no vive).
4. Lanza `prueba_reproduccion.py --lote --cantidad 15 --sin-ui --via ambas
   --paralelo 3 --salida D:\civerplay-prueba-reproduccion`.
5. El probador registra solo: `resultados.jsonl`, `cola-reparacion.jsonl`,
   capturas portada/frame en `capturas\`, cola `cola.jsonl` sin repetir.
6. Vigilante registra: `logs\vigilante-local.log` (rotación 5 MB) y
   `estado-autonomia.json` (RAM, gate, lock, lotes, filas) cada ciclo.
7. Sincronización fuera de Lenovo: el resumen vive en
   `estado-autonomia.json`; cualquier agente puede leerlo por mesh.
   Sin credenciales nuevas inventadas.

## Control manual equivalente
- Disparar: `schtasks /Run /TN CiverPlay-PruebaReproduccion-Vigilante`
- Logs: `D:\civerplay-prueba-reproduccion\logs\vigilante-local.log`
- Configurar gate: editar `D:\civerplay-prueba-reproduccion\config-autonomia.json`
- Desactivar: `schtasks /Change /TN CiverPlay-PruebaReproduccion-Vigilante /DISABLE`
- Desinstalar/revertir: `schtasks /Delete /TN CiverPlay-PruebaReproduccion-Vigilante /F`
  y borrar `D:\civerplay-prueba-reproduccion\autonomia\` (respaldo en git).

## Instalación
En Lenovo, desde clon/pull de este repo:
`powershell -ExecutionPolicy Bypass -File jellyfin-capturas\instalar-vigilante-local.ps1`
