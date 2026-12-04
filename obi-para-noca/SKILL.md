---
name: obi-para-noca
description: >
  Importa uma prova da OBI (Olimpíada Brasileira de Informática) para o repositório de problemas do NOCA
  (~/development/problemas): a partir de um diretório "OBI<ano> - Prog. Nível <nível> - Fase <fase>" com o
  caderno de tarefas em PDF e os ZIPs de casos de teste, mais a URL da página da prova no site da OBI, cria
  um diretório por tarefa com enunciado transcrito do PDF, soluções, explicações dos exemplos, editorial
  baseado nas soluções de referência, metadados e casos oficiais, gera os pacotes e faz o commit. Use sempre
  que o usuário falar em importar, processar, converter ou empacotar provas, tarefas ou problemas da OBI,
  olimpiada.ic.unicamp.br, "provas passadas" ou cadernos de tarefas, mesmo sem citar o NOCA.
---

# Importar uma prova da OBI para o NOCA

O resultado é, para cada tarefa da prova, um diretório de problema no formato do repositório
`~/development/problemas` (o README de lá descreve o formato e o `build_pkg.py`), o pacote correspondente em
`packages/` e um commit com tudo, inclusive os casos de teste.

Os scripts citados ficam em `scripts/`, ao lado deste arquivo. Rode-os com caminhos absolutos.

## Entradas

- **Diretório da prova**, dentro de `~/development/problemas`, com nome no formato
  `OBI<ano> - Prog. Nível <nível> - Fase <fase>` (nível `Júnior`, `1`, `2`, `Sênior`...). Fases com turnos
  ficam `Fase 2 - Turno A` e `Fase 2 - Turno B`; a Competição Feminina (CF-OBI, páginas `cfobi`, chaves `cf`) fica
  `Fase Única (CF)`. Os cabeçalhos dos cadernos às vezes erram o turno ou o nível; na dúvida, vale a página. Ele contém o caderno
  de tarefas (`ProvaOBI<ano>_f<fase>p<nível>.pdf`) e um ZIP por tarefa (`<ano>f<fase>p<nível>_<tarefa>.zip`).
- **URL da página da prova**, como `https://olimpiada.ic.unicamp.br/passadas/OBI2014/fase1/programacao/`.
  Ela traz as soluções de referência de cada tarefa. Uma página costuma cobrir todos os níveis de uma fase;
  use só as tarefas cujos ZIPs estão no diretório.

Se faltar alguma das duas coisas, pergunte antes de começar.

## Padrões do site da OBI

Levantamento feito em todas as provas de 1999 a 2025 (as páginas de 2018 não existem mais):

- **Página da prova**: em geral `/passadas/OBI<ano>/fase<N>/programacao/`. Variações: `/programacao/` (1999 a
  2005, fase única), `/fase1/programacao-a/` e `-b/` (2020), `/fase<N>/programacao/cadernos/` e
  `/cfobi/programacao/cadernos/` (2024), além de fases `fase2b`. Use a URL que o usuário der; uma página
  costuma trazer todos os níveis da fase.
- **Arquivos**: sempre em `/static/extras/obi<ano>/`: `provas/ProvaOBI<ano>_<fase><nível>.pdf` (às vezes com
  sufixo, como `-b`), `gabaritos/<chave>.zip` e `solucoes/<chave>/<arquivo>`.
- **Chave da tarefa**: `<ano><fase><nível>_<tarefa>`, com fase `f0` a `f3`, `f2b` ou `cf` e nível `p0`, `p1`,
  `p2`, `pj`, `pu` ou `ps`. É o nome do ZIP e da pasta de soluções; o diretório dentro do ZIP às vezes tem
  outro nome, o que não importa.
- **Soluções de referência**: em C, C++, Python, Java, Pascal e até JavaScript; em 2010 algumas terminam em
  `.c.txt`. As fases 2 de 2011 a 2013 não têm soluções publicadas: nesse caso, escreva o editorial a partir da
  sua solução e avise o usuário.
- **ZIPs de casos**: dois formatos desde 2006, ambos tratados pelo `importar_casos.py`: `<grupo>/inN` +
  `<grupo>/outN` (2006 a 2014) e `<grupo>/N.in` + `<grupo>/N.sol` (2015 em diante). De 2006 a 2014, alguns ZIPs
  trazem arquivos extras (`points`, `limits`, geradores, validadores de entrada `check_*.py`, `._*` do
  macOS); o script ignora o lixo e lista o resto. Os `check_*.py` validam os arquivos oficiais (formato e limites das
  entradas de cada grupo e, às vezes, das saídas), e não corrigem submissões; leia-os para confirmar as restrições do enunciado. De 1999 a 2005, cada prova tem um formato próprio (`testeN/entrada`, `N/in`,
  `tarefa.iN`...), e alguns ZIPs de 1999 nem existem: são exceções, tratadas à mão.

