# Pagamentos
A cobrança passa por um gateway externo. A loja nunca recebe nem guarda o número do cartão, apenas um token.

## Recusa e novas tentativas
Quando o cartão é recusado, o sistema tenta de novo depois de 1, 6 e 24 horas. Se a última tentativa falhar, o pedido vai para `cancelado` e a reserva de estoque é liberada.

Recusa definitiva, como cartão roubado, não gera nova tentativa.

## Pix
O QR code vale por 30 minutos. Um Pix que chega depois disso é estornado de forma automática, porque o estoque pode já ter sido vendido.

## Resultado desconhecido
Timeout no gateway não significa recusa. O pedido vai para `em_conciliacao` e uma tarefa consulta a cobrança pela referência do pedido a cada 5 minutos. Nunca envie outra cobrança antes dessa consulta: o cliente pode pagar duas vezes.

## Valores
Guarde dinheiro como inteiro em centavos ou em coluna `DECIMAL`. Não use `FLOAT` nem `DOUBLE`.

## Códigos de recusa
- `P51`: saldo ou limite insuficiente.
- `P54`: cartão vencido.
- `P91`: banco emissor fora do ar.

`P91` é temporário e entra nas novas tentativas. `P54` pede outro cartão ao cliente.
