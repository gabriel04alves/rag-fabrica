# SPEC-009: Entrega com Docker Compose

- **Status:** Rascunho
- **Tipo:** chore
- **Requisitos:** RNF07
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0012
- **Depende de:** SPEC-002
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

App e worker sobem numa máquina limpa com um comando, com volumes para ChromaDB, SQLite e a camada bruta. É a forma de entrega do artefato ao orientador e à banca.

## Fora do escopo

- HTTPS e endereço público (SPEC-014).
- Infraestrutura de nuvem própria (fora do escopo dos requisitos).

## Pronto quando

- [ ] `docker compose up` sobe o app e o worker numa máquina sem Python instalado, a partir do repositório e de um `.env` (RNF07; passo manual descrito na Verificação).
- [ ] ChromaDB, SQLite e a camada bruta ficam em volumes e sobrevivem a `docker compose down` seguido de `up` (passo manual).
- [ ] O `.env` não entra na imagem; as chaves chegam só em tempo de execução (RNF05, conferido na inspeção da imagem).
- [ ] App e worker usam o mesmo lock do uv e Python 3.13 (RNF08).
- [ ] Um `.env.example` sem valores lista as variáveis necessárias, e o README explica como subir.
- [ ] O CI continua verde.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Dockerfile com uv e Python 3.13
- [ ] `compose.yaml` com app, worker e volumes
- [ ] `.env.example` e instruções no README

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
