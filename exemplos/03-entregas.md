# Entregas
O envio é feito por transportadoras parceiras. Cada pacote tem um código próprio, diferente do número do pedido.

## Prazo
O prazo começa a contar na confirmação do pagamento, não na criação do pedido. São 2 dias úteis para separar os livros, mais o tempo da transportadora.

## Frete grátis
Vale para compras acima de R$ 150,00 em livros, com entrega no Sul ou no Sudeste. Vale-presente não entra na soma.

## Endereço não encontrado
A transportadora faz duas tentativas. Se as duas falharem, o pacote volta ao depósito e o cliente tem 5 dias para corrigir o endereço. Sem resposta, o pedido é estornado, com desconto do frete.

## Rastreio
As transportadoras avisam cada mudança por webhook. Os eventos podem chegar fora de ordem, então compare a data do evento antes de atualizar o pacote.

`ENT-07` indica pacote retido em posto fiscal. `ENT-12` indica avaria no transporte e abre um reenvio.