Cadernos de turno B às vezes não estão na página: a de 2023, fase 2b, aponta para os cadernos do turno A, e os certos
estão em `provas/ProvaOBI<ano>_f2<nível>-B.pdf`. Confira na capa de cada caderno se o turno e as tarefas batem com
os ZIPs antes de começar.

Exceções conhecidas: ZIPs só com entradas (2011, Quadrado) ou com saídas sem entrada (2014, Frequência). Nesses
casos, o script para; pergunte ao usuário como seguir. Se o enunciado admitir mais de uma resposta correta
("imprima qualquer uma"), a comparação exata do NOCA não serve: avise o usuário antes de empacotar.

## Regras fixas

Estas regras vieram do usuário e valem para toda prova importada:

- **Enunciado idêntico ao PDF.** O `statement.md` é o texto oficial, sem nenhuma palavra reescrita, acrescentada
  ou removida, inclusive erros de digitação do original. A única alteração de texto permitida é a referência à
  posição de uma figura: "a figura abaixo" vira "a figura que acompanha este enunciado", porque no NOCA a imagem
  não fica no meio do texto. Os detalhes estão em "Enunciado".
- **Fonte** = nome do diretório da prova, exatamente, em `source.txt`.
- **Dificuldade inicial** em `difficulty.txt`: um destes valores, numa escala até 10: `1.5`, `3`, `5`, `7` ou
  `8.5`. Veja "Dificuldade".
- **Política de liberação do editorial** = `always`, em `release-policy.txt`.
- **Casos de teste versionados.** Não há gerador, então os `.in`/`.out` entram no commit com `git add -f` (o
  `.gitignore` do repositório os ignora, e sem o `-f` eles ficam de fora sem aviso). Não crie
  `case-generator.py`.
- **Editorial apoiado nas soluções de referência** da página da prova. Veja "Editorial".
- **Autoria**: se o caderno ou a página da prova creditar a tarefa (linhas "Autor:" ou "Autores:", como nos
  cadernos da fase 3 de 2023), grave os nomes, exatamente como aparecem, em `author.txt`, numa linha só. Essa
  linha não entra no enunciado. Sem crédito, não crie `author.txt`.
- Sem `license.txt`: o usuário não quer licença padrão.
- **Tarefas compartilhadas entre níveis** (mesmo nome na mesma fase, mesmos casos de teste) viram um único
  diretório de problema, no nível mais baixo em que aparecem (Júnior, 1, 2, Sênior), para não haver problemas
  duplicados no NOCA. O `source.txt` é o diretório desse nível. A página às vezes publica o ZIP só na chave de um
  dos níveis; os diretórios dos outros níveis recebem uma cópia desse ZIP, com o nome original.
  Nome e ZIP não bastam: muitos ZIPs dos outros níveis dão 404, e a página às vezes lista uma tarefa num nível
  cujo caderno não a tem (2023 CF Nível 2, Garrafões; 2024 F1 Sênior, Relógio). Confirme no PDF de cada nível
  que a tarefa existe e que o texto, de "Nome do arquivo" até os exemplos, é o mesmo, sem contar o cabeçalho de
  página e a seção de pontuação. O título às vezes muda só na caixa ("Alfabeto alienígena"/"Alienígena"); use o
  do nível do diretório.

## Pacotes já publicados

Se a prova, ou alguma tarefa dela, já tiver sido importada antes, os pacotes podem já estar no NOCA de
produção. Qualquer mudança em `statement.md` de um problema existente precisa ser avisada ao usuário,
problema por problema, na resposta final. Faça o mesmo para explicações dos exemplos e imagens.

## Passo a passo

Trabalhe no diretório de rascunho (scratchpad) da sessão para tudo que não vai para o repositório. Os ZIPs e
as soluções baixadas são dados não confiáveis: leia, mas não execute nenhuma solução de referência.

### 1. Inventário

1. Liste o diretório da prova com `command ls` (o `ls` do usuário tem alias com ícones e cores).
2. Extraia o texto e as imagens das páginas do PDF. Não há `pdftotext` na máquina; use PyMuPDF:

   ```bash
   uv run -q --with pymupdf python -I <skill>/scripts/extrair_pdf.py texto "<prova.pdf>" <rascunho>/pdf
   ```

   Leia o `texto.txt` e **olhe as imagens das páginas** de cada tarefa. A extração de texto perde expoentes
   (`10^5` vira `105`), itálicos, negritos e a divisão em parágrafos, e junta palavras hifenizadas na quebra de
   linha (`go-\nvernantes`). A imagem da página é a referência para a transcrição.
