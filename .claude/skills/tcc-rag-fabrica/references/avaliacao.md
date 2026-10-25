# Avaliação

Consolidado em 14/10/2026. Avaliação completa, aqui, não é comparar muitas técnicas: é a tabela CBB → métrica preenchida com números medidos, mais o resultado central e os controles de validade.

## Sumário

1. O que a avaliação precisa mostrar
2. Configurações
3. Métricas
4. Golden dataset
5. Juiz e reprodutibilidade
6. Avaliação com bolsistas
7. O que fica de fora

## 1. O que a avaliação precisa mostrar

1. O RAG responde melhor que o mesmo LLM sem contexto (correção factual contra a configuração Base).
2. Sem a classe A3, as perguntas de "por quê" pioram. Esse é o resultado central da tese.
3. O sistema não vaza contexto entre projetos e se abstém quando não há evidência (configuração Cruzado e perguntas sobre projeto inexistente).
4. Cada CBB implementado tem um número medido.

## 2. Configurações

| Configuração | Índice consultado | O que demonstra |
|---|---|---|
| Base | Nenhum: LLM puro | O chat genérico que o artefato precisa superar |
| RAG | Collections do projeto certo, todas as classes | O artefato (B2) |
| RAG sem A3 | Projeto certo, sem issues, PRs e mensagens de commit | O resultado central |
| Cruzado | Collections de outro projeto | Segregação (B3) e controle de assimetria de corpus |

- O controle cruzado não é opcional: sem ele, qualquer vantagem do RAG fica confundida com a assimetria entre os corpora.
- Na configuração Cruzado, a resposta certa é a abstenção.
- Todas passam pelo mesmo caso de uso `responder`, com histórico vazio. "RAG sem A3" é um filtro de classe nos metadados, não um índice separado.
- Cada configuração roda 3 vezes; reporte média e desvio, não só a média. São cerca de 600 respostas (50 perguntas × 4 configurações × 3 rodadas) e alguns milhares de chamadas do juiz.

## 3. Métricas

| Grupo | Métrica | Usa juiz? | Observação |
|---|---|---|---|
| Índice | Recall do HNSW contra o top-k exato por busca exaustiva | Não | Meta acima de 0,95. Separa navegação do índice de semântica |
| Recuperação | Recall@k e MRR no nível do ativo | Não | Calculados direto pelos ids de ativo do golden |
| Geração | Faithfulness e relevância da resposta (RAGAS) | Sim | Não existem para a Base, que não tem contexto |
| Correção | Correção factual contra a resposta de referência | Sim | É a métrica que permite comparar com a Base |
| Abstenção | Taxa de abstenção correta | Não, regra | Perguntas sobre projeto inexistente e toda a configuração Cruzado |
| C1 | Ativos capturados por classe e por repositório | Não | Descritiva |
| C2 | Acurácia da classificação numa amostra conferida à mão | Não | Descritiva |
| B4 | Cobertura de proveniência e acerto nas perguntas de autoria | Não | Descritiva |
| C4 | Classes recuperadas por tipo de pergunta, latência e tokens | Não | Mostra se as perguntas de "por quê" de fato buscam A3, o que liga a analítica de uso à tese |

Dois cuidados de interpretação:

- A relevância da resposta favorece o modelo genérico, que responde no tema mesmo quando inventa. Por isso a comparação com a Base usa correção factual.
- Recall do índice e recall da recuperação são coisas diferentes: o primeiro diz se o HNSW achou os vizinhos certos; o segundo, se os vizinhos certos respondem a pergunta. Reporte os dois separados.

## 4. Golden dataset

- **50 perguntas:** 12 de A1 (onde está), 12 de A2 (como fazer), 16 de A3 (por que foi assim), 5 de A5 (quem trabalhou) e 5 de abstenção (sobre projeto inexistente). A divisão por classe pode mudar conforme o resultado do levantamento (ver `contexto-academico.md`).
- **Distribuição:** nos três projetos escolhidos no levantamento. Trocar "3 repositórios" por "3 projetos" ainda é pendência.
- **Referências no nível do ativo:** caminho e intervalo de linhas, número da issue ou do PR, nome e página do documento. Nunca o id do chunk: qualquer mudança de chunking quebraria o gabarito.
- **Crescimento planejado:** 15 perguntas na semana de 12/10, 35 na de 19/10 e 50 na de 26/10.
- **Formato sugerido (JSONL, uma pergunta por linha):**

```json
{"id": "proj1-a3-004", "projeto": "proj1", "categoria": "A3", "pergunta": "Por que o projeto trocou o banco de dados?", "resposta_referencia": "…", "ativos_referencia": [{"tipo": "pr", "repositorio": "proj1-backend", "numero": 42}, {"tipo": "arquivo", "repositorio": "proj1-backend", "caminho": "src/db.py", "linhas": [10, 58]}]}
```

## 5. Juiz e reprodutibilidade

- **Juiz diferente do gerador,** congelado em modelo, prompt e temperatura, e documentado em apêndice. O gerador também é congelado na rodada.
- **RAGAS com versão fixada no lock:** as métricas mudam entre versões.
- **Modo avaliação (RF19):** índice congelado no SHA de cada repositório, versão do perfil fixa e sincronização pausada. O relatório lista SHAs, versão do perfil e versões de modelos e bibliotecas.
- **Guarde tudo:** respostas brutas, contextos recuperados e julgamentos de cada rodada, para recalcular métricas sem chamar o LLM de novo. Cache dos julgamentos por pergunta, resposta, contexto e versão do juiz evita pagar duas vezes pela mesma chamada.
- **HNSW congelado:** mesmos `M`, `ef_construction` e `ef_search` em todas as configurações.

## 6. Avaliação com bolsistas

Pendente com o orientador: depende de o comitê de ética dispensar a submissão (a Resolução CNS 510/2016 prevê hipóteses de dispensa), porque uma submissão leva de 30 a 90 dias e não cabe antes de meados de novembro.

- **Se entrar:** instrumento curto, de 5 a 8 itens em escala Likert (completude, confiança, esforço economizado); o feedback do RF17 vira dado de pesquisa; consentimento e id pseudônimo (RNF04); o RF11 vira Must e a hospedagem precisa de HTTPS (RNF10).
- **Se sair:** reescrever o objetivo específico 5 antes do Cap. 4.

## 7. O que fica de fora

- **Comparação de embeddings:** responde qual representação é melhor, não a pergunta de pesquisa, e dobraria a indexação.
- **Chunking AST × janela:** a escolha se justifica pela literatura, sem experimento próprio.
- **Busca híbrida (BM25 + vetorial):** bônus. Só entra se o núcleo fechar até 25/10, usando FTS5 no mesmo SQLite e sem refazer os embeddings.
- **Comparação com agentes autônomos:** descartada em definitivo. A ablação do modo multiagente (SPEC-037) compara modos do mesmo sistema, com o mesmo `responder` (RF19), e não é comparação com agentes.
- **Modo multiagente e as métricas:** a resposta aberta do modo multiagente marca o conhecimento do modelo com `[geral]` (ADR-0026). A SPEC-011 decide se essas frases saem antes do juiz da fidelidade; a taxa de abstenção continua medida pela marca `abstencao`, que vale nos dois modos.

Os resultados são descritivos, não inferenciais: a amostra é pequena e o objetivo é caracterizar, não provar causalidade.
