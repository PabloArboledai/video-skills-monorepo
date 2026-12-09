#!/usr/bin/env python3
"""build_index.py — genera INDICE.md a partir de un directorio de salida del pipeline.

Uso: build_index.py <dir-salida>
Lee <dir>/*/metadata.json (o *.info.json) y escribe INDICE.md en <dir>.
Sin dependencias externas.
"""
import json
import os
import sys


def load_meta(d):
    for name in ("metadata.json",):
        p = os.path.join(d, name)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    for f in os.listdir(d):
        if f.endswith(".info.json"):
            with open(os.path.join(d, f), encoding="utf-8") as fh:
                j = json.load(fh)
            return {"id": j.get("id"), "title": j.get("title"),
                    "uploader": j.get("uploader"), "duration": j.get("duration"),
                    "webpage_url": j.get("webpage_url"),
                    "description": j.get("description") or ""}
    return None


def main():
    out = sys.argv[1]
    rows = []
    for name in sorted(os.listdir(out)):
        d = os.path.join(out, name)
        if not os.path.isdir(d):
            continue
        m = load_meta(d)
        if not m:
            continue
        tr = os.path.exists(os.path.join(d, "transcript.txt"))
        subs = any(f.endswith(".vtt") for f in os.listdir(d))
        estado = "transcripción completa" if tr else ("subtítulos .vtt" if subs else "solo descripción")
        dur = m.get("duration")
        dur_s = f"{int(dur//60)}:{int(dur%60):02d}" if isinstance(dur, (int, float)) else "—"
        rows.append((m.get("title") or name, m.get("uploader") or "—",
                     dur_s, m.get("webpage_url") or "", estado))
    lines = ["# Índice de videos analizados", "",
             "| Video | Canal | Duración | URL | Estado |",
             "|---|---|---|---|---|"]
    for t, u, d, url, e in rows:
        lines.append(f"| {t} | {u} | {d} | {url} | {e} |")
    lines += ["", f"Total: {len(rows)} videos."]
    open(os.path.join(out, "INDICE.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"OK INDICE.md con {len(rows)} videos")


if __name__ == "__main__":
    main()
