# -*- coding: utf-8 -*-
"""lecciones.py: dopamina para la memoria procedimental de Claude.

Cada línea de «Lo esencial» (Claude - método) y de «Correcciones recurrentes» lleva un id
y dos contadores al final, como comentario de Obsidian (no se ve en lectura):

    1. **Acentos**: escribir archivos con Python ... %%E01 +3 -0%%

+n = veces que la línea ayudó; -m = veces que estorbó o llevó a un error. Idea tomada de
ACE (Agentic Context Engineering, ICLR 2026): viñetas con id y contadores, actualizadas por
deltas, nunca reescribiendo la nota entera (reescribirla la colapsa y pierde lo útil).

Lecciones en sombra (27 nov 2026, idea de ARTEX, `ARTEX_RSI_LESSONS=shadow`, y de Harness²):
una lección nueva no entra directo a «Lo esencial», que se lee en cada sesión. Entra a la
sección «En sombra» y solo si trae las tres cosas que pide la regla de admisión:
la acción (**Título**: qué hacer), la señal (cuándo aplica) y la evidencia (de dónde salió:
la fecha del log de método, un commit o [[la nota]]). Mientras está en sombra no se lee al
empezar: `sombra <palabras de la tarea>` dice cuáles *habrían* aplicado y lo anota; al cerrar
se marca + si habría ayudado y - si habría estorbado. Sube con `promover` cuando suma al
menos 2 ayudas y más ayudas que estorbos; si no sirve, `descartar` la mueve al Historial.

    python .cerebro/lecciones.py numerar          pone id y contadores a las líneas que no los tienen
    python .cerebro/lecciones.py marcar E01 +     la línea ayudó en esta sesión (E, C o S)
    python .cerebro/lecciones.py marcar C04 -     la línea estorbó o llevó a un error
    python .cerebro/lecciones.py listar           todas, con sus contadores
    python .cerebro/lecciones.py listar --alertas las que estorbaron más de lo que ayudaron y las de sombra
                                                  sin señal, sin evidencia o sin datos después de 30 días
    python .cerebro/lecciones.py proponer "**Título**: qué hacer" --cuando "palabra, otra" --evidencia "log 2026-11-27"
    python .cerebro/lecciones.py sombra <palabras de la tarea>
    python .cerebro/lecciones.py promover S01
    python .cerebro/lecciones.py descartar S01 --razon "no se volvió a presentar"

No cambia `updated`: un contador no es una edición del contenido.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
METODO = "wiki/meta/claude/Claude - método.md"
SOMBRA = "## En sombra"
ARCHIVOS = {
    "E": (METODO, "## Lo esencial", re.compile(r"^\d+\. ")),
    "C": ("wiki/meta/claude/lecciones/Correcciones recurrentes.md", None, re.compile(r"^- ")),
    "S": (METODO, SOMBRA, re.compile(r"^- ")),
}
MARCA = re.compile(r"\s*%%([ECS])(\d+) \+(\d+) -(\d+)%%\s*$")
CAMPOS = re.compile(r"\s·\s(cuando|evidencia|desde):\s*")
ACCION = re.compile(r"^-?\s*\*\*[^*]{3,}\*\*:\s*\S.{9,}")
EVIDENCIA = re.compile(r"\d{4}-\d{2}-\d{2}|\b[0-9a-f]{7,40}\b|\[\[[^\]]+\]\]")
MIN_AYUDAS = 2
DIAS_SIN_DATOS = 30
REGISTRO_SOMBRA = os.path.join(AQUI, "salida", "sombra.jsonl")
INTRO_SOMBRA = ("Lecciones nuevas que todavía no se leen al empezar (regla de admisión y modo sombra, ver "
                "`.cerebro/AUTOMEJORA.md`). Cada una trae acción, `cuando` y `evidencia`. "
                "`lecciones.py sombra <palabras>` dice cuáles habrían aplicado; sube a «Lo esencial» con "
                f"`promover` cuando suma {MIN_AYUDAS} ayudas o más y más ayudas que estorbos.")


def _leer(rel):
    with open(os.path.join(RAIZ, rel), encoding="utf-8") as f:
        return f.read().split("\n")


def _escribir(rel, lineas):
    p = os.path.join(RAIZ, rel)
    tmp = p + ".tmp-lecciones"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lineas))
    os.replace(tmp, p)


def _inicio_cuerpo(lineas):
    if lineas and lineas[0].strip() == "---":
        return next(i for i in range(1, len(lineas)) if lineas[i].strip() == "---") + 1
    return 0


def _rango(lineas, seccion):
    """Índices de las líneas del cuerpo donde viven las lecciones (sin frontmatter). Vacío si falta la sección."""
    inicio = _inicio_cuerpo(lineas)
    fin = len(lineas)
    if seccion:
        cab = next((i for i in range(inicio, len(lineas)) if lineas[i].strip() == seccion), None)
        if cab is None:
            return range(0)
        inicio = cab + 1
        fin = next((i for i in range(inicio, len(lineas)) if lineas[i].startswith("## ")), len(lineas))
    return range(inicio, fin)


def _items():
    """[(prefijo, rel, índice de línea, id o None, +n, -m, texto)]"""
    out = []
    for pre, (rel, seccion, patron) in ARCHIVOS.items():
        ls = _leer(rel)
        for i in _rango(ls, seccion):
            if not patron.match(ls[i]):
                continue
            m = MARCA.search(ls[i])
            texto = MARCA.sub("", ls[i])
            if m:
                out.append((pre, rel, i, f"{m.group(1)}{m.group(2)}", int(m.group(3)), int(m.group(4)), texto))
            else:
                out.append((pre, rel, i, None, 0, 0, texto))
    return out


def campos(texto):
    """Separa «- **X**: acción · cuando: a, b · evidencia: … · desde: fecha» en (acción, {campo: valor})."""
    partes = CAMPOS.split(texto)
    accion, out = partes[0].strip(), {}
    for k, v in zip(partes[1::2], partes[2::2]):
        out[k] = v.strip()
    return accion, out


def _palabras(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return [w for w in re.findall(r"[a-z0-9ñ.-]{3,}", s)]


def _coincide(consulta, cuando):
    """Misma regla que el léxico del hipocampo: palabra exacta o mismo arranque de 5 letras."""
    for w in _palabras(consulta):
        for c in _palabras(cuando):
            if w == c or (len(w) >= 5 and len(c) >= 5 and w[:5] == c[:5]):
                return True
    return False


def _problemas_admision(accion, c):
    """Lo que le falta a una lección para entrar (vacío si cumple la regla)."""
    falta = []
    if not ACCION.match(accion):
        falta.append("acción → escribe «**Título**: qué hacer», con el qué hacer en una frase")
    if not _palabras(c.get("cuando", "")):
        falta.append("señal → `--cuando` con las palabras de la tarea en que aplica")
    if not EVIDENCIA.search(c.get("evidencia", "")):
        falta.append("evidencia → la fecha del log de método, un commit o [[la nota]] donde pasó")
    return falta


def numerar():
    nuevos = 0
    for pre, (rel, _, _) in ARCHIVOS.items():
        items = [x for x in _items() if x[0] == pre]
        mayor = max((int(x[3][1:]) for x in items if x[3]), default=0)
        ls = _leer(rel)
        for _, _, i, ident, _, _, texto in items:
            if ident is None:
                mayor += 1
                ls[i] = f"{texto.rstrip()} %%{pre}{mayor:02d} +0 -0%%"
                nuevos += 1
        _escribir(rel, ls)
    print(f"numeradas: {nuevos} líneas nuevas")


def marcar(ident, signo):
    ident = ident.upper()
    for pre, rel, i, idx, mas, menos, texto in _items():
        if idx == ident:
            if signo == "+":
                mas += 1
            else:
                menos += 1
            ls = _leer(rel)
            ls[i] = f"{texto.rstrip()} %%{ident} +{mas} -{menos}%%"
            _escribir(rel, ls)
            print(f"{ident} +{mas} -{menos}  {texto[:70]}")
            return
    sys.exit(f"No encontré {ident}. Corre `lecciones.py listar` o `numerar`.")


def listar(alertas=False):
    n = 0
    hoy = dt.date.today()
    for pre, rel, i, idx, mas, menos, texto in _items():
        avisos = []
        if menos > mas:
            avisos.append("estorba más de lo que ayuda: revisar en la actualización")
        if pre == "S":
            accion, c = campos(texto)
            avisos += [f"falta {p}" for p in _problemas_admision(accion, c)]
            try:
                desde = dt.date.fromisoformat(c.get("desde", ""))
            except ValueError:
                desde = None
            if desde and (hoy - desde).days >= DIAS_SIN_DATOS and mas + menos == 0:
                avisos.append(f"{DIAS_SIN_DATOS} días en sombra sin datos → `descartar` o seguir midiendo")
            elif mas >= MIN_AYUDAS and mas > menos:
                avisos.append("lista para `promover`")
        if alertas and not avisos:
            continue
        n += 1
        aviso = ("  ← " + "; ".join(avisos)) if avisos else ""
        print(f"{idx or '(sin id)'} +{mas} -{menos}  {texto.strip()[:90]}{aviso}")
    if alertas:
        print(f"Lecciones con alerta: {n}")


def _asegurar_sombra(ls):
    """Crea la sección «En sombra» antes de «## Lecciones» (o al final) si no existe."""
    if any(l.strip() == SOMBRA for l in ls):
        return ls
    i = next((k for k, l in enumerate(ls) if l.strip() == "## Lecciones"), len(ls))
    return ls[:i] + [SOMBRA, "", INTRO_SOMBRA, ""] + ls[i:]


