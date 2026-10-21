# SPEC-016: documentos técnicos por upload

Passo manual do critério "Uma pergunta no escopo do projeto cita o documento enviado, com nome e página" (RF04, RF12). O `AppTest` não simula o `st.file_uploader`, então o envio real também é conferido aqui.

## Passos

1. Suba o app (`uv run streamlit run src/rag_fabrica/app/servidor.py`) e, em outro terminal, deixe o worker pronto (`uv run rag-worker executar --uma-vez` depois do envio).
2. Em Admin › Projetos, num projeto com ao menos um repositório indexado, abra "Documentos" e envie um PDF pequeno, com camada de texto, de duas ou três páginas, escolhendo a classe. Use um texto que os repositórios não respondem (por exemplo, uma ata com uma decisão inventada para o teste).
3. Confira o arquivo em `dados/bruto/documentos/<hash>.pdf` e a situação "na fila" na tabela.
4. Rode `uv run rag-worker executar --uma-vez`. Na página, a situação vira "indexado", com partes e chunks.
5. Envie um `.txt` e um PDF escaneado (ou um PDF de imagem): o `.txt` é recusado na hora com a mensagem em português; o escaneado termina o job em erro com "PDF sem camada de texto".
6. No chat, abra uma conversa nesse projeto e pergunte o que só o documento responde.

## O que conferir

- A resposta cita o documento como "documentos · <nome>.pdf, p. N", e N é a página certa.
- O link abre a página do documento na parte citada, com o texto mascarado; o botão "Baixar o original" só aparece para o admin.
- Numa conversa de outro projeto, a mesma pergunta não cita o documento.

## Passo das mudanças pedidas (tarefas 12 a 16)

1. Em Admin › Projetos, envie dois arquivos de uma vez (por exemplo, um PDF e um Markdown), com uma descrição.
2. Rode `uv run rag-worker executar --uma-vez` duas vezes; os dois ficam "indexado".
3. Em Admin › Documentos, escolha o PDF e envie uma versão nova com um texto diferente. Rode o worker de novo; a versão vai a 2.
4. No chat, pergunte algo que só o texto novo responde: a resposta cita o PDF com o texto novo.
5. Remova o Markdown (marque a confirmação), rode o worker e confira que ele sumiu da tabela e de `dados/bruto/documentos/`.

## Resultado

2026-10-21: passou, executado pelo humano no `/verificar`. Envio e citação em `dd05829`; vários arquivos, versão nova e remoção em `53ce5c7`.
