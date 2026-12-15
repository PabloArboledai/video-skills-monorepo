---
name: jellyfin-transcoding-hwa
description: Transcodificación Jellyfin y aceleración por hardware (Intel/AMD/NVIDIA/Apple/Rockchip), bitrate, hilos, tone-mapping HDR→SDR. Use cuando un cliente no reproduce directo o el CPU se satura.
---

# Jellyfin Transcoding + HWA

Fuente absorbida 2026-12-15: `jellyfin-docs/general/post-install/transcoding/` (index, downmix, hardware-acceleration/{amd,apple,intel,nvidia,rockchip,known-issues}).

## Reglas
- Direct Play primero; transcode solo si el cliente no soporta códec/contenedor/subtítulos. Medir antes de activar HWA.
- Bitrate/resolución: limitar por usuario/red; hilos de transcode según núcleos, dejar margen al sistema.
- HWA por vendor: Intel QSV/VAAPI (OneVPL/MediaSDK, Arc), AMD AMF/VAAPI, NVIDIA NVENC, Apple VideoToolbox, Rockchip MPP. Verificar con log de ffmpeg que realmente usa hardware, no asumir por el toggle.
- Tone-mapping HDR→SDR solo con HWA compatible; si se ve lavado, revisar método antes que bitrate.
- Downmix de audio a estéreo cuando el cliente no soporta multicanal.
- Known issues por vendor en la doc absorbida: revisar antes de culpar al cliente.

## Prueba real 2026-12-15
`search-docs.py "hardware acceleration"` → 50 resultados en 1179.9 ms (VM). En CiverPlay el hover preview transcodifica 480p/1500kbps verificado; ítems resolver fallan ffmpeg (500) y locales funcionan.

## Reversión
Dashboard → Reproducción → Transcodificación: volver a "Ninguno"/valores previos y reiniciar servicio si aplica.
