---
name: problem-editorial
description: >-
  Cria um editorial didático de um problema de programação competitiva a
  partir do enunciado em PDF, opcionalmente usando uma URL de vídeo do
  YouTube ou um esboço de solução em Markdown. Use para escrever, completar
  ou melhorar editoriais com algoritmo, prova, complexidade e exemplos.
  Não cria enunciados novos nem pacotes de competição.
---

# Editorial de problema

Produza um editorial em Markdown que ensine a descobrir, justificar e
implementar uma solução correta. O texto precisa ser compreensível sem
assistir ao vídeo nem consultar o esboço. Escreva em português brasileiro,
exceto se o usuário pedir outro idioma. Ajuste a profundidade à dificuldade:
problemas diretos não precisam de uma discussão artificialmente longa.

## Entradas e entrega

O PDF do enunciado é a fonte principal. Receba-o por arquivo ou URL. Use,
quando fornecidos, uma URL de vídeo do YouTube, transcrição/legendas ou um
esboço de solução em Markdown; vídeo e esboço podem coexistir. Aceite também
pedidos de melhoria de um editorial existente com essas fontes.

Identifique o problema pretendido antes de resolver. Se o PDF for um
caderno, localize a letra ou o título indicado; não transforme um pedido
sobre um problema em editoriais para o caderno inteiro. Pergunte apenas
quando houver ambiguidade material que o contexto não resolva.

Respeite o destino solicitado. Sem destino explícito, siga a organização
local dos editoriais; se não houver uma, salve um arquivo
`editorial-<identificador-ou-titulo>.md` próximo ao PDF local ou no diretório
de trabalho para um PDF remoto. Preserve o arquivo existente ao revisá-lo
e não altere outros editoriais. Só gere implementação completa, testes
permanentes ou índice de vários problemas se isso fizer parte do pedido;
pseudocódigo e verificações temporárias integram o trabalho normal.

## Leitura das fontes

Extraia a especificação completa antes de escolher o algoritmo. Leia regras,
limites, garantias, formato de entrada/saída, exemplos e explicações. Registre
os detalhes que mudam a solução: empates, extremos inclusivos, repetições,
indexação, condições de parada, aritmética modular e valores máximos.

Use um leitor de PDF disponível ou extração de texto. Se houver fórmulas,
figuras, tabelas ou saída com espaços significativos, confira visualmente as
páginas relevantes: texto extraído pode perder símbolos ou alinhamento.
Para PDF digitalizado, use OCR disponível e confirme os detalhes ambíguos
na imagem. Se uma parte essencial continuar ilegível, peça essa informação;
não invente regras para preencher a lacuna.

Para um vídeo, use transcrições/legendas locais ou ferramentas disponíveis
para consultar o conteúdo. Confira que o vídeo corresponde ao problema.
Legendas automáticas podem confundir variáveis, desigualdades e termos
algorítmicos. Preserve a ideia central, retirando tentativas abandonadas,
comentários de placar e erros de digitação da explicação final.

Para Markdown, leia o esboço inteiro e diferencie afirmações demonstradas de
intuições ou lacunas. Em conflito, prevalece o enunciado. Corrija erros do
esboço ou do vídeo; não lhes atribua uma prova ou alternativa desenvolvida
por você. Identifique mudanças relevantes de abordagem em uma frase.

Se o vídeo estiver inacessível, informe essa limitação brevemente e continue
com o PDF e as outras fontes disponíveis. Não escreva uma síntese do vídeo
sem ter consultado seu conteúdo. Se não houver material complementar,
desenvolva a solução a partir do enunciado; ele é suficiente como entrada.

## Desenvolvimento e verificação

Antes de redigir a versão final, estabeleça a modelagem, o invariante ou a
recorrência e uma solução que respeite os limites reais. Use as seguintes
orientações para resolver lacunas, sem impor uma técnica específica:

- Explique como as restrições levam à escolha do algoritmo e derive a
  transição, fórmula, critério guloso ou estrutura de dados necessária.
- Complete os detalhes que permitem implementar: estados e casos base,
  ordem de processamento, consultas/atualizações, regras de combinação,
  sentinelas e tratamento das extremidades, conforme o caso.
- Demonstre a correção por argumento adequado: indução, troca, paridade,
  limites inferior/superior, cobertura de casos ou outro. Experimentos e
  desenhos ajudam a descobrir uma propriedade, mas não substituem a prova.
- Distinga uma condição necessária de uma suficiente. Se usar aproximação
  ou salto, prove o erro ou a faixa restante e explique a correção exata.
- Analise todas as etapas e parâmetros, inclusive leitura, ordenação,
  consultas repetidas, deduplicação, saída, pré-processamento e recursão.
  Separe memória auxiliar dos dados de entrada quando isso for relevante.
- Calcule os maiores intermediários, não só a resposta. Indique tipos
  suficientes e promoções antes de multiplicações. Não dependa de overflow
  com sinal em linguagens nas quais ele não tem comportamento definido.

