SELECT
    id_pesquisa,
    titulo,
    ano_publicacao,
    orientador,
    resumo,
    categoria::TEXT AS categoria,
    status_submissao::TEXT AS status_submissao,
    id_universidade
FROM Pesquisa
WHERE id_pesquisa = %(id_pesquisa)s;