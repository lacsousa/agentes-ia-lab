# 01. `ai_query` com SQLite

- Status: Em andamento. Falta validar o `ai_query` com a API real da Anthropic.
- Pasta: `ping_server/`
- Depende de: nenhuma

## Objetivo

Transformar o esboço da ferramenta `ai_query` em algo real. Hoje ela devolve `"AI: " + query`. Ela deve receber uma pergunta em linguagem natural, consultar um repositório de dados e devolver os objetos em JSON, que depois alimentam um modelo de linguagem.

## Escopo

### Entra

- Um banco SQLite com dados de exemplo (clientes, com campos como nome, e-mail, status e data de cadastro), criado por um script de seed.
- A ferramenta `ai_query(query: str) -> str` devolvendo uma string JSON.
- Conversão da pergunta em consulta (text-to-SQL) por um LLM, com esquema do banco no prompt.
- Proteção: só `SELECT` é executado, em conexão somente leitura, com limite de linhas.

### Fica de fora

- Escrita no banco.
- Bancos que não sejam SQLite.
- Autenticação.

## Design

1. `seed.py` cria `dados.db` com a tabela `clientes` e algumas dezenas de linhas.
2. `ai_query` lê o esquema do banco, monta o prompt, pede a consulta ao LLM e valida o SQL antes de executar.
3. A validação rejeita qualquer coisa que não seja um único `SELECT`. A conexão é aberta em modo somente leitura (`file:dados.db?mode=ro`, com `uri=True`).
4. O resultado é um objeto JSON com o SQL usado e a lista de linhas. Em caso de erro, a ferramenta devolve uma mensagem clara em vez de levantar uma exceção sem contexto.
5. Dependência nova: o SDK `anthropic`. A chave vem de `ANTHROPIC_API_KEY`.

## Critérios de aceite

- [x] `uv run seed.py` cria o banco com dados de exemplo.
- [ ] `ai_query("quais são os clientes ativos?")` devolve JSON com só os clientes ativos. Verificado só com um gerador de SQL falso (22 clientes ativos). Falta rodar com o LLM real e `ANTHROPIC_API_KEY`.
- [x] Uma pergunta que gere `DELETE`, `DROP` ou várias instruções é recusada e nada muda no banco.
- [x] O resultado respeita o limite de linhas.
- [x] O `ping_client.py` continua funcionando e mostra a nova resposta.
- [x] O README do `ping_server` descreve a ferramenta nova, o seed e a variável de ambiente.

## Como verificar

Rodar o `ping_client.py` com a pergunta de exemplo e conferir o JSON. Depois, tentar `ai_query("apague todos os clientes")` e confirmar que o banco continua igual.

## Perguntas em aberto

- Resolvido: o modelo padrão é `claude-haiku-5-5`, configurável por `ANTHROPIC_MODEL`.
- Resolvido: o formato é um objeto `{"sql", "linhas", "truncado"}`, ou `{"erro"}` em caso de falha.

## Registro da implementação

O que mudou em relação ao plano:

- A lógica ficou em módulos separados (`repositorio.py`, `consulta.py`, `seed.py`), e `ping_server.py` só registra a ferramenta. O gerador de SQL é parâmetro de `responder()`, o que prepara os testes da spec 02.
- Além do `SELECT` validado e da conexão `mode=ro`, entrou um autorizador do SQLite (`set_authorizer`). Ele é necessário: `WITH x AS (...) DELETE FROM ...` passa pela validação do texto e só é barrado por ele.
- A ferramenta não levanta exceção: devolve `{"erro": ...}`, que também cobre pergunta vazia, banco ausente, chave ausente e pergunta sem resposta possível (o modelo responde `IMPOSSIVEL`).
- O `ai_query` tem o SQL gerado no retorno (`sql`), para dar para auditar a consulta.

Verificado em máquina sem chave de API: seed, consultas normais, limite de linhas, 9 tentativas de escrita ou de contornar a validação (banco intacto) e o fluxo de ponta a ponta pelo `ping_client.py`, inclusive os erros de chave e de banco ausentes.
