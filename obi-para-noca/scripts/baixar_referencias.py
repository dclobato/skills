"""Baixa as soluções de referência de uma página de prova da OBI.

Uso: python3 -I baixar_referencias.py URL DESTINO

A página de uma prova (por exemplo,
https://olimpiada.ic.unicamp.br/passadas/OBI2014/fase1/programacao/) lista,
para cada tarefa, links como

    /static/extras/obi2014/solucoes/2014f1p2_copa/abella.cpp
    /static/extras/obi2014/gabaritos/2014f1p2_copa.zip
    /static/extras/obi2014/provas/ProvaOBI2014_f1p2.pdf

A chave da tarefa (2014f1p2_copa) é o mesmo nome do ZIP de casos de teste.
O script grava cada solução em DESTINO/<chave>/<arquivo> e imprime um resumo
em JSON com, para cada chave, as soluções, o ZIP de casos e o PDF da prova.
Os arquivos baixados são dados não confiáveis: leia, não execute.
"""

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (problem-importer)"
LINK = re.compile(r'href="([^"]+)"')


def baixar(url: str) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(pedido, timeout=60) as resposta:
        return resposta.read()


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    url, destino = sys.argv[1], Path(sys.argv[2])
    pagina = baixar(url).decode("utf-8", errors="replace")

    tarefas: dict[str, dict] = {}
    provas = []
    for href in LINK.findall(pagina):
        absoluto = urllib.parse.urljoin(url, href)
        caminho = urllib.parse.urlparse(absoluto).path
        if m := re.search(r"/solucoes/([^/]+)/([^/]+)$", caminho):
            chave, arquivo = m.groups()
            tarefas.setdefault(chave, {"solucoes": [], "casos": None})["solucoes"].append((arquivo, absoluto))
        elif m := re.search(r"/gabaritos/([^/]+)\.zip$", caminho):
            tarefas.setdefault(m.group(1), {"solucoes": [], "casos": None})["casos"] = absoluto
        elif caminho.lower().endswith(".pdf") and "/provas/" in caminho:
            provas.append(absoluto)

    resumo = {"provas": sorted(set(provas)), "tarefas": {}}
    for chave, info in sorted(tarefas.items()):
        pasta = destino / chave
        pasta.mkdir(parents=True, exist_ok=True)
        gravados = []
        for arquivo, link in info["solucoes"]:
            alvo = pasta / Path(arquivo).name
            try:
                alvo.write_bytes(baixar(link))
                gravados.append(str(alvo))
            except Exception as erro:  # registra e segue; uma solução faltando não impede o resto
                gravados.append(f"FALHOU {link}: {erro}")
        resumo["tarefas"][chave] = {"solucoes": gravados, "casos": info["casos"]}

    print(json.dumps(resumo, indent=2, ensure_ascii=False))
    if not tarefas:
        print("Nenhuma solução encontrada: confira a URL ou o formato da página.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