def proponer(texto, cuando, evidencia):
    accion = texto.strip()
    if not accion.startswith("- "):
        accion = "- " + accion
    c = {"cuando": cuando or "", "evidencia": evidencia or ""}
    falta = _problemas_admision(accion, c)
    if falta:
        sys.exit("No entra a sombra, le falta:\n  " + "\n  ".join(falta))
    titulo = re.search(r"\*\*([^*]+)\*\*", accion).group(1).strip().lower()
    for _, _, _, idx, _, _, t in _items():
        m = re.search(r"\*\*([^*]+)\*\*", t)
        if m and m.group(1).strip().lower() == titulo:
            sys.exit(f"Ya hay una lección «{m.group(1).strip()}» ({idx}) → `marcar {idx} +` en vez de duplicarla")
    ls = _asegurar_sombra(_leer(METODO))
    rango = _rango(ls, SOMBRA)
    mayor = max((int(x[3][1:]) for x in _items() if x[0] == "S" and x[3]), default=0)
    ident = f"S{mayor + 1:02d}"
    linea = f"{accion.rstrip('. ')}. · cuando: {cuando.strip()} · evidencia: {evidencia.strip()} · desde: {dt.date.today().isoformat()} %%{ident} +0 -0%%"
    ult = max((k for k in rango if ls[k].strip()), default=rango.start - 1)
    nuevas = [linea] if ls[ult].startswith("- ") else ["", linea]   # tras el párrafo de intro, una línea en blanco
    ls[ult + 1:ult + 1] = nuevas
    fin = ult + len(nuevas) + 1
    if fin < len(ls) and ls[fin].startswith("## "):
        ls.insert(fin, "")
    _escribir(METODO, ls)
    print(f"{ident} en sombra: {accion[:80]}")


