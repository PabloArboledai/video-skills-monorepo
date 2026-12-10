---
name: jellyfin-scheduled-tasks
description: "Tareas programadas de Jellyfin: qué hacen, cuándo corren y cómo revisarlas. Úsala cuando la biblioteca no se actualiza sola o algo falla en segundo plano."
---

# Jellyfin: tareas programadas

Fuente: curso Jellyfin (Human Technology), video #39 ("Descubre el Motor
Oculto: Las Tareas en Jellyfin").

## Cuándo usarla
- La biblioteca no se actualiza sola; quieres saber qué tarea falló.
- Ajustar cada cuánto se escanea, se limpian cachés o se actualizan metadatos.

## Pasos
1. Panel de control → Tareas programadas: lista de tareas con estado y
   última ejecución.
2. Tareas clave: "Scan Media Library" (escaneo), "Refresh People",
   "Clean Cache and Temp Directories", actualización de plugins.
3. Para cambiar la frecuencia: tarea → ⋮ → intervalo (p. ej. cada 12 h).
4. Para forzar una: tarea → "Ejecutar ahora" y mira el resultado.

## Verificación
```bash
curl -s -H "X-Emby-Token: $JELLYFIN_API_KEY" "$JELLYFIN_URL/ScheduledTasks" \
  | python3 -c "
import json,sys
for t in json.load(sys.stdin):
    r=t.get('LastExecutionResult') or {}
    print(t.get('Name'),'|',t.get('State'),'| último:',r.get('EndTimeUtc'))"
# O con el MCP jellyfin: herramienta scheduled_tasks()
```

## Errores comunes
- Tarea en "Failed": abre su resultado y lee el error; suele ser una ruta
  de biblioteca caída o permisos.
- Escaneos que nunca terminan: biblioteca con un monte de red caído;
  repara el monte primero.

## Reversión
Las tareas no se borran (son del sistema); solo se cambia su intervalo o
se desactivan. Volver al intervalo por defecto revierte el cambio.
