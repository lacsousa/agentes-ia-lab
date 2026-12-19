# Specs

Cada spec descreve um próximo passo do laboratório: o objetivo, o que entra e o que não entra, e como saber que ficou pronto. A ideia é implementar uma por vez, na ordem, e marcar o status aqui.

## Índice

| # | Spec | Pasta do exemplo | Depende de | Status |
|---|---|---|---|---|
| 01 | [`ai_query` com SQLite](01-ai-query-sqlite.md) | `ping_server/` | nenhuma | Em andamento |
| 02 | [Testes automatizados do servidor MCP](02-testes-servidor-mcp.md) | `ping_server/` | 01 | Planejada |
| 03 | [Resources, prompts e transporte HTTP](03-resources-prompts-http.md) | `ping_server/` | 01 | Planejada |
| 04 | [Agente com loop de tool use](04-agente-tool-use.md) | `agente_tool_use/` | 01 | Planejada |
| 05 | [Agente com várias fontes](05-agente-varias-fontes.md) | `agente_multifonte/` | 03, 04 | Planejada |
| 06 | [Multiagente com roteador](06-multiagente-roteador.md) | `multiagente/` | 04 | Planejada |
| 07 | [RAG simples como ferramenta MCP](07-rag-simples.md) | `rag_mcp/` | 03 | Planejada |
| 08 | [Avaliação de agentes](08-avaliacao-agentes.md) | `avaliacao_agentes/` | 04 | Planejada |

Status possíveis: Planejada, Em andamento, Pronta.

## Convenções

- Cada exemplo novo é um projeto `uv` independente, criado com `uv init --vcs none nome_da_pasta`, para não gerar um `.git` aninhado.
- Python 3.12 ou mais recente e `mcp[cli]` 2.4.0 ou mais recente. Na versão 2.x, o servidor usa `MCPServer`, importado de `mcp.server.mcpserver`. Exemplos antigos com `FastMCP` não valem.
- No transporte `stdio`, a saída padrão é o canal com o cliente. Logs vão para `sys.stderr`.
- Chaves de API ficam em variável de ambiente (`ANTHROPIC_API_KEY`), nunca no código nem no git.
- Cada exemplo tem um README próprio, e a tabela do [README da raiz](../README.md) ganha uma linha quando o exemplo fica pronto.
- Ao concluir uma spec, marcar os critérios de aceite, trocar o status acima e registrar no fim da spec o que mudou em relação ao plano.

## Modelo de spec

```markdown
# NN. Título

- Status:
- Pasta:
- Depende de:

## Objetivo
## Escopo
### Entra
### Fica de fora
## Design
## Critérios de aceite
## Como verificar
## Perguntas em aberto
```
