# -*- coding: utf-8 -*-
"""mapa.py: comprueba que el mapa de funciones de un proyecto sigue diciendo la verdad.

Idea de pstack (Lauren Tan, 2 dic 2026): el mapa de funciones es «memoria materializada» para el
agente (qué hay, cómo se llega, con qué selector), y solo sirve si se mantiene al día. Un mapa
viejo es peor que ninguno: manda al agente a buscar algo que ya no existe. Sirve para el MAPA.md
de cualquier proyecto (un sitio, una práctica, una app nueva).

    python .cerebro/mapa.py <MAPA.md> <carpeta o archivo> [más…] [--ext .html,.js,.css]

Lee lo que el mapa pone entre comillas invertidas y revisa dos cosas:
  - selectores (`#id`, `.clase`, `[data-x]`, `[data-x="y"]`): el nombre aparece en el código dado;
  - rutas (`src/js/10-papel.js`, `tests/todo.py`): el archivo existe junto al mapa o en la raíz del vault.
Omite lo que es plantilla (`#c<k>`, `{id}`, `*`), las líneas que hablan de lo anterior u obsoleto
(«direcciones de versiones anteriores») y lo que se pase en `--ignorar`. Lo de `dist/` o `build/` no se
exige (sale al compilar). Sale con código 1 si algo del mapa ya no existe,
con la lista de qué y cómo arreglarlo; 0 si todo está.
"""
import argparse
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
EXT = ".html,.htm,.js,.mjs,.ts,.tsx,.jsx,.css,.scss,.vue,.svelte,.py,.java,.kt,.swift"
COMILLAS = re.compile(r"`([^`\n]+)`")
SELECTOR = re.compile(r"^(?:[#.][A-Za-z_][\w-]*|\[[A-Za-z_][\w-]*(?:[~^$*|]?=[^\]]+)?\])$")
RUTA = re.compile(r"^[\w.-]+(?:/[\w.-]+)+\.[A-Za-z0-9]{1,5}$|^[\w-]+\.(?:py|js|ts|tsx|css|html|md|json|java)$")
PLANTILLA = re.compile(r"[<>{}*$]")
GENERADAS = {"dist", "build", "out", "salida", "_site"}
HISTORICO = re.compile(r"versi[oó]n(?:es)? (?:anterior|vieja|antigua)|obsolet|ya no exist|retirad|(?:direcci[oó]n|direcciones|rutas?|selector(?:es)?) (?:viej|anterior|antigu)", re.I)


def fuentes(objetivos, exts):
    texto = []
    for o in objetivos:
        if os.path.isfile(o):
            archivos = [o]
        else:
            archivos = [os.path.join(d, f) for d, ds, fs in os.walk(o)
                        for f in fs if os.path.splitext(f)[1].lower() in exts
                        if not any(x in d for x in ("node_modules", ".git", "__pycache__"))]
        for a in archivos:
            with open(a, encoding="utf-8", errors="replace") as f:
                texto.append(f.read())
    return "\n".join(texto)


def nombre(sel):
    if sel.startswith("["):
        return re.match(r"\[([\w-]+)", sel).group(1)
    return sel[1:]


def revisar(mapa, objetivos, exts, ignorar=()):
    with open(mapa, encoding="utf-8") as f:
        texto = f.read()
    tokens, historicos = [], 0
    for linea in texto.split("\n"):
        viejo = HISTORICO.search(linea)   # «las direcciones de versiones anteriores (`#vestir`…)»: ya no deben existir
        for m in COMILLAS.finditer(linea):
            for t in re.split(r",\s*", m.group(1).strip()):   # `#hola, #hola-t` en una sola celda
                if not t or PLANTILLA.search(t) or t in ignorar:
                    continue
                if viejo:
                    historicos += 1
                else:
                    tokens.append(t)
    selectores = sorted({t for t in tokens if SELECTOR.match(t)})
    rutas = sorted({t for t in tokens if RUTA.match(t) and not SELECTOR.match(t)})
    codigo = fuentes(objetivos, exts)
    if not codigo:
        sys.exit(f"No encontré código ({', '.join(sorted(exts))}) en {', '.join(objetivos)} → ¿falta compilar (dist/)?")
    faltan_sel = [s for s in selectores if not re.search(r"(?<![\w-])" + re.escape(nombre(s)) + r"(?![\w-])", codigo)]
    base = os.path.dirname(os.path.abspath(mapa))
    sueltos = {f for d, ds, fs in os.walk(base) if not any(x in d for x in ("node_modules", ".git")) for f in fs}

    def existe(r):
        if r.split("/")[0] in GENERADAS:      # dist/, build/…: salen al compilar, no se exigen
            return True
        if "/" not in r:                      # `funciones.py` suelto: en cualquier carpeta del proyecto
            return r in sueltos
        return os.path.exists(os.path.join(base, r)) or os.path.exists(os.path.join(RAIZ, r))
    faltan_rutas = [r for r in rutas if not existe(r)]
    print(f"{mapa}: {len(selectores)} selectores, {len(rutas)} rutas" + (f" ({historicos} marcados como de versiones anteriores, sin revisar)" if historicos else ""))
    for s in faltan_sel:
        print(f"  falta selector {s} → ya no está en el código: corregir la fila del mapa (o la prueba que lo usa)")
    for r in faltan_rutas:
        print(f"  falta ruta {r} → el archivo se movió o se borró: corregir la ruta en el mapa")
    if faltan_sel or faltan_rutas:
        print(f"mapa desactualizado: {len(faltan_sel)} selectores y {len(faltan_rutas)} rutas sin respaldo")
        return 1
    print("mapa al día")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mapa")
    ap.add_argument("objetivos", nargs="+", help="carpetas o archivos con el código que el mapa describe")
    ap.add_argument("--ext", default=EXT)
    ap.add_argument("--ignorar", default="", help="lo que no se revisa, separado por comas (p. ej. «#viejo,.otra»)")
    a = ap.parse_args()
    exts = {e.strip().lower() if e.strip().startswith(".") else "." + e.strip().lower() for e in a.ext.split(",") if e.strip()}
    sys.exit(revisar(a.mapa, a.objetivos, exts, {x.strip() for x in a.ignorar.split(",") if x.strip()}))


if __name__ == "__main__":
    main()
