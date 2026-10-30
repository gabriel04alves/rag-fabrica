# Exploração da SPEC-050

Capturas de 2026-10-30, com o código da branch e o tema do app. Chromium headless por CDP, perfil descartável, e a tela de entrada renderizada sozinha (`sessao._tela_entrar`) com a mesma `.streamlit/config.toml` do produto. Sem `.env`, provedores, índice ou dados pessoais.

## Antes

- `antes/login-1440.png`: título, descrição e ação num cartão central pequeno (SPEC-030).
- `antes/login-codex-1440.png`: a primeira tentativa desta entrega. Marca só em texto, exemplo num bloco escuro fixo que pesa no tema claro e não lembra o chat, citações como texto `[1] [2]`, parágrafo estreito e botão esticado na coluna.

## Depois

- `depois/login-{light,dark}-1440.png`, `login-light-768.png`, `login-dark-390.png` e `login-light-390-palco.png`. O comportamento do produto, citar a fonte, virou o recurso visual: o título termina com a citação 1, e a nota de rodapé no fim da coluna a resolve, com a regra de abstenção. À direita, um palco com o trecho de código, o pull request e a resposta citada em folhas sobrepostas; os números das folhas casam com as citações da resposta. Tudo é fictício e rotulado assim, sem links.
- Em palco estreito, uma container query empilha as folhas sem giro. Sem rolagem horizontal em 390, 768 e 1440 px; em 390 px a ação fica acima da dobra.
- `depois/login-menu-tema.png`: o menu ⋮ com Sistema, Claro e Escuro (`toolbarMode = "viewer"`). `login-menu-escuro-sistema-claro.png`: sistema claro e Escuro escolhido no menu; o login segue a escolha, porque as cores usam `light-dark()` sobre o `color-scheme` que o Streamlit põe no contêiner do app.
- Movimento: só a entrada das folhas, uma vez, desligada com `prefers-reduced-motion`.
- Contraste: os pares do login nos dois temas estão em `tests/app/test_tema.py` (AA, 4,5:1). O detector do Impeccable não apontou achados (`[]`).
- O `st.html` descarta `svg` e todo `<style>` cujo texto pareça uma tag, até num comentário. Os ícones são máscaras CSS (Lucide, ISC) e o CSS não tem o sinal de menor.

## Depurador

As mudanças do chat e do depurador da primeira tentativa foram desfeitas a pedido do humano; o chat volta ao estado da `dev`.

Limite da inspeção: OAuth real e leitores de tela não foram simulados; o roteiro manual os reserva para `/verificar`.
