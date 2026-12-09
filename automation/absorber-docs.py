#!/usr/bin/env python3
"""absorber-docs.py — absorbe UNA sección de jellyfin-docs/ por ciclo.

Uso: python3 automation/absorber-docs.py
Lee automation/state.json (puntero `next_doc`), toma el siguiente .md/.mdx
de jellyfin-docs/general/ sin absorber, extrae título + encabezados y
escribe automation/absorbidos/<slug>.md (checklist: qué dice la sección,
qué skill/tool/MCP aplicaría, qué falta probar). Avanza el puntero y
actualiza contadores en state.json. Idempotente: si ya no quedan secciones,
informa SIN_ABSORBER y no toca nada (el ciclo pasa a transcripciones).
Nunca toca CiverCode ni el Jellyfin vivo. Sin red.
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STATE = REPO / "automation" / "state.json"
DOCS = REPO / "jellyfin-docs" / "general"
OUTDIR = REPO / "automation" / "absorbidos"


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"next_doc": 0, "absorbidos": 0, "probados": 0,
            "fallos": [], "ultimo_head_upstream": "9a73aca"}


def main():
    state = load_state()
    docs = sorted(p for p in DOCS.rglob("*.md*")
                  if ".git" not in p.parts and p.name not in ("index.md",))
    idx = state.get("next_doc", 0)
    if idx >= len(docs):
        print(f"SIN_ABSORBER total={len(docs)} absorbidos={state.get('absorbidos', 0)}")
        print("Siguiente trabajo: transcripciones de videos (0/43) por fleet-1.")
        return 0
    doc = docs[idx]
    text = doc.read_text(errors="replace")
    title = next((l.lstrip("# ").strip() for l in text.splitlines()
                  if l.startswith("# ")), doc.stem)
    heads = [l.strip() for l in text.splitlines() if l.startswith("## ")]
    slug = re.sub(r"[^a-z0-9]+", "-", doc.stem.lower()).strip("-") or "doc"
    out = OUTDIR / f"{idx:03d}-{slug}.md"
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"# Absorbido: {title}\n\n"
        f"- Fuente: `jellyfin-docs/general/{doc.relative_to(DOCS)}`\n"
        f"- Fecha: ciclo automatizado (ver automation/PROGRESO.md)\n"
        f"- Encabezados: {len(heads)}\n\n"
        + "".join(f"- {h}\n" for h in heads)
        + "\n## Qué skill/tool/MCP aplicaría\n\n"
        "- (lo decide el ciclo que lo prueba; si la sección es solo "
        "referencia, anotarlo aquí como `solo-referencia`)\n\n"
        "## Qué falta probar\n\n"
        "- [ ] Probar en vivo por fleet-1 contra CiverPlay lo que esta "
        "sección describe (solo lectura).\n")
    state["next_doc"] = idx + 1
    state["absorbidos"] = state.get("absorbidos", 0) + 1
    state["ultima_absorbida"] = str(doc.relative_to(REPO))
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
    print(f"ABSORBIDO {idx + 1}/{len(docs)} {doc.relative_to(REPO)} -> {out.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
