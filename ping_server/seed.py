"""Cria (ou recria) o banco dados.db com clientes de exemplo.

Uso:
    uv run seed.py
"""

from repositorio import DB_PATH, criar_banco

if __name__ == "__main__":
    total = criar_banco()
    print(f"Banco criado em {DB_PATH} com {total} clientes.")
