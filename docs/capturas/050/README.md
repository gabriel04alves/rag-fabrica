# Exploração da SPEC-050

Capturas de 2026-10-30, com o código da branch e o tema do app. Chrome 156, perfil descartável, serviços falsos dos testes e identidade “Admin de demonstração”. Sem `.env`, provedores, índice persistente ou dados pessoais. O login e a saída são simulados; as telas e a navegação são as do produto.

## Antes

- `antes/login-1440.png`: título, descrição e ação num cartão central pequeno.
- `antes/chat-1440.png`: depurador vazio à direita e campo de pergunta no rodapé, ocupando a largura das duas colunas. Confirma a desconexão descrita no plano.

## Implementação do login

- `depois/login-{light,dark}-{390,768,1440}.png`: apresentação e exemplo fictício, com ação nativa. Sem rolagem horizontal nas seis combinações inspecionadas.
- Os dois testes novos falharam antes da alteração por ausência de HTML. Depois: 25 testes de sessão/disposição passaram; nove contratos de importação preservados.
- `uv build --wheel --out-dir /tmp/spec050/dist` passou; os três arquivos de `app/login/` estão na wheel, sem mudança de dependências ou empacotamento.
- `agent-browser` não está instalado. Inspeção pelo Chrome existente com CDP, sem instalar ferramentas. O lançador temporário usa a mesma configuração `.streamlit/config.toml` do produto.

Estas são evidências de implementação. A verificação formal e a revisão acadêmica continuam nas etapas próprias.

## Implementação do depurador

- `depois/chat-{light,dark}-{390,768,1440}.png`: entrada junto ao histórico; painel recolhível ao lado ou empilhado pelo Streamlit (390 px).
- No navegador, o texto “Rascunho preservado” continuou na entrada após ligar, desligar e ligar o modo. Só Enter enviou a pergunta. Sem rolagem horizontal nas seis combinações.
- Os testes novos de painel recolhível e entrada na coluna falharam antes do código. O teste de falha também mostrou o resumo incorretamente concluído após rerun. Após os ajustes: 52 testes de chat, depurador e disposição passaram; nove contratos preservados.
- A entrada deixa de ser fixa no rodapé nos dois modos. O cabeçalho do depurador fica fora do espaço substituído durante a geração, e os detalhes dos passos continuam recolhidos.

## Acabamento

- Teclado: o botão de entrada e o cabeçalho do painel receberam foco por Tab no Chrome; a ação nativa continuou alcançável. O resumo do rastro manteve o estado de falha após alternar o modo. A ida à página Projetos, o retorno ao chat e a saída simulada não deixaram o HTML do login nas páginas internas.
- `depois/login-foco.png`, `depurador-vazio.png`, `depurador-ao-vivo.png`, `depurador-recolhido.png`, `depurador-falha.png` e `depurador-falha-apos-rerun.png` documentam os estados. Gerador falso com espera de 3 s; nenhuma cota consumida.
- Os pares de cor próprios do exemplo foram acrescentados ao teste de contraste. Sessão e tema: 40 testes passaram. A inspeção mecânica do Impeccable não apontou achados (`[]`). O SVG decorativo que o `st.html` sanitizava foi removido.
- Limite da inspeção: OAuth real e comportamento de leitores de tela não foram simulados; o roteiro manual os reserva para `/verificar`.
