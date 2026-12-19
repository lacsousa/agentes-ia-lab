# 08. Avaliação de agentes

- Status: Planejada
- Pasta: `avaliacao_agentes/`
- Depende de: 04

## Objetivo

Medir se um agente acerta. Um conjunto fixo de perguntas com respostas esperadas é executado contra o agente, e o resultado vira um relatório comparável entre versões.

## Escopo

### Entra

- Um arquivo de casos de teste (JSONL ou YAML) com `pergunta`, `resposta_esperada` e, quando couber, a ferramenta que deveria ser chamada.
- Um executor que roda cada caso contra o agente da spec 04 e registra resposta, ferramentas chamadas, número de iterações, tempo e tokens.
- Dois tipos de verificação: determinística (a resposta contém um valor, a ferramenta certa foi chamada) e por LLM como juiz, para respostas em texto livre.
- Um relatório em Markdown ou CSV com taxa de acerto e a lista dos casos que falharam.

### Fica de fora

- Painel web.
- Geração automática de casos de teste.

## Design

- Os casos de dados usam o banco da spec 01 com o mesmo seed, para que as respostas esperadas sejam estáveis.
- O juiz LLM recebe pergunta, resposta esperada e resposta do agente, e devolve aprovado ou reprovado com uma justificativa curta. Usar um modelo diferente do agente quando possível.
- Cada execução grava um arquivo com data e versão do agente, para comparar rodadas.

## Critérios de aceite

- [ ] Há ao menos 15 casos, cobrindo perguntas que precisam de ferramenta, que não precisam e que não têm resposta.
- [ ] `uv run avaliar.py` roda todos os casos e gera o relatório.
- [ ] O relatório mostra a taxa de acerto, o custo em tokens e os casos que falharam.
- [ ] Duas execuções podem ser comparadas lado a lado.
- [ ] O README explica as limitações do juiz LLM.

## Como verificar

Rodar a avaliação, piorar o prompt do agente de propósito e confirmar que a taxa de acerto cai no relatório.

## Perguntas em aberto

- Como tratar a variação entre execuções do mesmo caso: rodar cada caso mais de uma vez e usar a média?
