INSERT INTO Pesquisa (
    titulo,
    ano_publicacao,
    orientador,
    resumo,
    categoria,
    id_universidade
)
VALUES (
    %(titulo)s,
    %(ano_publicacao)s,
    %(orientador)s,
    %(resumo)s,
    %(categoria)s,
    %(id_universidade)s
)
RETURNING
    id_pesquisa,
    titulo,
    ano_publicacao,
    orientador,
    resumo,
    categoria::TEXT AS categoria,
    status_submissao::TEXT AS status_submissao,
    id_universidade;