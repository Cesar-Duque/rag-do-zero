import json
from types import SimpleNamespace as Obj

import groq
import httpx
import numpy as np
import pytest

import rag


def test_documento_sem_secao_vira_um_trecho():
    assert rag.dividir("# Título\nTexto.", "a.md") == [
        {"id": "a.md#Introdução", "texto": "Título > Introdução\nTexto."}
    ]


def test_titulo_dentro_de_codigo_nao_abre_secao():
    trechos = rag.dividir("# T\n```\n## comentário\n```\n## Real\nfim", "a.md")
    assert [t["id"] for t in trechos] == ["a.md#Introdução", "a.md#Real"]


def test_secao_longa_e_dividida_sem_perder_texto():
    frases = [f"Frase número {i} do parágrafo." for i in range(200)]
    linhas = [f"- item {i}" for i in range(300)]
    trechos = rag.dividir("# T\n## S\n" + " ".join(frases) + "\n" + "\n".join(linhas), "a.md")

    corpos = [t["texto"].split("\n", 1)[1] for t in trechos]
    assert len(corpos) > 1
    assert all(len(c) <= rag.LIMITE + 1 for c in corpos)
    assert "\n".join(corpos).split("\n") == frases + linhas


def test_palavras_ignora_acento_e_maiuscula():
    assert rag.palavras("Migração, PHPStan!") == ["migracao", "phpstan"]


def test_palavra_rara_vale_mais_que_comum():
    trechos = [{"texto": t} for t in ("o banco", "o phpstan", "o teste", "nada aqui")]
    notas = rag.notas_por_palavra("o phpstan", trechos)
    assert notas.argmax() == 1
    assert notas[0] == notas[2] > notas[3] == 0


def test_busca_junta_significado_e_palavra(monkeypatch):
    monkeypatch.setattr(rag, "embutir", lambda textos: np.array([[1.0, 0.0]]))
    trechos = [{"texto": t} for t in ("longe", "igual", "perto phpstan")]
    indice = trechos, np.array([[0.0, 1.0], [1.0, 0.0], [0.8, 0.6]])

    def ordem(modo):
        return [t["texto"] for _, t in rag.buscar("phpstan", indice, k=2, modo=modo)]

    assert ordem("significado") == ["igual", "perto phpstan"]
    assert ordem("palavra")[0] == "perto phpstan"
    assert ordem("hibrida") == ["perto phpstan", "igual"]


def test_termos_tecnicos_acham_trecho_com_outro_vocabulario(monkeypatch):
    monkeypatch.setattr(rag, "embutir", lambda textos: np.array([[1.0, 0.0]]))
    trechos = [{"texto": t} for t in ("cartão", "testar restore do backup")]
    indice = trechos, np.array([[1.0, 0.0], [0.8, 0.6]])
    termos = rag.termos_tecnicos("recuperar dados", cliente_falso("stop", "backup\n restore "))

    assert termos == "backup restore"
    assert rag.buscar("recuperar dados", indice, k=1)[0][1] == trechos[0]
    assert rag.buscar("recuperar dados", indice, k=1, termos=termos)[0][1] == trechos[1]


def cliente_falso(motivo, conteudo=""):
    escolha = Obj(finish_reason=motivo, message=Obj(content=conteudo))
    completions = Obj(create=lambda **_: Obj(choices=[escolha]))
    return Obj(chat=Obj(completions=completions))


TRECHOS = [{"id": "a.md#S", "texto": "A"}, {"id": "b.md#S", "texto": "B"}]


def test_resposta_lista_so_fontes_que_existem():
    frases = [
        {"texto": "Um.", "trechos": [2, 2]},
        {"texto": "Dois.", "trechos": [0, 9, -1]},  # números inventados
    ]
    cliente = cliente_falso("stop", json.dumps({"frases": frases}))
    assert rag.responder("?", TRECHOS, cliente) == "Um. [2]\nDois.\n\n[2] b.md#S"


def test_resposta_sem_citacao_avisa():
    frases = [{"texto": "Os documentos não respondem.", "trechos": []}]
    cliente = cliente_falso("stop", json.dumps({"frases": frases}))
    assert "Nenhuma fonte citada." in rag.responder("?", TRECHOS, cliente)


def test_resposta_vazia_nao_sai_em_branco():
    resposta = rag.responder("?", TRECHOS, cliente_falso("stop", '{"frases": []}'))
    assert resposta.startswith("O modelo não encontrou resposta")


def test_resposta_cortada_nao_e_lida():
    assert "length" in rag.responder("?", TRECHOS, cliente_falso("length", '{"fra'))


def cliente_que_falha(codigo, falhas):
    chamadas = []

    def create(**_):
        chamadas.append(1)
        if len(chamadas) <= falhas:
            resposta = httpx.Response(400, request=httpx.Request("POST", "http://teste"))
            raise groq.BadRequestError(codigo, response=resposta, body=None)
        return cliente_falso("stop", '{"frases": []}').chat.completions.create()

    return Obj(chat=Obj(completions=Obj(create=create))), chamadas


@pytest.mark.parametrize(
    "codigo, falhas, chamadas_esperadas, funciona",
    [
        ("json_validate_failed", 2, 3, True),
        ("json_validate_failed", 3, 3, False),
        ("outro_erro", 1, 1, False),
    ],
)
def test_repete_so_quando_o_formato_falha(codigo, falhas, chamadas_esperadas, funciona):
    cliente, chamadas = cliente_que_falha(codigo, falhas)
    if funciona:
        rag.responder("?", TRECHOS, cliente)
    else:
        with pytest.raises(groq.BadRequestError):
            rag.responder("?", TRECHOS, cliente)
    assert len(chamadas) == chamadas_esperadas
