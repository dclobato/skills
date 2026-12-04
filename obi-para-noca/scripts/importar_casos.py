"""Monta tests/NN.in e tests/NN.out a partir do ZIP oficial de uma tarefa da OBI.

Uso: python3 -I importar_casos.py ZIP DIR_PROBLEMA EXEMPLOS.json [--limite-mb N]

EXEMPLOS.json é uma lista com os exemplos do caderno de tarefas, na ordem do
PDF: [{"in": "1 0\\n", "out": "B\\n"}, ...]. Eles viram os casos 01, 02, ...,
e os casos oficiais vêm em seguida. Casos com a mesma entrada (comparada sem
espaços sobrando) entram uma só vez; se duas cópias tiverem saídas
diferentes, o script para.

O ZIP é lido sem ser extraído. Os pares entrada/saída são reconhecidos nos
formatos que a OBI usa desde 2006:
  grupo/inN + grupo/outN       (2006 a 2014: copa/1/in1, copa/1/out1, ...)
  grupo/N.in + grupo/N.sol     (2015 em diante; também aceita .out e .ans)
  in/X + out/X, input/X + output/X
Os casos oficiais seguem a ordem natural dos caminhos (grupo 1 antes do 10).

Casos muito grandes: se os casos (entradas e saídas, sem os exemplos) passarem
de --limite-mb megabytes (padrão: 20), o script corta casos oficiais. Fica
sempre pelo menos um caso de cada grupo de pontuação (a pasta do caso dentro
do ZIP), o maior do grupo, e todo caso com menos de 100 KB, que quase não pesa;
os demais entram do menor para o maior enquanto couberem. A ordem original é mantida, e o corte aparece no resumo.

Arquivos de sistema (._*, *~, .DS_Store) são ignorados. Outros arquivos sem
par são listados: se parecerem casos de teste (inN, outN, *.in, *.sol...), o
script para; os demais (points, limits, geradores, validadores) são só
listados. Os scripts check_*.py dos ZIPs de 2010 a 2013 validam os arquivos
oficiais: conferem formato e limites das entradas (às vezes, também das
saídas) de cada grupo; não corrigem submissões.
Eles ajudam a confirmar as restrições, mas não indicam corretor especial.
"""

import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath


