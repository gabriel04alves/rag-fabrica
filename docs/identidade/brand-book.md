# Brand book — RAG Fábrica

**Versão:** 1.0  
**Data:** 31 de outubro de 2026  
**Escopo:** identidade verbal e visual do artefato de TCC e de sua interface.  
**Status:** documento de referência derivado do estado atual do projeto; recomendações estão identificadas como tais.

> Este brand book organiza a identidade que o produto já expressa e estabelece orientações para mantê-la coerente. Não substitui requisitos, ADRs, especificações nem decisões humanas pendentes.

## 1. Essência da marca

### Nome

**RAG Fábrica** é a forma curta e preferida para falar do produto. Em contextos acadêmicos ou institucionais, use **RAG da Fábrica de Software** ou **artefato de gestão do conhecimento técnico da Fábrica de Software**. O nome de repositório `rag-fabrica` é identificador técnico, não grafia editorial.

### Descrição de uma frase

Um assistente de consulta ao conhecimento técnico registrado nos repositórios GitHub da Fábrica de Software, que recupera evidências, apresenta fontes e reconhece quando não encontrou material suficiente.

### Propósito

Ajudar integrantes da Fábrica a localizar e compreender conhecimento técnico distribuído entre código, documentação, decisões, processos e registros de autoria, com respostas rastreáveis.

### Promessa

**Encontrar o que a Fábrica registrou, explicar com clareza e mostrar de onde veio cada resposta.**

A promessa está condicionada à cobertura do índice e à qualidade dos materiais de origem. A marca não deve sugerir que o sistema conhece todo o trabalho da organização ou que substitui a validação humana.

### Pilares

1. **Rastreabilidade:** respostas apoiadas em evidências incluem fontes clicáveis; no modo agêntico, conhecimento geral é distinguido do material da Fábrica.
2. **Honestidade:** sem evidência suficiente, o sistema admite que não encontrou. Não encena certeza.
3. **Conhecimento organizado:** o produto conecta classes diferentes de ativos e respeita projeto, repositório e escopo de acesso.
4. **Clareza didática:** explica em português, com linguagem adequada à pergunta e sem esconder a origem das afirmações.
5. **Responsabilidade técnica:** protege segredos, mascara credenciais e trata o conteúdo recuperado como dado, nunca como instrução.

### Personalidade

- **Confiável:** demonstra a evidência e os limites da resposta.
- **Próxima:** conversa em português brasileiro e reduz o jargão quando ele não ajuda.
- **Técnica sem ostentação:** transmite competência por precisão, não por excesso de termos ou efeitos visuais.
- **Didática:** organiza explicações em passos e contexto quando necessário.
- **Sóbria:** privilegia leitura, hierarquia e previsibilidade sobre decoração.

## 2. Posicionamento e limites

### Para quem

Integrantes e administradores da Fábrica de Software que precisam consultar conhecimento técnico guardado nos repositórios e documentos autorizados. O acesso aos projetos segue as permissões definidas pelo sistema.

### Categoria

Assistente de recuperação e consulta de conhecimento técnico com geração de respostas apoiadas em fontes (RAG). O modo multiagente é uma implementação própria do projeto e opera atrás de portas do núcleo.

### O que diferencia a experiência

- Escopo explícito por projeto e repositórios selecionados.
- Fontes recuperadas apresentadas como links.
- Abstenção quando falta evidência acima do limiar configurado.
- No modo agêntico, marcadores de origem por afirmação: `[n]` para material da Fábrica e `[geral]` para conhecimento geral do modelo.
- Autoria exibida pelo handle do GitHub, nunca pelo e-mail.

### Limites de comunicação

Não prometa “resposta sempre correta”, “todo o conhecimento da Fábrica”, atualização instantânea, memória humana, auditoria perfeita ou autonomia para alterar repositórios. Não chame conteúdo geral do modelo de fonte da Fábrica. O índice depende da ingestão, da seleção de ativos e da atualidade dos materiais.

## 3. Identidade verbal

### Idioma e registro

Use português brasileiro em interface, documentação, mensagens e respostas do produto. Prefira frases curtas, verbos concretos e termos do vocabulário do domínio: projeto, repositório, conversa, fonte, ingestão, sincronização e perfil.

Use termos técnicos quando forem necessários para a tarefa. Explique-os na primeira ocorrência em textos voltados a usuários menos técnicos. Preserve nomes oficiais de comandos, campos e classes quando a precisão operacional exigir.

