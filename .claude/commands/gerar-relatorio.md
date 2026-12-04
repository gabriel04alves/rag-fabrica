---
description: Explora o repositório inteiro e gera, ou complementa, o relatório de desenvolvimento completo em temp/relatorio-DDMMAAAA.md
argument-hint: "[foco ou seção a aprofundar, opcional]"
allowed-tools: Bash(date:*), Bash(ls:*), Bash(cp:*), Bash(wc:*), Bash(find:*), Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git tag:*), Bash(git show:*), Bash(git rev-parse:*), Bash(git rev-list:*), Bash(git merge-base:*), Bash(git shortlog:*), Bash(git diff:*), Bash(uv run lint-imports:*), Read, Write, Edit, Agent
disable-model-invocation: true
---

# /gerar-relatorio

Gere o relatório de desenvolvimento do projeto. Foco pedido (vazio = relatório inteiro): $ARGUMENTS

Este command é sob demanda e não faz parte do fluxo de entrega. Ele só lê o repositório e escreve em `temp/`, que o `.gitignore` já exclui. Não commite, não faça push, não mude de branch e não edite nada fora de `temp/`.

## Contexto

- Data de hoje (DDMMAAAA): !`date +%d%m%Y`
- Data de hoje (ISO): !`date +%F`
- Branch atual: !`git branch --show-current`
- HEAD: !`git rev-parse --short HEAD`
- Mudanças locais: !`git status --short`
- Commits na branch: !`git rev-list --count HEAD`
- Tags: !`git tag --sort=creatordate`
- Conteúdo de `temp/`: !`ls temp`

## 1. Decida o modo

O arquivo de saída é `temp/relatorio-DDMMAAAA.md`, com a data de hoje.

1. Liste em `temp/` os arquivos `relatorio-DDMMAAAA.md`. Ordene pela data do **nome** (ano, mês, dia), nunca pela data de modificação.
2. Escolha o modo:

| Situação | Modo | O que fazer |
| --- | --- | --- |
| Nenhum relatório em `temp/` | **Do zero** | Escreva o relatório inteiro (seções 3 a 5). |
| Há relatório de dia anterior | **Complemento** | Copie o mais recente para `relatorio-<hoje>.md` com `cp` e complemente a cópia (seção 6). O anterior fica intacto. |
| `relatorio-<hoje>.md` já existe | **Complemento no mesmo dia** | Complemente esse arquivo no lugar, sem copiar. |

3. Em complemento, leia o relatório base **inteiro** antes de explorar. Ele diz o que já está coberto. O cabeçalho dele traz o **commit base**. Se o cabeçalho não tiver o commit base, ou o commit não existir mais (`git rev-parse --verify <hash>`), use a data do relatório como limite com `git log --since`, e avise isso no registro de atualizações.
4. Diga ao humano, em uma linha, o modo escolhido e o arquivo-base, e siga sem esperar resposta.

## 2. Como explorar

Siga a ordem de leitura do `AGENTS.md`, com este acréscimo: para o histórico, leia também `docs/contexto/` quando precisar da intenção de uma decisão antiga. Só leia, nunca edite.

### `docs/memoria/` é o núcleo do histórico

`docs/memoria/` é a fonte central do histórico do projeto e reúne as informações mais importantes sobre ele. Leia **todos** os arquivos dela, por inteiro, antes de qualquer outra coisa:

| Arquivo | O que traz para o relatório |
| --- | --- |
| `README.md` | O mapa da pasta e a regra de uso de cada arquivo. |
| `estado.md` | A fase atual, o trabalho em andamento e o diário de sessões, que é a melhor trilha do que foi feito e quando. |
| `pendencias.md` | As decisões abertas e quem decide cada uma. |
| `conceitos.md` | O guia canônico de conceitos do TCC. |
| `aprendizados.md` | As armadilhas de biblioteca, API e ambiente que o projeto encontrou. |
| `glossario.md` | O vocabulário do domínio. |

Use a memória como espinha da linha do tempo (3.2) e da história por entrega (3.3), e confirme cada fato com o git e com o código. Se a memória e o git divergem, registre as duas versões na seção 3.12.

### Cada módulo tem um README, e você deve lê-los todos

