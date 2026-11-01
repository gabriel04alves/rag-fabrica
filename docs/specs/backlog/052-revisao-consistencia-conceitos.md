# SPEC-052: Revisão de consistência dos conceitos do TCC

- **Status:** Rascunho
- **Tipo:** docs
- **Requisitos:** — (entrega só de documentação; toca a coluna "CBB (KM)" do RF11, RF13, RF16 e RF17 e a leitura do RF08)
- **CBBs (KM):** —; objetivo: coerência do método (rastreio CBB do KM → requisito → funcionalidade → métrica) e do constructo (taxonomia de classes de ativo) antes do Cap. 4 e da rodada
- **ADRs relacionados:** ADR-0015, ADR-0022, ADR-0025, ADR-0026, ADR-0028, ADR-0030; ADR-0006, ADR-0013 e ADR-0031 (uso de IA)
- **Depende de:** o guia [`docs/memoria/conceitos.md`](../../memoria/conceitos.md) (2026-10-31); `pendência: Definição de KM B4`; `pendência: Classe Processo (A4) sem categoria de pergunta`
- **Marco:** Avaliação (cerca de 2026-11-08), antes do realinhamento da SPEC-012 e da escrita do Cap. 4
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Conferir todo o projeto contra o guia canônico de conceitos e deixar um relatório classificado de cada violação (Parte A); depois, aplicar só as correções do tipo "Corrigir" que o Gabriel aprovar nos documentos vivos (Parte B). Serve ao Gabriel e ao orientador: a banca não acha no repositório um conceito que contradiz o texto do TCC.

## Contexto

Em 2026-10-31, o guia de consolidação de conceitos corrigiu a correspondência KAM → KM (não é 1:1: KAM B2 → KM A4; KAM C3 e C4 sem equivalente), trocou "implementa" por "instrumenta, apoia ou dá insumo", deu nome às classes de ativo e fixou o papel de cada condição da avaliação. Na mesma sessão, o guia foi disseminado em:

| Onde | O que mudou |
| --- | --- |
| `docs/memoria/conceitos.md` | Cópia versionada do guia, com nota de origem |
| `AGENTS.md` | Item 4 da leitura inicial, seção "Conceitos do TCC", linha da skill e linha em "Quando escrever o quê" |
| `docs/README.md`, `docs/memoria/README.md` | O guia como nível 0 da hierarquia de verdade, para conceitos |
| Skill `tcc-rag-fabrica` (`SKILL.md` e todas as `references/`) | Correspondência corrigida, relação de cada CBB, classes pelo nome, condições da avaliação, ameaças à validade, conferência por `grep` |
| `docs/memoria/glossario.md` | Termos canônicos (ativo, chunk, classe, CBB, instrumentar, Base, modo simples, condições) e classes pelo nome |
| `docs/memoria/pendencias.md` | Seção "Conceitos do TCC" com os itens **[ABERTO]** do guia |

Esta spec confere o resto e confirma o que foi disseminado. O protocolo é o da seção 9 do guia.

## Fora do escopo

- Mudar o status de ADR ou mover spec de pasta: só o Gabriel e os commands fazem isso (guia, seção 7).
- Decidir qualquer item **[ABERTO]** ou "Decidir com Gabriel/orientador" (classe Processo, definição de KM B4, revisão do IT-CMF, Moura et al., golden, calibração, uso de IA, SPEC-041): só apontar onde impacta.
- Reescrever specs finalizadas e abandonadas, `docs/contexto/`, migrações aplicadas, mensagens de commit e o livro em `temp/livro/`: só anotar como "Histórico".
- Editar o guia `docs/memoria/conceitos.md`: erros e lacunas do guia vão para o relatório (item 3 do fim) e para as pendências.
- Realinhar as métricas da SPEC-012 (fica na própria SPEC-012, depois da pendência de KM B4) e escrever o texto do TCC no Overleaf.
- Código: docstrings só se o relatório achar violação e o Gabriel aprovar; nenhuma mudança de comportamento.

## Pronto quando

- [ ] O relatório `docs/revisoes/052-consistencia-conceitos.md` existe, com uma tabela por arquivo no formato da seção 9.3 do guia (gravidade, `arquivo:linha`, trecho, regra violada, correção proposta, tipo), cobrindo os seis níveis de escopo da seção 9.1, na ordem.
- [ ] Cada busca mínima da seção 9.2 do guia aparece no relatório com o comando exato e a contagem de acertos, separando violações de falsos positivos (classe de ativo, histórico, explicação do erro).
- [ ] Cada uma das 23 inconsistências IC-01 a IC-23 tem situação registrada: corrigida (com o commit), aberta (com os arquivos), histórica ou fora do alcance do repositório (IC-21, se a memória citada for a do projeto no Claude, fora do Git).
- [ ] O relatório traz as três listas finais da seção 9.3: inconsistências novas, decisões **[ABERTO]** com os arquivos que cada uma bloqueia, e pontos em que o guia parece errado ou incompleto (ver "Desvios e notas").
- [ ] O Gabriel aprovou, item a item ou por grupo, as correções do tipo "Corrigir" da Parte B; as recusadas ficam no relatório com o motivo.
- [ ] As correções aprovadas estão aplicadas nos documentos vivos (níveis 1 a 4 da seção 9.1), e a conferência de `km-itcmf.md`, seção 5.5, e o `grep` de conceitos do `SKILL.md` acham só linhas históricas ou explicativas.
- [ ] Os itens "Decidir" novos estão em `docs/memoria/pendencias.md`, na seção "Conceitos do TCC".
- [ ] `docs/README.md` mapeia a pasta `revisoes/`; `git diff --check` limpo; `uv run pytest` e `uv run lint-imports` passam se algum `.py` mudou.