Reproduza os exemplos oficiais com contas ou protótipos executáveis. Para
uma propriedade não trivial, uma otimização delicada ou uma correção de
solução, compare um protótipo com uma referência independente em instâncias
pequenas. Use casos exaustivos quando viáveis ou casos aleatórios
reproduzíveis, além das fronteiras pertinentes. Corrija discrepâncias antes
de apresentar a propriedade como resolvida. Esses protótipos podem ficar
em diretório temporário.

Em geometria, confira degenerações e convenções de contagem; em arte ASCII,
compare os caracteres e espaços exatos; em enumeração, verifique se conta
objetos distintos ou maneiras de gerá-los. Inclua esses cuidados apenas
quando se aplicarem ao problema.

Se uma lacuna de correção não puder ser resolvida, exponha precisamente a
parte pendente em vez de apresentar um editorial completo e comprovado.
Não declare aceitação no juiz, desempenho medido ou testes que não executou.

## Estrutura do editorial

Mantenha as seções abaixo na ordem indicada. Não deixe marcadores vazios
nem inclua seções de vídeo quando não houver vídeo fornecido.

### Título e identificação

Use `# <letra, se houver> — <título>` ou apenas `# <título>` quando não
houver letra. Acrescente concurso/ano apenas se conhecidos e um link para
o enunciado. Em cadernos, cite as páginas impressas; ao usar `#page=` no
link, conte também capa e outras páginas sem numeração impressa. Para
arquivos locais, prefira links relativos ao editorial.

### Síntese da fonte ou da ideia

Com vídeo consultado, use `## Síntese do vídeo` e resuma seu raciocínio
central. Sem vídeo consultado, use `## Síntese da solução`, indicando quando
a ideia vem do esboço fornecido. Explique a redução em poucas frases e
distinga qualquer alternativa sua da abordagem da fonte. Não invente
atribuição a um vídeo ou esboço ausente.

### Entendendo o problema

Use `## Entendendo o problema`. Reformule o objetivo, os dados, as operações
permitidas, as condições da resposta e os limites relevantes. Preserve as
regras exatas, mas retire a história que não contribui para a modelagem.
Defina a notação antes de usá-la e esclareça ambiguidades comuns.

### Solução algorítmica

Use `## Solução algorítmica`. Conduza da observação inicial ao algoritmo
completo. Organize subetapas em subtítulos quando necessário e inclua
pseudocódigo suficiente para implementar a solução, sem esconder a parte
difícil em uma função indefinida. Em tarefas elementares, uma fórmula e
poucas linhas de pseudocódigo bastam.

Inclua `### Por que funciona`, com a demonstração que conecta o algoritmo
à especificação. Provas de lemas ou etapas podem aparecer antes, próximas
das fórmulas; nesse caso, use a subseção para completar o argumento global.
Diferencie a garantia de correção das escolhas de implementação.

### Análise de complexidade

Use `## Análise de complexidade`. Dê tempo e espaço, definindo os parâmetros.
Explique a origem dos fatores e custos amortizados quando houver. Não
substitua a análise por uma estimativa vaga de operações ou promessa de
que passa no tempo. Se oferecer alternativas, diga a qual delas cada
limite se aplica.

### Por que uma solução mais simples seria ruim?

Use exatamente `## Por que uma solução mais simples seria ruim?`.
Analise a abordagem ingênua mais natural, indicando seu custo ou um
contraexemplo para uma ideia incorreta. Se a solução direta já é a melhor,
diga isso: não invente uma alternativa inviável para justificar a seção.
Uma alternativa que também funciona deve ser apresentada honestamente.

### Exemplo e cuidados

Use `## Exemplo e cuidados`. Desenvolva um exemplo oficial ou um exemplo
pequeno identificado como ilustrativo, mostrando decisões e valores
intermediários que esclareçam o algoritmo. Liste apenas os cuidados
pertinentes: indexação, empates, zeros, repetições, limites, tipos numéricos,
precisão, pilha e formato da saída. Confira que o exemplo e o pseudocódigo
seguem as mesmas convenções.

### Vídeo original

Quando houver URL de vídeo fornecida, termine com `## Vídeo original` e um
link descritivo. Se não conseguiu consultá-lo, registre isso junto ao link,
sem atribuir conteúdo a ele. Se houver apenas um esboço Markdown, referencie
o arquivo na identificação ou na síntese, sem criar uma seção de vídeo.

## Revisão e comunicação da entrega

Releia o texto como alguém que só tem o enunciado e o editorial. Confirme
que a parte difícil está explicada, que notação e limites são consistentes,
que links locais existem e que fórmulas, tabelas e blocos de código estão
bem formados. Preserve espaços significativos nos exemplos de saída.

Entregue o arquivo e uma mensagem curta com seu caminho, o que foi
produzido e as verificações realmente realizadas. Relate limitações de
fontes ou de correção que ainda afetem o resultado. Não acrescente um
relatório longo de testes ao editorial nem deixe depender dele uma prova.
