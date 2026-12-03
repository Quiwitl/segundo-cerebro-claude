# -*- coding: utf-8 -*-
"""medir.py: medir un cambio en cualquier proyecto sin perseguir ruido.

Idea de pstack (Lauren Tan, 2 dic 2026): `hillclimb` («un cambio, una medición, se queda o se
revierte») y `explain-the-number` («si la variación entre corridas es mayor que el efecto, para»).
Sirve para lo que sea que imprima un número o tarde un tiempo: cuadros lentos de un artefacto,
`hipocampo.py evaluar`, tokens por actualización, una prueba de rendimiento, una tarea de la escuela.

    python .cerebro/medir.py ruido --cmd "<comando>" [--patron "<regex con un grupo>"] [-n 5] [--cwd DIR]
        corre el MISMO comando n veces y dice cuánto varía solo: un cambio tiene que moverlo más que eso
    python .cerebro/medir.py ab --a "<comando A>" --b "<comando B>" [--patron ...] [-n 5] [--mejor menor|mayor]
                             [--registro intentos.tsv --hipotesis "por qué ayudaría" --cambio "qué se cambió"]
        corre A y B alternados (A, B, A, B…), compara medianas contra el ruido y da el veredicto
    python .cerebro/medir.py anotar intentos.tsv --hipotesis ... --cambio ... --antes X --despues Y --veredicto se-queda|revertido
    python .cerebro/medir.py ver intentos.tsv

Sin `--patron` mide los segundos que tarda el comando. Con `--patron`, el primer grupo de la regex
(o el último número de la salida si la regex no tiene grupo) es la métrica.

Veredictos de `ab`: «mejora» o «empeora» solo si la diferencia de medianas supera el ruido (el rango
más ancho de A o de B); si no, «dentro del ruido»: no es un pase, hay que medir más o cambiar más.

El registro es un TSV al que solo se agregan filas (una por intento: fecha, hipótesis, cambio,
métrica, n, antes, después, delta, ruido, veredicto, nota). Un intento equivocado se corrige con
una fila nueva, nunca editando la vieja. Va junto al proyecto (p. ej. proyectos/x/intentos.tsv).
"""
import argparse
import datetime as dt
import os
import re
import statistics
import subprocess
import sys
import time

COLUMNAS = ["fecha", "hipotesis", "cambio", "metrica", "n", "antes", "despues", "delta", "ruido", "veredicto", "nota"]
NUMERO = re.compile(r"-?\d+(?:[.,]\d+)?")


