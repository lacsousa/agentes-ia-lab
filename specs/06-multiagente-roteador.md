# 06. Multiagente com roteador

- Status: Planejada
- Pasta: `multiagente/`
- Depende de: 04

## Objetivo

Mostrar o padrão em que um agente roteador recebe a pergunta, decide qual agente especialista deve resolvê-la e devolve a resposta. Cada especialista tem instruções e ferramentas próprias.

## Escopo

### Entra

- Um agente roteador que classifica a pergunta e escolhe um especialista.
- Dois ou três especialistas, por exemplo: dados (usa o `ai_query`), redação (resume e reescreve textos) e cálculo.
- Um registro dos passos: quem recebeu, quem foi escolhido e por quê.
- Uma variante opcional em que dois agentes debatem uma resposta antes de entregá-la.

### Fica de fora

- Execução paralela de agentes.
- Memória de longo prazo entre sessões.

## Design

- Cada especialista é uma instância do loop da spec 04, com prompt de sistema e conjunto de ferramentas próprios.
- O roteador devolve uma saída estruturada (nome do especialista e justificativa curta). Se o nome não existir, o roteador responde ele mesmo.
- O registro de passos é exibido no terminal e gravado em arquivo `.jsonl` para consulta.

## Critérios de aceite

- [ ] Uma pergunta sobre clientes é roteada ao especialista de dados.
- [ ] Um pedido de resumo é roteado ao especialista de redação.
- [ ] Uma pergunta fora de todos os domínios recebe resposta do próprio roteador, sem erro.
- [ ] O registro mostra, para cada pergunta, o especialista escolhido e a justificativa.
- [ ] O README compara este padrão com um único agente com todas as ferramentas.

## Como verificar

Rodar um conjunto de perguntas de cada domínio e conferir no registro se o roteamento foi o esperado.

## Perguntas em aberto

- A variante de debate entra aqui ou vira uma spec própria? A skill `loop-debate-agentes` disponível no ambiente pode servir de referência.
