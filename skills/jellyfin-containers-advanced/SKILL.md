---
name: jellyfin-containers-advanced
description: "Jellyfin en contenedores avanzado: Podman, Kubernetes, Synology, TrueNAS, instalación manual/desde fuente. Úsala para desplegar fuera de Lenovo o en staging."
---
# Jellyfin contenedores avanzado
Fuente: docs absorbidos 029-036 (podman/kubernetes/manual/source/synology/truenas/windows, 2026-12-15).
## Cuándo
- Staging desechable, HP One Docker, o NAS. Producción CiverPlay sigue nativa en Lenovo; no migrar sin orden.
## Reglas
- Volúmenes persistentes config/cache/media separados; UID/GID dueño de media.
- Hardware transcoding: pasar /dev/dri solo si el nodo lo soporta; HP One sin AVX no transcodifica pesado.
- Kubernetes: 1 réplica (SQLite no comparte), PVC config, service ClusterIP + ingress.
## Verificación
`curl -s http://host:8096/System/Info/Public` 200 y escaneo de biblioteca de prueba. Reversión: bajar contenedor, volúmenes intactos.
