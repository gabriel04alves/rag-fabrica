"""Termo de consentimento do primeiro acesso (RNF04, SPEC-014).

Mudar o texto pede uma versão nova: quem aceitou a anterior aceita de novo.
"""

# PENDENTE: texto a validar com o orientador (pendência "Com o Fábio", CEP).
# Versão 2 (SPEC-018): o termo passou a citar as avaliações das respostas e os comentários.
VERSAO_TERMO = 2

TERMO = """\
Este sistema é o artefato de um Trabalho de Conclusão de Curso do Bacharelado em \
Sistemas de Informação do IFC Araquari. Ele responde perguntas sobre os projetos da \
Fábrica de Software a partir dos repositórios, citando as fontes.

Ao usar o sistema, você concorda que:

- as suas perguntas, as respostas, as fontes citadas e as suas avaliações das respostas, \
com os comentários que você escrever, ficam registradas com um identificador pseudônimo no \
lugar do seu e-mail, para medir o uso e a qualidade das respostas;
- o seu e-mail fica só na lista de acesso, usada para liberar a entrada e o papel;
- o pesquisador pode analisar esses registros de forma agregada, sem identificar quem perguntou;
- você pode pedir ao administrador que desative o seu acesso a qualquer momento.

Não cole senhas, tokens ou dados pessoais nas perguntas. O sistema mascara os segredos \
que reconhece antes de gravar, mas não garante encontrar todos."""
