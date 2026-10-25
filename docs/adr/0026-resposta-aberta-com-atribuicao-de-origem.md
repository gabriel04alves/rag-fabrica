# ADR-0026: Abrir a resposta para ensinar, com a origem de cada afirmação marcada

- **Status:** Proposto
- **Data:** 2026-10-25
- **Requisitos:** RF12, RF14, RF13, RNF06, RF19
- **Origem:** ajuste do humano no `/plano` da [SPEC-039](../specs/ativas/039-modo-multiagente.md), em 2026-10-25: "o ecossistema deveria ser mais aberto, em tom mais didático e com liberdade para ensinar o aluno", com o modelo dizendo "quando buscou do material e quando o conhecimento veio de fora ou do seu treinamento"

## Contexto

- Hoje a resposta é binária: ou responde só com o que os trechos dizem, com citação em toda afirmação (RF12), ou se abstém com uma frase fixa, sem chamar o LLM, quando nenhum trecho fica abaixo do limiar (RF14). O humano acha isso "preto no branco" para um público de bolsistas que está aprendendo.
- As duas regras ficam no código, não no perfil (`AGENTS.md`), e sustentam duas medidas da tese: a fidelidade do RAGAS, que julga a resposta contra os trechos, e o controle negativo B2 (configuração Cruzado), que espera abstenção.
- Uma resposta livre, que mistura conhecimento geral com fatos do projeto, quebraria as duas medidas e abriria espaço para o modelo inventar como o projeto funciona.
- O humano pediu, além disso, uma persona por usuário (aluno, didático e livre; professor, técnico), que virou a SPEC-040, e uma busca na internet, que virou a SPEC-041.

## Decisão

No modo multiagente, a resposta pode ensinar além do material, e cada afirmação diz de onde veio.

- **Marcas de origem:** `[n]` para o material da Fábrica recuperado pelos agentes, que vira link (RF12); `[geral]` para o conhecimento do modelo, que aparece no chat como o selo "conhecimento geral", sem link; `[web n]` reservada para a SPEC-041.
- **Fronteira:** afirmação sobre o projeto (o código, as decisões, as pessoas, a estrutura) exige `[n]`. `[geral]` só vale para conceito geral. O verificador trata a violação como erro.
- **Sem evidência no escopo:** a resposta diz que não achou nos repositórios, pode ensinar o conceito geral só com `[geral]` e sugere quem trabalhou perto (RF13). `abstencao` e a origem continuam no registro, como hoje: a abstenção passa a significar "sem evidência do projeto", e não "sem texto".
- **Estilo:** o compositor recebe um `Estilo` do domínio; o didático é o padrão. A SPEC-040 escolhe o estilo pela persona do usuário, definida pelo admin.
- **Registro:** `consultas.marcas_gerais` conta as marcas `[geral]` de cada resposta (C4, RNF03).
- **Modo simples:** não muda. Com `MODO_MULTIAGENTE` desligado, valem as regras de hoje.

## Alternativas consideradas

- **Manter a resposta binária:** preserva as medidas sem esforço, mas não atende ao pedido e ensina pouco.
- **Camada geral numa seção separada e rotulada:** mais fácil de filtrar na avaliação, mas a explicação fica partida do contexto do projeto. O humano preferiu a marca por afirmação.
- **Resposta livre, sem marca:** o que o humano descreveu como uma das pontas; quebra o RF12, o RF14, a fidelidade e o controle negativo.
- **Busca na internet para dar fonte ao conhecimento geral:** reduz a alucinação, mas traz vazamento de dados do projeto, injeção por páginas da web e perda de reprodutibilidade. Fica para a SPEC-041.

## Consequências

- O aluno aprende o conceito em volta e por onde continuar (arquivos, PRs e pessoas), o que reforça B2 e B4.
- O controle negativo e a taxa de abstenção continuam medidos pela marca `abstencao`.
- A fidelidade do RAGAS passa a ver frases sem fonte por desenho. A SPEC-011 decide se as frases com `[geral]` saem da resposta antes do juiz (pendência nova).
- O conhecimento geral de um modelo leve pode estar errado. O selo deixa claro que não é fonte da Fábrica, e `marcas_gerais` mede quanto da resposta veio de fora.
- As regras fixas do `AGENTS.md` (RF12 e RF14) mudam de texto para o modo multiagente, e a skill `tcc-rag-fabrica` acompanha.
- Como verificar: testes do compositor e do verificador com as marcas; teste de abstenção que ensina o geral sem fonte; o modo simples passa a suíte atual sem mudança.
