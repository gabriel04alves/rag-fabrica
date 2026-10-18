# ADR-0016: Restringir projetos por usuário, com atribuição do admin

- **Status:** Aceito (2026-10-18)
- **Data:** 2026-10-18
- **Requisitos:** RF01, RF06, RF11, RF13, RNF04
- **Origem:** pendência "Repositórios privados" (`memoria/pendencias.md`), decidida com o humano no `/plano 001`

## Contexto

A organização tem repositórios privados que nem todo membro vê. A recomendação anterior era ingerir só o que todos já veem e não construir permissão por projeto. O humano decidiu que o sistema deve poder restringir projetos por usuário. Isso muda o escopo do RF11 e o "Fora do escopo" das SPEC-002 e SPEC-014.

## Decisão

Cada projeto é **aberto** ou **restrito**. Um projeto aberto é visível para todo usuário ativo. Um projeto restrito é visível só para os usuários que o admin liga a ele.

- O cadastro é feito pelo admin, numa tabela usuário × projeto no SQLite e num campo de visibilidade em `projetos`.
- O admin vê todos os projetos.
- A permissão é conferida no núcleo, como o papel (RF11):
  - o seletor de escopo lista só os projetos permitidos;
  - o `responder` recusa um escopo que inclua um projeto não permitido;
  - "quem sabe sobre X" (RF13) considera só os projetos permitidos.
- Como há uma collection por repositório (ADR-0003), o filtro é a escolha das collections; não há filtro por chunk.
- Repositórios privados podem ser ingeridos. O token continua somente leitura (ADR-0011).
- A CLI de avaliação roda sem usuário, com todos os projetos do golden, pelo mesmo `responder` (RF19).
- Até o login existir (SPEC-014), o único usuário é o admin, e a regra não muda nada.

## Alternativas consideradas

- **Ingerir só o que todos veem:** simples, mas deixa de fora os repositórios privados.
- **Tudo restrito por padrão:** mais seguro, mas obriga o admin a liberar cada usuário em cada projeto, até os públicos.
- **Espelhar as permissões do GitHub:** exige o handle do GitHub de cada usuário (o login é Google) e consultas à API, com mais acoplamento e mais trabalho.

## Consequências

- Repositórios privados entram no índice sem expor o conteúdo a quem não deveria vê-lo.
- Uma entrega nova, depois da SPEC-014, no marco Complementos. O `/roadmap` cria a spec e tira "permissão por projeto" do "Fora do escopo" das SPEC-002 e SPEC-014.
- O `responder` recebe o escopo já resolvido em collections. A checagem fica num caso de uso antes dele, para a CLI de avaliação continuar igual ao app.
- Risco: um escopo montado fora do caso de uso pode vazar um projeto restrito. Um teste do núcleo deve cobrir a recusa.
- Para verificar: um usuário não ligado a um projeto restrito não o vê no seletor, e o núcleo recusa uma pergunta com esse escopo (teste).