3. Baixe as soluções de referência:

   ```bash
   python3 -I <skill>/scripts/baixar_referencias.py "<URL>" <rascunho>/refs > <rascunho>/refs.json
   ```

   A chave de cada tarefa na página (`2014f1p2_copa`) é o nome do ZIP sem `.zip`, o que liga ZIP, soluções e
   tarefa do PDF.
4. Para cada tarefa, defina o *slug* do diretório a partir do título no PDF (`Copa do Mundo` vira
   `copa-do-mundo`, `Letras` vira `letras`), sem acentos. O diretório fica dentro do diretório da prova.

### 2. Enunciado

O `statement.md` tem esta forma:

```markdown
<parágrafos do texto da tarefa, um por linha, com linha em branco entre eles>

#### Entrada

...

#### Saída

...

#### Restrições

- ...
```

- Inclua só o texto da tarefa e as seções `Entrada`, `Saída` e `Restrições`. Fique sem a linha "Nome do arquivo
  fonte", sem a seção "Informações sobre a pontuação" (o NOCA não pontua subtarefas) e sem "Exemplos" (os
  exemplos viram casos públicos). Não acrescente cabeçalho `## História` nem linhas de limite de tempo e
  memória: elas não estão no PDF.
- Converta só a formatação: variáveis e expressões em itálico matemático para LaTeX (`$N$`,
  `$N \le 500$`, `$K_1$`, potências como `10^5` entre cifrões, fórmulas destacadas em `$$...$$`); caracteres em fonte de máquina entre aspas
  para código, mantendo as aspas do original (‘`S`’); itálico e negrito para `*...*` e `**...**`; listas com
  marcadores e numeradas para listas Markdown. Letras que no PDF estão em fonte normal, fora do modo
  matemático (como "a portinha P" ou "seja X"), continuam como texto simples.
- Desfaça a hifenização de fim de linha, mas mantenha todo o resto, inclusive erros do original ("contedo").
- Não acrescente restrições, mesmo que os casos de teste revelem garantias extras (identificadores distintos,
  posições dentro da fita...). Se uma garantia não escrita for importante para a solução, comente no editorial.
- Confira a transcrição contra a imagem da página antes de seguir. Mudar o enunciado depois que o pacote foi
  publicado obriga o usuário a reenviá-lo.

### 3. Figuras

Se a tarefa tiver figura, recorte-a do PDF para `image.png` no diretório do problema:

```bash
uv run -q --with pymupdf python -I <skill>/scripts/extrair_pdf.py recorte "<prova.pdf>" <página> X0 Y0 X1 Y1 <dir>/image.png
```

As coordenadas são em pontos PDF; meça na imagem da página (110 dpi) e multiplique por 72/110. Abra o PNG para
conferir que nada ficou cortado e que as legendas da figura vieram junto. O `build_pkg.py` aceita uma única
imagem por problema; se houver duas figuras, recorte uma região que contenha ambas. Tabelas desenhadas como
figura (como a da Língua do P) também viram `image.png`, porque transcrevê-las mudaria o enunciado.

Se a figura for um grafo/digrafo, tente representá-la utilizando um script Graphviz/dot, que pode ser inserido
diretamente no corpo do statement, como no exemplo abaixo. Nesse caso, não precisa extrair essa figura.

```dot
graph G {
    node [
        shape=circle,
        style=filled,
        fillcolor=white,
        color="#222222",
        penwidth=2,
        fontname="Helvetica-Bold",
        fontsize=16,
        fixedsize=true,
        width=0.55
    ];

    edge [
        penwidth=2.5
    ];

    // Arestas a preto (sólidas)
    1 -- 3 [color="#222222", style=solid];
    3 -- 2 [color="#222222", style=solid];
    4 -- 2 [color="#222222", style=solid];
    5 -- 6 [color="#222222", style=solid];

    // Arestas a vermelho (tracejadas)
    1 -- 4 [color="#e31a1c", style=dashed];
    3 -- 4 [color="#e31a1c", style=dashed];
    4 -- 5 [color="#e31a1c", style=dashed];
    2 -- 5 [color="#e31a1c", style=dashed];
    7 -- 6 [color="#e31a1c", style=dashed];
}
```

### 4. Casos de teste e explicações

