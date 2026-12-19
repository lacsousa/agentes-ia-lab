"""Lógica da ferramenta `ai_query`: pergunta em linguagem natural -> SQL -> JSON.

O gerador de SQL é recebido como parâmetro de `responder`, para poder ser
trocado por um fake em testes sem chamar a API.
"""

import json
import os
import re
import sys
from typing import Callable

from repositorio import (
    LIMITE_PADRAO,
    ConsultaInvalida,
    executar_select,
    obter_esquema,
)

MODELO_PADRAO = "claude-haiku-5-5"

GeradorSQL = Callable[[str, str], str]  # (pergunta, esquema) -> sql

_PROMPT_SISTEMA = """Você converte perguntas em português para consultas SQL do SQLite.

Esquema do banco:

{esquema}

Regras:
- Responda somente com um único comando SELECT, sem explicações e sem markdown.
- Use só as tabelas e colunas do esquema acima.
- A coluna status guarda 'ativo' ou 'inativo'.
- Se a pergunta não puder ser respondida com esse esquema, responda exatamente: IMPOSSIVEL"""


def _extrair_sql(texto: str) -> str:
    """Tira cercas de código (```sql ... ```) caso o modelo as use."""
    cerca = re.search(r"```(?:sql)?\s*(.*?)```", texto, re.DOTALL | re.IGNORECASE)
    return (cerca.group(1) if cerca else texto).strip()


def gerar_sql_com_llm(pergunta: str, esquema: str) -> str:
    """Pede ao modelo da Anthropic o SQL que responde à pergunta."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError(
            "A variável de ambiente ANTHROPIC_API_KEY não está definida. "
            "Defina-a antes de iniciar o servidor."
        )
    import anthropic

    cliente = anthropic.Anthropic()
    resposta = cliente.messages.create(
        model=os.environ.get("ANTHROPIC_MODEL", MODELO_PADRAO),
        max_tokens=500,
        system=_PROMPT_SISTEMA.format(esquema=esquema),
        messages=[{"role": "user", "content": pergunta}],
    )
    texto = "".join(b.text for b in resposta.content if b.type == "text")
    return _extrair_sql(texto)


def responder(
    pergunta: str,
    gerador: GeradorSQL = gerar_sql_com_llm,
    limite: int = LIMITE_PADRAO,
) -> str:
    """Responde à pergunta e devolve sempre uma string JSON.

    Sucesso: {"sql": ..., "linhas": [...], "truncado": bool}
    Falha:   {"erro": "mensagem clara"}
    """
    if not pergunta.strip():
        return _json({"erro": "A pergunta veio vazia."})

    sql = ""
    try:
        sql = gerador(pergunta, obter_esquema())
        if sql.strip().rstrip(";").upper() == "IMPOSSIVEL":
            return _json({"erro": "Essa pergunta não pode ser respondida com os dados disponíveis."})
        linhas, truncado = executar_select(sql, limite)
    except ConsultaInvalida as erro:
        return _json({"erro": str(erro), "sql": sql})
    except FileNotFoundError as erro:
        return _json({"erro": str(erro)})
    except Exception as erro:  # falha de rede, chave inválida, etc.
        print(f"ai_query falhou: {erro!r}", file=sys.stderr)
        return _json({"erro": f"Falha ao gerar a consulta: {erro}"})
    return _json({"sql": sql, "linhas": linhas, "truncado": truncado})


def _json(dados: dict) -> str:
    return json.dumps(dados, ensure_ascii=False, default=str)
