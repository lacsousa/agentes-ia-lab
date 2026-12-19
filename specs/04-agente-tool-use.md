# 04. Agente com loop de tool use

- Status: Planejada
- Pasta: `agente_tool_use/`
- Depende de: 01

## Objetivo

Construir o primeiro agente do laboratório: um cliente que usa a API da Anthropic, descobre as ferramentas de um servidor MCP, deixa o modelo decidir qual chamar e repete o ciclo até chegar a uma resposta final.

## Escopo

### Entra

- Um cliente MCP que sobe o `ping_server` por `stdio` e lista as ferramentas.
- Conversão do esquema das ferramentas MCP para o formato de ferramentas da API da Anthropic.
- O loop do agente: enviar a mensagem, executar as chamadas de ferramenta pedidas, devolver os resultados ao modelo e repetir até o modelo responder sem pedir ferramenta.
- Um chat no terminal que mantém o histórico da conversa.
- Limite de iterações, para o loop não rodar para sempre.

### Fica de fora

- Interface gráfica.
- Streaming da resposta.
- Mais de um servidor MCP (é a spec 05).

## Design

1. Ao iniciar, o agente conecta ao servidor e monta a lista de ferramentas.
2. A cada turno do usuário, chama o modelo com o histórico e as ferramentas.
3. Se a resposta pedir ferramentas, o agente chama cada uma no servidor MCP e anexa os resultados ao histórico.
4. O ciclo termina quando a resposta não pede mais ferramentas ou quando o limite de iterações é atingido.
5. Erros de ferramenta voltam ao modelo como resultado de erro, para ele se corrigir.
6. Modelo e chave configurados por variável de ambiente. A chave é `ANTHROPIC_API_KEY`.

## Critérios de aceite

- [ ] Perguntar "quais são os clientes ativos?" faz o agente chamar `ai_query` e responder com base no resultado.
- [ ] Uma pergunta que não precisa de ferramenta é respondida sem chamar nenhuma.
- [ ] O histórico persiste entre turnos: uma pergunta de seguimento ("e quantos são?") funciona.
- [ ] O limite de iterações interrompe o loop com uma mensagem clara.
- [ ] O terminal mostra quais ferramentas foram chamadas e com quais argumentos.
- [ ] O README explica o loop com um diagrama simples.

## Como verificar

Rodar o chat, fazer as perguntas dos critérios e conferir no terminal as chamadas de ferramenta exibidas. Forçar um erro de ferramenta e ver o modelo reagir.

## Perguntas em aberto

- Qual modelo usar como padrão? Um modelo menor basta para o laboratório.
- Mostrar o raciocínio intermediário do agente ou só as chamadas de ferramenta?
