import sys

# pyrefly: ignore[missing-import]
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("ping_server")


@mcp.tool(name='ping', description='essa função retorna a string pong quando chamada')
def ping() -> str:
    """Essa função retorna a string 'pong' quando chamada. """

    return "pong"


@mcp.tool(name='echo_ping_server', description='essa função retorna a string message quando chamada')
def echo_ping_server(message: str) -> str:
    """Essa função retorna a string message quando chamada."""
    return message
    

@mcp.tool(name='ai_query', description='essa função recebe uma query de um usuários em linguagem natural e retorna objetos de dados a partir de um repositório')
def ai_query(query: str) -> str:
    """Essa função recebe uma query de um usuários em linguagem
    natual e retorna objetos de dados a partir de um repositório
    retornando os dados em json string, que podem ser utilizados
    para alimentar um modelo de linguagem 
    """

    return "AI: " + query

if __name__ == "__main__":
    # No modo stdio, a saída padrão é o canal com o cliente MCP:
    # mensagens de log precisam ir para stderr.
    print("Server is running! 🚀", file=sys.stderr)
    print(ping(), file=sys.stderr)
    print(echo_ping_server("Vai danada !!!"), file=sys.stderr)

    mcp.run(transport="stdio")
    # mcp.run(transport="streamable-http")
