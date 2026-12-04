"""Compila e roda solution.* e bad.* de problemas contra os casos em tests/.

Uso: python3 -I verificar.py DIR_PROBLEMA [DIR_PROBLEMA ...]

Para cada programa, mostra quantos casos passaram, quantos passaram de 1 s
e o pior tempo (o tempo limite de execução é 3 s por caso). A comparação
exige saída idêntica; quando só difere em espaços, o caso conta como certo,
mas aparece marcado com (ws) para você conferir. Os executáveis de C++ vão
para um diretório temporário.
"""

import subprocess
import sys
import tempfile
import time
from pathlib import Path


def programas(d: Path, binarios: Path):
    for nome in ("solution", "bad"):
        if (d / f"{nome}.py").exists():
            yield f"{nome}.py", [sys.executable, str(d / f"{nome}.py")]
        if (d / f"{nome}.cpp").exists():
            exe = binarios / f"{d.name}-{nome}"
            subprocess.run(["g++", "-O2", "-std=c++17", "-w", "-o", str(exe), str(d / f"{nome}.cpp")], check=True)
            yield f"{nome}.cpp", [str(exe)]


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    falhou = False
    with tempfile.TemporaryDirectory() as tmp:
        for d in map(Path, sys.argv[1:]):
            casos = sorted((d / "tests").glob("*.in"))
            print(f"{d} ({len(casos)} casos)")
            for rotulo, cmd in programas(d, Path(tmp)):
                ok = lentos = 0
                pior = 0.0
                falhas = []
                for caso in casos:
                    esperado = caso.with_suffix(".out").read_bytes()
                    inicio = time.perf_counter()
                    try:
                        with caso.open("rb") as entrada:
                            r = subprocess.run(cmd, stdin=entrada, capture_output=True, timeout=3)
                        dt = time.perf_counter() - inicio
                    except subprocess.TimeoutExpired:
                        lentos += 1
                        pior = 3.0
                        continue
                    pior = max(pior, dt)
                    lentos += dt > 1
                    if r.stdout == esperado:
                        ok += 1
                    elif r.stdout.split() == esperado.split():
                        ok += 1
                        falhas.append(caso.stem + "(ws)")
                    else:
                        falhas.append(caso.stem)
                print(f"   {rotulo}: {ok}/{len(casos)} certos, {lentos} acima de 1 s, pior {pior:.2f} s"
                      + (f", divergências: {' '.join(falhas[:8])}" if falhas else ""))
                if rotulo.startswith("solution") and (ok < len(casos) or lentos):
                    falhou = True
    return 1 if falhou else 0


if __name__ == "__main__":
    sys.exit(main())
