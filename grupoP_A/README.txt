# README - Informações sobre o trabalho
GRUPO:P10A
MEMBROS: Gonçalo ALmeida && RAFAEL ANJOS 
nªMecanográficos: 134254 && 
## Informações Gerais (NÃO ALTERAR)

O código tem de ser fornecido em ficheiros Python, em codificação UTF-8,
e tem de ser executável num ambiente Unix standard (Linux, WSL ou MacOS).


## Instalação e Requisitos

Não é preciso instalar nenhuma biblioteca externa com o `pip`. Usámos apenas o Python standard e a biblioteca gráfica `tkinter`.

Requisitos:
- Python 3.10 ou superior
- `tkinter`

Se for testado num ambiente Ubuntu/Linux e o `tkinter` não estiver instalado, basta correr:

sudo apt update && sudo apt install -y python3-tk


## Como executar o programa

Basta abrir o terminal na pasta onde estão o ficheiro do programa (`prog.py`) e o ficheiro com os dados dos voos (`voos.txt`).

Para executar o programa basta abrir a pasta onde se encontra o programa e executar:
python3 prog.py


## Estrutura do Código

Fizemos o programa de forma procedural e simples, sem usar classes nem dicionários complexos:
- Cada voo é guardado numa lista simples com 7 posições: `[codigo, origem, destino, partida_str, partida_dt, preco, lugares]`.
- A reserva atual é uma lista de pares `[codigo, quantidade]`.
- O código está dividido em funções curtas de modo a ser facil de interpretar


## O que o programa faz

- Leitura do ficheiro: Lê o ficheiro em UTF-8, valida a linha de cabeçalho e verifica se há erros nos dados (preços/lugares negativos, linhas mal formatadas ou códigos de voo repetidos).
- Consulta e Filtros: Mostra a lista de voos numa tabela gráfica. É possível filtrar por origem, destino, data (`AAAA-MM-DD`), preço máximo e lugares disponíveis. Clicar numa linha da tabela preenche automaticamente o código para reservar.
- Reserva e Desconto de Ida e Volta: Permite adicionar voos à reserva validando os lugares disponíveis. Se houver um voo de ida (`A -> B`) e um de regresso (`B -> A`) com data posterior, o programa aplica automaticamente 15% de desconto no voo de regresso.
- Fatura e Pagamento: Gera a fatura formatada por ordem de partida, desconta os lugares reservados na lista principal e limpa a reserva. Dá também para guardar a fatura num ficheiro de texto (`.txt`) onde der mais jeito ao utilizar.
- Guardar alterações: Ao fechar o programa ou clicar em "Terminar e Guardar", permite atualizar os lugares no ficheiro original ou escolher um ficheiro novo para guardar.


## Passos para testar o trabalho

1. Arrancar o programa com `python3 prog.py` tendo o `voos.txt` na mesma pasta.
2. Experimentar filtrar voos (por exemplo, destino `LIS` ou mínimo de `10` lugares) e usar o botão de limpar filtros.
3. Tentar reservar um voo inexistente, introduzir quantidades inválidas (ex: `0` ou valores negativos) ou pedir mais lugares do que os que existem no voo.
4. Adicionar um voo de ida (ex: `TP1941` `OPO -> LIS`) e o respetivo regresso (ex: `TP1946` `LIS -> OPO` em data posterior) e confirmar que o desconto de 15% aparece aplicado no regresso.
5. Carregar em "Pagar e Emitir Fatura", confirmar que a fatura é emitida com o total certo e que a reserva fica limpa. Ao sair, escolher guardar para verificar que o ficheiro de voos fica atualizado com os novos lugares.