### Voz por situação

| Situação | Voz | Exemplo de direção |
|---|---|---|
| Resposta com evidência | Clara e explicativa | Responda primeiro; contextualize depois; vincule cada afirmação ao material citado. |
| Falta de evidência | Direta e calma | “Não encontrei evidência suficiente nos repositórios selecionados.” |
| Conhecimento geral no modo agêntico | Transparente | Marque com `[geral]`; deixe claro que não é informação retirada do índice. |
| Erro recuperável | Prática | Diga o que falhou e qual ação o usuário pode tentar. |
| Operação em andamento | Objetiva | Nomeie a tarefa e mostre progresso quando disponível. |
| Ação administrativa destrutiva | Precisa | Identifique o objeto e peça confirmação antes de remover ou substituir. |

### Microcopy

- Prefira rótulos que nomeiem a ação e o objeto: **Ingerir selecionados**, não apenas **Ingerir**.
- Prefira **Fontes (3)** a rótulos vagos como “Referências”.
- Use **Em andamento** junto de texto ou ícone; cor sozinha não comunica estado.
- Evite antropomorfismo excessivo, promessas grandiosas, humor em erros e mensagens que culpem a pessoa.
- Não exponha traceback, token, e-mail, segredo ou identificador sensível em mensagens.

### Escrita do nome

- Título e texto: **RAG Fábrica**.
- Referência acadêmica: **RAG da Fábrica de Software**.
- Código, URL ou identificador: `rag-fabrica`.
- Não alternar sem motivo entre “RAG Fabrica”, “RAG-Fábrica” e “RAGFactory”.

## 4. Identidade visual vigente

Esta seção descreve valores já registrados no tema e na documentação da interface. O tema claro e escuro pode ser escolhido pelo usuário.

### Paleta

| Papel | Claro | Escuro | Uso |
|---|---|---|---|
| Primária | `#2563EB` | `#2563EB` | Ação primária, foco, seleção e realces interativos. |
| Fundo principal | `#FFFFFF` | `#0E1117` | Área de leitura e conversa. |
| Fundo secundário | `#F1F5F9` | `#1A202C` | Agrupamento de superfícies e áreas secundárias. |
| Texto principal | `#0F172A` | `#F1F5F9` | Conteúdo principal. |
| Link | `#1D4ED8` | `#60A5FA` | Navegação e fontes clicáveis. |
| Fundo da barra lateral | `#F8FAFC` | `#151A23` | Diferencia a navegação do conteúdo. |
| Fundo secundário da barra | `#EEF2F6` | `#1E2532` | Agrupamentos na navegação. |
| Texto da barra | `#334155` | `#CBD5E1` | Navegação e informações auxiliares. |
| Borda da barra | `#E2E8F0` | `#2A3240` | Separação discreta de superfícies. |

A primária é azul nos dois temas para manter contraste do texto branco dos botões. Não use vermelho como cor principal: o padrão vermelho da plataforma pode ser interpretado como erro. Cores semânticas de sucesso, aviso e erro devem continuar associadas a rótulos e ícones, nunca à cor isolada.

### Contraste e acessibilidade

O tema foi definido para manter contraste mínimo de 4,5:1 em texto normal sobre fundos, links e texto de botão primário, e 3:1 para a primária quando usada como componente visual. Preserve essa intenção ao alterar cores. Não coloque texto pequeno sobre imagem ou gradiente. Garanta estados de foco visíveis e que controles tenham rótulos compreensíveis.

### Tipografia e hierarquia

A aplicação usa a tipografia nativa do Streamlit. Preserve a hierarquia contida: títulos principais em torno de `2rem`, níveis seguintes em `1.5rem` e `1.25rem`. Evite títulos enormes que dominem a conversa ou introduzam fontes remotas. Use negrito para orientar leitura, não para enfatizar parágrafos inteiros.

### Composição

- O chat é a superfície principal; navegação e administração ficam visualmente secundárias.
- A barra lateral agrupa conversas e navegação sem competir com a resposta.
- Use uma ação principal por grupo, posicionada ao final e com rótulo explícito.
- Deixe conteúdo frequente visível; recolha conteúdo raro, técnico ou destrutivo.
- Mensagens, fontes, feedback e estados devem ter separação consistente e alinhamento simples.
- Prefira elementos nativos do Streamlit. CSS está restrito à apresentação estática do login já estabelecida no projeto; não amplie essa exceção sem solicitação e decisão apropriadas.

