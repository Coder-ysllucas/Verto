import sqlite3
from contextlib import closing
from pathlib import Path

ARQUIVO = Path(__file__).parent / "historico.db"


def salvar(texto, traducao, arquivo=ARQUIVO):
    with closing(sqlite3.connect(arquivo)) as banco, banco:
        banco.execute(
            """CREATE TABLE IF NOT EXISTS consultas (
                texto TEXT PRIMARY KEY,
                traducao TEXT NOT NULL,
                vezes INTEGER NOT NULL DEFAULT 1,
                ultima TEXT NOT NULL
            )"""
        )
        banco.execute(
            """INSERT INTO consultas (texto, traducao, ultima)
            VALUES (?, ?, datetime('now', 'localtime'))
            ON CONFLICT(texto) DO UPDATE SET
                traducao = excluded.traducao,
                vezes = vezes + 1,
                ultima = excluded.ultima""",
            (texto.lower(), traducao),
        )
