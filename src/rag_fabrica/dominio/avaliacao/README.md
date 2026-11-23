# `dominio/avaliacao`

O golden, a rodada e as métricas da avaliação, sem dependência de tecnologia (RF08, RF19, SPEC-057).

| Módulo | Responsabilidade |
| --- | --- |
| `golden.py` | Esquema do golden (`PerguntaGolden`, `AtivoReferencia`, `Categoria`, `Esperado`), leitura do JSONL com erro por linha e resolução do SHA curto por prefixo. |
| `catalogo.py` | O catálogo do índice para o validador (caminhos por ramo, issues, PRs, commits, períodos da linha do tempo, diretórios de autoria) e `conferir_golden`, que aponta o que falta. |
| `rodada.py` | `Configuracao` (Base, agêntico, sem A3, Cruzado), os escopos de cada pergunta com a troca do Cruzado, o `Congelamento` com as divergências e o `RegistroRodada` (RF19, RNF03). |
| `saida.py` | `Saida`, `TrechoGuardado` e `EtapaGuardada`: uma linha por tentativa, com a resposta bruta, os trechos por agente, o contexto fixo, as notas, o plano e as etapas; `ultimas` dá a última tentativa de cada par. |
| `referencias.py` | Se um trecho guardado acerta um ativo de referência, com as regras do recall (qualquer versão do caminho, período da linha do tempo, autoria do diretório), e os ativos distintos na ordem do registro. |
| `metricas.py` | As métricas sem juiz, das saídas guardadas: Recall@k, MRR e tamanho efetivo; abstenção correta por caso e por origem, com a abstenção nas respondíveis ao lado; latência média e p95, chamadas e tokens por papel. |
| `tratamento.py` | O que sai antes do juiz da fidelidade (frases com `[geral]`, bloco mermaid e notas fixas do núcleo) e quanto saiu de cada resposta. |
| `julgamento.py` | O que vai ao juiz (a resposta tratada e os contextos na fidelidade; a resposta inteira e a referência na correção factual), a chave do cache, e as médias com juiz, com e sem as abstenções. |
| `uso.py` | O relatório de uso do estudo naturalístico: consultas do chat por projeto, usuários distintos pelo pseudônimo, abstenção por origem, respostas avaliadas e votos positivos, sem texto (RNF04). |
