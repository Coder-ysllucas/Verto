import json

from caminhos import DADOS

ARQUIVO = DADOS / "config.json"
PADRAO = {"velocidade": 1.0, "falar_auto": False}


def ler():
    try:
        return {**PADRAO, **json.loads(ARQUIVO.read_text(encoding="utf-8"))}
    except (OSError, ValueError, TypeError):
        return dict(PADRAO)


def definir(nome, valor):
    dados = ler()
    dados[nome] = valor
    ARQUIVO.write_text(json.dumps(dados), encoding="utf-8")
