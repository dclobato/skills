#### Entendendo o problema

São dados a distância percorrida $D$, em quilômetros, com $0 \le D \le 10000.00$, e o tempo gasto $T$, em minutos, com $0.01 \le T \le 100000.00$. Pede-se a velocidade média $V$, em metros por segundo, dada por

$$
V = \frac{D \times 1000}{T \times 60},
$$

impressa no formato `V=` seguido do valor com exatamente duas casas decimais.

Como há apenas um par de valores de entrada e uma única linha de saída, não há decisões a tomar nem casos a combinar: basta ler $D$ e $T$, converter as unidades por meio da fórmula e formatar o resultado. O fator $1000$ transforma quilômetros em metros e o fator $60$ transforma minutos em segundos, de modo que o quociente já sai diretamente em metros por segundo. O ponto delicado é o arredondamento para duas casas, que deve seguir o arredondamento usual da metade para cima. As restrições garantem que nenhum teste cai exatamente no meio entre duas representações com duas casas, de modo que a formatação das linguagens usuais produz o resultado esperado sem ambiguidade. O tempo é sempre positivo, portanto nunca há divisão por zero, e a distância pode ser nula, caso em que a velocidade é zero.

#### Percorrendo os primeiros casos

No primeiro caso, a entrada é `1.00 1.00`. A distância em metros é $1.00 \times 1000 = 1000$ e o tempo em segundos é $1.00 \times 60 = 60$, logo a velocidade exata é $V = 1000 / 60 = 16.666\ldots$, que arredondada para duas casas decimais vale $16.67$, pois a terceira casa é $6$. A saída é portanto `V=16.67`.

No segundo caso, a entrada é `3.60 2.00`. A distância em metros é $3.60 \times 1000 = 3600$ e o tempo em segundos é $2.00 \times 60 = 120$, logo a velocidade exata é $V = 3600 / 120 = 30.00$, que já possui representação exata com duas casas. A saída é portanto `V=30.00`. Observe que esquecer a conversão de unidades e dividir diretamente $3.60$ por $2.00$ daria $1.80$, um valor bem distante do correto.

#### Teoria algorítmica

Trata-se de um problema de aritmética elementar com uma conversão de unidades seguida de uma divisão em ponto flutuante. A forma mais direta e também a mais eficiente é ler a distância e o tempo como números reais de dupla precisão, multiplicar a distância por $1000$, multiplicar o tempo por $60$ e dividir o primeiro resultado pelo segundo.

Como os valores envolvidos têm no máximo nove dígitos significativos, o tipo `double` representa todos os casos com folga, e a formatação com duas casas decimais resolve o arredondamento final. Uma forma equivalente é calcular $D \times 50 / (T \times 3)$, que produz o mesmo valor matemático, mas a forma com $1000$ e $60$ deixa explícita a conversão de quilômetros para metros e de minutos para segundos.

Um erro comum é inverter os fatores de conversão, dividindo por $1000$ ou multiplicando por $60$ no numerador, o que altera o resultado por várias ordens de grandeza. Outro erro comum é imprimir apenas o número sem o prefixo `V=`, ou com espaços e número de casas decimais diferentes do especificado.

#### Análise de complexidade

O programa realiza uma leitura de tamanho fixo, duas multiplicações, uma divisão e uma impressão. O tempo de execução é, portanto, $O(1)$, e o consumo de memória também é $O(1)$, pois apenas algumas variáveis escalares são armazenadas.
