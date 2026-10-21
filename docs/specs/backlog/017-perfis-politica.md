# SPEC-017: Perfis editáveis e política de resposta

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF09, RF10
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0001
- **Depende de:** SPEC-002, SPEC-006, SPEC-026
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin ajusta numa página a temperatura, o top-k e o limiar, e escreve a política de resposta, num perfil versionado. As regras fixas continuam no código.

## Fora do escopo

- Juiz do RAGAS na tela: ele é congelado na avaliação.
- Ajuste fino de modelos.
- Escolher provedores, modelos e a ordem de fallback (SPEC-026).
- Editar a chave de API pela tela.
- Rodar de novo a avaliação: se esta spec fechar depois dela, a diferença vai para as limitações.

## Pronto quando

- [ ] A página Admin › Configuração edita a temperatura, o top-k por collection e o limiar de abstenção.
- [ ] Mudar a temperatura cria a versão seguinte do perfil, e as consultas depois disso registram essa versão (RF09, teste).
- [ ] A tela mostra só se a chave existe no `.env`, nunca o valor (RNF05, teste).
- [ ] A política de resposta é um campo de texto versionado com o perfil e anexado às instruções do sistema depois das regras fixas (RF10, teste).
- [ ] Uma política que proíbe um tema faz o sistema recusar perguntas sobre ele (RF10; passo manual).
- [ ] Os casos de uso conferem o papel de admin no núcleo (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Página Admin › Configuração
- [ ] Política no perfil e no prompt

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
