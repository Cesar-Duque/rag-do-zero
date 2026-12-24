# API
A API atende o site, o aplicativo e os parceiros. As respostas usam JSON.

## Autenticação
Cada parceiro recebe um token `Bearer`. Guarde-o em variável de ambiente ou em um cofre de segredos, nunca no código nem em URL, porque endereços ficam gravados em logs. Um token vazado deve ser revogado no painel, em **Parceiros > Tokens**.

## Paginação
As listas usam cursor. Envie o valor de `proximo` da resposta anterior para receber a página seguinte. O limite máximo é de 100 itens por página.

## Limite de uso
São 60 requisições por minuto para cada token. Acima disso, a API responde 429 e informa em `Retry-After` quantos segundos esperar.

## Erros
Todo erro traz `codigo` e `mensagem`. Mostre a mensagem ao usuário, mas programe pelo código, que não muda.

Resposta 200 com HTML indica que a requisição caiu no site, e não na API. Confira se o endereço começa com `/api` e se o cabeçalho `Accept: application/json` foi enviado.

## Versões
Campo novo pode aparecer a qualquer momento. Remover ou renomear campo exige versão nova, e a anterior continua no ar por 6 meses.
