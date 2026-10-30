# ADR-0029: Guardar as conexões com provedores de geração no SQLite, com a chave cifrada

- **Status:** Proposto
- **Data:** 2026-10-30
- **Requisitos:** RNF05, RF09, RF11, RNF03; toca RF18, RF19
- **Origem:** pedido do humano em 2026-10-30. O rascunho da SPEC-046 foi absorvido pela seção "Diretivas para a implementação" (roadmap de 2026-10-30); o número 046 não se reaproveita.

## Contexto

O RNF05 e o `AGENTS.md` dizem que as chaves ficam só no `.env` e que só o módulo de composição o lê. Os provedores de geração são três, fixos em `composicao._provedores` (Gemini, Groq e Ollama). Para usar a OpenAI, a Anthropic ou outro provedor, é preciso mudar o código, editar o `.env` e reiniciar. A SPEC-026 já tirou o mapa de modelos do `.env` e o pôs no perfil versionado, editado no Admin; a chave ficou de fora (era fora do escopo).

O humano quer uma área de Admin para as credenciais e a conexão com qualquer provedor. O adaptador `GeradorOpenAICompativel` (SPEC-039) já fala com qualquer API compatível com a da OpenAI, o que cobre a maior parte dos provedores sem SDK novo.

## Decisão

As conexões com provedores de geração ficam numa tabela `conexoes` do SQLite, editada só pelo admin, com a chave de API cifrada por uma chave-mestra que fica no `.env` (`RAG_CHAVE_MESTRA`) e que só a composição lê.

- A cifra é Fernet, da biblioteca `cryptography`, que já está no lock como dependência do `authlib` e passa a ser dependência direta.
- A chave é decifrada só no adaptador, com a chave-mestra entregue pela composição. O núcleo recebe e repassa a chave como valor opaco, sem `repr`, e nunca a devolve à interface.
- Uma conexão tem nome, tipo (`gemini` ou `openai_compativel`), URL base e chave. Nome, tipo e URL não mudam depois do cadastro; só a chave se troca. O nome é o prefixo de `conexao:modelo` no mapa do perfil (ADR-0028).
- O `.env` só semeia as conexões na primeira subida, como na SPEC-026.
- Continuam no `.env`: a chave-mestra, o token do GitHub, os segredos do login e a chave da Gemini usada pelo embedder `gemini`.
- O RNF05 passa a dizer: "Token do GitHub somente leitura; segredos no `.env` ou, para as conexões de geração, cifrados no banco com a chave-mestra do `.env`".

## Diretivas para a implementação

Valem para a spec que vier a implementar este ADR (CBB: Suporte; ADRs 0018, 0021, 0025 e 0028).

