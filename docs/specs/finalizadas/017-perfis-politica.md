# SPEC-017: Perfis editáveis e política de resposta

- **Status:** Concluída (2026-10-30)
- **Tipo:** feat
- **Requisitos:** RF09, RF10; toca RF11, RF12, RF14, RF18, RNF03, RNF05
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0001, ADR-0021, ADR-0026, ADR-0028
- **Depende de:** SPEC-002, SPEC-006, SPEC-026
- **Marco:** Complementos
- **Branch:** `feat/017-perfis-politica`
- **PR:** [#45](https://github.com/gabriel04alves/rag-fabrica/pull/45)

## Objetivo

O admin ajusta numa página a temperatura, o top-k e o limiar, e escreve a política de resposta, num perfil versionado. As regras fixas continuam no código. Uma pergunta sobre um tema que a política proíbe é recusada, e o registro marca a recusa como abstenção pela política.

## Fora do escopo

- Juiz do RAGAS na tela: ele é congelado na avaliação.
- Ajuste fino de modelos.
- Escolher provedores, modelos e a ordem de fallback (SPEC-026). A página mostra o modelo do perfil, sem editá-lo.
- Editar a chave de API pela tela.
- Rodar de novo a avaliação: se esta spec fechar depois dela, a diferença vai para as limitações.
- Histórico das versões do perfil na tela, com a diferença entre elas (sugestão abaixo).
- Política no orquestrador e nos especialistas: só quem escreve a resposta final a recebe (ver Plano).

## Pronto quando

- [x] A página Admin › Resposta edita a temperatura, o top-k por collection e o limiar de abstenção (teste com `AppTest`).
- [x] Mudar a temperatura cria a versão seguinte do perfil, e as consultas depois disso registram essa versão (RF09, teste).
- [x] A tela mostra só se a chave existe no `.env`, nunca o valor (RNF05, teste).
- [x] A política de resposta é um campo de texto versionado com o perfil e anexado às instruções do sistema depois das regras fixas, nos dois modos (RF10, teste).
- [x] Sem política, as instruções e o hash do comportamento ficam iguais aos de hoje (RNF03, teste).
- [x] A recusa pela política vira abstenção com origem `politica`, sem fontes (RF12, RF14, teste).
- [ ] Uma política que proíbe um tema faz o sistema recusar perguntas sobre ele, nos dois modos (RF10; passo manual em `docs/testes-manuais/017-perfis-politica.md`).
- [x] Os casos de uso conferem o papel de admin no núcleo (RF11, teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

Mudanças nos critérios: entraram o hash sem política, a origem da recusa e os dois modos. A política não pode ter cara de abstenção comum nem resposta sem citação (RF12), e o modo multiagente é o rumo do projeto.

## Plano

### Domínio e banco (RF09, RF10, RNF03)

- `dominio/perfil.py`: `ParametrosPerfil.politica: str = ""`, sem espaços nas pontas, até 2.000 caracteres (o texto entra em toda chamada final). As versões antigas leem `""`.
- Migração `022_politica_perfis.sql`: `ALTER TABLE perfis ADD COLUMN politica TEXT NOT NULL DEFAULT ''`. Os gatilhos da 008 continuam recusando `UPDATE` e `DELETE`.
- `adaptadores/sqlite`: `criar_versao` grava e `_perfil` lê a coluna.
- `dominio/modelos.py`: `OrigemAbstencao.POLITICA = "politica"`. A coluna `consultas.origem_abstencao` já é texto, sem migração. O Painel mostra a origem nova na coluna "Via" sem mudança.

### Prompt (RF10, RF12, RF14)

- `aplicacao/prompt.py`:
  - `MARCADOR_POLITICA = "FORA_DA_POLITICA"`, ao lado do `MARCADOR_ABSTENCAO`.
  - `MOLDURA_POLITICA`: texto fixo que diz que a política vem do admin, que as regras acima prevalecem sobre ela e que a pergunta sobre algo que ela proíbe recebe só a linha `FORA_DA_POLITICA` e uma frase. A política vai entre `<politica>` e `</politica>`, escapada.
  - `com_politica(instrucoes, politica) -> str`: devolve as instruções sem mudança quando a política é vazia; senão, as instruções, depois a moldura com a política.
  - `hash_comportamento(*instrucoes, politica)`: o hash de hoje sem política; com política, inclui a `MOLDURA_POLITICA`. O texto da política é identificado pela versão do perfil, que a consulta já grava.
- `aplicacao/simples.py`: `recusa_da_politica(texto) -> Resposta | None`, como `abstencao_do_modelo`: `abstencao=True`, `fontes=[]`, `origem_abstencao=POLITICA` e o texto fixo "Essa pergunta está fora da política de resposta definida para o sistema." mais a frase do modelo. Conferida antes do `SEM_EVIDENCIA`.

### Modo simples

- `EstrategiaSimples` gera com `com_politica(INSTRUCOES, perfil.parametros.politica)` e confere a recusa antes da abstenção e das fontes. O hash do registro passa a vir de `hash_comportamento`.
- A reescrita não recebe a política: ela não responde.

### Modo multiagente (ADR-0025, ADR-0026)

- A política vai só ao compositor e ao compositor sem evidência, que escrevem o que o usuário lê. O orquestrador, os especialistas, o verificador e a revalidação não a recebem: nenhum deles escreve a resposta final do zero, e o teto de 9 chamadas não muda.
- `compor` e `compor_sem_evidencia` recebem a política. Com o marcador na saída, o fluxo devolve `recusa_da_politica` antes do verificador, o que poupa a chamada dele. No caminho sem evidência, a recusa também troca o "ensinar o geral".
- `hash_multiagente(estilo, politica)` segue a mesma regra do simples.

Custo aceito: numa pergunta proibida com evidência, o plano e os especialistas rodam antes da recusa. Barrar no orquestrador exigiria outro formato de plano; fica como sugestão.

### Casos de uso (RF09, RF11, RNF05)

Em `aplicacao/perfil.py`:

- `VisaoConfiguracao`: versão, temperatura, top-k, limiar, política, modelo do perfil e os `ProvedorGeracao` (só se a chave existe).
- `ConfiguracaoResposta(perfis, provedores)(usuario) -> VisaoConfiguracao`, com `exigir_admin`.
- `DefinirConfiguracao(perfis, relogio)(usuario, temperatura, top_k, limiar, politica) -> Perfil`, com `exigir_admin`. Parte da versão ativa com `replace`, para manter o modelo e o mapa da SPEC-026. Recusa os parâmetros iguais aos da ativa e a política com segredo (`contem_segredo`, RF18): o texto vai a todo prompt e fica no banco.
- `CriarVersaoPerfil` fica como está. Os dois casos novos entram em `composicao.py` e em `tests/app/servicos.py`.

### Interface (RF09, RF10)

- `app/app_pages/resposta.py`, em `PAGINAS_ADMIN`, com o ícone `:material/tune:`.
  - Provedores no topo, com `tabela_provedores`: a variável e "definida" ou "falta", nunca o valor.
  - Modelo do perfil só para leitura, com link para Modelos.
  - `st.form` com a chave pela versão, como em Modelos: temperatura (0 a 2, passo 0,1), top-k por collection (1 a 50), limiar de distância (0 a 2, passo 0,01) e a política (`st.text_area`, `max_chars=2000`, com a legenda de que as regras fixas prevalecem).
  - "Salvar como versão N+1" e o toast da versão criada.
- O erro de validação aparece com `st.error`, e o acesso negado para.
- Nome: "Configuração" colidiria com a legenda "Configurações" da barra lateral; o humano escolheu "Resposta" na aprovação (2026-10-28).

### Import-linter (RNF01)

Nenhum contrato novo. A página só chama casos de uso, e o núcleo não importa nada novo. `lint-imports` confere.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Página edita os três parâmetros | `tests/app/test_resposta.py`, com `AppTest`: muda os campos, salva e a versão ativa tem os valores |
| Versão seguinte e consultas com ela | `tests/aplicacao/test_perfil.py` e `tests/test_composicao.py`: `DefinirConfiguracao` e, depois, `perguntar` grava `perfil_versao` novo |
| Chave sem valor | `AppTest` com a chave falsa no ambiente: o valor não aparece na página |
| Política anexada depois das regras | Gerador falso que captura as instruções: começam com `INSTRUCOES` (ou as do compositor) e terminam com a moldura e a política |
| Sem política, nada muda | Teste de igualdade das instruções e dos dois hashes com os de hoje |
| Recusa vira abstenção pela política | Testes do simples e do multiagente, com o verificador sem chamada |
| Recusa real | Passo manual nos dois modos, com uma política que proíbe um tema e uma pergunta sobre ele com evidência no índice |
| Admin no núcleo | `AcessoNegado` para o usuário comum nos dois casos de uso |

### Avaliação e reprodutibilidade

- Natureza F2: com a política vazia, as respostas avaliadas não mudam (instruções e hashes iguais).
- Temperatura, top-k e limiar já eram do perfil. A rodada fixa a versão (`Responder(versao_perfil=…)`, pendência "Perfil fixo na avaliação", SPEC-010). A política da versão da rodada deve ser vazia, ou o relatório a declara.
- A métrica de abstenção (SPEC-031) passa a separar a origem `politica` de `limiar` e `modelo`.

### Riscos

- O modelo pode ignorar a política ou recusar demais. A instrução reduz isso, mas não garante, e o passo manual mede o caso típico. Vai para as limitações, junto com a injeção de instrução (RF10).
- O admin pode escrever uma política que contradiz uma regra fixa ("não cite fontes"). A moldura diz que as regras fixas prevalecem, e a citação e a abstenção continuam conferidas no código.
- Mudar o limiar pela tela muda a abstenção. A calibração continua pendente (pendência "Calibração do limiar sem vazamento"), e a tela só cria versões.

Sem ADR novo nem dependência nova.

## Tarefas

1. [x] Política no perfil: `ParametrosPerfil.politica`, migração 022, adaptador SQLite e `OrigemAbstencao.POLITICA`, com testes.
2. [x] Prompt: `MARCADOR_POLITICA`, `MOLDURA_POLITICA`, `com_politica`, `hash_comportamento` e `recusa_da_politica`, com testes (sem política, nada muda).
3. [x] Modo simples com a política e a recusa, com testes.
4. [x] Modo multiagente com a política no compositor e no caminho sem evidência, e a recusa antes do verificador, com testes.
5. [x] Casos de uso `ConfiguracaoResposta` e `DefinirConfiguracao`, na composição e nos serviços de teste, com testes (admin, mantém o modelo e o mapa, recusa igual e segredo, consulta seguinte com a versão nova).
6. [x] Página Admin › Resposta em `PAGINAS_ADMIN`, com testes `AppTest` (edita, salva, chave sem valor, usuário comum barrado).
7. [x] Documentos: `visao-geral.md`, `interface.md` (sete páginas), READMEs das camadas tocadas e o roteiro do passo manual em `docs/testes-manuais/017-perfis-politica.md`.

## Verificação

2026-10-28, commit `7b85a72`.

| Critério | Como | Resultado |
| --- | --- | --- |
| Página Admin › Resposta edita temperatura, top-k e limiar | `tests/app/test_resposta.py` (`AppTest`): `test_salva_os_quatro_campos_na_versao_seguinte_e_mantem_o_modelo_e_o_mapa`, `test_campos_respeitam_as_faixas` | Passou |
| Temperatura nova cria a versão seguinte e as consultas a registram | `test_alterar_a_temperatura_cria_a_versao_seguinte`, `test_definir_configuracao_cria_a_versao_seguinte_e_mantem_o_modelo_e_o_mapa`, `test_consulta_depois_de_definir_a_configuracao_registra_a_versao_nova` | Passou |
| A tela mostra só se a chave existe | `test_mostra_os_provedores_sem_o_valor_da_chave`, `test_configuracao_mostra_os_parametros_o_modelo_e_se_a_chave_existe` | Passou |
| Política versionada e anexada depois das regras fixas, nos dois modos | `test_politica_vai_nas_instrucoes_depois_das_regras_fixas`, `test_politica_vai_so_ao_compositor_depois_das_regras_fixas`, `test_politica_vai_ao_compositor_sem_evidencia`, `test_politica_vai_e_volta_e_a_versao_antiga_le_vazio` | Passou |
| Sem política, instruções e hash iguais aos de hoje | `test_sem_politica_as_instrucoes_ficam_como_estao`, `test_sem_politica_os_hashes_sao_os_de_antes`, `test_sem_politica_as_instrucoes_e_o_hash_sao_os_de_hoje`, `test_sem_politica_o_hash_e_as_instrucoes_ficam_como_antes` | Passou |
| Recusa vira abstenção com origem `politica`, sem fontes | `test_recusa_da_politica_vira_abstencao_sem_fontes_com_origem_propria`, `test_recusa_do_compositor_vira_abstencao_sem_chamar_o_verificador`, `test_recusa_sem_evidencia_troca_o_ensinar_o_geral` | Passou |
| Política que proíbe um tema faz recusar, nos dois modos | Passo manual em `docs/testes-manuais/017-perfis-politica.md` | Pendente: o humano adiou a execução |
| Casos de uso conferem o admin no núcleo | `test_so_admin_cria_versao`, `test_configuracao_so_para_admin`, `test_usuario_comum_nao_ve_a_pagina` | Passou |
| `uv run lint-imports` | Comando | Passou: 9 contratos mantidos |
| Testes passam | `uv run pytest` | Passou: 1319 testes |

```text
$ uv run pytest
1319 passed, 4 deselected, 5 warnings in 52.13s

$ uv run lint-imports
Analyzed 132 files, 507 dependencies.
Contracts: 9 kept, 0 broken.
```

O passo manual fica desmarcado até o humano rodá-lo e o `/verificar` registrar o resultado.

## Revisão acadêmica

2026-10-30, commit `c278307`.

**CBBs e objetivo:** RF09 e RF10 são "Suporte" e não têm CBB próprio. A entrega dá a parte de configuração e de escopo à B2 (métodos habilitadores), com a abstenção pela política (RF14) e o perfil versionado (RNF03). Avança o objetivo específico 4 (recuperação e resposta com registro analítico), na etapa de demonstração da DSR.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| #1, #3, #4, #6, #11: rastreio, RAG sem laço (2 e 9 chamadas), taxonomia, reprodutibilidade e divergências | Sem ressalva | Aceito |
| #2: a SPEC-031 separa a abstenção só por `limiar` e `modelo` | Registrar como pendência | `pendencias.md`, "Origem `politica` na abstenção correta" |
| #5: a rodada pode usar uma versão com política não vazia | Registrar como pendência | `pendencias.md`, "Política não vazia na rodada" (SPEC-010) |
| #9: a obediência à política só tem o passo manual | Registrar como pendência | `pendencias.md`, "Obediência à política sem número" |
| #10: prazo e passo manual de recusa real | O humano adiou o passo manual e segue para o `/pr` | `pendencias.md`, "Passo manual da SPEC-017"; o critério fica desmarcado |
| #8: RF09 e RF10 sem CBB próprio | Aceito como suporte à B2 | Cap. 4 |

**Para o texto:**

- Cap. 4: guardrails em duas camadas (RF10), com as regras fixas no código e a política do admin atrás de uma moldura que diz que as regras prevalecem. A política é versionada com o perfil, e o hash do comportamento muda só quando há política.
- Cap. 4: três origens de abstenção (`limiar`, `modelo`, `politica`), e a recusa da política não cita fontes nem aponta autores.
- Cap. 4: no multiagente, a política vai só a quem escreve a resposta final, e o teto de 9 chamadas não muda.
- Cap. 5 e limitações: a política reduz, não garante; a verificação foi manual e sem número (pendência), e o passo manual de recusa real está adiado.
- Pergunta da banca: "Como você sabe que a política é obedecida?"

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Desvio: `hash_comportamento` do plano ficou como `hash_instrucoes(*instrucoes, politica="")`, o nome que já existe; renomear só mexeria nos três usos sem mudar o efeito.
- Desvio: a recusa pela política não recebe o "Quem trabalhou na área" que o `Responder` acrescenta às abstenções: apontar autores dos trechos do tema proibido iria contra a recusa. Teste nos dois modos.
- Limite aceito: se o compositor falha, as partes dos especialistas saem prontas (já era assim), e elas não receberam a política. Vai para as limitações com o risco de o modelo ignorar a política.
- Sugestão: histórico das versões do perfil na página, com a diferença entre elas (RNF03).
- Sugestão: o orquestrador barra a pergunta proibida antes dos especialistas, para poupar as chamadas.