def chave_natural(caminho: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", caminho)]


def normalizar(dados: bytes) -> bytes:
    return b"\n".join(linha.rstrip() for linha in dados.strip().splitlines())


def pares(nomes: list[str]) -> tuple[list[tuple[str, str]], list[str]]:
    existentes = set(nomes)
    usados, encontrados = set(), []
    for nome in nomes:
        p = PurePosixPath(nome)
        candidatos = []
        if m := re.fullmatch(r"in(\d+)", p.name):
            candidatos = [str(p.with_name(f"out{m.group(1)}"))]
        elif p.suffix == ".in":
            candidatos = [str(p.with_suffix(s)) for s in (".out", ".sol", ".ans")]
        elif len(p.parts) >= 2 and p.parts[-2] in ("in", "input"):
            irmao = {"in": "out", "input": "output"}[p.parts[-2]]
            candidatos = [str(p.parent.with_name(irmao) / p.name)]
        saida = next((c for c in candidatos if c in existentes), None)
        if saida:
            encontrados.append((nome, saida))
            usados.update((nome, saida))
    sobras = [n for n in nomes if n not in usados]
    encontrados.sort(key=lambda par: chave_natural(par[0]))
    return encontrados, sobras


LIXO = re.compile(r"(^|/)(\._[^/]*|[^/]*~|\.DS_Store)$")
PARECE_CASO = re.compile(r"(^|/)(in\d*|out\d*|entrada|saida|[^/]*\.(in|out|sol|ans))$")


def reduzir(oficiais: list, limite: int) -> tuple[list, int]:
    """Escolhe casos oficiais dentro do limite, com pelo menos um por grupo."""
    tamanho = lambda c: len(c[1]) + len(c[2])
    if sum(map(tamanho, oficiais)) <= limite:
        return oficiais, 0
    escolhidos, total = set(), 0
    grupos = {}
    for i, c in enumerate(oficiais):
        if c[0] not in grupos or tamanho(c) > tamanho(oficiais[grupos[c[0]]]):
            grupos[c[0]] = i
    for i in grupos.values():
        escolhidos.add(i); total += tamanho(oficiais[i])
    for i, c in enumerate(oficiais):
        if i not in escolhidos and tamanho(c) < 100_000:
            escolhidos.add(i); total += tamanho(c)
    for i in sorted(range(len(oficiais)), key=lambda i: tamanho(oficiais[i])):
        if i not in escolhidos and total + tamanho(oficiais[i]) <= limite:
            escolhidos.add(i); total += tamanho(oficiais[i])
    return [c for i, c in enumerate(oficiais) if i in escolhidos], len(oficiais) - len(escolhidos)


def main() -> int:
    args = sys.argv[1:]
    limite_mb = 20.0
    if "--limite-mb" in args:
        i = args.index("--limite-mb"); limite_mb = float(args[i + 1]); del args[i:i + 2]
    if len(args) != 3:
        print(__doc__)
        return 2
    zip_path, destino, exemplos_path = Path(args[0]), Path(args[1]), Path(args[2])
    exemplos = json.loads(exemplos_path.read_text(encoding="utf-8"))

    with zipfile.ZipFile(zip_path) as z:
        nomes = [i.filename for i in z.infolist()
                 if not i.is_dir() and "__MACOSX" not in i.filename and not LIXO.search(i.filename)]
        encontrados, sobras = pares(nomes)
        casos_sem_par = [n for n in sobras if PARECE_CASO.search(n)]
        auxiliares = [n for n in sobras if n not in casos_sem_par]
        if auxiliares:
            print("Arquivos auxiliares ignorados:", *auxiliares[:20], sep="\n  ", file=sys.stderr)
        if casos_sem_par:
            print("Casos de teste sem par (confira o ZIP e trate à mão):", *casos_sem_par[:20], sep="\n  ", file=sys.stderr)
            return 1
        if not encontrados:
            print("Nenhum par entrada/saída encontrado no ZIP.", file=sys.stderr)
            return 1
        oficiais = [(str(PurePosixPath(e).parent), z.read(e), z.read(s)) for e, s in encontrados]

    casos = [(ex["in"].encode(), ex["out"].encode()) for ex in exemplos]
    vistos = {normalizar(i): o for i, o in casos}
    repetidos = 0
    unicos = []
    for grupo, entrada, saida in oficiais:
        chave = normalizar(entrada)
        if chave in vistos:
            if normalizar(vistos[chave]) != normalizar(saida):
                print("Entrada repetida com saídas diferentes; confira o ZIP.", file=sys.stderr)
                return 1
            repetidos += 1
            continue
        vistos[chave] = saida
        unicos.append((grupo, entrada, saida))
    unicos, cortados = reduzir(unicos, int(limite_mb * 1e6))
    casos += [(entrada, saida) for _, entrada, saida in unicos]

    tests = destino / "tests"
    tests.mkdir(parents=True, exist_ok=True)
    largura = max(2, len(str(len(casos))))
    for n, (entrada, saida) in enumerate(casos, start=1):
        (tests / f"{n:0{largura}d}.in").write_bytes(entrada)
        (tests / f"{n:0{largura}d}.out").write_bytes(saida)
    total_mb = sum(len(e) + len(s) for e, s in casos) / 1e6
    print(f"{destino}: {len(casos)} casos ({len(exemplos)} exemplos, {len(oficiais)} oficiais, {repetidos} repetidos descartados"
          + (f", {cortados} cortados por tamanho" if cortados else "") + f"), {total_mb:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
