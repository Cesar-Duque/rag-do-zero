# Operação
A aplicação roda em dois ambientes de produção iguais, azul e verde. Só um recebe tráfego por vez.

## Publicação
A versão nova sobe no ambiente parado. O tráfego só muda quando `/pronto` responde 200 três vezes seguidas. Para voltar à versão anterior, rode `farol voltar`, que devolve o tráfego ao outro ambiente sem novo build.

## Backup e restore
O backup roda todo dia às 3h e fica guardado por 35 dias, em outra região. Uma vez por mês, a equipe faz o restore em um ambiente isolado e confere a contagem de pedidos. Backup que nunca passou por restore não conta como backup.

## Modo de leitura
`FAROL_SOMENTE_LEITURA=1` bloqueia novas compras e mantém a consulta ao catálogo. Use em manutenção do banco. Webhooks recebidos nesse período ficam na fila.

## Rotação de segredos
As variáveis de ambiente são lidas quando o processo inicia. Depois de trocar uma senha ou chave, reinicie também os workers da fila, ou eles continuam usando o valor antigo.
