"""Repositório de dados do ping_server: banco SQLite de clientes.

Concentra tudo o que mexe no banco: criar e popular (seed), descrever o esquema,
validar o SQL gerado pelo LLM e executá-lo em modo somente leitura.
"""

import re
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "dados.db"

LIMITE_PADRAO = 50

ESQUEMA_SQL = """
CREATE TABLE clientes (
    id            INTEGER PRIMARY KEY,
    nome          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    status        TEXT NOT NULL CHECK (status IN ('ativo', 'inativo')),
    cidade        TEXT NOT NULL,
    cadastrado_em TEXT NOT NULL  -- data no formato AAAA-MM-DD
);
"""

# Dados fixos (sem aleatoriedade), para que as respostas sejam sempre as mesmas.
# (nome, cidade, status, data de cadastro)
_CLIENTES = [
    ("Ana Souza", "Goiânia", "ativo", "2023-01-10"),
    ("Bruno Lima", "Anápolis", "ativo", "2023-02-14"),
    ("Carla Dias", "Goiânia", "inativo", "2023-02-28"),
    ("Daniel Alves", "Brasília", "ativo", "2023-03-05"),
    ("Elisa Rocha", "Goiânia", "ativo", "2023-03-19"),
    ("Fábio Nunes", "Aparecida de Goiânia", "inativo", "2023-04-02"),
    ("Gabriela Melo", "Brasília", "ativo", "2023-04-21"),
    ("Hugo Barros", "Anápolis", "ativo", "2023-05-08"),
    ("Isabela Costa", "Goiânia", "ativo", "2023-05-30"),
    ("João Pereira", "Rio Verde", "inativo", "2023-06-12"),
    ("Karina Freitas", "Goiânia", "ativo", "2023-06-25"),
    ("Lucas Martins", "Brasília", "ativo", "2023-07-09"),
    ("Marina Ribeiro", "Aparecida de Goiânia", "ativo", "2023-07-31"),
    ("Nelson Teixeira", "Goiânia", "inativo", "2023-08-15"),
    ("Olívia Cardoso", "Anápolis", "ativo", "2023-09-03"),
    ("Paulo Gomes", "Rio Verde", "ativo", "2023-09-22"),
    ("Quênia Moraes", "Goiânia", "ativo", "2023-10-07"),
    ("Rafael Pinto", "Brasília", "inativo", "2023-10-28"),
    ("Sofia Araújo", "Goiânia", "ativo", "2023-11-11"),
    ("Tiago Mendes", "Aparecida de Goiânia", "ativo", "2023-12-01"),
    ("Úrsula Campos", "Goiânia", "ativo", "2024-01-16"),
    ("Vítor Batista", "Anápolis", "inativo", "2024-02-09"),
    ("Wanda Correia", "Brasília", "ativo", "2024-03-04"),
    ("Xavier Monteiro", "Goiânia", "ativo", "2024-03-27"),
    ("Yara Vieira", "Rio Verde", "ativo", "2024-04-18"),
    ("Zeca Duarte", "Goiânia", "inativo", "2024-05-06"),
    ("Amanda Reis", "Goiânia", "ativo", "2024-06-13"),
    ("Bernardo Salles", "Brasília", "ativo", "2024-07-02"),
    ("Cecília Farias", "Anápolis", "ativo", "2024-08-20"),
    ("Diego Siqueira", "Goiânia", "inativo", "2024-09-14"),
]


def _email(nome: str) -> str:
    """Gera um e-mail fictício a partir do nome, sem acentos."""
    sem_acento = (
        nome.lower()
        .translate(str.maketrans("áàâãéêíóôõúüç", "aaaaeeiooouuc"))
        .replace(" ", ".")
    )
    return f"{sem_acento}@exemplo.com.br"


def criar_banco(caminho: Path = DB_PATH) -> int:
    """Cria o banco do zero, substituindo um existente, e devolve quantos clientes inseriu."""
    caminho.unlink(missing_ok=True)
    with sqlite3.connect(caminho) as conn:
        conn.executescript(ESQUEMA_SQL)
        conn.executemany(
            "INSERT INTO clientes (nome, email, status, cidade, cadastrado_em)"
            " VALUES (?, ?, ?, ?, ?)",
            [(nome, _email(nome), status, cidade, data) for nome, cidade, status, data in _CLIENTES],
        )
    return len(_CLIENTES)


def _conectar_somente_leitura(caminho: Path) -> sqlite3.Connection:
    """Abre o banco em modo somente leitura (`mode=ro`)."""
    conn = sqlite3.connect(f"{caminho.as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.set_authorizer(_autorizador)
    return conn


# Tipos de operação que uma consulta de leitura precisa. Qualquer outra
# (INSERT, DROP, ATTACH, PRAGMA...) é negada pelo próprio SQLite.
_PERMITIDAS = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}


def _autorizador(acao: int, *_) -> int:
    return sqlite3.SQLITE_OK if acao in _PERMITIDAS else sqlite3.SQLITE_DENY


class ConsultaInvalida(ValueError):
    """O SQL recebido não é uma consulta de leitura segura."""


def obter_esquema(caminho: Path = DB_PATH) -> str:
    """Devolve o CREATE TABLE de cada tabela, para colocar no prompt do LLM."""
    if not caminho.exists():
        raise FileNotFoundError(
            f"Banco '{caminho.name}' não encontrado. Rode `uv run seed.py` para criá-lo."
        )
    with _conectar_somente_leitura(caminho) as conn:
        linhas = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
    return "\n\n".join(linha["sql"] + ";" for linha in linhas)


def validar_sql(sql: str) -> str:
    """Aceita só um único SELECT (ou WITH ... SELECT) e devolve o SQL limpo, sem `;` final.

    É a primeira barreira. As outras duas são a conexão `mode=ro` e o autorizador
    do SQLite, que valem mesmo se esta validação tiver uma brecha.
    """
    limpo = sql.strip().rstrip(";").strip()
    if not limpo:
        raise ConsultaInvalida("O SQL gerado veio vazio.")
    if ";" in limpo:
        raise ConsultaInvalida("Só é permitida uma instrução por consulta.")
    if not re.match(r"(?is)^(select|with)\b", limpo):
        raise ConsultaInvalida("Só consultas SELECT são permitidas.")
    return limpo


def executar_select(
    sql: str, limite: int = LIMITE_PADRAO, caminho: Path = DB_PATH
) -> tuple[list[dict], bool]:
    """Executa o SELECT e devolve (linhas como dicionários, se foi truncado pelo limite)."""
    sql = validar_sql(sql)
    if not caminho.exists():
        raise FileNotFoundError(
            f"Banco '{caminho.name}' não encontrado. Rode `uv run seed.py` para criá-lo."
        )
    try:
        with _conectar_somente_leitura(caminho) as conn:
            cursor = conn.execute(sql)
            linhas = cursor.fetchmany(limite + 1)
    except sqlite3.Error as erro:
        # Inclui consultas negadas pelo autorizador e SQL com erro de sintaxe.
        raise ConsultaInvalida(f"O SQLite recusou a consulta: {erro}") from erro
    truncado = len(linhas) > limite
    return [dict(linha) for linha in linhas[:limite]], truncado
