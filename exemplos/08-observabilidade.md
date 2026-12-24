# Observabilidade
Logs, métricas e alertas ajudam a descobrir o que aconteceu sem acessar o servidor.

## Logs
Cada linha é um JSON com `pedido_id` e `requisicao_id`. Não registre e-mail, CPF, endereço nem token. Para investigar um cliente, parta do número do pedido.

## Métricas
Use labels com poucos valores possíveis, como rota e código de resposta. Identificador de usuário ou de pedido cria uma série para cada valor e derruba o servidor de métricas.

## Alertas
Um alerta só acorda alguém se o cliente for afetado e houver uma ação a tomar. O restante vira tarefa para o dia seguinte.

`A13` avisa que a fila de e-mails está parada há mais de 10 minutos. `A20` avisa que mais de 5% dos pagamentos estão em conciliação.
