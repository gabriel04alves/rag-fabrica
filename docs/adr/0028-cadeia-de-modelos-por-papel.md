# ADR-0028: Cadeia de modelos por papel no `.env`, com fallback só na sobrecarga e nunca na avaliação

- **Status:** Aceito (2026-10-27)
- **Data:** 2026-10-25
- **Requisitos:** RF19, RNF02, RNF03, RNF05, RNF09
- **Origem:** [SPEC-042](../specs/finalizadas/042-modelos-por-agente.md), depois da sobrecarga da Gemini no uso do modo multiagente (SPEC-039)
- **Altera:** [ADR-0018](0018-geracao-com-fallback-entre-provedores.md) (Aceito), na parte de onde a cadeia fica; refina o [ADR-0025](0025-modo-multiagente-implementacao-propria.md) (Proposto), no esforço por papel e na contagem do teto

## Contexto

No modo multiagente, cada papel usa o modelo do seu nível de esforço (`RAG_MODELO_LEVE`, `MEDIO`, `FORTE`), e o nível vazio usa o modelo do perfil. Em 2026-10-25, a Gemini respondeu 503 e 429 durante o uso, e a cota gratuita do modelo do perfil (20 requisições por dia) não aguenta uma pergunta de até 9 chamadas. A Groq responde em menos de 1 s, mas limita a 8.000 tokens por minuto por modelo, o que não comporta os quatro especialistas em paralelo. Os papéis de um mesmo nível têm necessidades diferentes, e um nível com um modelo só não tem para onde ir quando o provedor cai.

O ADR-0018 prevê uma cadeia de modelos no perfil versionado, editada no admin (SPEC-026), e cita a cadeia fixa no `.env` como corte. A avaliação (SPEC-010) precisa de uma rodada de cerca de 2.000 chamadas com os mesmos modelos do começo ao fim (RF19).

## Decisão

Cada papel do modo multiagente tem uma cadeia ordenada de modelos, lida do `.env` só pela composição; o núcleo cai para o próximo modelo apenas quando o provedor está indisponível, e nunca no modo avaliação.

- `RAG_MODELO_<PAPEL>` (por exemplo, `RAG_MODELO_COMPOSITOR`) aceita `provedor:modelo[,provedor:modelo...]`, na ordem de tentativa, e vale acima do nível. Os níveis continuam valendo e também aceitam cadeias. Sem papel nem nível, vale o modelo do perfil, como hoje. O modelo do perfil não entra no fim da cadeia sem estar escrito.
- Os adaptadores levantam `ProvedorIndisponivel`, definida em `portas/`, no 429 e no 5xx depois das suas repetições e na cota diária esgotada. Qualquer outro erro propaga sem fallback.
- Cada tentativa é uma chamada ao LLM e ocupa uma vaga do teto de 9. A tentativa que caiu fica em `consultas_etapas` com a situação `sobrecarga`, e a seguinte registra o modelo que respondeu.
- Com `fallback=False` no `Responder`, o que a CLI de avaliação usa, só o primeiro modelo de cada cadeia responde, a sobrecarga propaga e não aciona o modo simples por falha.
- A SPEC-026 leva o mapa para o perfil versionado e a página do admin, sem mudar o núcleo.

## Alternativas consideradas

- **Só por nível de esforço:** não separa os especialistas do verificador nem os especialistas entre si, e o limite por minuto da Groq continua estourando.
- **Cadeia no perfil já nesta entrega:** é a SPEC-026; aqui o prazo é o congelamento da avaliação.
- **Fallback em qualquer erro:** esconderia erro de configuração (chave inválida, modelo inexistente) atrás de outro modelo.
- **Fallback fora do teto:** mudaria o teto de 9 chamadas do ADR-0025.
- **Fallback com registro também na avaliação:** a rodada misturaria modelos, e a comparação entre configurações perderia sentido.

## Consequências

- O chat continua respondendo quando um provedor cai, e cada papel pode ir ao provedor que melhor serve à tarefa dele.
- As respostas do chat podem vir de modelos diferentes; a análise de uso (C4) separa por `consultas_etapas.modelo`.
- Com muitas sobrecargas, o teto acaba antes do compositor, e a resposta sai com as partes prontas ou se abstém.
- O `.env` ganha até nove variáveis opcionais.
- Como verificar: testes com gerador falso conferem a ordem da cadeia, a etapa `sobrecarga`, o teto e o modo sem fallback; testes com HTTP falso conferem que os adaptadores só levantam `ProvedorIndisponivel` em erro temporário; o import-linter mantém o SDK fora do núcleo.

## Validação com o RAG agêntico (2026-10-27)

Conferido no `/plano` da SPEC-026 e aceito pelo humano. O fallback só na sobrecarga, a tentativa no teto de 9 e o modo sem fallback na avaliação seguem valendo para o modo agêntico. Uma parte é transitória: "no `.env`". Com a SPEC-026, o mapa passa ao perfil versionado, como o ADR-0018 decide, e as variáveis `RAG_MODELO_<PAPEL>` e de nível só semeiam a primeira versão com mapa. Os níveis de esforço deixam de escolher modelo depois da semente: o perfil guarda a cadeia já resolvida de cada papel, o que fecha a lacuna de reprodutibilidade do ADR-0025.