- **Domínio:** a conexão é uma entidade do núcleo (nome, tipo, URL base e se tem chave). A chave circula como valor opaco `Segredo`, com `repr` mascarado. Nenhum nome de provedor ou de modelo entra no núcleo (ADR-0021).
- **Porta `Conexoes`:** listar, obter, gravar, trocar a chave e remover. A chave se decifra no adaptador SQLite, com a chave-mestra entregue pela composição.
- **Tabela:** migração 023, `conexoes` (nome único, tipo, URL base, chave cifrada, criada em, chave trocada em).
- **Tipos:** `gemini` (adaptador atual) e `openai_compativel` (`GeradorOpenAICompativel` com a URL base da conexão), que cobre Groq, OpenAI, Anthropic, OpenRouter, Mistral, DeepSeek e Ollama.
- **Imutabilidade:** nome, tipo e URL não mudam depois do cadastro; mudar o destino é cadastrar outra conexão. Assim um `conexao:modelo` gravado numa versão do perfil aponta sempre para o mesmo destino (RNF03, RF19).
- **Remoção:** não se remove conexão usada pelo mapa da versão ativa do perfil; o caso de uso diz que papéis a usam.
- **Casos de uso de admin:** cadastrar, trocar a chave, testar e remover, com o papel conferido no núcleo e o usuário comum recusado (RF11).
- **Sem reinício:** `ProvedoresConfigurados` lê as conexões a cada pergunta e descarta o gerador em cache quando a chave muda. Um provedor cadastrado na hora já pode entrar no mapa da página Modelos; a recusa de conexão sem chave segue no núcleo (RF09).
- **Sem chave-mestra:** o app sobe com as conexões marcadas como sem chave, sem quebrar.
- **Semente:** na primeira subida com a migração, `GEMINI_API_KEY`, `GROQ_API_KEY` e `OLLAMA_URL` semeiam as conexões `gemini`, `groq` e `ollama`, com os nomes do mapa atual, para nenhuma versão do perfil quebrar. Depois, mudar o `.env` não muda as conexões.
- **Página:** `app_pages/conexoes.py` (Configurações › Conexões), antes de Modelos. Lista nome, tipo, URL, "chave definida" ou "—" e a data da última troca; cadastra com a chave num campo de senha que se esvazia ao salvar; "Testar" faz uma chamada mínima e mostra só "ok" ou o erro sem a chave. Avisa que o provedor recebe trechos do escopo. A tabela de provedores sai da página Modelos.
- **Fora do escopo:** chave e modelo por usuário (BYOK, pendência própria; a tabela serve de base); o embedder; SDK nativo por provedor (spec e ADR próprios, se a API compatível não bastar); listar modelos pelo `/models` (sugestão futura); o juiz do RAGAS (SPEC-011); custo ou cota por conexão; que provedores valem para projeto restrito (pendência "Provedores gratuitos e projetos restritos"); recifrar ao trocar a chave-mestra.
- **Em aberto para o plano:** se a Gemini deixa de ser obrigatória para o app subir (exige que todo papel tenha conexão no mapa); se a camada compatível da Anthropic basta para o compositor; se o worker, que hoje não gera texto, fica sem a chave-mestra.

## Alternativas consideradas

- **Manter tudo no `.env` e só mostrar na página:** é o estado atual. Não atende ao pedido, e acrescentar provedor segue exigindo código e reinício.
- **Chave em texto puro no SQLite:** um backup ou uma cópia do volume `dados` vazaria todas as chaves.
- **Cofre externo (Vault, gerenciador de segredos da nuvem):** é infraestrutura nova para uma instância local com um admin, e não cabe no Docker Compose do RNF07.
- **SDK nativo por provedor (Anthropic, OpenAI):** dá acesso a recursos próprios, mas traz uma dependência por provedor. Fica para quando um provedor não funcionar pela API compatível.

## Consequências

- Acrescentar ou trocar um provedor vira ação do admin, sem código e sem reinício.
- O volume `dados` passa a guardar segredos cifrados; perder a `RAG_CHAVE_MESTRA` torna as chaves ilegíveis, e o admin as cadastra de novo. Trocar a chave-mestra exige recifrar, o que fica fora da SPEC-046.
- A interface passa a receber uma chave digitada: o campo é de senha, se esvazia ao salvar, e a chave não entra em `session_state`, log nem mensagem de erro.
- O `AGENTS.md` (regra "Só o módulo de composição lê o `.env`; segredos não saem dali") e o RNF05 mudam ao aceitar.
- Verificação: teste que grava uma conexão e confere que o valor da chave não aparece no arquivo do SQLite; teste que procura o valor em `consultas`, `jobs`, logs e `repr`; import-linter sem contrato novo, porque a `cryptography` fica no adaptador SQLite; testes dos casos de uso (papel, imutabilidade, remoção bloqueada, troca de chave sem reinício, semente); `AppTest` da página; e o passo manual de cadastrar uma conexão compatível que não existia (OpenAI ou Anthropic), testá-la, pô-la no compositor e responder em português com ao menos uma fonte clicável (RF12, RNF06).