## Plano

Preenchido pelo `/plano`. Esboço:

1. **Parte A, relatório (sem editar nada):** rodar as buscas da seção 9.2 sobre o escopo da seção 9.1 e ler os trechos achados. Ordem: memória e skill e `AGENTS.md` (confirmar a disseminação de 2026-10-31); `docs/requisitos/`, `docs/arquitetura/` (em especial `rag-agentico.md`, `capacidade.md`, `visao-geral.md`), glossário e roadmap; os 31 ADRs, Propostos primeiro (0022, 0025, 0026, 0030); specs em `backlog/` e `ativas/` (004, 010, 011, 012, 031, 034, 035, 041, 048, 049, 051); texto do TCC, se o Gabriel passar os capítulos; por fim, as finalizadas, as abandonadas e o livro, só anotando.
2. **Classificar** cada achado por gravidade (Alta, Média, Baixa) e tipo (Corrigir, Decidir com Gabriel, Decidir com orientador, Histórico), e cruzar com IC-01 a IC-23.
3. **Ponderar com o Gabriel** as correções e as decisões, como no `/revisar`.
4. **Parte B:** aplicar as aprovadas, um commit por grupo de arquivos (requisitos, arquitetura, ADRs Propostos só no conteúdo, specs do backlog e ativas), e atualizar o relatório com o commit de cada uma.

## Tarefas

- [ ] Criar `docs/revisoes/` e o esqueleto do relatório; mapear a pasta em `docs/README.md`.
- [ ] Rodar as buscas mínimas da seção 9.2 e registrar comandos e contagens.
- [ ] Nível 1: memória, skill, `AGENTS.md`, `.claude/commands/`.
- [ ] Nível 2: `docs/requisitos/`, `docs/arquitetura/`, glossário, roadmap, `docs/processo/`.
- [ ] Nível 3: ADRs, Propostos primeiro.
- [ ] Nível 4: specs de `backlog/` e `ativas/`, e `docs/specs/template.md`.
- [ ] Nível 5: texto do TCC, se disponível; se não, registrar a ausência.
- [ ] Nível 6: finalizadas, abandonadas e o livro (`temp/livro/`), só anotando.
- [ ] Situação de IC-01 a IC-23 e as três listas finais.
- [ ] Ponderação com o Gabriel.
- [ ] Parte B: correções aprovadas, um commit por grupo.
- [ ] Pendências novas e fechamento da memória (`estado.md`).

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

**Pontos em que o guia parece errado ou incompleto,** achados na disseminação de 2026-10-31. Entram no relatório (item 3 do fim) para o Gabriel decidir; o guia não foi alterado:

1. **Votos em dois lugares.** A seção 2.3 põe os votos no insumo de KM B6; a seção 6.3 põe a taxa de votos positivos no KM B5. Uma das duas precisa mudar.
2. **KM B1 com duas relações.** A seção 2.3 traz o B1 como diagnóstico e também como destino do insumo ("B6 (+ insumo para B1)"). Parece intencional (diagnosticado, com dados do painel), mas a frase-modelo da seção 2.4 só diz "diagnosticados".
3. **Moura et al. (2021).** O guia marca como aberto qual capacidade o artigo usou; a skill (`km-itcmf.md`, seção 1) registra que avaliou a BPM, com a edição de 2016. Se o registro da skill estiver certo, o item fecha e o parágrafo de continuidade da seção 2.4 muda de motivo.
4. **Hierarquia de fontes.** O nível 2 do guia põe ADR Aceito e specs de backlog no mesmo nível; `docs/README.md` ordena ADR aceito > requisitos e arquitetura > spec ativa. A disseminação manteve a ordem do `docs/README.md` abaixo do guia.
5. **IC-21.** A "memória do projeto (IA)" com o recorte em códigos da KAM não está no repositório. Se for a memória de um projeto no Claude, a correção é manual, pelo Gabriel.
6. **RF11 e o KM A4.** A seção 2.3 lista no A4 "perfis, modelos, embedder, Compose" e no B3 a permissão por projeto, mas não diz onde ficam o login e os papéis (RF11). A skill manteve o RF11 no A4 e a permissão também no B3.
