# 03. Resources, prompts e transporte HTTP

- Status: Planejada
- Pasta: `ping_server/`
- Depende de: 01

## Objetivo

Mostrar que o MCP vai além de ferramentas. O servidor passa a expor também um **resource** (dado que o cliente lê) e um **prompt** (modelo de instrução reutilizável), e a rodar por **HTTP**, além do `stdio`.

## Escopo

### Entra

- Um resource com o esquema do banco (tabelas e colunas), útil para o cliente ou o agente entender os dados antes de perguntar.
- Um prompt reutilizável, por exemplo "analise este cliente", que recebe o identificador do cliente.
- Escolha do transporte por argumento de linha de comando ou variável de ambiente (`stdio` por padrão, `streamable-http` opcional).
- Um cliente que se conecta ao servidor HTTP já em execução, em processo separado.

### Fica de fora

- Autenticação e HTTPS.
- Implantação em servidor remoto.

## Design

- Os decoradores de resource e prompt da `MCPServer` na versão 2.x devem ser confirmados na documentação do pacote antes de implementar. Não presumir os nomes da API antiga.
- O README do `ping_server` já cita a troca para `streamable-http`. Esta spec torna essa troca uma opção de verdade, sem editar o código.
- No modo HTTP, o servidor escuta em uma porta local. O cliente HTTP lê a URL de uma variável de ambiente ou argumento.

## Critérios de aceite

- [ ] O cliente lista o resource e lê o esquema do banco.
- [ ] O cliente lista o prompt e o obtém com um argumento preenchido.
- [ ] O servidor sobe nos dois transportes, escolhidos sem editar o código.
- [ ] Um cliente em outro processo usa as ferramentas pelo HTTP.
- [ ] O README explica a diferença entre ferramenta, resource e prompt, e quando usar cada um.

## Como verificar

Subir o servidor em HTTP em um terminal e rodar o cliente em outro. Repetir em `stdio` e comparar o resultado.

## Perguntas em aberto

- O resource do esquema é estático ou lido do banco a cada chamada?
