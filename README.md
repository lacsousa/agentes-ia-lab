# agentes-ia-lab

Laboratório de exemplos da disciplina de Agentes de IA da Pós-Graduação da UFG. Cada exemplo fica em uma pasta própria, com projeto Python independente (`pyproject.toml`, `.venv` e README).

## Exemplos

| Pasta | O que é | Status |
|---|---|---|
| [`ping_server/`](ping_server/) | Servidor MCP (Model Context Protocol) mínimo, com três ferramentas (`ping`, `echo_ping_server` e `ai_query`), mais um cliente Python que as chama. | Pronto. A `ai_query` ainda é um esboço. |

## Próximos exemplos

Os próximos passos estão descritos como specs na pasta [`specs/`](specs/), em ordem de dificuldade. Cada spec tem objetivo, escopo, design e critérios de aceite. O índice com o status de cada uma fica em [`specs/README.md`](specs/README.md).

1. [`ai_query` com SQLite](specs/01-ai-query-sqlite.md)
2. [Testes automatizados do servidor MCP](specs/02-testes-servidor-mcp.md)
3. [Resources, prompts e transporte HTTP](specs/03-resources-prompts-http.md)
4. [Agente com loop de tool use](specs/04-agente-tool-use.md)
5. [Agente com várias fontes](specs/05-agente-varias-fontes.md)
6. [Multiagente com roteador](specs/06-multiagente-roteador.md)
7. [RAG simples como ferramenta MCP](specs/07-rag-simples.md)
8. [Avaliação de agentes](specs/08-avaliacao-agentes.md)

## Como começar

Os exemplos usam [uv](https://docs.astral.sh/uv/) e Python 3.12 ou mais recente. Para rodar um deles:

```bash
cd ping_server
uv sync
uv run ping_client.py
```

O `uv sync` cria o `.venv` e instala as dependências. O `ping_client.py` sobe o servidor sozinho, lista as ferramentas e chama cada uma. Os detalhes de cada exemplo, como conectar ao Claude Desktop ou ao Claude Code, estão no README da própria pasta.

## Como adicionar um exemplo

Crie a pasta com `--vcs none`, para o `uv` não criar um repositório git dentro do repositório principal:

```bash
uv init --vcs none nome_do_exemplo
```

Se esse `.git` interno for criado, o git passa a tratar a pasta como um repositório separado e não rastreia os arquivos dela. Depois, adicione uma linha na tabela de exemplos acima.
