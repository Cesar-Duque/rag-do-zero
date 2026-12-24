# Pedidos
A Farol é uma livraria online fictícia, criada só para servir de exemplo neste repositório. Este documento descreve a vida de um pedido.

## Estados
Um pedido passa por `rascunho`, `aguardando_pagamento`, `pago`, `separado`, `enviado` e `entregue`. `cancelado` e `devolvido` são estados finais.

Só a classe `FluxoDoPedido` muda o estado. Alterar a coluna direto no banco pula o registro de histórico e os avisos ao cliente.

## Carrinho
O carrinho é um pedido em `rascunho` e expira depois de 7 dias sem alteração. O preço exibido nele é informativo: o valor final é recalculado ao fechar a compra.

## Cancelamento
Até o estado `separado`, o cancelamento é imediato e devolve os itens ao estoque. Depois de `enviado`, não há cancelamento: o cliente recebe o pacote e abre uma devolução.

## Devolução
O prazo é de 7 dias corridos a partir da entrega. O estorno usa o mesmo meio do pagamento e só começa quando o livro chega ao depósito e passa pela conferência.

## Requisições repetidas
`POST /pedidos` exige o cabeçalho `Idempotency-Key`. A chave fica guardada por 24 horas: repetir a mesma requisição devolve a primeira resposta, sem criar outro pedido.