def _anotar(registro):
    os.makedirs(os.path.dirname(REGISTRO_SOMBRA), exist_ok=True)
    with open(REGISTRO_SOMBRA, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"fecha": dt.datetime.now().isoformat(timespec="minutes"), **registro}, ensure_ascii=False) + "\n")


def sombra(consulta):
    """Qué lecciones en sombra habrían aplicado a esta tarea. No las muestra como reglas: solo las anota."""
    hits = []
    for pre, _, _, idx, mas, menos, texto in _items():
        if pre != "S":
            continue
        accion, c = campos(texto)
        if _coincide(consulta, c.get("cuando", "")):
            hits.append(idx)
            print(f"habría aplicado {idx} +{mas} -{menos}: {accion.lstrip('- ')[:100]}")
    _anotar({"consulta": consulta, "aplicarian": hits})
    if not hits:
        print(f"ninguna lección en sombra aplica a «{consulta}»")
    else:
        print("Al cerrar: `lecciones.py marcar <id> +` si habría ayudado, `-` si habría estorbado.")


def _sacar(ident):
    """Quita una línea de sombra y la devuelve como (acción, campos, +n, -m)."""
    ident = ident.upper()
    for pre, rel, i, idx, mas, menos, texto in _items():
        if pre == "S" and idx == ident:
            ls = _leer(rel)
            del ls[i]
            if 0 < i < len(ls) and not ls[i - 1].strip() and not ls[i].strip():
                del ls[i]   # no dejar dos líneas en blanco seguidas
            _escribir(rel, ls)
            accion, c = campos(texto)
            return accion, c, mas, menos
    sys.exit(f"No hay {ident} en sombra. Corre `lecciones.py listar`.")


