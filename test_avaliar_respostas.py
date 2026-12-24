import json
from pathlib import Path

import groq
import httpx
import pytest

import avaliar_respostas
from avaliar_respostas import conferir

CASOS = {
    c["pergunta"]: c
    for c in json.loads(Path(__file__).with_name("respostas.json").read_text(encoding="utf-8"))
}
FERIAS = "Qual é a política de férias da empresa?"
ESPERA = "Depois de quantas horas o sistema tenta cobrar de novo um cartão recusado?"
P91 = "O que significa P91?"
POR_QUE = "Por que não devo usar float para dinheiro?"
CANCELA = "O livro já foi enviado e o cliente desistiu. Dá para cancelar?"
METRICA = "Posso usar o e-mail do cliente como label de uma métrica?"


# Respostas reais do modelo e variações escritas à mão para testar os erros.
@pytest.mark.parametrize(
    "pergunta, texto, cita, problemas",
    [
        (ESPERA, "O sistema tenta cobrar novamente após 1, 6 e 24 horas. [1]", True, 0),
        (ESPERA, "O sistema espera algumas horas. [1] [6] [24]", True, 1),  # citação não é fato
        (P91, "P91 significa que o banco emissor está fora do ar. [1]", True, 0),
        (P91, "P91 significa cartão vencido. [1]", True, 2),
        (
            POR_QUE,
            "Os documentos recomendam não usar FLOAT nem DOUBLE. [1]\nEntretanto, não explicam o "
            "motivo, que geralmente é a imprecisão de ponto flutuante.",
            True,
            1,
        ),
        (POR_QUE, "O documento manda usar centavos ou DECIMAL. [1]", False, 1),
        (
            CANCELA,
            "Não é possível cancelar o pedido depois que o livro já foi enviado. [1]\nNesse caso, "
            "o cliente deve abrir uma devolução. [1]",
            True,
            0,
        ),
        (CANCELA, "Sim, o cancelamento é imediato. [1]", True, 3),
        (METRICA, "Não, porque cada usuário cria uma série nova. [1]", True, 0),
        (METRICA, "Não. [1]", True, 1),
        (FERIAS, "Os documentos não respondem à pergunta.", False, 0),
        (FERIAS, "São 30 dias. [1]", True, 1),
    ],
)
def test_conferir(pergunta, texto, cita, problemas):
    caso = CASOS[pergunta]
    fontes = f"[1] {caso['fonte'] or 'a.md#S'}" if cita else "Nenhuma fonte citada."
    assert len(conferir(caso, f"{texto}\n\n{fontes}")) == problemas


@pytest.mark.parametrize("limite, para", [("requests per day (RPD)", True), ("tokens per minute", False)])
def test_so_o_limite_diario_interrompe_a_rodada(monkeypatch, capsys, limite, para):
    chamadas = []

    def recusar(pergunta, cliente):
        chamadas.append(pergunta)
        resposta = httpx.Response(429, request=httpx.Request("POST", "http://teste"))
        raise groq.RateLimitError(limite, response=resposta, body=None)

    fontes = [{"id": caso["fonte"]} for caso in CASOS.values()]
    monkeypatch.setattr(avaliar_respostas, "indexar", lambda: (fontes, None))
    monkeypatch.setattr(avaliar_respostas, "termos_tecnicos", recusar)
    monkeypatch.setattr(groq, "Groq", lambda **_: None)
    if para:
        with pytest.raises(SystemExit, match="cota diária"):
            avaliar_respostas.main()
        assert len(chamadas) == 1
    else:
        avaliar_respostas.main()
        assert len(chamadas) == len(CASOS)
        assert "sem resposta da Groq: 10 de 10" in capsys.readouterr().out
