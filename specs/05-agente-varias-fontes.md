# 05. Agente com várias fontes

- Status: Planejada
- Pasta: `agente_multifonte/`
- Depende de: 03, 04

## Objetivo

Estender o agente da spec 04 para trabalhar com mais de um servidor MCP ao mesmo tempo e escolher, a cada pergunta, qual fonte usar.

## Escopo

### Entra

- Um segundo e um terceiro servidor MCP simples: um de arquivos (listar e ler arquivos de uma pasta permitida) e um de busca web ou de dados públicos.
- Um agente que conecta aos vários servidores, junta as ferramentas e trata colisões de nome (prefixo com o nome do servidor).
- Configuração dos servidores em um arquivo (JSON ou TOML) em vez de fixa no código.
- Perguntas que exigem combinar fontes, por exemplo "compare os clientes ativos com a lista do arquivo X".

### Fica de fora

- Servidores remotos com autenticação.
- Escolha automática de quais servidores carregar.

## Design

- O arquivo de configuração lista, para cada servidor, o nome e o comando para iniciá-lo.
- O agente guarda um mapa `nome_da_ferramenta -> servidor` para saber para onde enviar cada chamada.
- O servidor de arquivos só acessa uma pasta raiz configurada, e rejeita caminhos que saiam dela (`..`, links simbólicos).

## Critérios de aceite

- [ ] Adicionar um servidor novo exige só editar o arquivo de configuração.
- [ ] Ferramentas com o mesmo nome em servidores diferentes não colidem.
- [ ] O agente responde uma pergunta que usa duas fontes.
- [ ] O servidor de arquivos recusa caminhos fora da pasta permitida, com teste.
- [ ] O README descreve a configuração e como criar um servidor novo.

## Como verificar

Fazer uma pergunta que dependa de duas fontes e conferir as chamadas no terminal. Tentar ler `../../etc/hosts` pelo servidor de arquivos e confirmar a recusa.

## Perguntas em aberto

- A fonte web fica de fora para evitar dependência de rede nos testes, ou entra com um fake?