def promover(ident):
    ident = ident.upper()
    item = next((x for x in _items() if x[0] == "S" and x[3] == ident), None)
    if not item:
        sys.exit(f"No hay {ident} en sombra. Corre `lecciones.py listar`.")
    _, _, _, _, mas, menos, texto = item
    accion, c = campos(texto)
    falta = _problemas_admision(accion, c)
    if falta:
        sys.exit("No sube: le falta " + "; ".join(falta))
    if mas < MIN_AYUDAS or mas <= menos:
        sys.exit(f"No sube: {ident} va +{mas} -{menos}; necesita {MIN_AYUDAS} ayudas o más y más ayudas que estorbos "
                 "→ seguir midiendo con `sombra` y `marcar`")
    accion, c, mas, menos = _sacar(ident)
    ls = _leer(METODO)
    rango = _rango(ls, "## Lo esencial")
    numeradas = [i for i in rango if re.match(r"^\d+\. ", ls[i])]
    ultimo = numeradas[-1] if numeradas else rango.start
    n = int(re.match(r"^(\d+)\.", ls[ultimo]).group(1)) + 1 if numeradas else 1
    mayor_e = max((int(x[3][1:]) for x in _items() if x[0] == "E" and x[3]), default=0)
    nuevo_id = f"E{mayor_e + 1:02d}"
    cuerpo = accion.lstrip("- ").rstrip(". ")
    linea = f"{n}. {cuerpo} (cuando: {c['cuando']}; evidencia: {c['evidencia']}; en sombra desde {c.get('desde', '?')}, +{mas} -{menos}) %%{nuevo_id} +0 -0%%"
    ls = ls[:ultimo + 1] + [linea] + ls[ultimo + 1:]
    _escribir(METODO, ls)
    _anotar({"promovida": ident, "como": nuevo_id, "ayudas": mas, "estorbos": menos})
    print(f"{ident} → {nuevo_id} en «Lo esencial»: {cuerpo[:80]}")


def descartar(ident, razon):
    if not (razon or "").strip():
        sys.exit("Falta `--razon`: por qué se descarta (el Historial lo guarda para no volver a proponerla)")
    accion, c, mas, menos = _sacar(ident)
    ls = _leer(METODO)
    linea = (f"- Lección en sombra {ident.upper()} descartada el {dt.date.today().isoformat()} (+{mas} -{menos}): "
             f"{accion.lstrip('- ')} — {razon.strip()}")
    if any(l.strip() == "## Historial" for l in ls):
        i = next(k for k, l in enumerate(ls) if l.strip() == "## Historial")
        fin = next((k for k in range(i + 1, len(ls)) if ls[k].startswith("## ")), len(ls))
        while fin > i + 1 and not ls[fin - 1].strip():
            fin -= 1
        ls = ls[:fin] + [linea] + ls[fin:]
    else:
        ls = ls + ["", "## Historial", "", linea]
    _escribir(METODO, ls)
    _anotar({"descartada": ident.upper(), "razon": razon.strip()})
    print(f"{ident.upper()} descartada y anotada en «Historial»")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("numerar")
    m = sub.add_parser("marcar"); m.add_argument("id"); m.add_argument("signo", choices=["+", "-"])
    l = sub.add_parser("listar"); l.add_argument("--alertas", action="store_true")
    p = sub.add_parser("proponer"); p.add_argument("texto"); p.add_argument("--cuando", default="")
    p.add_argument("--evidencia", default="")
    s = sub.add_parser("sombra"); s.add_argument("palabras", nargs="+")
    pr = sub.add_parser("promover"); pr.add_argument("id")
    d = sub.add_parser("descartar"); d.add_argument("id"); d.add_argument("--razon", default="")
    a = ap.parse_args()
    if a.cmd == "numerar":
        numerar()
    elif a.cmd == "marcar":
        marcar(a.id, a.signo)
    elif a.cmd == "listar":
        listar(a.alertas)
    elif a.cmd == "proponer":
        proponer(a.texto, a.cuando, a.evidencia)
    elif a.cmd == "sombra":
        sombra(" ".join(a.palabras))
    elif a.cmd == "promover":
        promover(a.id)
    else:
        descartar(a.id, a.razon)


if __name__ == "__main__":
    main()
