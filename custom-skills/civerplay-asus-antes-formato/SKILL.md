# CiverPlay — ASUS antes del formateo

Inventaría qué proyectos quedan en la ASUS que hay que pasar a E:
antes de que la formateen, para no perder nada. Solo investiga y lista;
nunca copia en paralelo al runner del otro chat, nunca borra, nunca
restaura Jellyfin en ASUS. Creada 2026-12-09 23:28 MST, orden Rubén.

## Regla central

- Leer en vivo por fleet-5 SSH ASUS (`~/workspace/ssh-asus-via-fleet5.py`),
  nunca desde memoria ni desde un informe viejo.
- Comparar C: contra `E:\Respaldo-C-2026-12-09\` (top-level) y contra el
  progreso del runner `C:\Temp\dn-progress3.txt` / dn-run4.
- Lo que está en C: y no en E: va a la lista de pendientes, con prioridad.
- Nunca lanzar una copia propia en paralelo: pisaría al runner
  (dn-run4, 3 robocopy /MOVE /MT:8, ~11 MB/s, ~9% a 22:13:44).
- Nunca borrar en ASUS hasta que el runner marque DONE-ALL o SPACE-OUT
  y se verifique carpeta por carpeta.
- Credenciales/configs solo a E: (disco físico), nunca a GitHub, nunca
  valores en claro en informes.

## Un solo comando (desde esta VM)

```bash
bash ~/workspace/custom-skills/civerplay-asus-antes-formato/inventario-asus.sh
# Guarda el log en ~/workspace/civerplay-asus-eliminar/inventario-asus-<fecha>.log
```

## Qué inventaría, en orden

1. Progreso del runner: `type C:\Temp\dn-progress3.txt` (tail).
2. C: raíz: `dir C:\` — proyectos CiverPlay, CiverCode, CiverColmena,
   CiverSync, CiverVault, AI_Gateways, rclone, scripts, tools, MapaSubidas.
3. C:\CiverPlay\ (jellyfin_config), C:\CiverCode\, C:\CiverColmena\,
   C:\CiverSync\, C:\CiverVault\, C:\AI_Gateways\ — subcarpetas top.
4. Desktop de asus: `dir C:\Users\asus\Desktop` — Proyectos,
   Servidor_DANNAVG33, ENTREGA_RELEVO_CIVERPLAY_OPERACIONES, etc.
5. Home asus: `.ssh`, `.git-credentials`, `.cloudflare`, `.kaggle`,
   archivos sueltos grandes (asus_Antigravity_Brains.zip, skills .tar).
6. Victor Francisco: `dir C:\Users\"Victor Francisco"`.
7. E: libre y top-level de `E:\Respaldo-C-2026-12-09\` — qué ya está.
8. Espacio: copiable ~344 GB vs E: libre — si no cabe todo, priorizar
   brain > Escritorio > proyectos > datos usuario > resto.

## Estado conocido (2026-12-09 22:05–23:28 MST)

Pendiente en C:, no en E:: CiverPlay, CiverCode, CiverColmena, CiverSync,
CiverVault, AI_Gateways/new-api, Desktop/Proyectos, Documents/Downloads,
Victor Francisco, home asus, C:\rclone\scripts\tools\MapaSubidas, .env.
Ya en E:: Program Files\Jellyfin\Server\, CiverCapsule, JeikCode, brain
Antigravity (movido/verificado).
Perdido (sin respaldo dedicado): ProgramData\Jellyfin\ de ASUS — solo
sobrevive branding en `~/workspace/civerplay-migracion-asus/branding-asus.xml`.
No se restaura, orden Rubén 22:05 MST.
