# ping_server

Servidor MCP (Model Context Protocol) mínimo, feito para a disciplina de Agentes da Pós-Graduação da UFG. Ele expõe três ferramentas simples que um cliente MCP, como o Claude Desktop ou o Claude Code, pode chamar.

O objetivo é didático: mostrar como declarar ferramentas, como o MCP gera o esquema de entrada a partir dos tipos do Python e como conectar o servidor a um cliente.

## Ferramentas

| Ferramenta | Parâmetro | Retorno | Exemplo |
|---|---|---|---|
| `ping` | nenhum | `"pong"` | `ping()` → `pong` |
| `echo_ping_server` | `message: str` | o próprio `message` | `echo_ping_server("oi")` → `oi` |
| `ai_query` | `query: str` | string JSON com os dados que respondem à pergunta | `ai_query("quais são os clientes ativos?")` → `{"sql": ..., "linhas": [...], "truncado": false}` |

### Como o `ai_query` funciona

Ele recebe uma pergunta em português, pede a um modelo da Anthropic o SQL que a responde (text-to-SQL), executa esse SQL em um banco SQLite de clientes e devolve o resultado como JSON, pronto para alimentar um modelo de linguagem.

1. O esquema do banco (`CREATE TABLE`) vai no prompt do modelo, junto com a pergunta.
2. O SQL devolvido passa por três barreiras. Só `SELECT` é executado:
   - **Validação do texto:** rejeita SQL vazio, mais de uma instrução (`;`) e qualquer coisa que não comece com `SELECT` ou `WITH`.
   - **Conexão somente leitura:** o banco é aberto com `mode=ro`.
   - **Autorizador do SQLite:** nega qualquer operação que não seja leitura (`INSERT`, `DELETE`, `DROP`, `ATTACH`, `load_extension`...). É ele que barra casos como `WITH x AS (...) DELETE FROM ...`, que passam pela validação do texto.
3. O resultado tem limite de 50 linhas. Se houver mais, `truncado` vem `true`.

Resposta de sucesso:

```json
{"sql": "SELECT nome, cidade FROM clientes WHERE status = 'ativo'", "linhas": [{"nome": "Ana Souza", "cidade": "Goiânia"}], "truncado": false}
```

Resposta de erro (a ferramenta não levanta exceção, devolve o motivo):

```json
{"erro": "Só consultas SELECT são permitidas.", "sql": "DELETE FROM clientes"}
```

Se a pergunta não puder ser respondida com o esquema (por exemplo, "qual a previsão do tempo?"), o modelo responde `IMPOSSIVEL` e a ferramenta devolve um erro explicando isso.

#### Banco de exemplo

O banco `dados.db` tem a tabela `clientes` com 30 linhas fixas (`id`, `nome`, `email`, `status` com `ativo` ou `inativo`, `cidade` e `cadastrado_em`). Ele não vai para o git. Para criá-lo, ou recriá-lo do zero:

```bash
uv run seed.py
```

#### Chave de API

O `ai_query` chama a API da Anthropic, então precisa da variável de ambiente `ANTHROPIC_API_KEY`. A chave nunca fica no código.

```bash
export ANTHROPIC_API_KEY="sua-chave"
```

O modelo padrão é `claude-haiku-5-5`. Para trocar, defina `ANTHROPIC_MODEL`. Ao conectar ao Claude Desktop, a chave precisa ir no bloco `env` da configuração (veja abaixo), porque o app não lê o terminal.

Os parâmetros precisam ter tipo declarado (`message: str`). É a partir dele que o MCP monta o esquema da ferramenta e valida o que o cliente envia. Sem o tipo, um valor errado chega até a função e ela quebra com um erro genérico.

## Estrutura

| Arquivo | O que é |
|---|---|
| `ping_server.py` | O servidor MCP. É o arquivo que o Claude executa. |
| `ping_client.py` | Cliente MCP em Python que sobe o servidor, lista as ferramentas e chama cada uma. |
| `consulta.py` | Lógica do `ai_query`: gera o SQL com o LLM, executa e monta o JSON. O gerador de SQL é um parâmetro, para poder ser trocado por um fake em testes. |
| `repositorio.py` | Acesso ao banco: criação e seed, esquema, validação do SQL e execução somente leitura. |
| `seed.py` | Cria o `dados.db` com os clientes de exemplo. |
| `pyproject.toml` | Dependências do projeto e configuração do Pyright. |
| `uv.lock` | Versões exatas das dependências instaladas. |
| `.vscode/settings.json` | Faz o editor usar o Python do `.venv`. |

## Requisitos

