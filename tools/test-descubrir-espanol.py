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

# --- 1. Tipo: solo campo explícito; sin dato = sin-clasificar ---
check("tipo explícito pelicula/serie",
      caja.enriquecer_descubrir({"tipo": "pelicula"})["tipo"] == "pelicula"
      and caja.enriquecer_descubrir({"tipo": "Serie"})["tipo"] == "serie"
      and caja.enriquecer_descubrir({"mediatype": "movies"})["tipo"]
      == "sin-clasificar"
      and caja.enriquecer_descubrir({"mediatype": "movie"})["tipo"]
      == "pelicula")
check("sin tipo explícito => sin-clasificar (no se inventa del título)",
      caja.enriquecer_descubrir(
          {"titulo": "La Pelicula Temporada 2"})["tipo"]
      == "sin-clasificar")
check("catálogo real: todo ítem tiene tipo válido",
      all(i["tipo"] in caja.TIPOS_DESCUBRIR for i in todos))
check("filtro tipo solo devuelve clasificados como tal",
      all(i["tipo"] == "pelicula"
          for i in caja.cargar_descubrir(tipo="pelicula"))
      and all(i["tipo"] == "serie"
              for i in caja.cargar_descubrir(tipo="serie"))
      and len(caja.cargar_descubrir(tipo="pelicula"))
      + len(caja.cargar_descubrir(tipo="serie"))
      + len(caja.cargar_descubrir(tipo="sin-clasificar")) == len(todos))
check("resumen por_tipo suma el total",
      sum(r["por_tipo"].values()) == len(todos))

# --- 2. Fuente en UI (select con fuentes del catálogo) + API ---
fuentes_cat = sorted({i.get("fuente", "") for i in todos if i.get("fuente")})
check("filtro fuente API", fuentes_cat and all(
    i.get("fuente") == fuentes_cat[0]
    for i in caja.cargar_descubrir(fuente=fuentes_cat[0])))
html2 = caja.pagina_descubrir("", "", "", fuentes_cat[0] if fuentes_cat else "")
check("HTML selects tipo/fuente/audio",
      'name="tipo"' in html2 and 'name="fuente"' in html2
      and 'name="audio"' in html2)
check("HTML fuente del catálogo como opción",
      bool(fuentes_cat) and fuentes_cat[0] in html2)

# --- 3. Audio dialecto: declarado vs efectivo, ranking, filtro ---
def _con_pista(**kw):
    base = {"derechos_verificados": True, "audio_pista_verificada": True}
    base.update(kw)
    return caja.enriquecer_descubrir(base)

check("dialecto con pista verificada: latino/castellano/generico",
      _con_pista(audio_dialecto="latino")["audio_dialecto"] == "latino"
      and _con_pista(idioma="es-ES")["audio_dialecto"] == "castellano"
      and _con_pista(idioma="es-419")["audio_dialecto"] == "latino"
      and _con_pista(idioma="es")["audio_dialecto"] == "generico"
      and _con_pista()["audio_dialecto"] == "generico")
sin_pista = caja.enriquecer_descubrir(
    {"audio_dialecto": "latino", "idioma": "es-MX",
     "derechos_verificados": True})
check("metadata latina sin pista => sin-verificar y NO LISTO",
      sin_pista["audio_dialecto"] == "sin-verificar"
      and sin_pista["audio_dialecto_declarado"] == "latino"
      and not sin_pista["listo"]
      and not sin_pista["solicitar_habilitado"])
solo_subs = caja.enriquecer_descubrir(
    {"subtitulos_espanol": True, "derechos_verificados": True})
check("subtítulos nunca cuentan como audio",
      solo_subs["audio_dialecto"] == "sin-verificar"
      and not solo_subs["listo"])
check("catálogo real sin pista verificada => audio sin-verificar",
      all(i["audio_dialecto"] == "sin-verificar" for i in todos
          if not i["audio_pista_verificada"]))
check("filtro audio solo devuelve ese dialecto",
      all(i["audio_dialecto"] == "sin-verificar"
          for i in caja.cargar_descubrir(audio="sin-verificar"))
      and sum(len(caja.cargar_descubrir(audio=d))
              for d in caja.DIALECTOS_AUDIO) == len(todos))
check("resumen por_audio_dialecto suma el total",
      sum(r["por_audio_dialecto"].values()) == len(todos))
# Ranking: dentro de listos y de pendientes, latino>castellano>
# generico>sin-verificar (orden estable del catálogo real + sintético
# sobre la clave de orden usada por cargar_descubrir).
orden = sorted(
    [_con_pista(audio_dialecto=d) for d in
     ("sin-verificar", "generico", "castellano", "latino")],
    key=lambda i: (not i["listo"],
                   caja._RANGO_DIALECTO[i["audio_dialecto"]]))
# sin-verificar con pista cae a generico; el rango manda igual:
check("ranking latino>castellano>generico",
      [i["audio_dialecto"] for i in orden[:3]]
      == ["latino", "castellano", "generico"])
rangos = [(not i["listo"], caja._RANGO_DIALECTO[i["audio_dialecto"]])
          for i in todos]
check("catálogo ordenado listos y luego rango de audio",
      rangos == sorted(rangos))

# --- 4. Disponibilidad sin acentos + resumen honesto ---
disp = caja.disponibilidad("pelicula")
check("disponibilidad sin acentos encuentra",
      disp["disponible_en_indexer"] and len(disp["resultados"]) >= 1)
check("disponibilidad resumen honesto",
      disp["resumen"]["mostrados"] == len(disp["resultados"])
      and disp["resumen"]["listos"] + disp["resumen"]["pendientes"]
      == len(disp["resultados"])
      and 1 <= disp["resumen"]["fuentes_unicas"]
      <= max(1, len(disp["resultados"])))
check("disponibilidad vacía/inexistente = sin resultados",
      caja.disponibilidad("")["resultados"] == []
      and caja.disponibilidad("zzz-no-existe-zzz")["resultados"] == [])

# --- 5. OpenAPI con parámetros nuevos ---
params = {p["name"] for p in
          caja.OPENAPI["paths"]["/api/descubrir"]["get"]["parameters"]}
check("OpenAPI /api/descubrir parámetros q/decada/estado/fuente/tipo/audio",
      params == {"q", "decada", "estado", "fuente", "tipo", "audio"})

print("VERDE" if not fallos else f"ROJO ({len(fallos)})")
sys.exit(1 if fallos else 0)
