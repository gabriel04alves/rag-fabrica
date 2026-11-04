# SPEC-014: login Google, papéis e HTTPS

Passos manuais da [SPEC-014](../specs/ativas/014-acesso-bolsistas.md). Os `AppTest` simulam a identidade; só estes passos passam pelo Google de verdade.

## 1. Cliente OAuth no Google Cloud

1. No [Google Cloud Console](https://console.cloud.google.com/), crie ou escolha um projeto.
2. Em *APIs e serviços › Tela de consentimento OAuth*, escolha o tipo *Externo*, preencha nome e e-mail de suporte e acrescente os escopos `openid`, `email` e `profile`. Enquanto o app estiver em teste, só os *usuários de teste* cadastrados ali conseguem entrar.
3. Em *Credenciais › Criar credenciais › ID do cliente OAuth*, escolha *Aplicativo da Web* e autorize os redirects:
   - `http://localhost:8501/oauth2callback`, para o teste local;
   - `https://<endereço público>/oauth2callback`, quando houver servidor.
4. No `.env`, preencha (veja o `.env.example`):

   ```sh
   RAG_LOGIN=google
   GOOGLE_CLIENT_ID=...
   GOOGLE_CLIENT_SECRET=...
   RAG_COOKIE_SECRET=...      # python -c "import secrets; print(secrets.token_hex(32))"
   RAG_URL_PUBLICA=http://localhost:8501
   RAG_ADMINS=<seu e-mail>
   ```

## 2. Login em `localhost`

Suba o app pelo lançador: `uv run streamlit run src/rag_fabrica/app/servidor.py` (ou `docker compose up --build -d`).

| Passo | Esperado | Resultado |
| --- | --- | --- |
| Abrir <http://localhost:8501> sem login | Só a tela "Entrar com Google" | |
| Entrar com o e-mail de `RAG_ADMINS` | Termo de consentimento; o botão só libera depois de marcar "Li e concordo" | |
| Aceitar o termo | Chat, Minha conta e o menu Admin com Usuários | |
| Em Admin › Usuários, cadastrar uma segunda conta como Usuário | A conta aparece na tabela com consentimento pendente | |
| Entrar com a segunda conta (outra janela anônima) | Termo e, depois, só Chat e Minha conta, sem Admin | |
| Abrir `/repositorios` na URL com a segunda conta | A página não existe para ela | |
| Desativar a segunda conta como admin e interagir na janela dela | Tela "Sem acesso", com "A conta ... está desativada" | |
| Entrar com uma conta fora da lista | Tela "Sem acesso", com "não está liberado" | |
| Minha conta › Sair | Volta para a tela de entrada | |
| `sqlite3 dados/catalogo.db "select usuario from consultas order by id desc limit 3"` depois de perguntar | Só ids pseudônimos, nenhum e-mail | |

## 3. HTTPS no endereço público (RNF10)

O Google só aceita redirect `http` em `localhost`. No endereço público, o app fica atrás de um proxy com HTTPS, e `RAG_URL_PUBLICA` passa a ser `https://<endereço>`.

**Atualização (SPEC-054, 2026-11-03):** o endereço público passou a ser o domínio do app no Fabroku, com HTTPS do Let's Encrypt e o nginx do Dokku na frente ([ADR-0033](../adr/0033-implantacao-no-fabroku.md), Proposto). As variáveis e os pedidos ao admin estão na seção "Fabroku" de [`operacao-servidor.md`](../processo/operacao-servidor.md). As opções A e B abaixo ficam como registro, para o caso de o artefato rodar fora do Fabroku pelo Compose, que só publica o app em `127.0.0.1`.

### Opção A: proxy que a Fábrica já tiver

Encaminhe o domínio para `http://127.0.0.1:8501`, com WebSocket, porque o Streamlit fala com o navegador por `/_stcore/stream`. Num nginx:

```nginx
location / {
    proxy_pass http://127.0.0.1:8501;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 86400;
}
```

### Opção B: Caddy no Compose

Um serviço `proxy` com a imagem do Caddy, portas 80 e 443 abertas e um `Caddyfile` com `<domínio> { reverse_proxy app:8501 }`. O Caddy obtém e renova o certificado do Let's Encrypt sozinho, mas exige um domínio que aponte para a máquina. Como muda a entrega (ADR-0012), essa opção entra por um ADR antes de ser implementada.

### Conferir

| Passo | Esperado | Resultado |
| --- | --- | --- |
| Abrir `https://<endereço>` | Certificado válido e a tela de entrada | |
| Entrar com Google | Volta para `https://<endereço>/oauth2callback` e entra | |
