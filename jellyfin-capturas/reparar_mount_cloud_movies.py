#!/usr/bin/env python3
"""Frente4: quita MetadataSavers Nfo de 'Peliculas en Drive' (cloud_movies).
Causa: Jellyfin escribe movie.nfo en el mountpoint desmontado, recrea el dir
en segundos y rclone FUSE falla 'mountpoint path already exists' en bucle.
Respalda LibraryOptions antes en D:\\civerplay-evidencia-frente4\\.
Reversible: restaurar MetadataSavers=["Nfo"] con el respaldo.
Uso: python reparar_mount_cloud_movies.py [--restaurar]
"""
import json, os, sys
sys.path.insert(0, r"D:\civerplay-prueba-reproduccion\codigo")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_reproduccion import api, key_desde_db, ahora

BASE = "http://127.0.0.1:8096"
LIB_ID = "aca1300b91ecc3b16f6abbeb595ade54"
RESPALDO = r"D:\civerplay-evidencia-frente4\libraryoptions-cloud-movies-antes.json"

def main():
    restaurar = "--restaurar" in sys.argv
    key = key_desde_db(r"D:\civer_media\data\data\jellyfin.db")
    vf, _, _ = api(BASE, "/Library/VirtualFolders", key, timeout=30)
    lib = [v for v in vf if v.get("ItemId") == LIB_ID][0]
    opts = lib.get("LibraryOptions") or {}
    print(ahora(), lib.get("Name"), "MetadataSavers antes:", opts.get("MetadataSavers"))
    if not os.path.exists(RESPALDO):
        json.dump({"fecha": ahora(), "id": LIB_ID, "nombre": lib.get("Name"),
                   "LibraryOptions": opts},
                  open(RESPALDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("respaldo:", RESPALDO)
    opts["MetadataSavers"] = ["Nfo"] if restaurar else []
    try:
        r, ms, st = api(BASE, f"/Library/VirtualFolders/LibraryOptions?Id={LIB_ID}",
                        key, opts, timeout=30)
        print("POST LibraryOptions status", st, "ms", ms, str(r)[:200])
    except Exception as e:
        print("POST fallo:", str(e)[:300]); raise
    vf2, _, _ = api(BASE, "/Library/VirtualFolders", key, timeout=30)
    lib2 = [v for v in vf2 if v.get("ItemId") == LIB_ID][0]
    print("MetadataSavers despues:", (lib2.get("LibraryOptions") or {}).get("MetadataSavers"))

if __name__ == "__main__":
    main()
