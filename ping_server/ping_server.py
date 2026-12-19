import sys

# pyrefly: ignore[missing-import]
from mcp.server.mcpserver import MCPServer

from consulta import responder

mcp = MCPServer("ping_server")


@mcp.tool(name='ping', description='essa função retorna a string pong quando chamada')
def ping() -> str:
    """Essa função retorna a string 'pong' quando chamada. """

    return "pong"


@mcp.tool(name='echo_ping_server', description='essa função retorna a string message quando chamada')
def echo_ping_server(message: str) -> str:
    """Essa função retorna a string message quando chamada."""
    return message
    

@mcp.tool(name='ai_query', description='recebe uma pergunta em linguagem natural sobre os clientes e devolve, em JSON, os dados do banco que a respondem')
def ai_query(query: str) -> str:
    """Recebe uma pergunta em linguagem natural, converte em SQL com um LLM,
    executa em modo somente leitura no banco de clientes e devolve uma string JSON:
    {"sql": ..., "linhas": [...], "truncado": bool} ou {"erro": "..."}.
    """
    return responder(query)


if __name__ == "__main__":
    # No modo stdio, a saída padrão é o canal com o cliente MCP:
    # mensagens de log precisam ir para stderr.
    print("Server is running! 🚀", file=sys.stderr)
    print(ping(), file=sys.stderr)
    print(echo_ping_server("Vai danada !!!"), file=sys.stderr)

    mcp.run(transport="stdio")
    # mcp.run(transport="streamable-http")
