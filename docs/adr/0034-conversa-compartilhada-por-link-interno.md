# ADR-0034: Compartilhar a conversa por link interno, só leitura e revogável

- **Status:** Proposto
- **Data:** 2026-11-22
- **Requisitos:** RF20, RF06, RF11, RF16, RNF04
- **Origem:** feedback dos usuários e roadmap de 2026-11-22 (opção A, escolhida pelo humano); [SPEC-056](../specs/ativas/056-compartilhamento-conversas.md)

## Contexto

Desde a SPEC-007, só o dono abre a conversa (`conversa_da_pessoa`). Os usuários pediram para compartilhar conversas entre si. O app tem projetos restritos e repositórios privados (ADR-0016), o log usa id pseudônimo (RNF04) e só o admin vê e-mails. A regra "só o dono abre" muda, e a nova precisa manter a permissão do projeto e não ligar uma pessoa à outra.

## Decisão

O dono compartilha a conversa por um link interno do app, que dá acesso só para leitura à conversa como estava no momento do compartilhamento.

- O token é aleatório (`secrets.token_urlsafe`), não sai de ids e é guardado só como SHA-256 na tabela `compartilhamentos`. Por isso o link aparece uma vez, na geração.
- Cada conversa tem no máximo um link ativo. Gerar outro revoga o anterior; o dono revoga a qualquer momento.
- O link guarda o id da última mensagem incluída: mensagens gravadas depois não aparecem.
- Quem abre precisa estar logado (a entrada de sempre) e ter permissão no projeto, conferida no núcleo a cada abertura, como no ADR-0016. Projeto removido, link revogado e token inválido mostram só uma mensagem.
- A vista não mostra o dono, os votos nem o depurador. A tabela não guarda e-mail, quem recebeu nem quantas vezes o link foi aberto. Abrir o link não grava em `consultas`.
- Quem recebe pode continuar numa conversa própria: uma conversa nova, com o escopo que segue no projeto e no índice e com o histórico copiado, sem a consulta de origem das respostas. As perguntas seguintes vão para `consultas` com o pseudônimo de quem pergunta.

## Alternativas consideradas

- **Compartilhar com pessoas escolhidas pelo e-mail, com lista "Compartilhadas comigo":** mostraria os e-mails a quem não é admin e ligaria o pseudônimo a um e-mail (RNF04).
- **Exportar em Markdown ou PDF:** tira o conteúdo do controle de acesso e da revogação.
- **Link público, sem login:** exporia repositórios privados e projetos restritos.
- **Token guardado em texto, para mostrar o link de novo:** mais cômodo, mas quem lê o banco reconstruiria todos os links.

## Consequências

- Complementa o ADR-0016: a permissão do projeto continua sendo a barreira, agora também para quem recebe o link.
- O `responder`, o índice e a avaliação não mudam (RF19).
- O login do Streamlit volta à raiz do app; quem abre o link sem estar logado precisa abri-lo de novo depois de entrar.
- A tabela nova entra na pendência "Retenção dos dados pessoais".
- Para verificar: testes dos casos de uso (dono, permissão, revogação, fotografia, nada em `consultas`) e o passo manual no navegador.
