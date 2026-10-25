# ADR-0022: Aceitar a classe A4 no upload de documentos

- **Status:** Proposto
- **Data:** 2026-10-21
- **Requisitos:** RF04, RF15
- **Origem:** `/plano` da [SPEC-016](../specs/ativas/016-documentos-upload.md), pendência "RF04" de [`pendencias.md`](../memoria/pendencias.md), decidida pelo humano

## Contexto

O RF04 deixa o admin enviar documentos técnicos e vinculá-los a projetos. A pendência perguntava se o upload aceita só documentação deliberada (classe A2) ou também atas e planos (classe A4). A recomendação era só A2, porque a classe A4 está fora do escopo como delimitação escrita: fica fora do repositório e tem custo de ingestão alto (skill `tcc-rag-fabrica`, `contexto-academico.md` e `decisoes.md`).

O `Enum` `ClasseAtivo` já tem `REUNIOES` (classe A4, ADR-0015), sem nenhum produtor.

## Decisão

No upload, o admin escolhe a classe do documento entre A2 (documentação) e A4 (atas e planos). Decidido pelo humano em 2026-10-21, contra a recomendação.

- A classe A4 só entra pelo upload deliberado do admin. O sistema não coleta atas, backlog nem planos de outras ferramentas (Drive, Trello, quadros de projeto); essa coleta continua fora do escopo.
- A classe vem do `Enum` único do domínio e fica no metadado de cada chunk, como nas outras classes (RF15).
- Os formatos e o resto do RF04 não mudam: PDF com camada de texto, DOCX e Markdown.

## Alternativas consideradas

- **Só A2 (a recomendação):** mantém a delimitação já escrita e não abre perguntas novas no golden. O humano preferiu aceitar atas e planos que a Fábrica já tem em arquivo, porque guardam decisões de projeto que não estão no GitHub.
- **A4 por coleta automática de outras ferramentas:** custo alto de integração e nenhuma ferramenta comum aos projetos. Continua fora.

## Consequências

- A delimitação da classe A4 no texto muda de "fora" para "só pelo upload do admin". O Cap. 3 e a skill `tcc-rag-fabrica` precisam acompanhar (pendência em `pendencias.md`).
- A classe A4 passa a poder aparecer no top-k e no painel de uso. Na avaliação (SPEC-010), o relatório declara as classes presentes em cada configuração, como já pede a pendência "Classes presentes em cada configuração", e os documentos vinculados aos projetos avaliados entram no índice congelado.
- O golden (SPEC-004) não é obrigado a ter perguntas da classe A4. Se houver documentos A4 nos projetos avaliados, a decisão de incluir perguntas sobre eles é do humano.
- Verificação: a página do projeto oferece só A2 e A4 no upload; o caso de uso recusa outra classe (teste da SPEC-016).
