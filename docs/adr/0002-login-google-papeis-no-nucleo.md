# ADR-0002: Autenticar com `st.login` e Google; checar papéis no núcleo

- **Status:** Aceito
- **Data:** 2026-10-04
- **Requisitos:** RF11, RNF04, RNF10
- **Origem:** [especificação](../contexto/2026-10-04-especificacao-artefato-rag.md)

## Contexto

O sistema tem dois papéis, admin e usuário. Guardar senha própria traz risco e trabalho sem ganho para a pesquisa.

## Decisão

O login é feito por `st.login` com Google. A tabela `usuarios` (e-mail, papel, ativo) é editada pelo admin. O `st.navigation` esconde páginas por papel, e o núcleo confere o papel em cada caso de uso de admin.

## Alternativas consideradas

- **Senha própria:** exige armazenar e proteger credenciais.
- **Checar o papel só na interface:** não é testável e pode ser contornado.

## Consequências

- A autorização é testável sem interface.
- Com bolsistas usando o sistema, o endereço público precisa de HTTPS (RNF10).
