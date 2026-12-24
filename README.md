# RAG do zero

Responde perguntas sobre documentos em Markdown e cita a fonte de cada frase. A busca é escrita à mão, com embeddings e BM25, para mostrar como um RAG funciona por dentro.

```text
Pergunta: O livro já foi enviado e o cliente desistiu. Dá para cancelar?

Não é possível cancelar o pedido depois que o livro já foi enviado. [1]
Nesse caso, o cliente deve abrir uma devolução, que tem prazo de 7 dias corridos a partir
da entrega e o estorno ocorre quando o livro chega ao depósito. [2]

[1] 01-pedidos.md#Cancelamento
[2] 01-pedidos.md#Devolução
```

A pasta `exemplos` traz nove documentos de uma livraria fictícia, então dá para testar sem preparar nada.

## Instalar

Precisa de Python 3.10 ou mais novo. No Windows:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

No Linux e no macOS, crie o ambiente com `python3 -m venv .venv` e troque `.\.venv\Scripts\python` por `.venv/bin/python`.

Na primeira execução, o modelo de embeddings é baixado do Hugging Face. Depois ele roda no seu computador.

## Usar

```powershell
.\.venv\Scripts\python rag.py            # perguntas sobre os exemplos
.\.venv\Scripts\python rag.py C:\docs    # perguntas sobre os .md de outra pasta
.\.venv\Scripts\python avaliar.py        # mede a busca, sem usar a API
.\.venv\Scripts\python avaliar_respostas.py  # mede as respostas; 10 perguntas, 20 chamadas à Groq
.\.venv\Scripts\python -m pytest -q      # testes
```

As respostas usam o plano gratuito da [Groq](https://console.groq.com), que roda modelos abertos na nuvem. Crie uma chave lá e guarde em `GROQ_API_KEY`. No Windows:

```powershell
[Environment]::SetEnvironmentVariable('GROQ_API_KEY', (Read-Host 'Chave da Groq'), 'User')
```

Depois abra um terminal novo. Sem a chave, o programa busca só com a pergunta e mostra os trechos encontrados. Com ela, a pergunta e os 5 trechos são enviados à Groq, então não use documentos que não podem sair do seu computador. Cada pergunta gasta 2 chamadas, e o plano gratuito permite 100 por dia (veja seus [limites](https://console.groq.com/settings/limits)).

## Como funciona

1. `dividir`: separa cada documento em trechos, um por seção.
2. `indexar`: transforma cada trecho em um vetor que representa o significado.
3. `termos_tecnicos`: pede ao LLM as palavras que a documentação usaria. Quem pergunta diz "recuperar os dados"; o documento diz "restore" e "backup".
4. `buscar`: junta duas ordens de resultado, a dos vetores mais parecidos com o da pergunta (significado) e a das palavras em comum, em que as raras valem mais (BM25). Os termos técnicos entram só na segunda.
5. `responder`: entrega esses trechos numerados ao LLM, que indica quais sustentam cada frase. O código descarta números que não existem, mas não verifica se o trecho confirma a frase.

## Resultado da busca (24/12/2026)

47 trechos dos exemplos. Acerto@k é a parte das perguntas em que a seção certa veio entre as k primeiras; as 5 primeiras vão para o LLM. MRR é a média de 1 ÷ posição, e 1 é o ideal.

| Perguntas | Busca | Acerto@1 | Acerto@3 | Acerto@5 | MRR |
|---|---|---|---|---|---|
| Linguagem comum (20) | significado | 50% | 75% | 90% | 0,64 |
| | palavra | 40% | 55% | 60% | 0,51 |
| | híbrida | 50% | 80% | 90% | 0,65 |
| | **híbrida com termos** | 75% | 95% | 95% | 0,84 |
| Termo exato (8) | significado | 88% | 100% | 100% | 0,94 |
| | palavra | 100% | 100% | 100% | 1,00 |
| | híbrida | 100% | 100% | 100% | 1,00 |
| | **híbrida com termos** | 75% | 100% | 100% | 0,88 |

A híbrida com termos é o padrão: põe a seção certa entre as 5 primeiras em 27 das 28 perguntas, contra 26 da híbrida, e em 1º lugar mais vezes na linguagem comum. Em troca, gasta uma chamada a mais, piora um pouco os termos exatos e varia, porque o LLM não repete sempre os mesmos termos.

A pergunta que ainda falha é "Posso separar os números do painel por e-mail de cliente?": a seção certa fala em "métricas" e "labels" e aparece só em 15º.

São poucas perguntas, e os documentos foram escritos junto com elas. Uma pergunta a mais ou a menos muda o resultado em 5 pontos no primeiro grupo e em 12 no segundo. Leia os números como comparação entre as buscas, não como o acerto esperado em outros documentos.

`avaliar.py` usa os termos gravados em `perguntas.json`, então é grátis e repetível, mas não percebe mudanças em `INSTRUCAO_TERMOS`: nesse caso, gere os termos de novo. Rode antes e depois de cada mudança na busca para saber se ela ajudou.

## Resultado das respostas (24/12/2026)

`avaliar_respostas.py` confere cada resposta com `respostas.json`: fatos que precisam aparecer (`deve`), erros que não podem aparecer (`nao_pode`) e a seção que precisa ser citada (`fonte`; `null` quando os documentos não respondem).

| Resultado | Perguntas |
|---|---|
| Certa | 6 |
| Falha da busca: o modelo não recebeu a seção certa | 0 |
| Falha do modelo: recebeu e respondeu mal | 1 |
| Não medida: a cota diária da Groq acabou | 3 |

Na falha, o modelo avisou que os documentos não explicam por que evitar `FLOAT`, mas completou com o motivo por conta própria.

A conferência procura palavras, não entende frases: pode aprovar uma resposta confusa ou reprovar uma aceitável. As respostas também mudam a cada execução. Leia as que falharam antes de concluir algo.

## Licença

[MIT](LICENSE)
