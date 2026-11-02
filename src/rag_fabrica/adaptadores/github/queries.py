"""Textos das consultas GraphQL do GitHub, preservados sem alteração."""




REPOSITORIOS = """
query repositorios($org: String!, $cursor: String) {
  organization(login: $org) {
    repositories(first: 100, after: $cursor, orderBy: {field: NAME, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes { name visibility primaryLanguage { name } }
    }
  }
}
"""

ISSUES = """
query issues($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    issues(first: 100, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes { comments { totalCount } }
    }
  }
}
"""

# Comentários de revisão ficam nas threads. Um PR com mais de 100 threads é
# raro na Fábrica; acima disso, a contagem fica por baixo, o que só pode tirar
# um PR da lista de candidatos, nunca incluir um indevido.
PULL_REQUESTS = """
query pullRequests($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    pullRequests(first: 50, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        comments { totalCount }
        reviewThreads(first: 100) { nodes { comments { totalCount } } }
      }
    }
  }
}
"""


# Conteúdo das discussões, para a classe A3, com o login de quem escreveu e
# nunca o e-mail (SPEC-008, RNF04). Os limites por página cabem no custo da GraphQL; acima deles a
# discussão fica marcada como incompleta, nunca omitida em silêncio.
DISCUSSOES_ISSUES = """
query discussoesIssues($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    issues(first: 50, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body state createdAt updatedAt closedAt author { login }
        comments(first: 100) { totalCount nodes { body createdAt author { login } } }
      }
    }
  }
}
"""

DISCUSSOES_PRS = """
query discussoesPrs($owner: String!, $nome: String!, $cursor: String) {
  repository(owner: $owner, name: $nome) {
    pullRequests(first: 20, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body state merged createdAt updatedAt closedAt mergedAt author { login }
        headRefName baseRefName
        comments(first: 100) { totalCount nodes { body createdAt author { login } } }
        reviews(first: 50) { totalCount nodes { body createdAt author { login } } }
        reviewThreads(first: 50) {
          totalCount
          nodes { path comments(first: 50) { totalCount nodes { body createdAt author { login } } } }
        }
      }
    }
  }
}
"""


# Sincronização (SPEC-015): só as issues atualizadas desde a marca e os PRs do mais recente ao
# mais antigo, que a coleta lê até a primeira página mais velha que a marca.
DISCUSSOES_ISSUES_DESDE = DISCUSSOES_ISSUES.replace(
    "$cursor: String)", "$cursor: String, $since: DateTime!)", 1
).replace("after: $cursor, orderBy", "after: $cursor, filterBy: {since: $since}, orderBy", 1)
DISCUSSOES_PRS_RECENTES = DISCUSSOES_PRS.replace(
    "orderBy: {field: CREATED_AT, direction: ASC}", "orderBy: {field: UPDATED_AT, direction: DESC}", 1
)
