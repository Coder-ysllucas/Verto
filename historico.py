import sqlite3
from contextlib import closing
from pathlib import Path

ARQUIVO = Path(__file__).parent / "historico.db"


def criar(banco):
    banco.execute(
        """CREATE TABLE IF NOT EXISTS consultas (
            texto TEXT PRIMARY KEY,
            traducao TEXT NOT NULL,
            vezes INTEGER NOT NULL DEFAULT 1,
            ultima TEXT NOT NULL
        )"""
    )

def salvar(texto, traducao, arquivo=ARQUIVO):
    with closing(sqlite3.connect(arquivo)) as banco, banco:
        criar(banco)
        banco.execute(
            """INSERT INTO consultas (texto, traducao, ultima)
            VALUES (?, ?, datetime('now', 'localtime'))
            ON CONFLICT(texto) DO UPDATE SET
                traducao = excluded.traducao,
                vezes = vezes + 1,
                ultima = excluded.ultima""",
            (texto.lower(), traducao),
        )


def listar(busca="", arquivo=ARQUIVO):
    with closing(sqlite3.connect(arquivo)) as banco, banco:
        criar(banco)
        filtro = f"%{busca}%"
        return banco.execute(
            """SELECT texto, traducao, vezes FROM consultas
            WHERE texto LIKE ? OR traducao LIKE ?
            ORDER BY ultima DESC""",
            (filtro, filtro),
        ).fetchall()


def apagar(texto, arquivo=ARQUIVO):
    with closing(sqlite3.connect(arquivo)) as banco, banco:
        criar(banco)
        banco.execute("DELETE FROM consultas WHERE texto = ?", (texto,))
