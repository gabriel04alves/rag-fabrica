# SPEC-022: permissão por projeto

Passos manuais dos critérios "Na página Admin › Projetos, o admin marca um projeto como restrito e escolhe os usuários que o veem" e "Um repositório privado ingerido num projeto restrito não aparece para um usuário fora dele" (RF11, ADR-0016). Os `AppTest` cobrem a página e o seletor; aqui a conferência é com dois usuários reais.

## Preparação

- Dois usuários sem papel de admin em Admin › Usuários, os dois ativos e com o termo aceito: A (membro) e B (fora).
- Um repositório indexado que só o projeto restrito terá. O ideal é um privado; enquanto o token não alcança os privados (pendência "Repositórios privados no token"), use um público.
- Sem Google, `RAG_LOGIN=local` só tem o admin local: o passo com A e B precisa do login Google ou de duas contas no modo `google` em teste.

## Passos

1. Suba o app (`uv run streamlit run src/rag_fabrica/app/servidor.py`) e entre como admin.
2. Em Admin › Projetos, crie o projeto "Sigilo" com o repositório da preparação. Em "Acesso", escolha "Restrito aos membros", marque A e clique em "Salvar acesso". O projeto mostra "Restrito · 1 membro".
3. Ponha o mesmo repositório num projeto aberto e confira o aviso "Também em projeto aberto, à vista de todos". Tire-o do projeto aberto: o aviso some.
4. Entre como A. O seletor do chat lista "Sigilo"; pergunte algo que só o repositório responde: a resposta cita o repositório.
5. Entre como B. O seletor não lista "Sigilo". Uma pergunta de autoria ("quem trabalhou em X?") num projeto aberto não traz o handle que só aparece no repositório restrito.
6. Como admin, tire A dos membros e salve. Como A, abra a conversa do passo 4: a página recusa, dizendo que o projeto é restrito.

## O que conferir

- O conteúdo do repositório do projeto restrito não aparece para B em nenhuma tela: seletor, resposta, fontes ou sugestão de autores.
- A recusa do passo 6 vem na próxima interação, sem sair e entrar de novo.
- Em `consultas`, as perguntas de B não têm o repositório restrito no escopo.

## Resultado

2026-10-21: passou, executado pelo humano no `/verificar` em `33a906e` (Admin › Projetos e dois usuários).