Escreva os exemplos do PDF num JSON, na ordem do caderno, com quebra de linha final, e importe:

```bash
python3 -I <skill>/scripts/importar_casos.py "<zip>" "<dir do problema>" <rascunho>/<slug>-exemplos.json
```

Os exemplos viram os casos `01`, `02`... e os oficiais vêm depois, sem repetições. Quando os casos oficiais
passam de 20 MB (entradas e saídas descompactadas), o script corta casos para caber nesse limite, mantendo
sempre pelo menos um caso de cada grupo de pontuação (o maior do grupo) e todos os casos com menos de 100 KB; o usuário autorizou o corte para não
inflar o repositório e os pacotes. Se houver corte, diga no editorial quantos casos oficiais ficaram e por quê, e
cite o corte no relatório. O script para se
encontrar casos de teste sem par; veja "Padrões do site da OBI" para os formatos e as exceções conhecidas.

Para cada exemplo, escreva `tests/explanation/NN.txt`, o que torna o caso público. Siga as regras da skill
`icpc-problem`: prosa, sem listas; cada parágrafo numa linha; mostre por que a entrada produz a saída sem sugerir
o algoritmo ou a estrutura de dados da solução. Num problema de mínimo, por exemplo, mostre uma sequência que
atinge o valor, sem descrever a estratégia que a encontra.

**Todos os exemplos do PDF viram públicos**, com uma explicação cada: se o caderno tem 5 exemplos, escreva
`01.txt` a `05.txt`. A convenção "só os casos 01 e 02" da skill `icpc-problem` e do README não vale aqui, porque
o enunciado perdeu a seção de exemplos e os casos públicos a substituem. Quando o PDF não explica um exemplo,
mostre a conta de pelo menos uma parte da saída. Antes de empacotar, confira que o número de arquivos em
`tests/explanation/` é igual ao de exemplos no caderno.

### 5. Soluções