Cada pacote e subpacote de `src/rag_fabrica/` tem um `README.md` que descreve o que ele é, o que contém e como se encaixa nos vizinhos. Há também READMEs em `docker/`, `tests/arquitetura/`, `docs/` e nas subpastas de `docs/` e na raiz. **Leia todos antes de escrever a seção 3.6**, sem pular nenhum, e use o texto deles como base da descrição de cada módulo.

Liste-os com `find . -name 'README*'`, **excluindo**: `dados/` (é o corpus ingerido, não documentação do projeto), `temp/`, `.pytest_cache/`, `.venv/`, `.agents/` e `.claude/skills/*/assets/` (modelos de skill). Se achar um módulo (pasta com código Python) sem README, registre isso na seção 3.12 e descreva-o pelo código.

Se o README e o código divergem, vale o código; registre a divergência na seção 3.12.

### Fontes, da mais confiável para a menos

1. **O código** em `src/rag_fabrica/`, `scripts/`, `tests/`, `docker/`, `Procfile` e `pyproject.toml`. Descreva o que o código faz, não o que a doc diz que ele faz. Se os dois divergem, registre a divergência na seção 3.12.
2. **O git**: `git log --format='%h %ad %an %s' --date=short` (sem e-mail), `git tag`, merges de PR (`git log --merges`), `git show --stat`. Não use `%ae` nem `%ce`.
3. **Os documentos vivos**: `docs/memoria/` (acima), `docs/specs/` (todas as quatro pastas), `docs/adr/`, `docs/arquitetura/`, `docs/requisitos/`, `docs/processo/`, `docs/testes-manuais/` e os READMEs de cada módulo.
4. **O ferramental de agente**: `AGENTS.md`, `.claude/commands/`, `.claude/skills/` (cada `SKILL.md` e a pasta `references/` da `tcc-rag-fabrica`) e os ADRs 0006, 0013, 0014 e 0031. Não leia `.claude/settings.local.json` nem `.env`.

Para não estourar o contexto, delegue levantamentos independentes a subagentes em paralelo, por exemplo um por pacote (`dominio`, `portas`, `aplicacao`, `adaptadores`, `app`, `cli` com `composicao`), um para o git e um para `docs/`. Cada subagente de pacote **lê todos os READMEs do seu pacote** e devolve o texto relevante mais uma lista objetiva com arquivo:linha. Quem escreve o relatório continua responsável por ler os READMEs que sustentam a seção 3.6. Confira por amostragem o que voltar: abra pelo menos um arquivo por pacote antes de afirmar.

Se o relatório for um complemento, explore só o que mudou desde o commit base (`git diff --stat <base>..HEAD`, `git log <base>..HEAD`), mas releia os módulos tocados por esse intervalo.

Rode `uv run lint-imports` para registrar o estado das fronteiras. Se existir `scripts/medir_arquitetura.py`, leia o cabeçalho dele antes: só execute se ele não escrever fora de `temp/`. Registre a saída real, resumida. Não rode `pytest` aqui (é papel do `/verificar`), a não ser que o humano peça.

## 3. Conteúdo do relatório

Escreva em português. Cada afirmação vem de um arquivo, commit, spec ou ADR citado no texto (`caminho:linha`, `SPEC-NNN`, `ADR-NNNN`, hash curto). Não invente: o que não achou fica como "não encontrado" ou "a confirmar".

**A extensão não importa; importa ser completo e organizado.** O relatório pode ter milhares de linhas. Não resuma o que pode ser dito por inteiro, e não corte uma seção para economizar espaço. Em compensação, mantenha a ordem das seções, use títulos hierárquicos, um sumário com links no início, tabelas onde houver comparação e frases curtas, para o leitor achar qualquer assunto.

**Copiar é permitido.** Pode copiar trechos inteiros de READMEs, specs, ADRs, arquivos de `docs/memoria/` e outras documentações do repositório, em vez de parafrasear. Faça assim:
- cole o trecho em citação (`>`), com a fonte logo abaixo (`Fonte: caminho`);
- cole inteiro o que for decisivo (a definição de um módulo, o contexto e a decisão de um ADR, o "Pronto quando" de uma spec, o diário de uma sessão relevante) e costure o resto com texto seu;
- não cole o mesmo trecho duas vezes: na segunda, remeta à seção onde ele já está;
- mantenha a regra de segurança da seção 5 sobre segredos e e-mails mesmo dentro do trecho copiado.

Estrutura, nesta ordem:

**Cabeçalho**
- Título, data (ISO), branch, **commit base** (hash completo do HEAD analisado), modo (do zero ou complemento), relatório anterior (nome ou "nenhum").