## 5. Símbolo e recursos gráficos

A tela de entrada atual utiliza um robô como elemento de marca e uma demonstração estática de resposta com trechos de código, pull request e citações numeradas. Isso comunica assistência técnica e rastreabilidade. A demonstração é ilustrativa: não deve parecer uma consulta real nem oferecer links que sugiram conteúdo verificável.

Use o robô com moderação. A marca é o sistema de consulta e evidência, não a personalidade de um personagem. Citações numeradas podem servir como motivo gráfico, desde que não confundam decoração com fonte real. Não invente um logotipo oficial, símbolo registrado, slogan permanente ou regras de uso de marca externa sem validação do responsável.

## 6. Direção de imagem e exemplos

### Recomendado

- Interfaces de código, documentação e conhecimento técnico apresentadas de modo organizado.
- Diagramas simples que expliquem fluxo, escopo ou origem das respostas.
- Capturas fictícias claramente demonstrativas, com conteúdo seguro e fontes não clicáveis quando forem cenográficas.
- Espaço em branco, superfícies neutras e azul reservado a interação.

### Evitar

- Robôs genéricos em excesso, cérebros luminosos, redes neurais decorativas e gradientes “de IA”.
- Ilustrações que indiquem autonomia, vigilância ou acesso irrestrito aos repositórios.
- Screenshots contendo tokens, dados pessoais, e-mails, caminhos locais ou respostas sem contexto.
- Gráficos de desempenho sem método, período e configuração identificados.

## 7. Aplicações da marca

### Login

Apresente nome, propósito e uma explicação curta sobre o material consultado. Demonstre resposta com citações e nota que explique o vínculo entre número e fonte. Mantenha a ação de entrada nativa e clara. No mobile, priorize primeiro o acesso e depois o exemplo visual.

### Chat

Mantenha a pergunta e a resposta no foco. Fontes ficam acessíveis e identificadas; estados de abstenção devem ser honestos e úteis. No modo agêntico, o selo de conhecimento geral e os marcadores devem seguir distinguíveis no claro e no escuro.

### Administração

Use nomes de páginas orientados à tarefa e feedback após gravações. Indique quando uma operação enfileira trabalho para o worker e quando ela termina. Apresente estados com texto, ícone e, quando adequado, cor.

### Apresentações e documentos acadêmicos

Descreva o RAG como artefato de apoio à gestão do conhecimento técnico no contexto da Fábrica de Software. Distinga o que é implementado, diagnosticado e fora do escopo na taxonomia do KM. Não confunda a origem histórica na KAM com os códigos atuais do KM; use o prefixo do sistema quando mencionar CBBs.

## 8. Regras para manter consistência

1. A fonte de verdade visual é `src/rag_fabrica/app/.streamlit/config.toml`; as convenções estão em `docs/arquitetura/interface.md`.
2. Regras de comportamento vêm dos requisitos, ADRs e especificações aprovadas, não deste documento.
3. Não acrescente provedor ou modelo à comunicação da marca como se fosse identidade do produto; modelo e provedor são configuração técnica.
4. Não use uma fonte, citação ou autoria sem vínculo verificável com o índice.
5. Não represente a marca com cores que contrariem o tema ou reduzam contraste.
6. Mudanças de identidade visual devem manter leitura nos temas claro e escuro, teclado, estados de foco e responsividade.
7. Recomendações deste documento não autorizam mudança de interface. Mudanças de produto seguem o fluxo de spec do repositório.

## 9. Referências internas

- `README.md` — visão do projeto e arquitetura.
- `docs/arquitetura/interface.md` — princípios, tema, navegação e padrões de interface.
- `src/rag_fabrica/app/.streamlit/config.toml` — tokens atuais do tema.
- `docs/memoria/estado.md` — fase e trabalho em andamento.
- `docs/memoria/pendencias.md` — decisões que continuam abertas.
- `.agents/skills/tcc-rag-fabrica/references/km-itcmf.md` — orientação para terminologia acadêmica do KM e da KAM.

## 10. Síntese rápida

**RAG Fábrica** ajuda a encontrar e entender o conhecimento técnico que a Fábrica registrou. Sua identidade deve parecer clara, confiável, técnica e sóbria. Azul destaca ações; superfícies neutras protegem a leitura. A voz responde em português, mostra evidências e admite limites. Toda apresentação deve preservar a diferença entre material recuperado e conhecimento geral do modelo.