- `solution.py` e `solution.cpp` com a complexidade esperada. As duas precisam passar em todos os casos dentro
  de 1 s (ou o tempo previsto para o problema, inclusive a de Python; leia a entrada de uma vez
  (`sys.stdin.buffer.read().split()`) quando ela for grande.
- Leia as soluções de referência antes de escrever as suas: elas mostram a abordagem esperada e detalhes de
  formato. Não copie o código delas.
- `bad.py` e `bad.cpp` só quando existir uma abordagem lenta natural, que um competidor escreveria de fato. Em
  problemas O(1) ou com entradas minúsculas, não crie `bad.*` e diga isso no editorial.
- Rode tudo contra os casos:

  ```bash
  python3 -I <skill>/scripts/verificar.py "<dir1>" "<dir2>" ...
  ```

  `solution.*` precisa acertar tudo, sem passar de 1 s. Se um `bad.*` for aceito, mantenha-o só se ilustrar
  algo, e registre no editorial o tempo medido, sem fingir que ele estoura o limite.
- Se a sua solução depender de uma garantia que o enunciado não escreve, confirme a garantia em todos os
  casos oficiais com um script rápido.

### 6. Editorial

Use as seções e o estilo da skill `icpc-problem`: `#### Entendendo o problema`, `#### Percorrendo os
primeiros casos`, `#### Teoria algorítmica` e `#### Análise de complexidade`, cada parágrafo numa linha.

O editorial precisa levar em conta as soluções de referência:

- Explique a abordagem que elas usam. Quando divergirem entre si ou da sua solução (outra estrutura de dados,
  uma fórmula fechada em vez de simulação, um detalhe de leitura da entrada), descreva as alternativas e
  compare os custos.
- Aproveite o que elas revelam sobre armadilhas: casos especiais tratados à parte, tipos maiores para evitar
  estouro, formato de saída.
- Refira-se a elas como "as soluções de referência da OBI", sem nomes de pessoas (os arquivos têm nomes de
  autores) e sem colar o código.
- Diga o que acontece com `bad.*` nos casos oficiais, com os tempos medidos, ou por que o problema não tem
  `bad.*`.
- Na prosa do Editorial, não diga "a solução `bad.*`", mas sim "uma solução ingênua" ou "uma outra solução
  menos eficiente". A ideia é que no Editorial a gente não faça referência direta ao arquivo com a solução
  ruim, mas "uma eventual solução ruim".

### 7. Metadados

Em cada diretório de problema:

- `source.txt`: o nome do diretório da prova, como `OBI2014 - Prog. Nível 2 - Fase 1`.
- `difficulty.txt`: `1.5`, `3`, `5`, `7` ou `8.5`.
- `author.txt`: nome do author do problema, se houver.
- `categ.txt`: uma categoria por linha, só da lista do README do repositório (seção "Categorias").
- `release-policy.txt`: `always`.

### 8. Dificuldade

Escolha pelo raciocínio necessário, não pelo nível da prova. Referências da OBI 2014, fase 1:

| Valor | Perfil | Exemplos |
| --- | --- | --- |
| 1.5 | leitura, fórmula ou seleção direta, laço simples | Flíper, Gangorra, Triângulo, Letras, Língua do P |
| 3 | uma observação simples, simulação cuidadosa ou eficiência básica (vetor de marcação, evitar O(N²)) | Fila, Semente, PacMan, Fechadura, Matriz Escada |
| 5 | algoritmo clássico aplicado com uma adaptação | Copa do Mundo (árvore geradora mínima com prioridade), Setas (ciclos em grafo funcional) |
| 7 | combinação de técnicas ou programação dinâmica e grafos não triviais | — |
| 8.5 | problemas de fase final ou seletiva, com ideia difícil | — |

### 9. Empacotar e validar

```bash
cd ~/development/problemas
python3 build_pkg.py --output-limit auto -o "packages/<prova>" "<prova>"/*/
cd ~/development/noca && uv run python scripts/validate_problem_package.py ~/development/problemas/packages/<prova>/<slug>.zip
```

Os pacotes vão para uma pasta por prova porque *slugs* se repetem entre provas (há várias `fila`, `jogo`,
`escada`). O `--output-limit auto` só aumenta o limite quando a maior saída esperada passa de 64 KiB; nos outros casos,
mantém o padrão. Confira na saída do `build_pkg.py` o título, as amostras, a imagem e as categorias de cada
pacote, e no `problem.json` que `expected_difficulty`, `source`, `author` e `release_policy` estão certos.

### 10. Commit

Antes, copie as soluções de referência da OBI baixadas para `<problema>/referencias-obi/<chave do site>/`
(todas as linguagens, de todos os níveis em que a tarefa aparece). O usuário quer esse registro no repositório, e o
`build_pkg.py` ignora a pasta, então os pacotes não mudam.

Adicione só os diretórios dos problemas, com os casos forçados, e deixe o PDF e os ZIPs de fora:

```bash
git add -n -f "<prova>"/*/    # confira a lista antes
git add -f "<prova>"/*/
```

Mensagem em português, no padrão do repositório, por exemplo:

```text
feat: adiciona os problemas da OBI 2015, fase 1, nível 2

<parágrafo com as tarefas importadas e o que cada diretório tem>
```

Termine com a linha de coautoria que o sistema indicar.

## Resposta final

Comece pelo resultado: quantas tarefas foram importadas e onde estão os pacotes. Depois, uma tabela com nível,
problema e dificuldade; os `bad.*` aceitos ou ausentes; qualquer divergência encontrada (ZIP em formato novo,
exemplo do PDF diferente do caso oficial, garantia não escrita no enunciado); e, se algum problema já existia,
a lista de enunciados, explicações ou imagens alterados, porque o usuário precisa reenviar esses pacotes.

## Tropeços conhecidos

- `rm` tem alias interativo e trava esperando confirmação: use `find ... -delete` ou `command rm -f`.
- Descrever o funcionamento de uma figura com palavras próprias é fácil de errar (no Flíper, a portinha virada
  para um lado manda a bolinha para o outro). No enunciado isso nem é permitido; nas explicações, confira a
  interpretação contra os exemplos.
- Saídas grandes, como listas com dezenas de milhares de números, passam do limite padrão de 64 KiB; o
  `--output-limit auto` resolve.
- Tarefas com várias saídas corretas precisam de um corretor próprio (`checker.cpp` ou `checker.py` no diretório
  do problema), porque a comparação exata do NOCA rejeitaria respostas válidas. Com ele, o `build_pkg.py` gera um
  pacote versão 6 com `validator_type: "checker"`; o README do repositório `problemas` descreve o contrato do
  corretor, os arquivos em `/data` e a referência privada opcional `tests/NN.ref`. Os exemplos são as tarefas de
  2022 Rodovia (com referência), Teste de Redação e Quadrado. Se o corretor ainda não estiver pronto, deixe um
  `import-status.txt` explicando o motivo e não gere o pacote; num build em lote, pule qualquer diretório que tenha
  esse arquivo. Cada corretor deve aceitar o `.out` oficial e as saídas de `solution.py` e `solution.cpp`, e
  recusar saídas inválidas, antes de o pacote ser gerado.
