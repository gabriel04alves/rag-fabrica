# Documentação

Mapa da pasta `docs/`. Cada pasta tem um papel diferente, e o que muda com frequência fica separado do que é registro histórico.

| Pasta | O que guarda | Quem atualiza | Muda? |
| --- | --- | --- | --- |
| [`contexto/`](contexto/) | Documentos de origem: especificações, análises, atas, e-mails do orientador | Humano | Não. Cada arquivo é um retrato datado |
| [`identidade/`](identidade/) | Brand book e referências da identidade verbal e visual do produto | Humano e agente | Sim, conforme a identidade evolui |
| [`arquitetura/`](arquitetura/) | Visão atual da arquitetura: contêineres, módulos, fluxos e regras | Humano e agente | Sim, acompanha o código |
| [`requisitos/`](requisitos/) | RFs e RNFs vigentes, com critério de aceite | Humano e agente | Sim, só com decisão registrada |
| [`adr/`](adr/) | Decisões de arquitetura, uma por arquivo, numeradas | Humano e agente | Só o status; a decisão nova vira outro ADR |
| [`specs/`](specs/) | Specs do SDD: uma por entrega, com "pronto quando", em `backlog/`, `ativas/`, `finalizadas/` e `abandonadas/`, mais o roadmap | Humano e agente, pelos commands | Sim, até a entrega fechar |
| [`processo/`](processo/) | Como o trabalho anda: GitFlow e fluxo de entrega com os commands | Humano e agente | Só com decisão registrada (ADR-0014) |
| [`capturas/`](capturas/) | Capturas de tela das entregas de interface, antes e depois, por spec (`capturas/NNN/`), para o texto do TCC | Agente, na entrega | Não. Cada pasta é um retrato da entrega |
| [`testes-manuais/`](testes-manuais/) | Passos manuais de verificação adiados pelo humano, um arquivo por spec, com o índice dos pendentes | Agente, no `/verificar`; humano, ao executar | Sim, até cada passo ser feito |
| [`memoria/`](memoria/) | Memória de trabalho: estado atual, pendências, aprendizados, glossário | Agente, revisado pelo humano | Sim, a cada sessão |

## Ordem de leitura para quem chega

1. [`memoria/estado.md`](memoria/estado.md): onde o projeto está agora. Para escrever sobre o TCC, leia também [`memoria/conceitos.md`](memoria/conceitos.md).
2. [`arquitetura/visao-geral.md`](arquitetura/visao-geral.md): como o sistema se organiza. Depois, conforme o interesse: [`arquitetura/rag-agentico.md`](arquitetura/rag-agentico.md) (o RAG agêntico explicado), [`arquitetura/dados.md`](arquitetura/dados.md) (onde cada dado fica, para que serve e quem o usa), [`arquitetura/capacidade.md`](arquitetura/capacidade.md) (tamanho, memória e custo) e [`processo/operacao-servidor.md`](processo/operacao-servidor.md) (subir e operar no servidor).
3. [`requisitos/funcionais.md`](requisitos/funcionais.md) e [`requisitos/nao-funcionais.md`](requisitos/nao-funcionais.md).
4. [`adr/README.md`](adr/README.md): o índice das decisões.
5. A spec ativa em [`specs/`](specs/), se houver.
6. [`processo/fluxo-de-entrega.md`](processo/fluxo-de-entrega.md), antes da primeira entrega.

## Hierarquia de verdade

Quando dois documentos discordam, vale nesta ordem:

0. Para conceitos do TCC (IT-CMF, KAM e KM, relação dos CBBs com o artefato, taxonomia, condições de avaliação, convenções de escrita), o guia [`memoria/conceitos.md`](memoria/conceitos.md), exceto no que ele marca como **[ABERTO]**. Ele não decide arquitetura nem código.
1. ADR aceito mais recente sobre o assunto.
2. Requisitos e arquitetura vigentes (`requisitos/`, `arquitetura/`).
3. Spec ativa, dentro do escopo dela.
4. Documentos de `contexto/`, que mostram a intenção original mas podem estar superados.

Uma discordância encontrada é registrada em [`memoria/pendencias.md`](memoria/pendencias.md) e resolvida com um ADR ou uma correção no documento vigente.
