# Passo manual: SPEC-049, worker morto por falta de memória

**Executado em:** 2026-10-31, no commit `992c4fe`, no notebook do desenvolvimento (7,5 GB de RAM, com outros contêineres no ar). **Resultado: passou.**

Critério: com o worker morto por falta de memória, o job termina em erro com motivo, não fica em execução (RNF02), e o app continua respondendo.

## Preparação

Projeto Compose isolado (`-p rag-oom`), com volumes próprios, para não tocar no índice real. A imagem foi reconstruída com o código da branch.

```sh
export RAG_WORKER_MEMORIA=600m RAG_WORKER_CPUS=2 RAG_WORKER_MEMORIA_MAX_MB=5000 RAG_PORTA=8599
docker compose -p rag-oom -f docker/compose.yaml build worker
docker compose -p rag-oom -f docker/compose.yaml up -d
```

O teto suave ficou em 5000 MB (acima do limite do contêiner) de propósito, para que só o `mem_limit` agisse. O teto suave não foi exercitado neste passo.

O job foi enfileirado com um `INSERT` em `jobs` (tipo `ingestao`, repositório `fabricadesoftware-ifc/curso-modelagem-dados-django`, 1 MB). O worker pegou o job e começou a baixar os pesos do EmbeddingGemma 2 para o volume `modelos`.

## Resultado

- O download levou cerca de 25 minutos (volume `modelos` chegou a 1.421 MB). O job ficou em `executando` com o contêiner em 500 a 540 MiB de 600.
- Ao carregar o modelo, o kernel matou o processo: `Memory cgroup out of memory: Killed process (rag-worker) ... anon-rss:592972kB`. O Docker registrou o evento `oom` e `die` com código 137.
- O `restart: unless-stopped` subiu o worker de novo (`RestartCount=1`). No início, o `recuperar_interrompidos` marcou o job como `erro`: `interrompido: o worker parou durante a execução`, e o log trouxe `1 job interrompido marcado como erro`.
- O app seguiu `healthy`, com `HTTP 200` em `/_stcore/health`, sem reinício e com 113 MiB. O host e os outros contêineres não foram afetados.

## Observação

O motivo do erro é genérico: não diz que foi memória. Quem olha a página Repositórios vê "o worker parou", sem saber que deve subir `RAG_WORKER_MEMORIA`. Está em `capacidade.md` como R6 e segue como sugestão para o humano decidir.

## Limpeza

`docker compose -p rag-oom -f docker/compose.yaml down -v` removeu os contêineres e os volumes do teste. Os volumes `rag-fabrica_dados` e `rag-fabrica_modelos` ficaram como estavam. A imagem `rag-fabrica:latest` agora é a da branch.