**3.1 Resumo executivo.** O que é o projeto, em que fase está, números (commits, PRs mesclados, tags, specs por pasta, ADRs por status, módulos, testes) e os três ou quatro fatos mais importantes.

**3.2 Linha do tempo.** Do primeiro commit ao HEAD: marcos, tags e releases, com data e o que fechou cada um. Uma tabela Data | Marco | O que mudou | Referência. Agrupe por fase e explique as viradas (troca de embedder, entrada do modo multiagente, KM no lugar da KAM, implantação no Fabroku etc.), sem se limitar a esses exemplos.

**3.3 Histórico por entrega.** Uma subseção por spec, de todas as pastas, em ordem cronológica: ID e título, estado (backlog, ativa, finalizada, abandonada), branch e PR, datas, o que entregou ou por que foi abandonada, ADRs e requisitos (RF/RNF) ligados, arquivos principais criados. Hotfixes entram aqui também.

**3.4 Decisões (ADRs).** Tabela ADR | Título | Status | Substitui ou é substituído por | Efeito no código. Destaque as lacunas de numeração e os ADRs Propostos que ainda aguardam o humano.

**3.5 Arquitetura.** Camadas e fronteiras (`dominio`, `portas`, `aplicacao`, `adaptadores`, `cli`, `app`, `composicao`), os contratos do import-linter e o estado atual deles, as regras invioláveis do `AGENTS.md` e onde cada uma é imposta no código. Inclua um diagrama Mermaid das dependências entre camadas.

**3.6 Módulos e classes principais.** Um bloco por pacote e subpacote, cobrindo o código inteiro de `src/rag_fabrica/`:
- o README do módulo: copie o trecho que o define (o que é, o que contém, regras de fronteira) em citação com a fonte e acrescente o que o README não diz;
- tabela Arquivo | Classes e funções públicas | Papel, com `arquivo:linha`;
- entidades (dataclasses), portas (`Protocol`), casos de uso, adaptadores e quem implementa cada porta;
- dependências relevantes entre módulos.

Cubra, no mínimo: entidades de cada contexto de `dominio/`; todas as portas; todos os casos de uso de `aplicacao/` (ingestão, resposta, chat, gestão, contas, perfil); cada adaptador (SQLite e suas migrações, GitHub, Chroma, embedders, geradores e provedores, documentos, sistema); composição (`settings.py`, fábricas); CLIs (`rag-worker`, avaliação); e a interface Streamlit (páginas, componentes, formatadores, login).

**3.7 Fluxos de ponta a ponta.** Ingestão (da fila `jobs` ao Chroma), resposta (da pergunta à citação ou abstenção), avaliação (do golden ao RAGAS) e login e papéis. Para cada um, a sequência de chamadas entre módulos reais, com diagrama Mermaid quando ajudar.

**3.8 Modo multiagente.** Os agentes do **produto**: papéis (orquestrador, especialistas, compositor, verificador e os demais que existirem no código), prompts, teto de chamadas ao LLM, cadeia de modelos por papel, regras de citação (`[n]` e `[geral]`) e onde cada uma é imposta. Descreva só o que está no código e marque o que é apenas ADR Proposto.

**3.9 Dados.** Tabelas e migrações do SQLite, coleções do Chroma, camada bruta em disco, taxonomia de classes (Código, Documentação, Decisão, Processo, Autoria) e como o código a reflete.

**3.10 Ferramental de desenvolvimento com agentes.** O processo SDD, o `AGENTS.md`, cada command de `.claude/commands/` (etapa, argumentos, o que faz), cada skill de `.claude/skills/` (propósito, se é genérica ou do projeto, ajuste neste projeto) e o apoio do Codex (ADR-0031). Agentes de desenvolvimento ficam aqui; não os misture com os agentes do produto da seção 3.8.

**3.11 Qualidade, entrega e operação.** Estrutura de `tests/` (por camada, marcadores, o que roda sem rede), guardas de arquitetura e catraca, `scripts/`, CI, Docker Compose, `Procfile` e Fabroku, GitFlow e releases.

**3.12 Divergências e pendências.** (a) divergências entre código, specs, ADRs e docs que você encontrou, cada uma com os dois lados citados; (b) itens abertos de `docs/memoria/pendencias.md` e o que cada um impacta; (c) dívidas técnicas visíveis (exceções da catraca, TODOs, módulos grandes). Aponte, não decida.

