SELECT
    id_pesquisa,
    titulo,
    categoria::TEXT AS categoria,
    ano_publicacao,
    orientador,
    resumo,
    status_submissao::TEXT AS status_submissao,
    universidade,
    autores,
    areas,
    palavras_chave
FROM vw_catalogo_pesquisas
WHERE id_pesquisa = %(id_pesquisa)s;