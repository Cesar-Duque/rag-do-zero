# Contas
Cada pessoa tem uma conta, identificada pelo e-mail.

## Senhas
As senhas são guardadas com Argon2id. O link de redefinição vale por 20 minutos e funciona uma única vez. A tela responde a mesma mensagem para e-mail existente ou não, para não revelar quem tem conta.

## Sessões
A sessão termina depois de 14 dias sem uso. Trocar a senha encerra todas as outras sessões da conta.

## Dois fatores
O segundo fator usa um aplicativo gerador de códigos (TOTP). Na ativação, a pessoa recebe 10 códigos de recuperação, cada um válido uma vez. O suporte não desativa o segundo fator por telefone.

## Exclusão da conta
Os dados pessoais são anonimizados em até 30 dias. Os pedidos continuam guardados, sem o nome do cliente, porque a legislação fiscal exige o registro das vendas.
