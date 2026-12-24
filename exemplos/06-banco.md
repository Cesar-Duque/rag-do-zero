# Banco de dados
A Farol usa MySQL 8.

## Datas e fuso
Instantes são gravados em UTC e convertidos para o fuso do usuário apenas na tela. Data sem hora, como a de nascimento, usa `DATE` e nunca passa por conversão: tratá-la como meia-noite em UTC mostra o dia anterior no Brasil.

## Migrações
No MySQL, `ALTER TABLE` confirma a transação na hora. Se a migração falhar no meio, o que já rodou permanece. Por isso, faça uma alteração por migração e deixe cada uma pronta para rodar de novo.

## Índices
Crie um índice a partir de uma consulta lenta real, conferida com `EXPLAIN`. Em índice composto, a ordem das colunas importa: comece pelas usadas em comparação de igualdade.

## Processamento em lotes
Para percorrer tabelas grandes, use `percorrerPorId`, que lê 500 linhas por vez a partir do último id. Paginar com `OFFSET` enquanto as linhas são alteradas faz registros serem pulados.
