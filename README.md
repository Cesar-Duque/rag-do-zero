# RAG do zero

Responde perguntas sobre `C:\dev\engineering-knowledge-base\docs\knowledge` citando a fonte. A busca é escrita à mão para mostrar como um RAG funciona. Para usar outra pasta de Markdown, mude `PASTA` em `rag.py`.

## Instalar

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Na primeira execução, o modelo de embeddings é baixado do Hugging Face. Depois ele roda no seu computador.

## Usar

```powershell
.\.venv\Scripts\python rag.py            # perguntas e respostas
.\.venv\Scripts\python avaliar.py        # mede a busca, sem usar a API
.\.venv\Scripts\python avaliar_respostas.py  # mede as respostas; 10 perguntas, 20 chamadas à Groq
.\.venv\Scripts\python -m pytest -q      # testes
```

As respostas usam o plano gratuito da [Groq](https://console.groq.com), que roda modelos abertos na nuvem. Crie uma chave lá e guarde no Windows:

```powershell
[Environment]::SetEnvironmentVariable('GROQ_API_KEY', (Read-Host 'Chave da Groq'), 'User')
```

Depois abra um terminal novo. Sem a chave, o programa busca só com a pergunta e mostra os trechos encontrados. Com ela, a pergunta e os 5 trechos são enviados à Groq. Cada pergunta gasta 2 chamadas, e o plano gratuito permite 100 por dia (veja seus [limites](https://console.groq.com/settings/limits)).

## Como funciona

1. `dividir`: separa cada documento em trechos, um por seção.
2. `indexar`: transforma cada trecho em um vetor que representa o significado.
3. `termos_tecnicos`: pede ao LLM as palavras que a documentação usaria. Quem pergunta diz "recuperar os dados"; o documento diz "restore" e "backup".
4. `buscar`: junta duas ordens de resultado, a dos vetores mais parecidos com o da pergunta (significado) e a das palavras em comum, em que as raras valem mais (BM25). Os termos técnicos entram só na segunda.
5. `responder`: entrega esses trechos numerados ao LLM, que indica quais sustentam cada frase. O código descarta números que não existem, mas não verifica se o trecho confirma a frase.

## Resultado da busca (23/12/2026)

121 trechos. Acerto@k é a parte das perguntas em que a seção certa veio entre as k primeiras; as 5 primeiras vão para o LLM. MRR é a média de 1 ÷ posição, e 1 é o ideal.

| Perguntas | Busca | Acerto@1 | Acerto@3 | Acerto@5 | MRR |
|---|---|---|---|---|---|
| Linguagem comum (20) | significado | 60% | 80% | 95% | 0,72 |
| | palavra | 55% | 60% | 60% | 0,62 |
| | híbrida | 60% | 80% | 90% | 0,73 |
| | **híbrida com termos** | 75% | 95% | 95% | 0,83 |
| Termo exato (8) | significado | 38% | 38% | 50% | 0,46 |
| | palavra | 50% | 88% | 100% | 0,70 |
| | híbrida | 62% | 88% | 88% | 0,77 |
| | **híbrida com termos** | 50% | 88% | 100% | 0,72 |

A híbrida com termos é o padrão: põe a seção certa entre as 5 primeiras em 27 das 28 perguntas, contra 25 da híbrida. Em troca, gasta uma chamada a mais, às vezes tira a seção certa do 1º lugar e varia, porque o LLM não repete sempre os mesmos termos. `avaliar.py` usa os termos gravados em `perguntas.json`, então é grátis e repetível, mas não percebe mudanças em `INSTRUCAO_TERMOS`: nesse caso, gere os termos de novo. São poucas perguntas: uma a mais ou a menos muda o resultado em 5 pontos no primeiro grupo e em 12 no segundo.

Rode `avaliar.py` antes e depois de cada mudança na busca para saber se ela ajudou.

## Resultado das respostas (23/12/2026)

Medido antes dos termos técnicos; falta repetir com eles.

`avaliar_respostas.py` confere cada resposta com `respostas.json`: fatos que precisam aparecer (`deve`), erros que não podem aparecer (`nao_pode`) e a seção que precisa ser citada (`fonte`; `null` quando os documentos não respondem).

| Resultado | Perguntas |
|---|---|
| Certa | 7 de 10 |
| Falha da busca: o modelo não recebeu a seção certa | 1 de 10 |
| Falha do modelo: recebeu e respondeu mal | 2 de 10 |

A conferência procura palavras, não entende frases: pode aprovar uma resposta confusa ou reprovar uma aceitável. As respostas também mudam a cada execução. Leia as que falharam antes de concluir algo.
