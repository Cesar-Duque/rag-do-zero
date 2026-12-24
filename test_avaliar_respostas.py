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
BP901 = "O que significa BP901?"
POR_QUE = "Por que não devo usar float para dinheiro no MySQL?"
CANCELA = "Quem cancela a assinatura perde o acesso na hora?"
ESPERA = "Quantos dias o sistema espera entre as retentativas de uma renovação recusada?"


# Respostas reais do modelo, conferidas à mão com os documentos.
@pytest.mark.parametrize(
    "pergunta, texto, cita, problemas",
    [
        (ESPERA, "Espera 1 dia na primeira, 3 dias na segunda e 5 dias na terceira. [1]", True, 0),
        (ESPERA, "Espera alguns dias. [1] [3] [5]", True, 1),  # número de citação não é fato
        (BP901, "O padrão devolve BP901, mas não esclarece o que significa. [1]", True, 0),
        (BP901, "BP901 é o código padrão devolvido no QR do Pix. [1]", True, 2),
        (BP901, "BP901 é o código padrão devolvido ao gerar QR via Pix. [1]", True, 1),
        (POR_QUE, "Porque pode gerar imprecisão; use centavos ou DECIMAL. [1]", True, 1),
        (POR_QUE, "O documento manda usar centavos ou DECIMAL. [1]", False, 1),
        (
            CANCELA,
            "Se a assinatura for cancelada sem usar o parâmetro `at_period_end`, o acesso é "
            "encerrado imediatamente. [2]\nQuando o cancelamento é feito com `at_period_end`, o "
            "acesso permanece até o final do ciclo pago, não sendo cortado na hora. [2]",
            True,
            1,
        ),
        (
            CANCELA,
            "Cancelar a assinatura sem usar `at_period_end` encerra a assinatura imediatamente. [2]\n"
            "Entretanto, pausar, renovação recusada e cancelar não cortam o acesso já pago, ou seja, "
            "o acesso não é perdido na hora para o período já quitado. [2]",
            True,
            0,
        ),
        (
            CANCELA,
            "Se a assinatura for cancelada sem `at_period_end`, o cancelamento ocorre "
            "imediatamente. [2]\nMesmo assim, o cancelamento não corta o acesso já pago; o usuário "
            "mantém o acesso até o fim do ciclo pago. [2]",
            True,
            0,
        ),
        (CANCELA, "Quem cancela perde o acesso na hora. [2]", True, 2),
        (CANCELA, "Quem cancela não perde o acesso na hora. [2]", True, 0),
        (CANCELA, "O acesso é encerrado só no fim do ciclo, e continua até lá. [2]", True, 0),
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
