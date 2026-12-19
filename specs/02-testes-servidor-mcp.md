# 02. Testes automatizados do servidor MCP

- Status: Planejada
- Pasta: `ping_server/`
- Depende de: 01

## Objetivo

Validar as ferramentas do servidor com testes que rodam sem intervenção, usando o mesmo `Client` MCP do `ping_client.py`. Assim, qualquer mudança no servidor mostra na hora se algo quebrou.

## Escopo

### Entra

- `pytest` e `pytest-asyncio` como dependências de desenvolvimento.
- Uma pasta `tests/` com testes de ponta a ponta: o teste sobe o servidor por `stdio`, lista as ferramentas e chama cada uma.
- Testes de `ai_query` que não dependem de rede: o LLM é substituído por uma resposta fixa (fake) que devolve um SQL conhecido.
- Testes dos casos de erro: parâmetro com tipo errado, SQL perigoso, pergunta vazia.

### Fica de fora

- Testes que chamam a API real da Anthropic.
- Integração contínua (GitHub Actions).

## Design

- Uma fixture sobe o servidor e entrega o cliente conectado.
- O banco dos testes é um SQLite temporário, criado a partir do mesmo seed.
- Para trocar o LLM por um fake, o código do `ai_query` recebe a função geradora de SQL como dependência, em vez de chamar o SDK direto.

## Critérios de aceite

- [ ] `uv run pytest` passa do zero, em máquina sem chave de API.
- [ ] Há ao menos um teste para `ping`, `echo_ping_server` e `ai_query`.
- [ ] Há teste que prova que `DELETE` e `DROP` são recusados.
- [ ] Há teste que lista as ferramentas e confere nomes e esquemas de entrada.
- [ ] O README descreve como rodar os testes.

## Como verificar

Rodar `uv run pytest` com `ANTHROPIC_API_KEY` ausente. Depois, quebrar de propósito o retorno do `ping` e confirmar que um teste falha.

## Perguntas em aberto

- Vale também um teste de contrato do esquema JSON das ferramentas, para detectar mudanças acidentais?