- Python 3.12 ou mais recente
- [uv](https://docs.astral.sh/uv/)
- Pacote `mcp[cli]` 2.4.0 ou mais recente, instalado pelo `uv`
- Pacote `anthropic`, instalado pelo `uv`, e uma chave de API da Anthropic para o `ai_query`

A versão 2.x do pacote `mcp` mudou a API. O servidor é criado com `MCPServer`, importado de `mcp.server.mcpserver`. Exemplos antigos que usam `FastMCP` ou `create_http_app` não funcionam com esta versão.

## Instalação

Na pasta do projeto:

```bash
uv sync
```

O comando cria o `.venv` e instala as dependências. Depois, crie o banco de exemplo:

```bash
uv run seed.py
```

## Como executar

O servidor usa o transporte `stdio`. Ele não abre uma porta: quem o inicia é o cliente MCP, que conversa com ele pela entrada e saída padrão. Por isso, rodá-lo direto no terminal só serve para ver se ele sobe sem erro:

```bash
uv run ping_server.py
```

Ele mostra as mensagens de inicialização e fica esperando um cliente. Para sair, use Ctrl+C.

No modo `stdio`, a saída padrão é o canal de comunicação com o cliente. Qualquer `print` comum no meio dela quebra a conexão. Por isso, as mensagens de log do servidor vão para `sys.stderr`.

### Transporte HTTP

Para expor o servidor por HTTP, troque a última linha de `ping_server.py`:

```python
mcp.run(transport="streamable-http")
```

Nesse modo, o servidor fica escutando em uma porta, e os clientes se conectam a ele pela rede. A configuração do Claude Desktop abaixo vale só para `stdio`.

## Como conectar ao Claude

### Claude Desktop

O arquivo de configuração fica em:

```
~/Library/Application Support/Claude/claude_desktop_config.json
```

Também é possível abri-lo pelo app, em **Settings → Developer → Edit Config**. Dentro de `"mcpServers"`, adicione:

```json
"ping_server": {
  "command": "/caminho/para/uv",
  "args": [
    "--directory",
    "/caminho/para/ping_server",
    "run",
    "ping_server.py"
  ],
  "env": {
    "ANTHROPIC_API_KEY": "sua-chave"
  }
}
```

Troque os dois caminhos e a chave. O bloco `env` só é necessário para o `ai_query`. O arquivo de configuração fica no seu computador e não deve ir para o git.

Os caminhos:

- `/caminho/para/uv`: o resultado de `which uv`. Use o caminho completo, porque o Claude Desktop nem sempre encontra o `uv` pelo PATH.
- `/caminho/para/ping_server`: o caminho completo da pasta do projeto.

Depois de salvar, feche o Claude Desktop completamente (Cmd+Q) e abra de novo. As ferramentas `ping`, `echo_ping_server` e `ai_query` passam a aparecer na lista de ferramentas da conversa.

### Claude Code

```bash
claude mcp add ping_server --env ANTHROPIC_API_KEY="sua-chave" -- uv --directory "/caminho/para/ping_server" run ping_server.py
```

Para confirmar que o servidor foi registrado, rode `claude mcp list`.

## Cliente Python

O arquivo `ping_client.py` é um cliente MCP escrito em Python. Ele serve para testar o servidor sem depender do Claude Desktop e como exemplo de como um programa pode consumir ferramentas MCP.

```bash
uv run ping_client.py
```

O cliente sobe o `ping_server.py` como subprocesso (transporte `stdio`), lista as ferramentas e chama as três. A saída é parecida com esta:

```
Tools disponíveis:
  - ping: essa função retorna a string pong quando chamada
  - echo_ping_server: essa função retorna a string message quando chamada
  - ai_query: recebe uma pergunta em linguagem natural sobre os clientes e devolve, em JSON, os dados do banco que a respondem

ping             -> pong
echo_ping_server -> olá, servidor!
ai_query         -> {"sql": "SELECT ... WHERE status = 'ativo'", "linhas": [...], "truncado": false}
```

As linhas `Server is running!`, `pong` e `Vai danada !!!` que aparecem antes vêm do bloco `__main__` do servidor, que escreve em `stderr` ao subir. Não são resposta das ferramentas.

Dois argumentos opcionais trocam a mensagem enviada ao `echo_ping_server` e a pergunta enviada ao `ai_query`:

```bash
uv run ping_client.py "minha mensagem" "minha query"
```

### Como o cliente funciona

Ele usa a classe `Client` do `mcp` 2.4.0, importada de `mcp`. Ela substitui o par `ClientSession` + `stdio_client` das versões antigas.

```python
from mcp import Client, StdioServerParameters

params = StdioServerParameters(command=sys.executable, args=["ping_server.py"])

async with Client(params) as client:
    tools = await client.list_tools()
    result = await client.call_tool("echo_ping_server", {"message": "oi"})
```

- `StdioServerParameters` diz qual comando inicia o servidor. O cliente usa `sys.executable`, o Python do `.venv`.
- `client.call_tool(nome, argumentos)` devolve um `CallToolResult`. O texto fica em `result.content`, e `result.is_error` indica se a ferramenta falhou. A função `chamar()` do arquivo junta esse texto e levanta um erro quando `is_error` é verdadeiro.
- Os argumentos precisam ter o tipo declarado no servidor. Enviar um número para `ai_query`, por exemplo, devolve um erro de validação.

Para falar com o servidor em modo HTTP, passe a URL no lugar dos parâmetros. O resto do código não muda:

```python
async with Client("http://localhost:8000/mcp") as client:
    ...
```

## Problemas comuns

**O editor diz que não encontra `mcp.server.mcpserver`.** O editor está usando outro Python, não o do `.venv`. O `pyproject.toml` já aponta o Pyright para o `.venv`. Se o aviso continuar, rode **Developer: Reload Window**. Se ainda assim não resolver, rode **Python: Select Interpreter** e escolha `.venv/bin/python`.

**O Claude Desktop não mostra as ferramentas.** Confira, nesta ordem:

1. O caminho do `uv` na configuração é o caminho completo.
2. O servidor está com `transport="stdio"`.
3. Não há `print` sem `file=sys.stderr` no servidor.

Os logs do Claude Desktop ficam em `~/Library/Logs/Claude/`, no arquivo `mcp-server-ping_server.log`.
