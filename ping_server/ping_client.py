"""Cliente MCP para o ping_server.

Lança o ping_server.py como subprocesso (transporte stdio), lista as tools
expostas e chama cada uma delas.

Uso:
    uv run ping_client.py
    uv run ping_client.py "outra mensagem" "outra query"
"""

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.types import CallToolResult, TextContent

SERVER_PATH = Path(__file__).resolve().parent / "ping_server.py"

# Usa o mesmo interpretador (o .venv do projeto) para subir o servidor.
SERVER_PARAMS = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_PATH)],
)


def texto(result: CallToolResult) -> str:
    """Junta os blocos de texto de uma resposta de tool."""
    partes = [c.text for c in result.content if isinstance(c, TextContent)]
    return "\n".join(partes)


async def chamar(client: Client, nome: str, argumentos: dict | None = None) -> str:
    """Chama uma tool e devolve o texto, levantando erro se a tool falhar."""
    result = await client.call_tool(nome, argumentos or {})
    if result.is_error:
        raise RuntimeError(f"A tool '{nome}' falhou: {texto(result)}")
    return texto(result)


async def main(message: str, query: str) -> None:
    async with Client(SERVER_PARAMS) as client:
        tools = await client.list_tools()
        print("Tools disponíveis:")
        for tool in tools.tools:
            print(f"  - {tool.name}: {tool.description}")

        print()
        print("ping            ->", await chamar(client, "ping"))
        print(
            "echo_ping_server ->",
            await chamar(client, "echo_ping_server", {"message": message}),
        )
        print("ai_query        ->", await chamar(client, "ai_query", {"query": query}))


if __name__ == "__main__":
    message = sys.argv[1] if len(sys.argv) > 1 else "olá, servidor!"
    query = sys.argv[2] if len(sys.argv) > 2 else "quais são os clientes ativos?"
    asyncio.run(main(message, query))
