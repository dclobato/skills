"""Extrai texto e imagens de páginas de um caderno de tarefas da OBI.

Rode com PyMuPDF disponível, sem depender de nenhum projeto:

    uv run --with pymupdf python -I extrair_pdf.py texto PROVA.pdf SAIDA_DIR
    uv run --with pymupdf python -I extrair_pdf.py recorte PROVA.pdf PAGINA X0 Y0 X1 Y1 SAIDA.png

texto:   grava SAIDA_DIR/texto.txt (com marcadores "######## PAGINA n"),
         SAIDA_DIR/pagina-NN.png de cada página (110 dpi) e imprime quantos
         desenhos vetoriais e imagens cada página tem. Páginas com muitos
         desenhos além das tabelas de exemplo costumam ter figuras.
recorte: renderiza a região (em pontos PDF, 72 por polegada, origem no canto
         superior esquerdo) da página indicada (começando em 1) a 220 dpi,
         com fundo branco. Para converter coordenadas de pixel medidas na
         imagem de 110 dpi, multiplique por 72/110.
"""

import sys
from pathlib import Path

import fitz  # PyMuPDF


def texto(pdf: Path, saida: Path) -> None:
    saida.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf)
    partes = []
    for i, pagina in enumerate(doc, start=1):
        partes.append(f"\n######## PAGINA {i}\n{pagina.get_text()}")
        pagina.get_pixmap(dpi=110).save(saida / f"pagina-{i:02d}.png")
        print(f"pagina {i}: {len(pagina.get_drawings())} desenhos, {len(pagina.get_images())} imagens")
    (saida / "texto.txt").write_text("".join(partes), encoding="utf-8")
    print(f"texto em {saida / 'texto.txt'}")


def recorte(pdf: Path, pagina: int, caixa: list[float], saida: Path) -> None:
    doc = fitz.open(pdf)
    pix = doc[pagina - 1].get_pixmap(dpi=220, clip=fitz.Rect(*caixa), alpha=False)
    pix.save(saida)
    print(f"{saida}: {pix.width}x{pix.height}")


def main() -> int:
    if len(sys.argv) >= 4 and sys.argv[1] == "texto":
        texto(Path(sys.argv[2]), Path(sys.argv[3]))
    elif len(sys.argv) == 9 and sys.argv[1] == "recorte":
        recorte(Path(sys.argv[2]), int(sys.argv[3]), [float(v) for v in sys.argv[4:8]], Path(sys.argv[8]))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
