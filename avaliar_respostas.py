"""Mede as respostas do LLM com fatos obrigatórios e erros proibidos. Usa a Groq."""

import json
import re
from pathlib import Path

import groq

from rag import buscar, indexar, palavras, responder, termos_tecnicos


# Os padrões de respostas.json são comparados com o texto em minúsculas, sem acento nem pontuação.
# shortcut: padrão só vê palavras; frase com sentido errado e palavras certas passa. Leia as respostas
def conferir(caso, resposta):
    texto, _, fontes = resposta.rpartition("\n\n")
    limpo = " ".join(palavras(re.sub(r"\[\d+\]", "", texto)))
    problemas = [f"faltou: {nome}" for nome, p in caso["deve"].items() if not re.search(p, limpo)]
    problemas += [f"não podia: {nome}" for nome, p in caso["nao_pode"].items() if re.search(p, limpo)]
    if caso["fonte"] is None:
        if "Nenhuma fonte citada." not in fontes:
            problemas.append("citou fonte, mas os documentos não respondem")
    elif caso["fonte"] not in fontes:
        problemas.append(f"não citou {caso['fonte']}")
    return problemas


def main():
    casos = json.loads(Path(__file__).with_name("respostas.json").read_text(encoding="utf-8"))
    indice = indexar()
    if faltando := {c["fonte"] for c in casos} - {None} - {t["id"] for t in indice[0]}:
        raise SystemExit(f"Seções esperadas não existem nos documentos: {faltando}")
    # Ao bater no limite por minuto, o SDK espera o tempo que a Groq pede e tenta de novo.
    cliente = groq.Groq(max_retries=5)

    total = {"certa": 0, "falha da busca": 0, "falha do modelo": 0, "sem resposta da Groq": 0}
    for caso in casos:
        try:
            termos = termos_tecnicos(caso["pergunta"], cliente)
            trechos = [t for _, t in buscar(caso["pergunta"], indice, termos=termos)]
            resposta = responder(caso["pergunta"], trechos, cliente)
        except groq.APIError as erro:
            if "per day" in str(erro):  # o limite por minuto passa sozinho; o diário, não
                raise SystemExit(
                    f"\nA cota diária da Groq acabou em: {caso['pergunta']}\n"
                    f"Rodada interrompida, sem nota. Tente de novo mais tarde.\n{erro}"
                )
            total["sem resposta da Groq"] += 1
            print(f"\n[sem resposta da Groq] {caso['pergunta']}\n{erro}", flush=True)
            continue
        problemas = conferir(caso, resposta)
        if not problemas:
            resultado = "certa"
        elif caso["fonte"] and caso["fonte"] not in {t["id"] for t in trechos}:
            resultado = "falha da busca"  # o modelo nem recebeu a seção certa
        else:
            resultado = "falha do modelo"
        total[resultado] += 1
        print(f"\n[{resultado}] {caso['pergunta']}", *(f"  - {p}" for p in problemas), sep="\n")
        print(resposta, flush=True)

    print("\n" + "\n".join(f"{nome}: {n} de {len(casos)}" for nome, n in total.items()))


if __name__ == "__main__":
    main()