**3.13 Registro de atualizações.** Tabela Data | Modo | Commit base anterior | Commit base novo | Resumo do que entrou. Uma linha por execução deste command.

## 4. Regras de escrita do TCC

O relatório descreve o desenvolvimento, mas toca o vocabulário do TCC. Aplique o guia `docs/memoria/conceitos.md`, que manda em caso de dúvida:

- O artefato **instrumenta**, não implementa, CBB. Nunca escreva "CBB implementado".
- Use o prefixo: "KM B5", "KAM C4". Os documentos vivos e o código usam o KM (ADR-0030); specs finalizadas, ADRs anteriores e migrações citam a KAM, e o relatório deve respeitar o que cada fonte diz, sem converter por conta própria.
- Não afirme mudança de nível de maturidade da Fábrica.
- Não decida item [ABERTO]; aponte onde ele impacta.

## 5. Segurança e privacidade

- Nada de chaves, tokens, senhas, conteúdo de `.env` ou de `settings.local.json`. Cite só o **nome** das variáveis de configuração.
- Nada de e-mail ou dado pessoal. Autoria pelo handle do GitHub ou pelo nome que aparece no git, nunca pelo e-mail.
- Trecho de **código** não se copia em bloco: cite `arquivo:linha` e descreva. A liberdade de copiar da seção 3 vale para documentação (READMEs, markdowns, specs, ADRs), não para código-fonte.

## 6. Como complementar

Vale quando o modo é complemento.

- **Preserve.** Não apague nem reescreva o conteúdo existente. O relatório novo contém o anterior por inteiro mais o que mudou.
- **Acrescente no lugar certo.** Em cada seção 3.x, ao fim, abra `#### Complemento AAAA-MM-DD` com só o que é novo desde o commit base: specs, ADRs, módulos, classes, fluxos, commands e skills novos ou alterados, e a linha do tempo estendida. Seção sem novidade recebe "Sem mudanças neste período." para mostrar que foi conferida.
- **Corrija sem apagar.** Se algo do texto antigo deixou de valer (módulo removido, ADR substituído, spec que mudou de pasta), não edite o trecho original: registre dentro do complemento "Correção: <o que mudou>, antes <citação curta>, agora <fato novo com referência>".
- **Atualize o cabeçalho.** Troque o commit base e a data pelos de hoje e inclua "Complementa: relatorio-DDMMAAAA.md". Atualize os números da seção 3.1 e deixe uma frase dizendo o que mudou neles.
- **Registre.** Acrescente a linha da execução na seção 3.13.
- Se não houver nenhum commit novo desde o commit base e nenhuma mudança local relevante, não crie arquivo novo: diga isso ao humano e pare.

## 7. Escreva e confira

1. Escreva o arquivo com `Write` (do zero) ou `Edit` (complemento). O relatório será grande: crie primeiro o esqueleto com o sumário e todas as seções, e preencha uma por vez com `Edit`, sem tentar escrever tudo de uma vez.
2. Confira antes de terminar:
   - o nome é exatamente `temp/relatorio-DDMMAAAA.md` com a data de hoje;
   - todas as seções 3.1 a 3.13 existem;
   - todo pacote de `src/rag_fabrica/` aparece na seção 3.6 (compare com `find src/rag_fabrica -name '*.py'`);
   - todo `README.md` da lista da seção 2 foi lido, e o conteúdo de cada um de `src/rag_fabrica/` aparece na seção 3.6 (compare com `find src/rag_fabrica -name 'README.md'`);
   - cada arquivo de `docs/memoria/` foi lido e alimenta as seções 3.2, 3.3 e 3.12;
   - o relatório tem sumário com links e a ordem das seções 3.1 a 3.13;
   - toda spec das quatro pastas de `docs/specs/` e todo ADR de `docs/adr/` aparecem;
   - os diagramas Mermaid têm sintaxe fechada;
   - não há e-mail, chave ou token (releia o arquivo procurando `@` e `key`).
3. Rode `git status --short` e confirme que nada mudou fora de `temp/`.

## 8. Termine

Responda ao humano com: o caminho do arquivo, o modo (do zero ou complemento e de qual base), o tamanho (linhas), o commit base, três ou quatro destaques do que o relatório revela e as divergências ou lacunas que ele não conseguiu fechar. Não cole o relatório na resposta. Pare aqui.
