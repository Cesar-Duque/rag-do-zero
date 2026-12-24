"""Mede a busca com perguntas de resposta conhecida. Não chama a API."""

import json
from pathlib import Path

from rag import buscar, indexar

perguntas = json.loads(Path(__file__).with_name("perguntas.json").read_text(encoding="utf-8"))
indice = indexar()
ids = {t["id"] for t in indice[0]}

# Documento renomeado contaria como erro da busca; melhor parar e avisar.
if faltando := {e for item in perguntas for e in item["esperado"]} - ids:
    raise SystemExit(f"Seções esperadas não existem nos documentos: {faltando}")


def posicao(item, modo):
    # Os termos foram gerados pela Groq uma vez e gravados, para a medição ser grátis e repetível.
    opcoes = {"termos": item["termos"]} if modo == "com termos" else {"modo": modo}
    achados = [t["id"] for _, t in buscar(item["pergunta"], indice, k=len(indice[0]), **opcoes)]
    return min(achados.index(e) for e in item["esperado"]) + 1


MODOS = ("significado", "palavra", "hibrida", "com termos")
posicoes = {modo: [posicao(item, modo) for item in perguntas] for modo in MODOS}

print(f"{len(ids)} seções, {len(indice[0])} trechos, {len(perguntas)} perguntas\n")
print("Posição da seção certa em cada busca:")
print("signif.  palavra  híbrida  +termos")
for item, *linha in zip(perguntas, *posicoes.values()):
    print("".join(f"{p:>5}    " for p in linha) + item["pergunta"])

for tipo in dict.fromkeys(item["tipo"] for item in perguntas):
    print(f"\n{tipo:16}{'Acerto@1':>10}{'Acerto@3':>10}{'Acerto@5':>10}{'MRR':>7}")
    for modo in MODOS:
        ps = [p for p, item in zip(posicoes[modo], perguntas) if item["tipo"] == tipo]
        acertos = "".join(f"{sum(p <= k for p in ps) / len(ps):>10.0%}" for k in (1, 3, 5))
        print(f"{modo:16}{acertos}{sum(1 / p for p in ps) / len(ps):>7.2f}")
