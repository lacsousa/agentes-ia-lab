# 07. RAG simples como ferramenta MCP

- Status: Planejada
- Pasta: `rag_mcp/`
- Depende de: 03

## Objetivo

Implementar uma busca por similaridade sobre um conjunto de documentos e expô-la como ferramenta (e os documentos como resources) de um servidor MCP, para que qualquer agente use RAG sem saber como o índice funciona.

## Escopo

### Entra

- Um conjunto pequeno de documentos de exemplo em `docs/` (textos em Markdown).
- Divisão dos documentos em trechos, geração de embeddings e um índice local simples.
- A ferramenta `buscar_documentos(consulta: str, k: int = 3)` devolvendo os trechos mais próximos, com o arquivo de origem.
- Um comando para reconstruir o índice quando os documentos mudam.

### Fica de fora

- Banco vetorial externo ou serviço de nuvem.
- Reordenação (reranking) e busca híbrida.
- Documentos em PDF.

## Design

- O modelo de embeddings deve rodar localmente ou ser um serviço com chave configurada por variável de ambiente. Decidir na implementação, registrando a escolha na seção de perguntas em aberto.
- O índice fica em arquivo local (por exemplo, `.npy` ou SQLite) e entra no `.gitignore`.
- A ferramenta devolve JSON com `trecho`, `arquivo` e `pontuacao`, para o agente citar a origem.

## Critérios de aceite

- [ ] `uv run indexar.py` cria o índice a partir de `docs/`.
- [ ] `buscar_documentos("...")` devolve trechos relevantes de uma pergunta cuja resposta está nos documentos.
- [ ] Uma pergunta sem resposta nos documentos devolve pontuações baixas, e o README explica como interpretá-las.
- [ ] O agente da spec 04, apontado para este servidor, responde citando o arquivo de origem.
- [ ] O README descreve o fluxo: dividir, gerar embeddings, buscar, gerar a resposta.

## Como verificar

Fazer três perguntas cuja resposta está em documentos diferentes e conferir os trechos devolvidos.

## Perguntas em aberto

- Qual modelo de embeddings usar? Qual o tamanho dos trechos e a sobreposição entre eles?
