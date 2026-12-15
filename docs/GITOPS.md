# GITOPS — flujo único, siempre reversible

Orden Rubén 2026-12-15 14:49 MST: nuevos agentes prueban todo, siempre
mediante GitOps y CI/CD, reversible siempre. Aplica a este monorepo y a
todo agente que toque CiverPlay/personalización/videos.

## Flujo

```
rama frente/<tema>  →  ci-local.sh VERDE  →  commit  →  push (recibo)
      →  CI GitHub (.github/workflows/ci.yml) VERDE  →  merge a main
      →  pull en Lenovo desde GitHub  →  snapshot previo
      →  aplicar/probar en vivo  →  verificación con evidencia
      →  si falla: reversión inmediata al snapshot/commit anterior
```

1. **Rama por frente**: un agente = una rama/worktree. Nadie toca el
   checkout de otro; cambios por merge/rebase, nunca sobrescritura.
2. **CI local antes de commitear**: `bash ci-local.sh` debe dar VERDE
   (py_compile, bash -n, SKILL.md con name+description, catalogo.json
   válido, escaneo de secretos y URLs con userinfo).
3. **Commit + push con recibo**: `BASE_LOCAL=97bfea0 bash push-via-lenovo.sh`
   (o la vía que responda) y recibo verificable: GitHub contiene HEAD
   local (`git ls-remote` / merge-base). Sin recibo no está hecho.
   Nunca `--force`, nunca secretos, nunca URL con userinfo.
4. **CI en GitHub**: `.github/workflows/ci.yml` corre el mismo
   `ci-local.sh` en push a main/frente/** y en PR. Rojo = no se mergea
   ni se despliega; se corrige en la rama.
5. **Despliegue = pull desde GitHub** en el destino (Lenovo u otro nodo):
   nunca archivos sueltos sin versionar (ley GitHub antes de lanzar,
   2026-12-11).
6. **Snapshot antes de aplicar** en servidor vivo: config/plugins/CSS
   previos guardados con fecha; plugins/skins uno a uno, solo
   targetAbi 12.x y manifests del autor oficial.
7. **Verificación con evidencia**: curl/log/captura/conversación real,
   doble lectura en réplicas. Nada se declara funcionando sin verlo.
8. **Reversión siempre lista**: commit anterior, snapshot o carpeta
   borrable; si no funciona se deja como estaba y se documenta por qué.
   Lo que ya corre no se para ni se pivota a mitad de camino.

## Probar todo (agentes nuevos)

- Cada skill/tool/MCP nuevo entra con prueba ejecutada y evidencia en el
  commit (salida, ms, HTTP), no solo descripción.
- Cada tanda de videos/repos/skins cierra con conteos antes→después
  medidos y recibo de push.
- Bloqueos se rodean rotando nodos (Lenovo/HP One/HP CPU/ThinkPad/AWS
  autorizado para videos, WireGuard/VPN) con pausas anti-bloqueo; se
  registra fecha, comando, error y tiempo. Una vía no se declara muerta
  por un solo fallo.

## Reversión de este sistema

Borrar `.github/workflows/ci.yml`, `ci-local.sh` y este documento en un
commit; el resto del repo no depende de ellos en runtime.
