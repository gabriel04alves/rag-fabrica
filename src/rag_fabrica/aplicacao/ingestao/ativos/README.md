# `aplicacao/ingestao/ativos`

A camada prata: cada ativo sai com a classe da taxonomia e o texto já mascarado, antes de qualquer chunk ou embedding. O texto de uma discussão ou de um commit começa pelo cabeçalho, que o chunking repete nos chunks seguintes. `__init__.py` reexporta `montar_ativos` e os tetos.

| Módulo | Responsabilidade |
| --- | --- |
| `montagem.py` | `montar_ativos`: os ativos de arquivo, discussão e commit, e a reunião dos de autoria, mapa e linha do tempo. |
| `mascara.py` | `Mascara`: mascara cada texto e soma as ocorrências do repositório (RF18). |
| `autoria.py` | Os ativos da classe Autoria (A5): o repositório e os diretórios mais mexidos (RF13). |
| `mapa.py` | O mapa do repositório: estrutura, arquivos-chave e extensões, num ativo só (SPEC-038). |
| `linha_do_tempo.py` | A linha do tempo por período, em ordem de data, com os tetos de um chunk (SPEC-025). |
| `utils.py` | `contagem`: a frase de contagem que o mapa e a linha do tempo repetem (R17). |