def correr(cmd, patron, cwd):
    """Una corrida: devuelve la métrica (float). Sale con error si el comando falla o no da número."""
    t0 = time.perf_counter()
    r = subprocess.run(cmd, shell=True, cwd=cwd or None, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    seg = time.perf_counter() - t0
    if r.returncode != 0:
        sys.exit(f"El comando falló (código {r.returncode}): {cmd}\n{(r.stdout + r.stderr)[-600:]}")
    if not patron:
        return seg
    salida = r.stdout + r.stderr
    m = re.search(patron, salida, re.M)
    if not m:
        sys.exit(f"La salida no tiene /{patron}/ → revisa el patrón. Final de la salida:\n{salida[-400:]}")
    texto = m.group(1) if m.groups() else (NUMERO.findall(m.group(0)) or [""])[-1]
    try:
        return float(texto.replace(",", "."))
    except ValueError:
        sys.exit(f"/{patron}/ capturó «{texto}», que no es un número → pon el número en el primer grupo")


def resumen(xs):
    return {"mediana": statistics.median(xs), "min": min(xs), "max": max(xs), "rango": max(xs) - min(xs)}


def fmt(x):
    return f"{x:.4g}"


def ruido(a):
    xs = [correr(a.cmd, a.patron, a.cwd) for _ in range(a.n)]
    r = resumen(xs)
    rel = f" ({r['rango'] / abs(r['mediana']) * 100:.1f} % de la mediana)" if r["mediana"] else ""
    print(f"{a.n} corridas de lo mismo: {', '.join(fmt(x) for x in xs)}")
    print(f"mediana {fmt(r['mediana'])} · rango {fmt(r['min'])}–{fmt(r['max'])} · ruido {fmt(r['rango'])}{rel}")
    print(f"→ un cambio tiene que mover la mediana más de {fmt(r['rango'])} para contar")
    return r


def veredicto(da, db, mejor):
    ruido_ = max(da["rango"], db["rango"])
    delta = db["mediana"] - da["mediana"]
    if abs(delta) <= ruido_:
        return delta, ruido_, "dentro del ruido"
    gana = delta < 0 if mejor == "menor" else delta > 0
    return delta, ruido_, "mejora" if gana else "empeora"


def anotar_fila(registro, fila):
    nuevo = not os.path.exists(registro) or os.path.getsize(registro) == 0
    os.makedirs(os.path.dirname(os.path.abspath(registro)), exist_ok=True)
    with open(registro, "a", encoding="utf-8", newline="\n") as f:
        if nuevo:
            f.write("\t".join(COLUMNAS) + "\n")
        f.write("\t".join(str(fila.get(c, "")).replace("\t", " ").replace("\n", " ") for c in COLUMNAS) + "\n")


def ab(a):
    xa, xb = [], []
    for _ in range(a.n):   # alternados: lo que cambie en la máquina afecta a los dos por igual
        xa.append(correr(a.a, a.patron, a.cwd))
        xb.append(correr(a.b, a.patron, a.cwd))
    da, db = resumen(xa), resumen(xb)
    delta, ruido_, v = veredicto(da, db, a.mejor)
    print(f"A: mediana {fmt(da['mediana'])} (rango {fmt(da['min'])}–{fmt(da['max'])})")
    print(f"B: mediana {fmt(db['mediana'])} (rango {fmt(db['min'])}–{fmt(db['max'])})")
    print(f"delta {fmt(delta)} · ruido {fmt(ruido_)} · mejor {a.mejor} → {v}")
    if v == "dentro del ruido":
        print("→ no es un pase: medir con más corridas (-n) o probar un cambio más grande")
    if a.registro:
        anotar_fila(a.registro, {"fecha": dt.datetime.now().isoformat(timespec="minutes"), "hipotesis": a.hipotesis,
                                 "cambio": a.cambio, "metrica": a.patron or "segundos", "n": a.n,
                                 "antes": fmt(da["mediana"]), "despues": fmt(db["mediana"]), "delta": fmt(delta),
                                 "ruido": fmt(ruido_), "veredicto": v, "nota": a.nota})
        print(f"anotado en {a.registro}")
    return v


def anotar(a):
    if a.veredicto not in ("se-queda", "revertido", "dentro del ruido", "mejora", "empeora"):
        sys.exit("--veredicto: se-queda, revertido, mejora, empeora o «dentro del ruido»")
    if not a.hipotesis.strip():
        sys.exit("--hipotesis: por qué ayudaría el cambio (el mecanismo, no «a ver si»)")
    delta = ""
    try:
        delta = fmt(float(a.despues) - float(a.antes))
    except ValueError:
        pass
    anotar_fila(a.registro, {"fecha": dt.datetime.now().isoformat(timespec="minutes"), "hipotesis": a.hipotesis,
                             "cambio": a.cambio, "metrica": a.metrica, "n": a.n, "antes": a.antes, "despues": a.despues,
                             "delta": delta, "ruido": a.ruido, "veredicto": a.veredicto, "nota": a.nota})
    print(f"anotado en {a.registro}")


def ver(a):
    if not os.path.exists(a.registro):
        sys.exit(f"No existe {a.registro}")
    with open(a.registro, encoding="utf-8") as f:
        filas = [l.rstrip("\n").split("\t") for l in f if l.strip()]
    cab, filas = filas[0], filas[1:]
    i = {c: k for k, c in enumerate(cab)}
    for f in filas:
        g = lambda c: f[i[c]] if c in i and i[c] < len(f) else ""
        print(f"{g('fecha')[:16]}  {g('veredicto'):17} {g('antes'):>8} → {g('despues'):<8} ruido {g('ruido'):<6} {g('cambio')[:50]}")
    quedan = sum(1 for f in filas if f[i["veredicto"]] in ("se-queda", "mejora"))
    print(f"{len(filas)} intentos · {quedan} se quedaron")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd_", required=True)
    comun = argparse.ArgumentParser(add_help=False)
    comun.add_argument("--patron", default="")
    comun.add_argument("-n", type=int, default=5)
    comun.add_argument("--cwd", default="")
    r = sub.add_parser("ruido", parents=[comun]); r.add_argument("--cmd", required=True)
    b = sub.add_parser("ab", parents=[comun]); b.add_argument("--a", required=True); b.add_argument("--b", required=True)
    b.add_argument("--mejor", choices=["menor", "mayor"], default="menor")
    b.add_argument("--registro", default=""); b.add_argument("--hipotesis", default=""); b.add_argument("--cambio", default="")
    b.add_argument("--nota", default="")
    n = sub.add_parser("anotar"); n.add_argument("registro")
    for c in ("hipotesis", "cambio", "antes", "despues", "veredicto"):
        n.add_argument(f"--{c}", required=True)
    for c in ("metrica", "n", "ruido", "nota"):
        n.add_argument(f"--{c}", default="")
    v = sub.add_parser("ver"); v.add_argument("registro")
    a = ap.parse_args()
    if a.cmd_ in ("ruido", "ab") and a.n < 3:
        sys.exit("-n: al menos 3 corridas; con menos no hay ruido que medir")
    {"ruido": ruido, "ab": ab, "anotar": anotar, "ver": ver}[a.cmd_](a)


if __name__ == "__main__":
    main()
