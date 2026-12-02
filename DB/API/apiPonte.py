"""Conexão com o MySQL (o mesmo servidor que o MySQL Workbench acessa).

Padrão do WAMP: usuário root, sem senha, localhost:3306.
Se o seu root tiver senha, defina antes de rodar o app:
    $env:DB_SENHA = "suaSenha"
"""
import os
from pathlib import Path

import mysql.connector

CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORTA", "3306")),
    "user": os.environ.get("DB_USUARIO", "root"),
    "password": os.environ.get("DB_SENHA", ""),
}
NOME_BANCO = os.environ.get("DB_NOME", "sistema_terreno")

ARQUIVO_SCHEMA = Path(__file__).resolve().parent.parent / "schema.sql"


def conectar():
    """Abre uma conexão já usando o banco do sistema."""
    return mysql.connector.connect(database=NOME_BANCO, **CONFIG)


def criar_banco():
    """Cria o banco e as tabelas (roda o schema.sql) se ainda não existirem."""
    comandos = []
    for comando in ARQUIVO_SCHEMA.read_text(encoding="utf-8").split(";"):
        linhas = [l for l in comando.splitlines() if not l.strip().startswith("--")]
        comando = "\n".join(linhas).strip()
        if comando:
            comandos.append(comando)

    conn = mysql.connector.connect(**CONFIG)
    try:
        cursor = conn.cursor()
        for comando in comandos:
            cursor.execute(comando)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    criar_banco()
    conn = conectar()
    print("Conectado ao banco", NOME_BANCO if conn.is_connected() else "- falha na conexão")
    conn.close()
