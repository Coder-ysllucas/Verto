import os

import deepl
from dotenv import set_key

from caminhos import DADOS

ARQUIVO = DADOS / ".env"
NOME = "DEEPL_API_KEY"


def ler():
    return os.getenv(NOME)


def salvar(valor):
    deepl.DeepLClient(valor).get_usage()
    ARQUIVO.touch(exist_ok=True)
    set_key(str(ARQUIVO), NOME, valor)
    os.environ[NOME] = valor
