# Velocidade média

Enunciado: [Velocidade média](statement.md). Este é um exemplo ilustrativo da estrutura de editorial; o link pressupõe o pacote de problema gerado.

## Síntese da solução

Converta a distância de quilômetros para metros e o tempo de minutos para segundos. A velocidade média é o quociente dessas grandezas, formatado com duas casas decimais.

## Entendendo o problema

São dados a distância percorrida $D$, em quilômetros, com $0 \le D \le 10000.00$, e o tempo gasto $T$, em minutos, com $0.01 \le T \le 100000.00$. Pede-se a velocidade média $V$, em metros por segundo, dada por

$$
V = \frac{D \times 1000}{T \times 60},
$$

impressa no formato `V=` seguido do valor com exatamente duas casas decimais.

Como há apenas um par de valores de entrada e uma única linha de saída, não há decisões a tomar nem casos a combinar: basta ler $D$ e $T$, converter as unidades por meio da fórmula e formatar o resultado. O fator $1000$ transforma quilômetros em metros e o fator $60$ transforma minutos em segundos, de modo que o quociente já sai diretamente em metros por segundo.

## Solução algorítmica

Trata-se de um problema de aritmética elementar com uma conversão de unidades seguida de uma divisão em ponto flutuante. A forma mais direta e também a mais eficiente é ler a distância e o tempo como números reais de dupla precisão, multiplicar a distância por $1000$, multiplicar o tempo por $60$ e dividir o primeiro resultado pelo segundo.

```text
ler D, T
V ← (D × 1000) / (T × 60)
imprimir "V=" seguido de V com duas casas decimais
```

### Por que funciona

Um quilômetro corresponde a mil metros, e um minuto corresponde a sessenta segundos. Assim, os fatores de conversão produzem exatamente a distância em metros e o tempo em segundos. Como o tempo é positivo, a divisão está definida e, pela definição de velocidade média, fornece o valor pedido. A formatação acrescenta o prefixo e o número de casas exigidos.

## Análise de complexidade

O programa realiza uma leitura de tamanho fixo, duas multiplicações, uma divisão e uma impressão. O tempo de execução é, portanto, $O(1)$, e o consumo de memória também é $O(1)$, pois apenas algumas variáveis escalares são armazenadas.

## Por que uma solução mais simples seria ruim?

A fórmula direta já tem custo constante e é a solução mais simples adequada. Não há uma abordagem assintoticamente melhor nem motivo para criar uma alternativa inviável neste exemplo.

## Exemplo e cuidados

Os casos abaixo ilustram os dois primeiros testes do pacote; não são exemplos oficiais de uma fonte externa.

No primeiro caso, a entrada é `1.00 1.00`. A distância em metros é $1.00 \times 1000 = 1000$ e o tempo em segundos é $1.00 \times 60 = 60$, logo a velocidade exata é $V = 1000 / 60 = 16.666\ldots$, que arredondada para duas casas decimais vale $16.67$, pois a terceira casa é $6$. A saída é portanto `V=16.67`.

No segundo caso, a entrada é `3.60 2.00`. A distância em metros é $3.60 \times 1000 = 3600$ e o tempo em segundos é $2.00 \times 60 = 120$, logo a velocidade exata é $V = 3600 / 120 = 30.00$, que já possui representação exata com duas casas. A saída é portanto `V=30.00`. Observe que esquecer a conversão de unidades e dividir diretamente $3.60$ por $2.00$ daria $1.80$, um valor bem distante do correto.

O tempo deve ser positivo; a distância pode ser zero. Confira a regra de arredondamento do enunciado e sua implementação nas duas linguagens, especialmente em fronteiras de centésimos. Não suponha que uma operação em ponto flutuante garante, por si só, qualquer regra específica de desempate. Preserve o prefixo `V=` e as duas casas decimais.
