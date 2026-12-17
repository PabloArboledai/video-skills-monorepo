#!/usr/bin/env python3
"""Pruebas del buscador Descubrir en español (sin red).
Uso: python3 tools/test-descubrir-espanol.py  (exit 0 = verde)
"""
import importlib.util
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "caja", os.path.join(RAIZ, "tools", "fuentes-legitimas-caja.py"))
caja = importlib.util.module_from_spec(spec)
spec.loader.exec_module(caja)

fallos = []


def check(nombre, cond):
    print(("OK   " if cond else "FAIL ") + nombre)
    if not cond:
        fallos.append(nombre)


todos = caja.cargar_descubrir()
r = caja.resumen_descubrir(todos)
check("catálogo no vacío", len(todos) > 0)
check("resumen consistente",
      r["mostrados"] == len(todos)
      and r["listos"] + r["pendientes"] == len(todos)
      and r["con_ano"] + r["sin_ano"] == len(todos))
check("fuentes únicas <= títulos (conteo honesto)",
      1 <= r["fuentes_unicas"] <= len(todos))
# Solicitar solo con derechos + pista verificados, nunca por metadata.
check("solicitar == derechos y pista verificados",
      all(i["solicitar_habilitado"] == bool(
          i["derechos_verificados"] and i["audio_pista_verificada"])
          for i in todos))
sintetico = caja.enriquecer_descubrir(
    {"titulo": "X", "derechos_verificados": True,
     "audio_pista_verificada": True})
check("verificado completo => LISTO y solicitar",
      sintetico["listo"] and sintetico["solicitar_habilitado"])
sintetico2 = caja.enriquecer_descubrir({"titulo": "Y", "idioma": "es"})
check("solo metadata es => NO LISTO",
      not sintetico2["listo"] and not sintetico2["solicitar_habilitado"])
# Búsqueda sin acentos y por tokens.
check("buscar sin acentos: pelicula",
      len(caja.cargar_descubrir("pelicula")) >= 1)
check("buscar token inexistente = 0",
      caja.cargar_descubrir("zzz-no-existe-zzz") == [])
# Filtros década / estado.
dec = caja.cargar_descubrir("", "1930")
check("década 1930 solo años 1930-1939",
      all(isinstance(i["ano"], int) and 1930 <= i["ano"] < 1940
          for i in dec))
check("estado pendientes + listos = total",
      len(caja.cargar_descubrir("", "", "pendientes"))
      + len(caja.cargar_descubrir("", "", "listos")) == len(todos))
# HTML: filtros, tarjetas, botón solicitar (deshabilitado si pendiente).
html = caja.pagina_descubrir("frankenstein", "", "")
check("HTML filtros q/decada/estado",
      'name="q"' in html and 'name="decada"' in html
      and 'name="estado"' in html)
check("HTML tarjetas", 'class="tarjetas"' in html
      and 'class="tarjeta"' in html)
check("HTML botón solicitar presente",
      "Solicitar" in html)
check("HTML conteo honesto visible", "fuente(s) única(s)" in html)

print("VERDE" if not fallos else f"ROJO ({len(fallos)})")
sys.exit(1 if fallos else 0)
